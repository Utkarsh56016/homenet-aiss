"""Rootless checks for externally pinned identity and source provenance."""

import hashlib
import os
from pathlib import Path
import subprocess
from types import SimpleNamespace

import pytest

from homenet_aiss.lab_live import blive1_integrity as integrity


def test_host_pin_verifies_nsfs_and_current_observer_without_pid1(monkeypatch):
    seen = []
    monkeypatch.setattr(integrity.os, "fstat", lambda fd: SimpleNamespace(st_ino=101, st_dev=9))
    monkeypatch.setattr(integrity.os, "stat", lambda path: seen.append(path) or SimpleNamespace(st_ino=202, st_dev=9))
    monkeypatch.setattr(integrity.fcntl, "ioctl", lambda fd, request: integrity.CLONE_NEWNET)
    integrity.verify_host_anchor(3, 101, 202)
    assert seen == ["/proc/self/ns/net"]


@pytest.mark.parametrize("case", ["wrong_type", "wrong_host", "wrong_observer", "different_device", "unavailable"])
def test_host_pin_rejects_identity_uncertainty(monkeypatch, case):
    host = SimpleNamespace(st_ino=101, st_dev=9)
    current = SimpleNamespace(st_ino=202, st_dev=9)
    if case == "wrong_host":
        host.st_ino = 100
    elif case == "wrong_observer":
        current.st_ino = 201
    elif case == "different_device":
        current.st_dev = 10
    monkeypatch.setattr(integrity.os, "fstat", lambda fd: host)
    monkeypatch.setattr(integrity.os, "stat", lambda path: current)
    def ioctl(fd, request):
        if case == "unavailable":
            raise PermissionError("not available")
        return 1 if case == "wrong_type" else integrity.CLONE_NEWNET
    monkeypatch.setattr(integrity.fcntl, "ioctl", ioctl)
    with pytest.raises(ValueError):
        integrity.verify_host_anchor(3, 101, 202)


def test_library_fd_must_match_mapped_inode_and_approved_hash(tmp_path):
    library = tmp_path / "libpcap.so"
    library.write_bytes(b"fixture")
    fd = os.open(library, os.O_RDONLY)
    try:
        st = os.fstat(fd)
        device = f"{os.major(st.st_dev):02x}:{os.minor(st.st_dev):02x}"
        maps = f"1000-2000 r-xp 00000000 {device} {st.st_ino} /some/path\n"
        approved = hashlib.sha256(b"fixture").hexdigest()
        assert integrity.verify_loaded_library(fd, approved, maps) == approved
        with pytest.raises(ValueError, match="digest"):
            integrity.verify_loaded_library(fd, "0" * 64, maps)
        with pytest.raises(ValueError, match="not mapped"):
            integrity.verify_loaded_library(fd, approved, maps.replace(str(st.st_ino), "0"))
        with pytest.raises(ValueError, match="deleted"):
            integrity.verify_loaded_library(fd, approved, maps.rstrip() + " (deleted)\n")
    finally:
        os.close(fd)


def test_committed_source_verification_rejects_worktree_tampering(tmp_path):
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    source = tmp_path / "collector.py"
    source.write_bytes(b"original\n")
    subprocess.run(["git", "-C", str(tmp_path), "add", "collector.py"], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "-c", "user.name=Test", "-c", "user.email=test@example.com",
                    "commit", "-qm", "fixture"], check=True)
    commit = subprocess.check_output(["git", "-C", str(tmp_path), "rev-parse", "HEAD"], text=True).strip()
    assert integrity.verify_committed_files(tmp_path, commit, ("collector.py",)) == {
        "collector.py": hashlib.sha256(b"original\n").hexdigest()
    }
    source.write_bytes(b"tampered\n")
    with pytest.raises(ValueError, match="differs"):
        integrity.verify_committed_files(tmp_path, commit, ("collector.py",))
    with pytest.raises(ValueError, match="path"):
        integrity.verify_committed_files(tmp_path, commit, ("../collector.py",))


def test_regular_file_cannot_pose_as_namespace_fd(tmp_path, monkeypatch):
    anchor = tmp_path / "anchor"
    anchor.write_bytes(b"not a namespace")
    with anchor.open("rb") as stream:
        inode = os.fstat(stream.fileno()).st_ino
        with pytest.raises(ValueError, match="unavailable"):
            integrity.verify_host_anchor(stream.fileno(), inode, inode + 1)
