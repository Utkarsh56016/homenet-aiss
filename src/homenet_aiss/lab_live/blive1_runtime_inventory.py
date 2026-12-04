"""Read-only inventory of file-backed executable memory mappings.

Does not capture packets, authenticate mapped RAM, or verify Python imports.
"""

from __future__ import annotations

import ctypes
import ctypes.util
from hashlib import sha256
import json
import os
from pathlib import Path
import stat

MAX_MAPS_BYTES = 2 * 1024 * 1024
MAX_MAPPINGS = 256
MAX_SINGLE_FILE = 64 * 1024 * 1024
MAX_TOTAL_FILE_BYTES = 512 * 1024 * 1024


def snapshot(maps_text: str) -> dict:
    if type(maps_text) is not str or not 0 < len(maps_text.encode()) <= MAX_MAPS_BYTES:
        raise ValueError("missing or oversized process mappings")

    objects = {}
    skipped = 0
    total = 0

    for line in maps_text.splitlines():
        fields = line.split(maxsplit=5)

        if len(fields) < 5:
            raise ValueError("malformed process mappings")

        if "x" not in fields[1]:
            continue

        if len(fields) < 6 or not fields[5].startswith("/"):
            skipped += 1
            continue

        name = fields[5]

        if name.endswith(" (deleted)"):
            raise ValueError("deleted executable mapping cannot be verified")

        if name in objects:
            continue

        if len(objects) >= MAX_MAPPINGS:
            raise ValueError("too many mapped executable files")

        try:
            major, minor = (
                int(value, 16)
                for value in fields[3].split(":")
            )
            expected_device = os.makedev(major, minor)
            expected_inode = int(fields[4])

            fd = os.open(
                name,
                os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW,
            )

            try:
                before = os.fstat(fd)

                if (
                    not stat.S_ISREG(before.st_mode)
                    or before.st_dev != expected_device
                    or before.st_ino != expected_inode
                    or before.st_size > MAX_SINGLE_FILE
                ):
                    raise ValueError(
                        f"mapped executable differs from on-disk file: {name}"
                    )

                total += before.st_size
                if total > MAX_TOTAL_FILE_BYTES:
                    raise ValueError(
                        "mapped executable byte budget exceeded"
                    )

                hashed = sha256()
                offset = 0

                while offset < before.st_size:
                    part = os.pread(
                        fd,
                        min(1024 * 1024, before.st_size - offset),
                        offset,
                    )
                    if not part:
                        raise ValueError(
                            "mapped executable truncated during read"
                        )

                    hashed.update(part)
                    offset += len(part)

                after = os.fstat(fd)

                before_identity = (
                    before.st_dev,
                    before.st_ino,
                    before.st_size,
                    before.st_mtime_ns,
                    before.st_ctime_ns,
                )
                after_identity = (
                    after.st_dev,
                    after.st_ino,
                    after.st_size,
                    after.st_mtime_ns,
                    after.st_ctime_ns,
                )

                if before_identity != after_identity:
                    raise ValueError(
                        "mapped executable changed during read"
                    )
            finally:
                os.close(fd)

        except (OSError, OverflowError) as exc:
            raise ValueError(
                f"unverifiable executable mapping: {name}"
            ) from exc

        objects[name] = {
            "path": name,
            "device": fields[3],
            "inode": expected_inode,
            "size": before.st_size,
            "sha256": hashed.hexdigest(),
        }

    if not objects:
        raise ValueError("no verifiable executable mappings")

    return {
        "schema": "BLIVE1_FILE_MAPPING_INVENTORY_V1",
        "source": "PROC_SELF_MAPS",
        "status": "ON_DISK_FILE_IDENTITIES_ONLY",
        "in_memory_code_verified": False,
        "python_imports_verified": False,
        "skipped_nonfile_executable_mappings": skipped,
        "files": sorted(
            objects.values(),
            key=lambda item: item["path"],
        ),
    }


def current_process_snapshot() -> dict:
    """Inspect this process without loading or opening any capture source."""
    with open("/proc/self/maps", encoding="utf-8") as stream:
        return snapshot(stream.read(MAX_MAPS_BYTES + 1))


def main() -> int:
    library = ctypes.util.find_library("pcap")

    if not library:
        raise SystemExit(
            "libpcap unavailable; no runtime inventory produced"
        )

    # Loads the system library. Does NOT create a capture socket.
    ctypes.CDLL(library)

    result = current_process_snapshot()

    if not any(
        "libpcap.so" in Path(item["path"]).name
        for item in result["files"]
    ):
        raise SystemExit("libpcap mapping not found")

    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
