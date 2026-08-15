"""Resource and latency profiler with high-resolution telemetry and fail-closed Jetson target probing."""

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
    JETSON_TARGET = "JETSON_TARGET"
    DEVELOPMENT_HOST = "DEVELOPMENT_HOST"
    UNKNOWN_HOST = "UNKNOWN_HOST"


class JetsonTargetProbe:
    """Probes execution host hardware identity, Tegra release, and software stack."""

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

        # Classify host
        model_str = (info["device_tree_model"] or "").lower()
        if "jetson" in model_str or tegra_p.is_file():
            info["is_jetson"] = True
            info["host_type"] = HostType.JETSON_TARGET.value
        elif platform.machine() in ("x86_64", "AMD64"):
            info["host_type"] = HostType.DEVELOPMENT_HOST.value
        else:
            info["host_type"] = HostType.UNKNOWN_HOST.value

        return info

    @staticmethod
    def _command_exists(cmd: str) -> bool:
        try:
            res = subprocess.run(["which", cmd], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            return res.returncode == 0
        except Exception:
            return False


class ResourceProfiler:
    """High-resolution timing and memory telemetry collector for model benchmarks."""

    def __init__(self, device: str = "cpu") -> None:
        self.device = device
        self.is_cuda = (device == "cuda" or (isinstance(device, torch.device) and device.type == "cuda")) and torch.cuda.is_available()

    def synchronize(self) -> None:
        if self.is_cuda:
            torch.cuda.synchronize()

    def get_current_memory_telemetry(self) -> dict[str, Any]:
        """Collects process RSS and CUDA allocator memory states without external dependencies."""
        mem: dict[str, Any] = {
            "rss_mb": None,
            "system_ram_used_mb": None,
            "swap_used_mb": None,
            "cuda_allocator_current_mb": None,
            "cuda_allocator_peak_mb": None,
        }

        # Process RSS from /proc/self/status or /proc/self/statm
        try:
            statm_p = Path("/proc/self/statm")
            if statm_p.is_file():
                parts = statm_p.read_text().split()
                # page size is typically 4096 bytes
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
                        mem_dict[k.strip()] = int(v.strip().split()[0])  # in kB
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
