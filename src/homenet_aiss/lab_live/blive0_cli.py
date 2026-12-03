"""Compare local B-LIVE0 test fixtures. This command cannot qualify a live source."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

from .b1_contract import BINDING_SCHEMA, Binding
from .b1_replay import _read_regular
from .blive0_contract import Frame, Receipt
from .blive0_oracle import qualify

MAX_PCAP_BYTES = 2 * 1024 * 1024
MAX_FRAME_BYTES = 8192
MAX_FRAMES = 4096
MAX_RECEIPT_BYTES = 8192
MAX_BINDINGS_BYTES = 16384


def _strict_json(data: bytes):
    def unique(items):
        result = dict(items)
        if len(result) != len(items):
            raise ValueError("duplicate JSON key")
        return result

    def invalid(value):
        raise ValueError(f"non-finite number: {value}")

    return json.loads(data.decode("utf-8"), object_pairs_hook=unique, parse_constant=invalid)


def _frames(raw: bytes) -> tuple[Frame, ...]:
    if raw and not raw.endswith(b"\n"):
        raise ValueError("frame file has an incomplete final record")
    if raw.count(b"\n") > MAX_FRAMES:
        raise ValueError("frame count exceeds the segment bound")
    result = []
    for line in raw.split(b"\n")[:-1]:
        if len(line) > MAX_FRAME_BYTES:
            raise ValueError("frame JSON exceeds the record bound")
        result.append(Frame.from_mapping(_strict_json(line)))
    return tuple(result)


def _bindings(raw: bytes) -> tuple[Binding, ...]:
    items = _strict_json(raw)
    if not isinstance(items, list) or not 2 <= len(items) <= 16:
        raise ValueError("invalid binding count")
    if any(not isinstance(item, dict) or item.get("schema") != BINDING_SCHEMA for item in items):
        raise ValueError("explicit B1 binding schema required")
    return tuple(Binding(**item) for item in items)


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("pcap", "frames", "receipt", "reference-receipt", "bindings"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--previous-receipt", type=Path)
    args = parser.parse_args(argv)
    try:
        pcap = _read_regular(args.pcap, MAX_PCAP_BYTES)
        raw_frames = _read_regular(args.frames, MAX_PCAP_BYTES)
        raw_receipt = _read_regular(args.receipt, MAX_RECEIPT_BYTES)
        raw_reference = _read_regular(args.reference_receipt, MAX_RECEIPT_BYTES)
        raw_bindings = _read_regular(args.bindings, MAX_BINDINGS_BYTES)
        raw_previous = _read_regular(args.previous_receipt, MAX_RECEIPT_BYTES) if args.previous_receipt else None
        receipt = Receipt.from_mapping(_strict_json(raw_receipt))
        reference = Receipt.from_mapping(_strict_json(raw_reference))
        previous = Receipt.from_mapping(_strict_json(raw_previous)) if raw_previous is not None else None
        report = qualify(pcap, _frames(raw_frames), receipt, _bindings(raw_bindings), previous=previous,
                         reference_receipt=reference)
        code_root = Path(__file__).parent
        report["harness_sha256"] = {
            name: _sha((code_root / name).read_bytes())
            for name in ("blive0_cli.py", "blive0_contract.py", "blive0_oracle.py", "b1_contract.py", "b1_replay.py")
        }
        report["input_sha256"] = {
            "pcap": _sha(pcap), "frames": _sha(raw_frames), "receipt": _sha(raw_receipt),
            "bindings": _sha(raw_bindings),
            "reference_receipt": _sha(raw_reference),
            "previous_receipt": _sha(raw_previous) if raw_previous is not None else None,
        }
    except (OSError, ValueError, TypeError, KeyError, RecursionError) as error:
        report = {
            "status": "INELIGIBLE", "live_source_qualification": "NOT_ESTABLISHED",
            "reasons": ["INVALID_OR_UNAVAILABLE_INPUT"], "detail": str(error),
        }
    print(json.dumps(report, sort_keys=True, allow_nan=False))
    return 0 if report["status"] == "FIXTURE_PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
