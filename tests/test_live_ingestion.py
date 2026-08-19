"""Unit, integration, and safety tests for Phase B5 Live Ingestion & Device Identity."""

from __future__ import annotations

import json
from pathlib import Path
import time
import pytest
from scapy.layers.inet import ICMP, IP, TCP, UDP
from scapy.layers.inet6 import IPv6
from scapy.layers.l2 import ARP, Ether
from scapy.packet import Packet

from homenet_aiss.ingestion import (
    CaptureEvent,
    CaptureLogger,
    CaptureSessionRecord,
    DeviceIdentity,
    DeviceRegistry,
    LiveSniffer,
    PacketMetadata,
    PacketParser,
    generate_session_id,
    get_manufacturer_hint,
    get_utc_timestamp_iso,
    list_available_interfaces,
    normalize_mac,
)
from homenet_aiss.ingestion.device_registry import is_special_or_multicast_mac


# ============================================================================
# 1. MAC Normalization & OUI Lookup Tests
# ============================================================================


def test_mac_normalization_formats():
    """Verify MAC normalization handles various casing, colons, hyphens, and dots."""
    assert normalize_mac("00:11:22:33:44:55") == "00:11:22:33:44:55"
    assert normalize_mac("AA:BB:CC:DD:EE:FF") == "aa:bb:cc:dd:ee:ff"
    assert normalize_mac("aa-bb-cc-dd-ee-ff") == "aa:bb:cc:dd:ee:ff"
    assert normalize_mac("0011.2233.4455") == "00:11:22:33:44:55"
    assert normalize_mac("AABBCCDDEEFF") == "aa:bb:cc:dd:ee:ff"
    assert normalize_mac("  dc:a6:32:01:02:03  ") == "dc:a6:32:01:02:03"


def test_mac_normalization_invalid_raises():
    """Verify invalid MAC strings raise ValueError."""
    with pytest.raises(ValueError, match="Invalid MAC address"):
        normalize_mac("")
    with pytest.raises(ValueError, match="Invalid MAC address"):
        normalize_mac(None)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="Cannot normalize"):
        normalize_mac("not-a-mac")
    with pytest.raises(ValueError, match="Cannot normalize"):
        normalize_mac("00:11:22:33:44")  # too short
    with pytest.raises(ValueError, match="Cannot normalize"):
        normalize_mac("00:11:22:33:44:55:66")  # too long


def test_special_or_multicast_mac_detection():
    """Verify broadcast, null, and multicast MACs are detected."""
    assert is_special_or_multicast_mac("ff:ff:ff:ff:ff:ff") is True
    assert is_special_or_multicast_mac("00:00:00:00:00:00") is True
    assert is_special_or_multicast_mac("01:00:5e:00:00:01") is True  # IPv4 Multicast
    assert is_special_or_multicast_mac("33:33:00:00:00:01") is True  # IPv6 Multicast
    assert is_special_or_multicast_mac("b8:27:eb:11:22:33") is False  # Unicast


def test_manufacturer_hint_oui_lookup():
    """Verify OUI manufacturer hint resolution and separation from device class proof."""
    # Raspberry Pi
    rpi_hint = get_manufacturer_hint("b8:27:eb:aa:bb:cc")
    assert rpi_hint == "Raspberry Pi Foundation"

    # Espressif
    esp_hint = get_manufacturer_hint("24:0a:c4:11:22:33")
    assert esp_hint == "Espressif Inc."

    # TP-Link
    tplink_hint = get_manufacturer_hint("50:c7:bf:12:34:56")
    assert tplink_hint == "TP-Link Technologies Co.,Ltd."

    # Unknown vendor
    unknown_hint = get_manufacturer_hint("02:00:00:00:00:01")
    assert unknown_hint is None


# ============================================================================
# 2. Synthetic Packet Parsing Tests
# ============================================================================


