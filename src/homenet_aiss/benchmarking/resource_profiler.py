"""Resource and latency profiler with high-resolution telemetry, CPU tracking, and fail-closed Jetson target probing."""

from __future__ import annotations

import enum
import os
import platform
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional
import torch


class HostType(str, enum.Enum):
    JETSON_NANO_TARGET = "JETSON_NANO_TARGET"
    OTHER_JETSON = "OTHER_JETSON"
    DEVELOPMENT_HOST = "DEVELOPMENT_HOST"
    UNKNOWN_HOST = "UNKNOWN_HOST"


class DevelopmentHostFingerprint:
    """Captures and verifies the execution host environment fingerprint for x86 formal resource benchmarks."""

    EXACT_REQUIRED_FIELDS = ("architecture", "python_major_minor", "critical_packages_present")
    RECORDED_CONTEXT_FIELDS = (
        "hostname",
        "cpu_model",
        "physical_cores",
        "logical_threads",
        "total_ram_bytes",
        "swap_total_bytes",
        "kernel",
        "os_name",
        "os_version",
        "python_version",
        "python_executable",
        "package_versions",
        "torch_cuda_available",
        "torch_cuda_version",
        "thread_env_vars",
    )

    @classmethod
    def capture_fingerprint(cls, repo_root: Path | str | None = None) -> dict[str, Any]:
        """Captures structured host and runtime fingerprint for formal development-host benchmarks."""
        pkgs = {}
        for name in ("numpy", "scipy", "pandas", "sklearn", "joblib", "torch"):
            try:
                mod = __import__(name)
                pkgs[name] = getattr(mod, "__version__", "UNKNOWN")
            except Exception:
                pkgs[name] = None

        critical_present = all(pkgs.get(k) is not None for k in ("numpy", "scipy", "pandas", "sklearn", "joblib", "torch"))
        cpu_model = platform.processor() or "UNKNOWN"
        try:
            with open("/proc/cpuinfo", "r", encoding="utf-8") as f:
                for line in f:
                    if line.startswith("model name"):
                        cpu_model = line.split(":", 1)[1].strip()
                        break
        except Exception:
            pass

        total_ram = None
        swap_total = None
        try:
            with open("/proc/meminfo", "r", encoding="utf-8") as f:
                for line in f:
                    if line.startswith("MemTotal:"):
                        total_ram = int(line.split()[1]) * 1024
                    elif line.startswith("SwapTotal:"):
                        swap_total = int(line.split()[1]) * 1024
        except Exception:
            pass

        thread_vars = [
            f"{k}={os.environ.get(k, 'UNSET')}"
            for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS")
        ]

        fingerprint = {
            "fingerprint_schema_version": "1.0.0",
            "fingerprint_status": "OBSERVED_AND_FROZEN",
            "capture_timestamp": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "exact_required": {
                "architecture": platform.machine(),
                "python_major_minor": f"{sys.version_info.major}.{sys.version_info.minor}",
                "critical_packages_present": critical_present,
            },
            "recorded_context": {
                "hostname": platform.node(),
                "cpu_model": cpu_model,
                "physical_cores": os.cpu_count(),
                "logical_threads": os.cpu_count(),
                "total_ram_bytes": total_ram,
                "swap_total_bytes": swap_total,
                "kernel": platform.release(),
                "os_name": platform.system(),
                "os_version": platform.version(),
                "python_version": platform.python_version(),
                "python_executable": sys.executable,
                "package_versions": pkgs,
                "torch_cuda_available": torch.cuda.is_available(),
                "torch_cuda_version": torch.version.cuda if torch.cuda.is_available() else None,
                "thread_env_vars": thread_vars,
            },
        }
        return fingerprint

    @classmethod
    def verify_fingerprint_match(cls, observed: dict[str, Any], expected: dict[str, Any]) -> tuple[bool, list[str]]:
        """Verifies observed host fingerprint against expected exact-required fields."""
        mismatches = []
        obs_req = observed.get("exact_required", {})
        exp_req = expected.get("exact_required", {})

        for field in cls.EXACT_REQUIRED_FIELDS:
            if obs_req.get(field) != exp_req.get(field):
                mismatches.append(
                    f"EXACT_REQUIRED mismatch on '{field}': expected {exp_req.get(field)}, observed {obs_req.get(field)}"
                )

        return len(mismatches) == 0, mismatches



