"""Restricted libpcap packet source for the reviewed observer namespace.

Opening this source requires independently approved namespace identity. This
module never enters a namespace and is inactive until an explicit open call.
"""
from __future__ import annotations

import ctypes
import ctypes.util
from dataclasses import dataclass
import selectors

from .blive1_integrity import verify_loaded_library

from homenet_aiss.ingestion.monitor import FILTER, INTERFACE, Scope

PCAP_ERRBUF_SIZE = 256
PCAP_TSTAMP_HOST = 0
PCAP_TSTAMP_PRECISION_NANO = 1
DLT_EN10MB = 1
SNAPLEN = 65535
MAX_WIRE_BYTES = 2 * 1024 * 1024


class _Timeval(ctypes.Structure):
    _fields_ = [("tv_sec", ctypes.c_long), ("tv_usec", ctypes.c_long)]


class _Header(ctypes.Structure):
    _fields_ = [("ts", _Timeval), ("caplen", ctypes.c_uint32), ("len", ctypes.c_uint32)]


class _BpfProgram(ctypes.Structure):
    _fields_ = [("bf_len", ctypes.c_uint), ("bf_insns", ctypes.c_void_p)]


class _Stats(ctypes.Structure):
    _fields_ = [("ps_recv", ctypes.c_uint), ("ps_drop", ctypes.c_uint), ("ps_ifdrop", ctypes.c_uint)]


@dataclass(frozen=True, slots=True)
class Packet:
    event_time_ns: int
    captured_length: int
    original_length: int
    data: bytes


def _libpcap(library_fd=None, approved_sha256=None):
    name = f"/proc/self/fd/{library_fd}" if library_fd is not None else ctypes.util.find_library("pcap")
    if not name:
        raise RuntimeError("libpcap unavailable")
    lib = ctypes.CDLL(name)
    if library_fd is not None:
        with open("/proc/self/maps", encoding="utf-8") as maps:
            verify_loaded_library(library_fd, approved_sha256, maps.read(2 * 1024 * 1024 + 1))
    specs = {
        "pcap_create": ([ctypes.c_char_p, ctypes.c_char_p], ctypes.c_void_p),
        "pcap_set_snaplen": ([ctypes.c_void_p, ctypes.c_int], ctypes.c_int),
        "pcap_set_promisc": ([ctypes.c_void_p, ctypes.c_int], ctypes.c_int),
        "pcap_set_timeout": ([ctypes.c_void_p, ctypes.c_int], ctypes.c_int),
        "pcap_set_tstamp_type": ([ctypes.c_void_p, ctypes.c_int], ctypes.c_int),
        "pcap_set_tstamp_precision": ([ctypes.c_void_p, ctypes.c_int], ctypes.c_int),
        "pcap_get_tstamp_precision": ([ctypes.c_void_p], ctypes.c_int),
        "pcap_activate": ([ctypes.c_void_p], ctypes.c_int),
        "pcap_datalink": ([ctypes.c_void_p], ctypes.c_int),
        "pcap_compile": ([ctypes.c_void_p, ctypes.POINTER(_BpfProgram), ctypes.c_char_p, ctypes.c_int, ctypes.c_uint32], ctypes.c_int),
        "pcap_setfilter": ([ctypes.c_void_p, ctypes.POINTER(_BpfProgram)], ctypes.c_int),
        "pcap_freecode": ([ctypes.POINTER(_BpfProgram)], None),
        "pcap_setnonblock": ([ctypes.c_void_p, ctypes.c_int, ctypes.c_char_p], ctypes.c_int),
        "pcap_get_selectable_fd": ([ctypes.c_void_p], ctypes.c_int),
        "pcap_next_ex": ([ctypes.c_void_p, ctypes.POINTER(ctypes.POINTER(_Header)), ctypes.POINTER(ctypes.POINTER(ctypes.c_ubyte))], ctypes.c_int),
        "pcap_stats": ([ctypes.c_void_p, ctypes.POINTER(_Stats)], ctypes.c_int),
        "pcap_close": ([ctypes.c_void_p], None),
        "pcap_geterr": ([ctypes.c_void_p], ctypes.c_char_p),
        "pcap_lib_version": ([], ctypes.c_char_p),
    }
    for name, (arguments, result) in specs.items():
        function = getattr(lib, name)
        function.argtypes = arguments
        function.restype = result
    return lib