def test_parse_ethernet_ipv4_tcp():
    """Verify Ethernet + IPv4 + TCP packet parsing."""
    pkt = Ether(src="b8:27:eb:11:22:33", dst="50:c7:bf:44:55:66") / IP(
        src="192.168.1.10", dst="192.168.1.1"
    ) / TCP(sport=54321, dport=80)
    meta = PacketParser.parse(pkt, interface="eth0", session_id="TEST-001")

    assert meta.capture_session_id == "TEST-001"
    assert meta.interface == "eth0"
    assert meta.src_mac == "b8:27:eb:11:22:33"
    assert meta.dst_mac == "50:c7:bf:44:55:66"
    assert meta.src_ip == "192.168.1.10"
    assert meta.dst_ip == "192.168.1.1"
    assert meta.ip_version == 4
    assert meta.protocol == "TCP"
    assert meta.src_port == 54321
    assert meta.dst_port == 80
    assert meta.packet_length > 0
    assert meta.parse_status == "PARSED"
    assert meta.error_message is None


def test_parse_ethernet_ipv4_udp():
    """Verify Ethernet + IPv4 + UDP packet parsing."""
    pkt = Ether(src="24:0a:c4:11:22:33", dst="ff:ff:ff:ff:ff:ff") / IP(
        src="192.168.1.55", dst="255.255.255.255"
    ) / UDP(sport=67, dport=68)
    meta = PacketParser.parse(pkt, interface="wlan0", session_id="TEST-002")

    assert meta.capture_session_id == "TEST-002"
    assert meta.interface == "wlan0"
    assert meta.src_mac == "24:0a:c4:11:22:33"
    assert meta.dst_mac == "ff:ff:ff:ff:ff:ff"
    assert meta.src_ip == "192.168.1.55"
    assert meta.dst_ip == "255.255.255.255"
    assert meta.ip_version == 4
    assert meta.protocol == "UDP"
    assert meta.src_port == 67
    assert meta.dst_port == 68
    assert meta.parse_status == "PARSED"


def test_parse_arp_who_has_and_is_at():
    """Verify ARP request and response parsing."""
    # ARP who-has (op=1)
    arp_req = Ether(src="b8:27:eb:aa:bb:cc", dst="ff:ff:ff:ff:ff:ff") / ARP(
        op=1, hwsrc="b8:27:eb:aa:bb:cc", psrc="192.168.1.50", pdst="192.168.1.1"
    )
    meta_req = PacketParser.parse(arp_req, interface="eth0", session_id="TEST-003")
    assert meta_req.protocol == "ARP"
    assert meta_req.arp_operation == "who-has"
    assert meta_req.src_mac == "b8:27:eb:aa:bb:cc"
    assert meta_req.src_ip == "192.168.1.50"
    assert meta_req.dst_ip == "192.168.1.1"

    # ARP is-at (op=2)
    arp_resp = Ether(src="50:c7:bf:aa:bb:cc", dst="b8:27:eb:aa:bb:cc") / ARP(
        op=2, hwsrc="50:c7:bf:aa:bb:cc", psrc="192.168.1.1", hwdst="b8:27:eb:aa:bb:cc", pdst="192.168.1.50"
    )
    meta_resp = PacketParser.parse(arp_resp, interface="eth0", session_id="TEST-003")
    assert meta_resp.protocol == "ARP"
    assert meta_resp.arp_operation == "is-at"
    assert meta_resp.src_mac == "50:c7:bf:aa:bb:cc"
    assert meta_resp.dst_mac == "b8:27:eb:aa:bb:cc"


def test_parse_ipv6_tcp():
    """Verify IPv6 + TCP packet parsing."""
    pkt = Ether(src="b8:27:eb:11:22:33", dst="50:c7:bf:44:55:66") / IPv6(
        src="fe80::1", dst="fe80::2"
    ) / TCP(sport=8080, dport=443)
    meta = PacketParser.parse(pkt, interface="eth0", session_id="TEST-004")

    assert meta.ip_version == 6
    assert meta.src_ip == "fe80::1"
    assert meta.dst_ip == "fe80::2"
    assert meta.protocol == "TCP"
    assert meta.src_port == 8080
    assert meta.dst_port == 443


