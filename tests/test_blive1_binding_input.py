"""Bounded binding input checks that never create a capture socket."""

import os
from pathlib import Path

import pytest

from homenet_aiss.lab_live import blive1_run


def options(home, binding):
    return [
        "--authorize-r2-capture", "--output", str(home / "HN-AISS-BLIVE1-new"),
        "--duration", "1", "--host-inode", "1", "--observer-inode", "2",
        "--ifindex", "3", "--bridge-ifindex", "4", "--peer-ifindex", "5",
        "--boot-id", "boot", "--binding-sha256", "a" * 64,
        "--bindings", str(binding), "--commit", "b" * 40, "--segment-id", "segment",
    ]


@pytest.mark.parametrize("kind", ["oversize", "symlink", "hardlink"])
def test_unsafe_binding_rejected_before_output_or_process(tmp_path, monkeypatch, kind):
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: tmp_path))
    binding = tmp_path / "HN-AISS-BLIVE1-BINDING-example"
    if kind == "oversize":
        binding.write_bytes(b"x" * 8193)
    else:
        target = tmp_path / "source"
        target.write_bytes(b"[]")
        if kind == "symlink":
            binding.symlink_to(target)
        else:
            os.link(target, binding)
    with pytest.raises(SystemExit) as exc:
        blive1_run.main(options(tmp_path, binding))
    assert exc.value.code == 2
    assert not (tmp_path / "HN-AISS-BLIVE1-new").exists()