class JetsonTargetProbe:
    """Probes execution host hardware identity, Tegra release, and software stack with Nano-specific classification."""

    @classmethod
    def classify_host(cls, model_str: Optional[str], is_tegra: bool, machine: str) -> HostType:
        """Classifies host with fine-grained distinction between Jetson Nano, other Jetson models, and development hosts."""
        model_lower = (model_str or "").lower()
        if "jetson" in model_lower:
            if "nano" in model_lower or "t210" in model_lower:
                return HostType.JETSON_NANO_TARGET
            return HostType.OTHER_JETSON
        if is_tegra:
            if "nano" in model_lower or "t210" in model_lower:
                return HostType.JETSON_NANO_TARGET
            if model_str:
                return HostType.OTHER_JETSON
            return HostType.UNKNOWN_HOST
        if machine in ("x86_64", "AMD64"):
            return HostType.DEVELOPMENT_HOST
        return HostType.UNKNOWN_HOST


    @classmethod
    def probe_host(cls) -> dict[str, Any]:
        info: dict[str, Any] = {
            "platform": platform.platform(),
            "machine": platform.machine(),
            "processor": platform.processor(),
            "python_version": platform.python_version(),
            "uname": " ".join(platform.uname()),
            "device_tree_model": None,
            "nv_tegra_release": None,
            "is_jetson": False,
            "host_type": HostType.UNKNOWN_HOST.value,
            "cuda_available": torch.cuda.is_available(),
            "cuda_version": torch.version.cuda if torch.cuda.is_available() else None,
            "cuda_device_name": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
            "torch_version": torch.__version__,
        }

        # Check /proc/device-tree/model
        dt_model_p = Path("/proc/device-tree/model")
        if dt_model_p.is_file():
            try:
                info["device_tree_model"] = dt_model_p.read_text(encoding="utf-8", errors="ignore").strip("\x00\n ")
            except Exception:
                pass

        # Check /etc/nv_tegra_release
        tegra_p = Path("/etc/nv_tegra_release")
        if tegra_p.is_file():
            try:
                info["nv_tegra_release"] = tegra_p.read_text(encoding="utf-8", errors="ignore").strip()
            except Exception:
                pass

        # Check scikit-learn & numpy & joblib
        try:
            import sklearn
            info["sklearn_version"] = sklearn.__version__
        except ImportError:
            info["sklearn_version"] = None

        try:
            import numpy
            info["numpy_version"] = numpy.__version__
        except ImportError:
            info["numpy_version"] = None

        try:
            import joblib
            info["joblib_version"] = joblib.__version__
        except ImportError:
            info["joblib_version"] = None

        # Check tegrastats availability
        info["tegrastats_available"] = cls._command_exists("tegrastats")
        info["nvpmodel_available"] = cls._command_exists("nvpmodel")
        info["jetson_clocks_available"] = cls._command_exists("jetson_clocks")

        # Classify host using fine-grained classifier
        host_enum = cls.classify_host(
            model_str=info["device_tree_model"],
            is_tegra=tegra_p.is_file(),
            machine=platform.machine(),
        )
        info["host_type"] = host_enum.value
        info["is_jetson"] = host_enum in (HostType.JETSON_NANO_TARGET, HostType.OTHER_JETSON)

        return info

    @staticmethod
    def _command_exists(cmd: str) -> bool:
        try:
            res = subprocess.run(["which", cmd], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            return res.returncode == 0
        except Exception:
            return False


class ResourceProfiler:
    """High-resolution timing, CPU tracking, and memory telemetry collector for model benchmarks."""

    def __init__(self, device: str = "cpu") -> None:
        self.device = device
        self.is_cuda = (device == "cuda" or (isinstance(device, torch.device) and device.type == "cuda")) and torch.cuda.is_available()
        self._prev_proc_time: Optional[float] = None
        self._prev_sys_time: Optional[float] = None
        self._prev_proc_ticks: Optional[float] = None
        self._prev_sys_ticks: Optional[tuple[float, float]] = None

    def synchronize(self) -> None:
        if self.is_cuda:
            torch.cuda.synchronize()

    def _get_process_cpu_ticks(self) -> Optional[float]:
        try:
            stat_p = Path("/proc/self/stat")
            if stat_p.is_file():
                parts = stat_p.read_text().split()
                # utime is field 13, stime is field 14 (0-indexed)
                utime = float(parts[13])
                stime = float(parts[14])
                return utime + stime
        except Exception:
            pass
        return None

    def _get_system_cpu_ticks(self) -> Optional[tuple[float, float]]:
        try:
            stat_p = Path("/proc/stat")
            if stat_p.is_file():
                first_line = stat_p.read_text().splitlines()[0]
                if first_line.startswith("cpu "):
                    fields = [float(x) for x in first_line.split()[1:]]
                    idle = fields[3] + (fields[4] if len(fields) > 4 else 0.0)
                    total = sum(fields)
                    return total, idle
        except Exception:
            pass
        return None

    def get_cpu_telemetry(self) -> tuple[Optional[float], Optional[float]]:
        """Calculates process CPU % and system CPU % across time deltas."""
        now = time.monotonic()
        cur_proc_ticks = self._get_process_cpu_ticks()
        cur_sys_ticks = self._get_system_cpu_ticks()

        proc_pct: Optional[float] = None
        sys_pct: Optional[float] = None

        if self._prev_proc_time is not None and cur_proc_ticks is not None and self._prev_proc_ticks is not None:
            dt = now - self._prev_proc_time
            if dt > 0:
                clk_tck = os.sysconf("SC_CLK_TCK") if hasattr(os, "sysconf") else 100
                d_proc_ticks = cur_proc_ticks - self._prev_proc_ticks
                proc_pct = float(100.0 * (d_proc_ticks / clk_tck) / dt)

        if cur_sys_ticks is not None and self._prev_sys_ticks is not None:
            total_now, idle_now = cur_sys_ticks
            total_prev, idle_prev = self._prev_sys_ticks
            d_total = total_now - total_prev
            d_idle = idle_now - idle_prev
            if d_total > 0:
                sys_pct = float(100.0 * (d_total - d_idle) / d_total)

        self._prev_proc_time = now
        self._prev_proc_ticks = cur_proc_ticks
        self._prev_sys_ticks = cur_sys_ticks

        return proc_pct, sys_pct

    def get_current_memory_telemetry(self) -> dict[str, Any]:
        """Collects process RSS, system RAM, swap, CPU %, and CUDA allocator memory states."""
        proc_cpu, sys_cpu = self.get_cpu_telemetry()

        mem: dict[str, Any] = {
            "process_cpu_percent": proc_cpu,
            "system_cpu_percent": sys_cpu,
            "rss_mb": None,
            "system_ram_used_mb": None,
            "swap_used_mb": None,
            "cuda_allocator_current_mb": None,
            "cuda_allocator_peak_mb": None,
        }

        # Process RSS from /proc/self/statm
        try:
            statm_p = Path("/proc/self/statm")
            if statm_p.is_file():
                parts = statm_p.read_text().split()
                page_size_kb = os.sysconf("SC_PAGE_SIZE") / 1024
                rss_kb = int(parts[1]) * page_size_kb
                mem["rss_mb"] = float(rss_kb / 1024)
        except Exception:
            pass

        # System RAM & Swap from /proc/meminfo
        try:
            meminfo_p = Path("/proc/meminfo")
            if meminfo_p.is_file():
                lines = meminfo_p.read_text().splitlines()
                mem_dict = {}
                for l in lines:
                    if ":" in l:
                        k, v = l.split(":", 1)
                        mem_dict[k.strip()] = int(v.strip().split()[0])
                if "MemTotal" in mem_dict and "MemAvailable" in mem_dict:
                    used_kb = mem_dict["MemTotal"] - mem_dict["MemAvailable"]
                    mem["system_ram_used_mb"] = float(used_kb / 1024)
                if "SwapTotal" in mem_dict and "SwapFree" in mem_dict:
                    swap_used_kb = mem_dict["SwapTotal"] - mem_dict["SwapFree"]
                    mem["swap_used_mb"] = float(swap_used_kb / 1024)
        except Exception:
            pass

        # CUDA allocator telemetry
        if torch.cuda.is_available():
            mem["cuda_allocator_current_mb"] = float(torch.cuda.memory_allocated() / (1024 * 1024))
            mem["cuda_allocator_peak_mb"] = float(torch.cuda.max_memory_allocated() / (1024 * 1024))

        return mem

    @staticmethod
    def parse_tegrastats_line(line: str) -> dict[str, Any]:
        """Parses a single line emitted by the tegrastats binary into structured telemetry metrics."""
        parsed: dict[str, Any] = {
            "raw_line": line.strip(),
            "ram_used_mb": None,
            "ram_total_mb": None,
            "gr3d_percent": None,
            "emc_percent": None,
            "temperatures_c": {},
        }
        tokens = line.strip().split()
        for i, token in enumerate(tokens):
            if token.startswith("RAM") and i + 1 < len(tokens):
                ram_part = tokens[i + 1]
                if "/" in ram_part:
                    cleaned = ram_part.replace("MB", "")
                    parts = cleaned.split("/")
                    if len(parts) == 2:
                        try:
                            parsed["ram_used_mb"] = float(parts[0])
                            parsed["ram_total_mb"] = float(parts[1])
                        except ValueError:
                            pass
            elif token.startswith("GR3D_FREQ") or token.startswith("GR3D"):
                val_token = tokens[i + 1] if i + 1 < len(tokens) and "%" in tokens[i + 1] else token
                if "%" in val_token:
                    pct_str = val_token.split("@")[0].replace("GR3D_FREQ", "").replace("GR3D", "").replace("%", "")
                    try:
                        parsed["gr3d_percent"] = float(pct_str)
                    except ValueError:
                        pass
            elif token.startswith("EMC_FREQ") or token.startswith("EMC"):
                val_token = tokens[i + 1] if i + 1 < len(tokens) and "%" in tokens[i + 1] else token
                if "%" in val_token:
                    pct_str = val_token.split("@")[0].replace("EMC_FREQ", "").replace("EMC", "").replace("%", "")
                    try:
                        parsed["emc_percent"] = float(pct_str)
                    except ValueError:
                        pass
            elif "@" in token and "C" in token:
                split_parts = token.split("@")
                if len(split_parts) == 2:
                    name, val = split_parts
                    val_c = val.replace("C", "")
                    try:
                        parsed["temperatures_c"][name] = float(val_c)
                    except ValueError:
                        pass
        return parsed