def test_parse_non_ip_generic_packet():
    """Verify non-IP or raw Ethernet packet doesn't crash parser."""
    pkt = Ether(src="b8:27:eb:11:22:33", dst="50:c7:bf:44:55:66", type=0x888E)  # 802.1X EAPOL
    meta = PacketParser.parse(pkt, interface="eth0", session_id="TEST-005")

    assert meta.src_mac == "b8:27:eb:11:22:33"
    assert meta.dst_mac == "50:c7:bf:44:55:66"
    assert meta.ip_version is None
    assert meta.parse_status == "PARSED"


def test_parse_corrupted_object_graceful_error():
    """Verify non-packet or exception-raising object returns PARSE_ERROR without crashing."""
    class CorruptPkt:
        def __len__(self):
            return 42

        def haslayer(self, layer):
            raise RuntimeError("Simulated corruption in layer dissection")

    meta = PacketParser.parse(CorruptPkt(), interface="eth0", session_id="TEST-006")
    assert meta.parse_status == "PARSE_ERROR"
    assert "Simulated corruption" in str(meta.error_message)


# ============================================================================
# 3. Device Registry & Manual Mapping Tests
# ============================================================================


def test_device_registry_observation_lifecycle():
    """Verify first_seen, last_seen, and multiple IPs for one MAC."""
    registry = DeviceRegistry()
    mac = "b8:27:eb:11:22:33"

    # First observation
    dev1 = registry.register_observation(mac=mac, ip="192.168.1.10", timestamp_utc="2026-08-20T00:00:00Z")
    assert dev1 is not None
    assert dev1.observed_mac == mac
    assert dev1.observed_ips == ["192.168.1.10"]
    assert dev1.first_seen == "2026-08-20T00:00:00Z"
    assert dev1.last_seen == "2026-08-20T00:00:00Z"
    assert dev1.manufacturer_hint == "Raspberry Pi Foundation"
    assert dev1.operator_assigned_device_class is None
    assert dev1.mapping_source == "OBSERVED_DEFAULT"

    # Second observation with new IP and later timestamp
    dev2 = registry.register_observation(mac=mac, ip="192.168.1.20", timestamp_utc="2026-08-20T00:01:00Z")
    assert dev2 is not None
    assert dev2.observed_mac == mac
    assert dev2.observed_ips == ["192.168.1.10", "192.168.1.20"]
    assert dev2.first_seen == "2026-08-20T00:00:00Z"  # Preserved
    assert dev2.last_seen == "2026-08-20T00:01:00Z"  # Updated

    # Lookup by IP
    by_ip = registry.get_device_by_ip("192.168.1.20")
    assert by_ip is not None
    assert by_ip.observed_mac == mac


def test_device_registry_manual_mapping_override(tmp_path):
    """Verify manual operator mappings apply correctly and override unknown defaults."""
    registry = DeviceRegistry()

    config_content = """
# This file contains operator-supplied demo mappings only.
# It is not inferred from OUI and does not establish equivalence to N-BaIoT training-device classes.
devices:
  - mac: "02:00:00:00:00:01"
    friendly_name: "Testbed Smart Doorbell"
    operator_assigned_device_class: "TESTBED_DOORBELL"
    device_importance: 1
    vulnerability_context: 1
    notes: "Controlled testbed smart doorbell node (demo operator mapping)"
"""
    cfg_file = tmp_path / "devices.yaml"
    cfg_file.write_text(config_content, encoding="utf-8")

    # Load config into registry
    count = registry.load_manual_mappings(cfg_file)
    assert count == 1

    # Register observation for the mapped MAC
    dev = registry.register_observation(mac="02-00-00-00-00-01", ip="192.168.1.10")
    assert dev is not None
    assert dev.observed_mac == "02:00:00:00:00:01"
    assert dev.friendly_name == "Testbed Smart Doorbell"
    assert dev.operator_assigned_device_class == "TESTBED_DOORBELL"
    assert dev.mapping_source == "MANUAL_OPERATOR"
    assert dev.device_importance == 1
    assert dev.vulnerability_context == 1
    assert dev.notes == "Controlled testbed smart doorbell node (demo operator mapping)"


