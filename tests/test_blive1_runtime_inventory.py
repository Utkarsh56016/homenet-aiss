"""Rootless verification of executable mapping inventory."""

from pathlib import Path
import os

import pytest

from homenet_aiss.lab_live.blive1_runtime_inventory import snapshot


def mapping(path: Path, *, inode=None, deleted=False):
    st = path.stat()
    dev = f"{os.major(st.st_dev):02x}:{os.minor(st.st_dev):02x}"

    return (
        f"1000-2000 r-xp 00000000 {dev} "
        f"{st.st_ino if inode is None else inode} "
        f"{path}{' (deleted)' if deleted else ''}\n"
    )


def test_inventory_hashes_and_deduplicates(tmp_path):
    lib = tmp_path / "lib-fake.so"
    lib.write_bytes(b"known source bytes")

    sample = (
        mapping(lib)
        + mapping(lib)
        + "2000-3000 r-xp 00000000 00:00 0 [vdso]\n"
    )

    result = snapshot(sample)

    assert result["status"] == "ON_DISK_FILE_IDENTITIES_ONLY"
    assert result["in_memory_code_verified"] is False
    assert len(result["files"]) == 1
    assert result["skipped_nonfile_executable_mappings"] == 1
    assert result["files"][0]["sha256"]


@pytest.mark.parametrize(
    "case",
    ["inode", "deleted", "missing", "empty"],
)
def test_unverifiable_mappings_fail_closed(tmp_path, case):
    lib = tmp_path / "lib-fake.so"
    lib.write_bytes(b"known source bytes")

    if case == "inode":
        sample = mapping(lib, inode=lib.stat().st_ino + 1)
    elif case == "deleted":
        sample = mapping(lib, deleted=True)
    elif case == "missing":
        sample = mapping(lib)
        lib.unlink()
    else:
        sample = (
            "2000-3000 r-xp 00000000 00:00 0 [vdso]\n"
        )

    with pytest.raises(ValueError):
        snapshot(sample)
