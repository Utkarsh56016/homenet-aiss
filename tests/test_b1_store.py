"""Rootless B1 transaction, recovery and retention checks."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import os
import sqlite3

import pytest

from homenet_aiss.lab_live.b1_contract import Binding, Frame, Receipt
from homenet_aiss.lab_live.b1_store import FeatureStore
from homenet_aiss.lab_live.b1_windows import aggregate

CODE = "a" * 40
SRC_MAC = "02:00:00:00:00:01"
DST_MAC = "02:00:00:00:00:02"
SRC_IP = "10.250.42.10"
DST_IP = "10.250.42.20"


def capture(index=0):
    start = index * 5_000_000_000
    end = start + 5_000_000_000
    receipt = Receipt("PCAP_REPLAY", "run", "stream", f"segment-{index}", f"{index + 1:064x}", "a"*64,
                      "lab", start, end, 0, 0, "PCAP_RECORD", 1, 1, 65535, 0, 0, 0, True, True, "b"*64)
    frame = Frame(*receipt.identity, 0, start + 42, "PCAP_RECORD", 1, 1, 65535, 60, 60, False,
                  SRC_MAC, DST_MAC, SRC_IP, DST_IP, 1, end)
    bindings = (Binding("sender", "lab", SRC_MAC, SRC_IP, 0, 20_000_000_000),
                Binding("receiver", "lab", DST_MAC, DST_IP, 0, 20_000_000_000))
    return receipt, aggregate((frame,), receipt, bindings)


def commit(store, index=0, previous=None):
    return store.commit(*capture(index), segment_index=index, previous_sha256=previous, code_commit=CODE)


def test_bounded_store_idempotency_and_atomic_checkpoint(tmp_path, monkeypatch):
    directory = tmp_path / "derived"
    store = FeatureStore(directory, max_segments=2)
    write = store._write_windows

    def failed_write(db, stream, segment_index, windows):
        write(db, stream, segment_index, windows[:1])
        raise RuntimeError("injected precommit failure")

    monkeypatch.setattr(store, "_write_windows", failed_write)
    with pytest.raises(RuntimeError, match="precommit"):
        commit(store)
    restored = FeatureStore(directory, max_segments=2)
    assert restored.read_windows() == ()
    with pytest.raises(ValueError, match="predecessor"):
        commit(restored, index=1)
    assert commit(restored)
    assert not commit(restored)
    previous = capture()[0].source_sha256
    assert commit(restored, index=1, previous=previous)
    first = restored.read_windows(limit=1)
    assert len(first) == 1 and len(restored.read_windows(offset=1)) == 3
    third, rows = capture(2)
    with pytest.raises(ValueError, match="retention exhausted"):
        restored.commit(third, rows, segment_index=2, previous_sha256=capture(1)[0].source_sha256, code_commit=CODE)
    assert len(restored.read_windows()) == 4


def test_concurrent_same_commit_and_conflicting_replay(tmp_path):
    store = FeatureStore(tmp_path / "derived")
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(lambda _: commit(store), range(2))) == [False, True]
    receipt, rows = capture()
    with pytest.raises(ValueError, match="conflicting checkpoint"):
        store.commit(receipt, rows, segment_index=0, previous_sha256=None, code_commit="c"*40)
    assert len(store.read_windows()) == 2


def test_hard_crash_leaves_no_committed_cursor(tmp_path):
    directory = tmp_path / "derived"
    store = FeatureStore(directory)
    pid = os.fork()
    if pid == 0:  # Exit the child without Python or SQLite cleanup.
        write = store._write_windows

        def write_then_exit(db, stream, index, rows):
            write(db, stream, index, rows[:1])
            os._exit(17)

        store._write_windows = write_then_exit
        commit(store)
        os._exit(1)
    _, status = os.waitpid(pid, 0)
    assert os.waitstatus_to_exitcode(status) == 17
    restored = FeatureStore(directory)
    assert restored.read_windows() == ()
    assert commit(restored)
    assert len(restored.read_windows()) == 2


def test_overlapping_segments_refused_gap_preserved_and_bad_row_detected(tmp_path):
    store = FeatureStore(tmp_path / "derived")
    initial, _ = capture()
    assert commit(store)
    overlapping = replace(initial, segment_id="overlap", source_sha256="f"*64)
    frame = Frame(*overlapping.identity, 0, 42, "PCAP_RECORD", 1, 1, 65535, 60, 60, False,
                  SRC_MAC, DST_MAC, SRC_IP, DST_IP, 1, 50)
    bindings = (Binding("sender", "lab", SRC_MAC, SRC_IP, 0, 20_000_000_000),
                Binding("receiver", "lab", DST_MAC, DST_IP, 0, 20_000_000_000))
    overlap_rows = aggregate((frame,), overlapping, bindings)
    with pytest.raises(ValueError, match="overlapping"):
        store.commit(overlapping, overlap_rows, segment_index=1, previous_sha256=initial.source_sha256,
                     code_commit=CODE)
    spaced, spaced_rows = capture(2)
    moved = Frame(*spaced.identity, 0, 10_000_000_042, "PCAP_RECORD", 1, 1, 65535, 60, 60, False,
                  SRC_MAC, DST_MAC, SRC_IP, DST_IP, 1, 10_000_000_100)
    changed_bindings = (replace(bindings[0], valid_until_ns=30_000_000_000), bindings[1])
    with pytest.raises(ValueError, match="provenance changed"):
        store.commit(spaced, aggregate((moved,), spaced, changed_bindings), segment_index=1,
                     previous_sha256=initial.source_sha256, code_commit=CODE)
    assert store.commit(spaced, spaced_rows, segment_index=1, previous_sha256=initial.source_sha256,
                        code_commit=CODE)
    assert len(store.read_windows()) == 4
    with sqlite3.connect(store.path) as db:
        assert db.execute("SELECT gap_ns FROM segments WHERE ordinal=1").fetchone() == (5_000_000_000,)
        db.execute("UPDATE windows SET body=? WHERE ordinal=1", (b"{}",))
    with pytest.raises(ValueError, match="integrity"):
        store.read_windows()


def test_refuses_unqualified_feature_and_foreign_directory(tmp_path):
    directory = tmp_path / "derived"
    store = FeatureStore(directory)
    receipt, rows = capture()
    forged = ({**rows[0], "features": [99.0, 0.0, 60.0]}, *rows[1:])
    with pytest.raises(ValueError, match="invalid feature"):
        store.commit(receipt, forged, segment_index=0, previous_sha256=None, code_commit=CODE)
    with pytest.raises(ValueError, match="provenance"):
        store.commit(replace(receipt, kernel_drops=None), rows, segment_index=0, previous_sha256=None, code_commit=CODE)
    alien = tmp_path / "alien"
    alien.mkdir(mode=0o700)
    source = alien / "events.sqlite3"
    source.write_bytes(b"original")
    with pytest.raises(ValueError, match="unsafe file"):
        FeatureStore(alien)
    assert source.read_bytes() == b"original" and len(list(alien.iterdir())) == 1


def test_quota_and_corruption_fail_explicitly(tmp_path):
    directory = tmp_path / "derived"
    store = FeatureStore(directory, quota_bytes=128 * 1024)
    assert commit(store)
    rogue = directory / "features.sqlite3-journal"
    rogue.write_bytes(b"x" * store.quota_bytes)
    with pytest.raises(ValueError, match="quota"):
        store.read_windows()
    rogue.unlink()
    store.path.write_bytes(b"not a SQLite database")
    with pytest.raises(ValueError, match="corrupt database"):
        FeatureStore(directory, quota_bytes=128 * 1024)