def test_unknown_device_remains_unknown():
    """Verify unmapped device remains UNKNOWN and does not guess device class from OUI."""
    registry = DeviceRegistry()
    dev = registry.register_observation(mac="24:0a:c4:99:88:77", ip="192.168.1.99")
    assert dev is not None
    assert dev.manufacturer_hint == "Espressif Inc."
    assert dev.operator_assigned_device_class is None  # UNKNOWN
    assert dev.mapping_source == "OBSERVED_DEFAULT"


def test_model_class_and_oui_boundary_isolation():
    """Verify strict separation: manufacturer_hint != operator_assigned_device_class != frozen_model_device_class.

    Also verify OUI lookup is a local static heuristic and does NOT infer CVE/CVSS or N-BaIoT classes.
    """
    registry = DeviceRegistry()

    # Case 1: Known OUI vendor (Raspberry Pi), unmapped -> hint present, class is None (UNKNOWN)
    dev_rpi = registry.register_observation(mac="b8:27:eb:aa:bb:cc", ip="10.0.0.5")
    assert dev_rpi.manufacturer_hint == "Raspberry Pi Foundation"
    assert dev_rpi.operator_assigned_device_class is None
    assert dev_rpi.vulnerability_context is None

    # Case 2: Manual operator mapping does not claim N-BaIoT model class equivalence
    registry.load_manual_mappings({
        "devices": [
            {
                "mac": "b8:27:eb:aa:bb:cc",
                "operator_assigned_device_class": "TESTBED_GATEWAY_NODE",
                "friendly_name": "Testbed Gateway",
                "vulnerability_context": 0,
            }
        ]
    })
    dev_updated = registry.get_device("b8:27:eb:aa:bb:cc")
    assert dev_updated.manufacturer_hint == "Raspberry Pi Foundation"
    assert dev_updated.operator_assigned_device_class == "TESTBED_GATEWAY_NODE"
    assert dev_updated.mapping_source == "MANUAL_OPERATOR"


# ============================================================================
# 4. Structured JSONL Logger Tests
# ============================================================================


def test_capture_logger_writes_valid_jsonl(tmp_path):
    """Verify CaptureLogger writes valid JSONL lines matching event schemas."""
    log_file = tmp_path / "test_capture.jsonl"
    session_id = "HN-AISS-CAPTURE-20260820-001"

    with CaptureLogger(output_path=log_file, capture_session_id=session_id) as logger:
        # 1. Session start
        rec = CaptureSessionRecord(
            capture_session_id=session_id,
            git_commit_sha="abc1234",
            host_platform="Linux-x86_64",
            capture_interface="lo",
            start_timestamp_utc=get_utc_timestamp_iso(),
        )
        logger.log_session_start(rec)

        # 2. Packet observed
        pkt_meta = PacketMetadata(
            capture_session_id=session_id,
            interface="lo",
            src_mac="00:11:22:33:44:55",
            dst_mac="66:77:88:99:aa:bb",
            src_ip="127.0.0.1",
            dst_ip="127.0.0.1",
            protocol="TCP",
            src_port=8000,
            dst_port=50000,
            packet_length=60,
        )
        logger.log_packet(pkt_meta)

        # 3. Queue drop
        logger.log_queue_drop(total_drops=5, queue_size=100)

        # 4. Session stop
        rec.stop_timestamp_utc = get_utc_timestamp_iso()
        rec.observed_packet_count = 1
        logger.log_session_stop(rec)

    assert log_file.is_file()
    lines = log_file.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 4

    parsed = [json.loads(line) for line in lines]
    assert parsed[0]["event_type"] == "SESSION_START"
    assert parsed[1]["event_type"] == "PACKET_OBSERVED"
    assert parsed[1]["data"]["src_port"] == 8000
    assert parsed[2]["event_type"] == "INGESTION_QUEUE_DROP"
    assert parsed[2]["data"]["total_drops"] == 5
    assert parsed[3]["event_type"] == "SESSION_STOP"


