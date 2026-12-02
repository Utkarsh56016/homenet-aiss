"""Rootless tests of the prospective qualification comparator and gate."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
from subprocess import CompletedProcess
from types import SimpleNamespace

import pytest

from scripts.qualification import r3_2c
from scripts.qualification.r3_2c import Experiment, compare_host_nft, qualification_passed


BASE = {"nftables": [
    {"metainfo": {"json_schema_version": 1}},
    {"table": {"family": "ip", "name": "nat", "handle": 1}},
    {"rule": {"family": "ip", "table": "nat", "chain": "PREROUTING", "handle": 3,
              "expr": [{"counter": {"packets": 800, "bytes": 189187}}, {"jump": {"target": "DOCKER"}}]}},
    {"counter": {"family": "ip", "table": "nat", "name": "observed", "handle": 4,
                 "packets": 10, "bytes": 400}},
]}


def compare(after):
    return compare_host_nft(json.dumps(BASE), json.dumps(after))


def test_counter_values_only_are_ignored():
    after = deepcopy(BASE)
    after["nftables"][2]["rule"]["expr"][0]["counter"].update(packets=804, bytes=190947)
    after["nftables"][3]["counter"].update(packets=0, bytes=0)
    report = compare(after)
    assert report["equal"] and report["entry_counts"] == [4, 4]
    assert len(report["ignored_counter_deltas"]) == 4
    assert report["first_difference"] is None
    assert compare_host_nft(json.dumps(BASE, sort_keys=True), json.dumps(BASE, indent=2))["equal"]


@pytest.mark.parametrize("case", [
    "handle", "verdict", "entry-order", "expression-order", "extra-rule", "removed-rule",
    "missing-counter-field", "invalid-counter-value", "counter-attribute", "named-counter-identity",
    "non-counter-packets", "type-change", "new-counter", "metadata",
])
def test_other_changes_are_detected(case):
    after = deepcopy(BASE)
    items = after["nftables"]
    rule = items[2]["rule"]
    expr = rule["expr"]
    counter = expr[0]["counter"]
    if case == "non-counter-packets":
        before = deepcopy(BASE)
        before["nftables"][2]["rule"]["expr"][1]["jump"]["packets"] = 10
        expr[1]["jump"]["packets"] = 11
        assert not compare_host_nft(json.dumps(before), json.dumps(after))["equal"]
        return
    changes = {
        "handle": lambda: rule.update(handle=5),
        "verdict": lambda: expr[1].update(jump={"target": "OTHER"}),
        "entry-order": lambda: items.__setitem__(slice(1, None), reversed(items[1:])),
        "expression-order": lambda: expr.reverse(),
        "extra-rule": lambda: items.append(items[2]),
        "removed-rule": lambda: items.pop(2),
        "missing-counter-field": lambda: counter.pop("bytes"),
        "invalid-counter-value": lambda: counter.update(bytes=True),
        "counter-attribute": lambda: counter.update(comment="added"),
        "named-counter-identity": lambda: items[3]["counter"].update(name="other"),
        "type-change": lambda: rule.update(handle=3.0),
        "new-counter": lambda: expr.append({"counter": {"packets": 0, "bytes": 0}}),
        "metadata": lambda: items[0]["metainfo"].update(json_schema_version=2),
    }
    changes[case]()
    assert not compare(after)["equal"]


@pytest.mark.parametrize("raw", ['{}', '{"nftables":[]}', '{"nftables":[],"nftables":[]}', '{"nftables":NaN}', '{'])
def test_malformed_snapshots_fail_closed(raw):
    assert not compare_host_nft(raw, raw)["equal"]


def test_pass_requires_all_gates_and_no_errors():
    gates = dict.fromkeys((
        "isolated_topology", "kernel_install_completed", "kernel_expiry_observed",
        "owned_delete_verified", "namespaces_deleted", "host_nft_semantic_equal",
        "host_links_semantic_equal", "host_routes_json_equal",
        "worker_before_inactive", "worker_before_install_inactive", "worker_after_inactive",
    ), True)
    assert qualification_passed({**gates, "host_nft_bytes_equal": False}, True)
    assert not qualification_passed(gates, False)
    for key in gates:
        assert not qualification_passed({**gates, key: False}, True)
    assert not qualification_passed({**gates, "cleanup_errors": ["incomplete"]}, True)


def test_worker_check_rejects_active(tmp_path, monkeypatch):
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    exp = Experiment(None, "a" * 40)
    monkeypatch.setattr(exp, "call", lambda *a, **kw: SimpleNamespace(returncode=0, stdout="active\n"))
    with pytest.raises(RuntimeError, match="inactivity"):
        exp.check_worker("before")
    assert exp.results["worker_before_inactive"] is False


def test_fresh_evidence_sealed_with_result_and_hashes(tmp_path, monkeypatch):
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    first, second = Experiment(None, "a" * 40), Experiment(None, "a" * 40)
    assert first.run_dir != second.run_dir
    first.results["qualification_result"] = "NO_GO_PRESERVE_EVIDENCE"
    first.finish()
    assert first.run_dir.stat().st_mode & 0o777 == 0o500
    assert json.loads((first.run_dir / "result.json").read_text())["qualification_result"] == "NO_GO_PRESERVE_EVIDENCE"
    for line in (first.run_dir / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split("  ")
        path = first.run_dir / name
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
        assert path.stat().st_mode & 0o222 == 0
    first.run_dir.chmod(0o700)  # Let pytest remove the temporary directory.


def test_nft_write_requires_owned_receiver_inode(tmp_path, monkeypatch):
    from scripts.qualification.r3_2c import NFT_EXE, NFT_SNAPSHOT

    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    exp = Experiment(None, "a" * 40)
    commands = []
    monkeypatch.setattr(exp, "call", commands.append)
    nft_write = [NFT_EXE, "-f", "test-transaction"]
    with pytest.raises(RuntimeError, match="host nftables"):
        exp.sudo(nft_write)
    with pytest.raises(RuntimeError, match="require the disposable receiver"):
        exp.sudo(nft_write, ns=exp.s)
    with pytest.raises(RuntimeError, match="not an owned"):
        exp.sudo(nft_write, ns=exp.r)
    exp.created.add(exp.r)
    exp.inodes[exp.r] = 100
    monkeypatch.setattr(Path, "lstat", lambda self: SimpleNamespace(st_ino=101))
    with pytest.raises(RuntimeError, match="identity changed"):
        exp.sudo(nft_write, ns=exp.r)
    assert commands == []
    monkeypatch.setattr(Path, "lstat", lambda self: SimpleNamespace(st_ino=100))
    exp.sudo(nft_write, ns=exp.r)
    exp.sudo(NFT_SNAPSHOT)
    assert commands == [
        ["sudo", "-n", "/usr/bin/ip", "netns", "exec", exp.r, *nft_write],
        ["sudo", "-n", *NFT_SNAPSHOT],
    ]


@pytest.fixture
def namespace_preflight(tmp_path, monkeypatch):
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    exp = Experiment(None, "a" * 40)
    events = []
    behavior = {"sudo_exit": 0, "stat_exit": 0, "stat_output": "4026531840\n", "self_error": False}

    def user_stat(path):
        events.append(("user stat", path))
        if path == "/proc/1/ns/net" or behavior["self_error"]:
            raise PermissionError(path)
        assert path == "/proc/self/ns/net"
        return SimpleNamespace(st_ino=4026531840)

    def fake_raw(argv, **kwargs):
        argv = tuple(argv)
        events.append(argv)
        if argv == r3_2c.WORKER_STATUS:
            return CompletedProcess(argv, 0, "inactive\n", "")
        if argv == ("sudo", "-v"):
            return CompletedProcess(argv, behavior["sudo_exit"], "", "")
        if argv == ("sudo", "-n", "/usr/bin/stat", "-Lc", "%i", "/proc/1/ns/net"):
            return CompletedProcess(argv, behavior["stat_exit"], behavior["stat_output"], "")
        if argv == ("sudo", "-n", *r3_2c.NFT_SNAPSHOT):
            return CompletedProcess(argv, 0, json.dumps(BASE), "")
        if argv[:5] == ("sudo", "-n", r3_2c.NETNS_EXE, "netns", "add"):
            raise RuntimeError("test stopped at first namespace creation")
        return CompletedProcess(argv, 0, "", "")

    monkeypatch.setattr(r3_2c, "os", SimpleNamespace(
        stat=user_stat, path=SimpleNamespace(lexists=lambda path: False),
    ))
    monkeypatch.setattr(r3_2c, "raw", fake_raw)
    return exp, events, behavior


def test_pid1_inode_uses_privileged_stat_after_authorization(namespace_preflight):
    exp, events, _ = namespace_preflight
    with pytest.raises(RuntimeError, match="test stopped at first namespace creation"):
        exp.prepare()
    assert events[:4] == [
        r3_2c.WORKER_STATUS,
        ("sudo", "-v"),
        ("user stat", "/proc/self/ns/net"),
        ("sudo", "-n", "/usr/bin/stat", "-Lc", "%i", "/proc/1/ns/net"),
    ]
    assert events[-1] == ("sudo", "-n", r3_2c.NETNS_EXE, "netns", "add", exp.r)
    assert exp.results["launch_netns_inode"] == exp.results["host_pid1_netns_inode"] == 4026531840


@pytest.mark.parametrize(("overrides", "error", "message"), [
    ({"sudo_exit": 1}, RuntimeError, "sudo-check returned 1"),
    ({"self_error": True}, PermissionError, "/proc/self/ns/net"),
    ({"stat_exit": 1}, RuntimeError, "host-inode returned 1"),
    ({"stat_output": "4026531841\n"}, RuntimeError, "differs from PID 1"),
    ({"stat_output": ""}, RuntimeError, "invalid PID 1"),
    ({"stat_output": "0\n"}, RuntimeError, "invalid PID 1"),
    ({"stat_output": "4026531840\nextra\n"}, RuntimeError, "invalid PID 1"),
])
def test_identity_failure_prevents_namespace_mutation(namespace_preflight, overrides, error, message):
    exp, events, behavior = namespace_preflight
    behavior.update(overrides)
    with pytest.raises(error, match=message):
        exp.prepare()
    exp.cleanup()
    assert not exp.created
    assert exp.results["namespaces_deleted"] is True
    assert set(events) <= {
        r3_2c.WORKER_STATUS,
        ("sudo", "-v"),
        ("user stat", "/proc/self/ns/net"),
        ("sudo", "-n", "/usr/bin/stat", "-Lc", "%i", "/proc/1/ns/net"),
    }
