"""Append-only evidence ledger and attempt recorder with fail-on-overwrite protection."""

from __future__ import annotations

import datetime
import hashlib
import json
from pathlib import Path
from typing import Any, Dict, Optional

from homenet_aiss.core.config import ExperimentConfig
from homenet_aiss.core.errors import EvidenceOverwriteBlockedError
from homenet_aiss.core.provenance import EnvironmentProvenance


class EvidenceRecorder:
    """Manages immutable, append-only experiment attempt directories and manifest persistence."""

    def __init__(self, output_root: Path | str | None = None, repo_root: Path | str | None = None) -> None:
        if repo_root is None:
            self.repo_root = Path(__file__).resolve().parents[3]
        else:
            self.repo_root = Path(repo_root).resolve()

        if output_root is None:
            self.output_root = self.repo_root / "experiments" / "track_a"
        else:
            self.output_root = Path(output_root).resolve()

    def generate_experiment_id(self, date_str: str | None = None, sequence_num: int = 1) -> str:
        if date_str is None:
            date_str = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d")
        return f"HN-AISS-P1A-{date_str}-{sequence_num:03d}"

    def create_attempt(
        self,
        experiment_id: str,
        attempt_num: int = 1,
        config: ExperimentConfig | None = None,
    ) -> dict[str, Any]:
        """Initializes a new attempt directory. Raises EvidenceOverwriteBlockedError if already existing."""
        attempt_id = f"attempt_{attempt_num:03d}"
        attempt_dir = self.output_root / experiment_id / attempt_id

        if attempt_dir.exists():
            raise EvidenceOverwriteBlockedError(
                f"Attempt directory already exists: {attempt_dir}. Overwriting existing evidence is prohibited."
            )

        # Create segregated subdirectories
        raw_dir = attempt_dir / "raw"
        derived_dir = attempt_dir / "derived"
        raw_dir.mkdir(parents=True, exist_ok=False)
        derived_dir.mkdir(parents=True, exist_ok=False)

        config_dict = config.to_dict() if config is not None else {}
        config_hash = config.compute_config_hash() if config is not None else ""

        attempt_metadata = {
            "experiment_id": experiment_id,
            "attempt_id": attempt_id,
            "status": "RUNNING",
            "start_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "config_hash": config_hash,
            "config": config_dict,
            "provenance": EnvironmentProvenance.capture_manifest_metadata(self.repo_root),
            "raw_dir": str(raw_dir),
            "derived_dir": str(derived_dir),
        }

        manifest_path = attempt_dir / "manifest.json"
        with open(manifest_path, "w", encoding="utf-8") as f:
            json.dump(attempt_metadata, f, indent=2)

        return {
            "attempt_dir": attempt_dir,
            "raw_dir": raw_dir,
            "derived_dir": derived_dir,
            "manifest_path": manifest_path,
            "metadata": attempt_metadata,
        }

    def record_attempt_completion(
        self,
        attempt_dir: Path,
        status: str = "COMPLETED",
        derived_metrics: dict[str, Any] | None = None,
        error_info: str | None = None,
    ) -> Path:
        """Finalizes attempt manifest with completion timestamp, status, and raw checksums."""
        manifest_path = attempt_dir / "manifest.json"
        if not manifest_path.is_file():
            raise FileNotFoundError(f"Manifest not found for attempt at {attempt_dir}")

        with open(manifest_path, "r", encoding="utf-8") as f:
            manifest = json.load(f)

        manifest["status"] = status
        manifest["end_utc"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
        if derived_metrics is not None:
            manifest["derived_metrics"] = derived_metrics
        if error_info is not None:
            manifest["error_info"] = error_info

        # Compute raw artifacts checksums
        raw_dir = attempt_dir / "raw"
        raw_checksums = {}
        if raw_dir.is_dir():
            for p in sorted(raw_dir.rglob("*")):
                if p.is_file():
                    h = hashlib.sha256()
                    with open(p, "rb") as f:
                        while chunk := f.read(65536):
                            h.update(chunk)
                    rel_p = str(p.relative_to(attempt_dir))
                    raw_checksums[rel_p] = h.hexdigest()
        manifest["raw_checksums"] = raw_checksums

        with open(manifest_path, "w", encoding="utf-8") as f:
            json.dump(manifest, f, indent=2)

        return manifest_path
