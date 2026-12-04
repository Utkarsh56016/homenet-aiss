"""Verification primitives for externally pinned capture identities.

A pin proves consistency with the supplied approval. Establishing the host
namespace and binary approvals is an independent operator responsibility.
"""
from __future__ import annotations

import fcntl
import hashlib
import os
from pathlib import Path
import re
import stat
import subprocess

NS_GET_NSTYPE = 0xB703
CLONE_NEWNET = 0x40000000
MAX_FILE_BYTES = 64 * 1024 * 1024
_HASH = re.compile(r"[0-9a-f]{64}")
_COMMIT = re.compile(r"[0-9a-f]{40}")


def verify_host_anchor(fd: int, expected_inode: int, observer_inode: int) -> None:
    """Verify an inherited, operator-pinned namespace FD against this observer."""
    if (type(fd) is not int or fd < 0 or type(expected_inode) is not int
            or type(observer_inode) is not int or min(expected_inode, observer_inode) < 1
            or expected_inode == observer_inode):
        raise ValueError("invalid host namespace approval")
    try:
        host = os.fstat(fd)
        ns_type = fcntl.ioctl(fd, NS_GET_NSTYPE)
        current = os.stat("/proc/self/ns/net")
    except OSError as exc:
        raise ValueError("host namespace identity unavailable") from exc
    if (ns_type != CLONE_NEWNET or host.st_ino != expected_inode
            or current.st_ino != observer_inode or host.st_dev != current.st_dev):
        raise ValueError("host or observer namespace identity mismatch")


def _read_fd(fd: int) -> bytes:
    info = os.fstat(fd)
    if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_FILE_BYTES:
        raise ValueError("executable identity is not a bounded regular file")
    data = bytearray()
    offset = 0
    while offset <= MAX_FILE_BYTES:
        part = os.pread(fd, min(1024 * 1024, MAX_FILE_BYTES + 1 - offset), offset)
        if not part:
            break
        data.extend(part)
        offset += len(part)
    after = os.fstat(fd)
    if (len(data) > MAX_FILE_BYTES or len(data) != info.st_size
            or (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)
            != (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns)):
        raise ValueError("executable identity changed during read")
    return bytes(data)


def verify_executable(fd: int, expected_sha256: str) -> str:
    if type(expected_sha256) is not str or not _HASH.fullmatch(expected_sha256):
        raise ValueError("invalid approved executable digest")
    actual = hashlib.sha256(_read_fd(fd)).hexdigest()
    if actual != expected_sha256:
        raise ValueError("executable digest mismatch")
    return actual


def verify_loaded_library(fd: int, expected_sha256: str, maps_text: str) -> str:
    """Bind a library FD to a mapped device/inode and an approved file digest."""
    if type(maps_text) is not str or len(maps_text) > 2 * 1024 * 1024:
        raise ValueError("process maps unavailable or oversized")
    info = os.fstat(fd)
    expected = (os.major(info.st_dev), os.minor(info.st_dev), info.st_ino)
    found = False
    for line in maps_text.splitlines():
        fields = line.split(maxsplit=5)
        if len(fields) < 5:
            raise ValueError("malformed process maps")
        try:
            major, minor = fields[3].split(":")
            identity = (int(major, 16), int(minor, 16), int(fields[4]))
        except (ValueError, TypeError) as exc:
            raise ValueError("malformed process maps identity") from exc
        if identity == expected:
            if len(fields) == 6 and fields[5].endswith(" (deleted)"):
                raise ValueError("loaded library mapping was deleted")
            found = True
    if not found:
        raise ValueError("approved library is not mapped")
    return verify_executable(fd, expected_sha256)


def verify_committed_files(repo: Path, commit: str, relative_paths: tuple[str, ...]) -> dict[str, str]:
    """Compare each bounded working-tree source to its pinned Git blob."""
    if type(commit) is not str or not _COMMIT.fullmatch(commit):
        raise ValueError("full approved commit is required")
    if type(relative_paths) is not tuple or not relative_paths:
        raise ValueError("approved source paths are required")
    root = Path(repo).resolve(strict=True)
    verified = {}
    for relative in relative_paths:
        path = Path(relative)
        if (type(relative) is not str or not relative or path.is_absolute()
                or any(part in ("..", ".") for part in path.parts) or relative in verified):
            raise ValueError("invalid approved source path")
        target = root / path
        if target.resolve(strict=True) != target:
            raise ValueError("source path resolves through a symlink")
        try:
            proc = subprocess.run(
                ["/usr/bin/git", "-C", str(root), "show", f"{commit}:{relative}"],
                check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=5,
            )
            if len(proc.stdout) > MAX_FILE_BYTES:
                raise ValueError("committed source exceeds limit")
            fd = os.open(target, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC)
            try:
                current = _read_fd(fd)
            finally:
                os.close(fd)
        except (OSError, subprocess.SubprocessError) as exc:
            raise ValueError("committed source identity unavailable") from exc
        if current != proc.stdout:
            raise ValueError("working source differs from approved commit")
        verified[relative] = hashlib.sha256(current).hexdigest()
    return verified