class RestrictedPcap:
    """Fixed Ethernet/ICMP socket; no host-namespace fallback."""

    def __init__(self, approved_scope: Scope, library_fd=None, library_sha256=None):
        if type(approved_scope) is not Scope:
            raise ValueError("reviewed observer scope required")
        self.scope = approved_scope
        self.library_fd = library_fd
        self.library_sha256 = library_sha256
        self.lib = None
        self.handle = None
        self.fd = None

    def _check(self, result: int, operation: str) -> None:
        if result != 0:
            detail = self.lib.pcap_geterr(self.handle)
            raise RuntimeError(f"{operation} failed: {detail!r} ({result})")

    def open(self) -> None:
        if self.handle:
            raise RuntimeError("capture is already open")
        self.scope.verify()
        self.lib = (_libpcap() if self.library_fd is None else
                    _libpcap(self.library_fd, self.library_sha256))
        err = ctypes.create_string_buffer(PCAP_ERRBUF_SIZE)
        self.handle = self.lib.pcap_create(INTERFACE.encode(), err)
        if not self.handle:
            raise RuntimeError(f"pcap_create failed: {err.value!r}")
        try:
            for function, value in (
                (self.lib.pcap_set_snaplen, SNAPLEN),
                (self.lib.pcap_set_promisc, 0),
                (self.lib.pcap_set_timeout, 100),
                (self.lib.pcap_set_tstamp_type, PCAP_TSTAMP_HOST),
                (self.lib.pcap_set_tstamp_precision, PCAP_TSTAMP_PRECISION_NANO),
            ):
                self._check(function(self.handle, value), function.__name__)
            # Warnings are failures because altered capture semantics are ambiguous.
            self._check(self.lib.pcap_activate(self.handle), "pcap_activate")
            if self.lib.pcap_datalink(self.handle) != DLT_EN10MB:
                raise RuntimeError("capture is not Ethernet")
            if self.lib.pcap_get_tstamp_precision(self.handle) != PCAP_TSTAMP_PRECISION_NANO:
                raise RuntimeError("nanosecond timestamp precision unavailable")
            program = _BpfProgram()
            self._check(self.lib.pcap_compile(self.handle, ctypes.byref(program), FILTER.encode(), 1, 0xffffffff), "pcap_compile")
            try:
                self._check(self.lib.pcap_setfilter(self.handle, ctypes.byref(program)), "pcap_setfilter")
            finally:
                self.lib.pcap_freecode(ctypes.byref(program))
            self._check(self.lib.pcap_setnonblock(self.handle, 1, err), "pcap_setnonblock")
            self.fd = self.lib.pcap_get_selectable_fd(self.handle)
            if self.fd < 0:
                raise RuntimeError("libpcap socket has no selectable descriptor")
            self.scope.verify()
        except BaseException:
            self.close()
            raise

    def read(self, timeout_seconds: float) -> Packet | None:
        if not self.handle or type(timeout_seconds) not in (int, float) or not 0 <= timeout_seconds <= 0.1:
            raise ValueError("invalid capture read or timeout")
        header = ctypes.POINTER(_Header)()
        payload = ctypes.POINTER(ctypes.c_ubyte)()
        # libpcap can hold multiple buffered packets after the FD becomes quiet.
        result = self.lib.pcap_next_ex(self.handle, ctypes.byref(header), ctypes.byref(payload))
        if result == 0:
            with selectors.DefaultSelector() as selector:
                selector.register(self.fd, selectors.EVENT_READ)
                if not selector.select(timeout_seconds):
                    return None
            result = self.lib.pcap_next_ex(self.handle, ctypes.byref(header), ctypes.byref(payload))
            if result == 0:
                return None
        if result != 1 or not header or not payload:
            raise RuntimeError("pcap read failed or ended")
        row = header.contents
        if row.ts.tv_sec < 0 or not 0 <= row.ts.tv_usec < 1_000_000_000:
            raise ValueError("invalid kernel timestamp")
        if not 0 < row.caplen <= SNAPLEN or row.len < row.caplen:
            raise ValueError("invalid captured frame lengths")
        data = ctypes.string_at(payload, row.caplen)
        return Packet(row.ts.tv_sec * 1_000_000_000 + row.ts.tv_usec, row.caplen, row.len, data)

    def stats(self) -> dict:
        if not self.handle:
            raise RuntimeError("capture is closed")
        stats = _Stats()
        if self.lib.pcap_stats(self.handle, ctypes.byref(stats)) != 0:
            return {"received": None, "kernel_drops": None, "interface_drops": None}
        return {"received": stats.ps_recv, "kernel_drops": stats.ps_drop, "interface_drops": None}

    def close(self) -> None:
        if self.handle:
            self.lib.pcap_close(self.handle)
            self.handle = None
            self.fd = None