# ============================================================================
# 5. LiveSniffer Lifecycle & Mock Driver Tests
# ============================================================================


class MockAsyncSniffer:
    """Mock AsyncSniffer driver for deterministic rootless unit testing."""

    def __init__(self, iface: str, prn: Any, store: bool = False, filter: str | None = None) -> None:
        self.iface = iface
        self.prn = prn
        self.store = store
        self.filter = filter
        self.is_running = False

    def start(self) -> None:
        self.is_running = True

    def stop(self) -> None:
        self.is_running = False


def test_livesniffer_lifecycle_and_processing(tmp_path):
    """Verify LiveSniffer starts, receives packets, queues, processes, and shuts down cleanly."""
    log_file = tmp_path / "test_sniffer.jsonl"
    registry = DeviceRegistry()

    sniffer = LiveSniffer(
        interface="lo",
        output_log_path=log_file,
        device_registry=registry,
        queue_size=50,
        sniffer_factory=MockAsyncSniffer,
    )

    assert not sniffer.is_running

    sniffer.start()
    assert sniffer.is_running

    # Inject synthetic packets into callback
    pkt1 = Ether(src="b8:27:eb:11:22:33", dst="50:c7:bf:44:55:66") / IP(
        src="192.168.1.10", dst="192.168.1.1"
    ) / TCP(sport=1234, dport=80)
    pkt2 = Ether(src="24:0a:c4:aa:bb:cc", dst="ff:ff:ff:ff:ff:ff") / ARP(
        op=1, hwsrc="24:0a:c4:aa:bb:cc", psrc="192.168.1.20", pdst="192.168.1.1"
    )

    sniffer._packet_callback(pkt1)
    sniffer._packet_callback(pkt2)

    # Wait for consumer queue to process
    time.sleep(0.3)

    record = sniffer.stop()
    assert not sniffer.is_running
    assert record.observed_packet_count == 2
    assert record.parse_error_count == 0
    assert record.stop_timestamp_utc is not None

    # Check registry discovered devices
    devices = registry.get_all_devices()
    assert len(devices) == 2
    macs = {d.observed_mac for d in devices}
    assert "b8:27:eb:11:22:33" in macs
    assert "24:0a:c4:aa:bb:cc" in macs


def test_livesniffer_bounded_queue_drop_behavior(tmp_path):
    """Verify that when the bounded queue fills, INGESTION_QUEUE_DROP events are recorded without crashing."""
    log_file = tmp_path / "test_drop.jsonl"

    sniffer = LiveSniffer(
        interface="lo",
        output_log_path=log_file,
        queue_size=2,  # Very small queue
        sniffer_factory=MockAsyncSniffer,
    )

    sniffer.start()

    # Fill queue rapidly
    pkt = Ether(src="b8:27:eb:11:22:33", dst="50:c7:bf:44:55:66") / IP(
        src="192.168.1.10", dst="192.168.1.1"
    ) / TCP(sport=100, dport=200)

    # Push 10 packets into size-2 queue while pausing consumer
    sniffer._consumer_thread = None  # Prevent immediate consumption
    for _ in range(10):
        sniffer._packet_callback(pkt)

    record = sniffer.stop()
    assert record.ingestion_queue_drop_count > 0


def test_livesniffer_empty_interface_raises():
    """Verify empty or None interface raises ValueError."""
    with pytest.raises(ValueError, match="Capture interface must be an explicit"):
        LiveSniffer(interface="")


def test_list_available_interfaces():
    """Verify list_available_interfaces returns a non-empty list on system."""
    ifaces = list_available_interfaces()
    assert isinstance(ifaces, list)
    assert len(ifaces) > 0
