"""Explicit rootless PCAP-to-feature replay. No model or live source is opened."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
from time import time_ns

from .b1_contract import BINDING_SCHEMA, SCHEMA, Binding
from .b1_replay import _read_regular, read_pcap, read_receipt
from .b1_store import FeatureStore, implementation_sha256
from .b1_windows import MAX_BINDINGS, aggregate


MAX_BINDINGS_BYTES = 16 * 1024
MAX_EVIDENCE_BYTES = 256 * 1024
_SHA256 = re.compile(r"[a-f0-9]{64}")
_COMMIT = re.compile(r"[a-f0-9]{40}")


def _unique_keys(pairs: list[tuple[str, object]]) -> dict:
    values = dict(pairs)
    if len(values) != len(pairs):
        raise ValueError("duplicate binding field")
    return values


def _reject_constant(value: str) -> None:
    raise ValueError(f"nonfinite binding value: {value}")


def read_bindings(path: Path) -> tuple[Binding, ...]:
    """Read an explicit versioned array without accepting unbounded JSON inputs."""
    try:
        raw = _read_regular(path, MAX_BINDINGS_BYTES)
        rows = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_keys, parse_constant=_reject_constant)
        if type(rows) is not list or not 2 <= len(rows) <= MAX_BINDINGS:
            raise ValueError("invalid binding count")
        if any(type(row) is not dict or row.get("schema") != BINDING_SCHEMA for row in rows):
            raise ValueError("explicit B1 binding schema required")
        return tuple(Binding(**row) for row in rows)
    except (TypeError, RecursionError) as exc:
        raise ValueError("malformed device bindings") from exc


def _check_output(directory: Path, sources: tuple[Path, ...]) -> None:
    destination = directory.resolve()
    if directory.absolute() != destination:
        raise ValueError("store path must be an unaliased directory")
    for source in sources:
        source_directory = source.resolve(strict=True).parent
        if destination.is_relative_to(source_directory) or source_directory.is_relative_to(destination):
            raise ValueError("derived store must be disjoint from source directories")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pcap", required=True, type=Path)
    parser.add_argument("--receipt", required=True, type=Path)
    parser.add_argument("--bindings", required=True, type=Path)
    parser.add_argument("--coverage-evidence", type=Path)
    parser.add_argument("--store", required=True, type=Path)
    parser.add_argument("--segment-index", required=True, type=int)
    parser.add_argument("--previous-sha256")
    parser.add_argument("--code-commit", required=True)
    args = parser.parse_args(argv)

    try:
        if not _COMMIT.fullmatch(args.code_commit):
            raise ValueError("explicit full Git commit SHA required")
        checkout = Path(__file__).resolve().parents[3]
        head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=checkout, check=True,
                              capture_output=True, text=True, timeout=3).stdout.strip()
        if head != args.code_commit:
            raise ValueError("requested commit does not match replay checkout HEAD")
        if not 0 <= args.segment_index <= 256:
            raise ValueError("invalid segment index")
        if args.segment_index == 0:
            if args.previous_sha256 is not None:
                raise ValueError("first segment cannot have a predecessor")
        elif args.previous_sha256 is None or not _SHA256.fullmatch(args.previous_sha256):
            raise ValueError("subsequent segments require a predecessor SHA-256")
        sources = (args.pcap, args.receipt, args.bindings)
        if args.coverage_evidence is not None:
            sources += (args.coverage_evidence,)
        _check_output(args.store, sources)

        receipt = read_receipt(args.receipt)
        if (receipt.evidence_sha256 is None) != (args.coverage_evidence is None):
            raise ValueError("coverage evidence file and receipt digest must be supplied together")
        if args.coverage_evidence is not None:
            evidence = _read_regular(args.coverage_evidence, MAX_EVIDENCE_BYTES)
            if not evidence or sha256(evidence).hexdigest() != receipt.evidence_sha256:
                raise ValueError("coverage evidence SHA-256 differs from receipt")
        bindings = read_bindings(args.bindings)
        frames = read_pcap(args.pcap, receipt, processing_time_ns=time_ns())
        records = aggregate(frames, receipt, bindings)
        store = FeatureStore(args.store)
        committed = store.commit(
            receipt, records, segment_index=args.segment_index,
            previous_sha256=args.previous_sha256, code_commit=args.code_commit,
        )
    except (OSError, ValueError, RuntimeError, sqlite3.Error, subprocess.SubprocessError) as error:
        print(f"B1 replay rejected: {error}", file=sys.stderr)
        return 1

    print(json.dumps({
        "mode": "FEATURE_ONLY_REPLAY",
        "source_kind": "PCAP_REPLAY",
        "coverage_status": "REPLAY_ATTESTATION_ONLY" if receipt.qualified else "UNQUALIFIED",
        "live_source_qualification": "NOT_ESTABLISHED",
        "schema": SCHEMA,
        "source_sha256": receipt.source_sha256,
        "code_commit": head,
        "implementation_sha256": implementation_sha256(),
        "segment_index": args.segment_index,
        "committed": committed,
        "record_counts": dict(Counter(row["status"] for row in records)),
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
