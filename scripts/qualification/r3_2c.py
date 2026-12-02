#!/usr/bin/env python3
"""HomeNet-AiSS R3-2C: prospective repeat of disposable-namespace kernel qualification.

Requires an explicit --execute-disposable flag. Never targets hn-aiss-receiver,
never invokes a host nft mutation, and never starts the S8-1B worker.

Prospective host counter comparator. R3-2B remains a recorded NO-GO.
This is an operator-run kernel experiment, NOT a containment approval. Inspect
this source and the generated emergency.sh before proceeding. Do not run over
SSH on a host where sudo access or namespace isolation is uncertain.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import shlex
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from decimal import Decimal

WORKTREE = Path(__file__).resolve().parents[2]
RUNNER_PATH = "scripts/qualification/r3_2c.py"
WORKER_STATUS = (
    "/usr/bin/systemctl", "show", "--property=ActiveState", "--value",
    "homenet-s8-worker.service",
)
TTL = 20
NETNS_EXE = "/usr/bin/ip"
NFT_EXE = "/usr/bin/nft"
PING_EXE = "/usr/bin/ping"
MAX_CMD_SECONDS = 20
NFT_SNAPSHOT = (NFT_EXE, "-j", "-a", "-y", "list", "ruleset")
SELF_NETNS = "/proc/self/ns/net"
HOST_NETNS_STAT = ("/usr/bin/stat", "-Lc", "%i", "/proc/1/ns/net")


def stamp():
    return datetime.now(timezone.utc).isoformat()


def raw(args, *, input_text=None, timeout=MAX_CMD_SECONDS):
    return subprocess.run(args, input=input_text, capture_output=True,
                          text=True, timeout=timeout, check=False)


def assert_baseline(expected_sha):
    if Path.cwd().resolve() != WORKTREE:
        raise RuntimeError("run from the reviewed R3-2C worktree root")
    checks = (
        (["git", "rev-parse", "HEAD"], expected_sha),
        (["git", "status", "--porcelain"], ""),
        (["git", "ls-files", "--", RUNNER_PATH], RUNNER_PATH),
    )
    for argv, expected in checks:
        result = raw(argv)
        if result.returncode != 0 or result.stdout.strip() != expected:
            raise RuntimeError(f"reviewed source verification failed: {shlex.join(argv)}")
    if not all(Path(p).is_file() for p in (NETNS_EXE, NFT_EXE, PING_EXE)):
        raise RuntimeError("missing approved /usr/bin/ip, nft or ping binary")
    from homenet_aiss.executor import s8_kernel
    if not Path(s8_kernel.__file__).resolve().is_relative_to(WORKTREE / "src"):
        raise RuntimeError("kernel driver did not load from the reviewed source tree")
    if s8_kernel.NFT != NFT_EXE or s8_kernel.IP != NETNS_EXE:
        raise RuntimeError("production tool paths do not match inspected contract")
    if TTL > s8_kernel.MAX_TTL:
        raise RuntimeError("qualification TTL exceeds production cap")
    return s8_kernel


# PREDECLARED before this new run. Ignore ONLY these live bridge countdown
# values, only when present and numeric in BOTH snapshots. All other fields,
# including flags, addresses, bridge settings, interface identities and links
# must match exactly. A missing timer key is NOT silently ignored.
VOLATILE_HOST_TIMERS = {
    ("docker0", "gc_timer"),
    ("virbr0", "gc_timer"),
    ("virbr0", "hello_timer"),
}


def host_links_semantic_comparison(before_text, after_text):
    before = json.loads(before_text)
    after = json.loads(after_text)
    if not isinstance(before, list) or not isinstance(after, list):
        raise ValueError("host interface inventory is not a list")

    def keyed(items):
        names = [item["ifname"] for item in items]
        if len(names) != len(set(names)):
            raise ValueError("duplicate host interface names")
        return {item["ifname"]: item for item in items}

    b = keyed(before)
    a = keyed(after)
    if set(b) != set(a):
        return {"equal": False, "reason": "interface-set-changed",
                "added": sorted(set(a) - set(b)),
                "removed": sorted(set(b) - set(a))}

    changed_timers = []
    for interface, key in sorted(VOLATILE_HOST_TIMERS):
        bi = b.get(interface)
        ai = a.get(interface)
        if bi is None and ai is None:
            continue
        if bi is None or ai is None:
            return {"equal": False, "reason": "timer-interface-missing"}
        try:
            bb = bi["linkinfo"]["info_data"]
            aa = ai["linkinfo"]["info_data"]
        except (TypeError, KeyError):
            return {"equal": False, "reason": "bridge-metadata-missing",
                    "interface": interface}
        if key not in bb or key not in aa:
            return {"equal": False, "reason": "timer-key-missing",
                    "interface": interface, "key": key}
        old, new = bb[key], aa[key]
        if type(old) not in (float, int) or type(new) not in (float, int):
            return {"equal": False, "reason": "timer-not-numeric",
                    "interface": interface, "key": key}
        if old != new:
            changed_timers.append({"interface": interface, "field": key,
                                   "before": old, "after": new})
        # Exclude only the timer VALUES after confirming key presence/type.
        bb.pop(key)
        aa.pop(key)
    return {"equal": b == a,
            "reason": "stable-attributes-match" if b == a else "stable-attributes-differ",
            "ignored_timer_deltas": changed_timers,
            "interface_count": len(b)}


def compare_host_nft(before_text, after_text):
    """Ignore numeric values only on anonymous rule counters and named counters."""
    def unique_object(items):
        obj = dict(items)
        if len(obj) != len(items):
            raise ValueError("duplicate JSON object key")
        return obj

    def reject_constant(value):
        raise ValueError(f"invalid JSON constant {value}")

    def normalize(raw_text):
        root = json.loads(raw_text, object_pairs_hook=unique_object,
                          parse_constant=reject_constant, parse_float=Decimal)
        if not isinstance(root, dict) or set(root) != {"nftables"} or not isinstance(root["nftables"], list):
            raise ValueError("unexpected nftables JSON envelope")
        counters = {}

        def normalize_counter(obj, path):
            if not isinstance(obj, dict):
                raise ValueError(f"invalid counter object at {path}")
            for field in ("packets", "bytes"):
                if type(obj.get(field)) is not int or obj[field] < 0:
                    raise ValueError(f"missing or invalid counter at {path + (field,)}")
                counters[path + (field,)] = obj[field]
                obj[field] = 0

        entries = root["nftables"]
        if not entries:
            raise ValueError("nftables JSON is missing metainfo")
        if not isinstance(entries[0], dict) or set(entries[0]) != {"metainfo"}:
            raise ValueError("nftables JSON is missing leading metainfo")
        for index, entry in enumerate(entries):
            if not isinstance(entry, dict) or len(entry) != 1:
                raise ValueError(f"invalid entry {index}")
            kind, obj = next(iter(entry.items()))
            if not isinstance(obj, dict):
                raise ValueError(f"invalid object at entry {index}")
            if kind == "counter":
                normalize_counter(obj, ("nftables", index, kind))
            elif kind == "rule":
                exprs = obj.get("expr")
                if not isinstance(exprs, list):
                    raise ValueError(f"invalid rule expressions at entry {index}")
                for pos, expr in enumerate(exprs):
                    if not isinstance(expr, dict) or len(expr) != 1:
                        raise ValueError(f"invalid rule expression at entry {index}, position {pos}")
                    if "counter" in expr and isinstance(expr["counter"], dict):
                        normalize_counter(expr["counter"], ("nftables", index, "rule", "expr", pos, "counter"))
        return root, counters

    def first_difference(left, right, path=()):
        if type(left) is not type(right):
            return path
        if isinstance(left, dict):
            if left.keys() != right.keys():
                return path + (sorted(left.keys() ^ right.keys())[0],)
            pairs = ((key, left[key], right[key]) for key in sorted(left))
        elif isinstance(left, list):
            if len(left) != len(right):
                return path
            pairs = ((i, a, b) for i, (a, b) in enumerate(zip(left, right)))
        else:
            return path if left != right else None
        for key, a, b in pairs:
            mismatch = first_difference(a, b, path + (key,))
            if mismatch is not None:
                return mismatch
        return None

    try:
        before, before_counters = normalize(before_text)
        after, after_counters = normalize(after_text)
        mismatch = first_difference(before, after)
    except (ValueError, RecursionError) as exc:
        return {"equal": False, "reason": "invalid-nft-json", "error": str(exc)}
    changes = [
        {"path": list(path), "before": before_counters[path], "after": after_counters[path]}
        for path in before_counters.keys() & after_counters.keys()
        if before_counters[path] != after_counters[path]
    ]
    return {
        "equal": mismatch is None,
        "reason": "stable-ruleset-matches" if mismatch is None else "stable-ruleset-differs",
        "first_difference": list(mismatch) if mismatch is not None else None,
        "entry_counts": [len(before["nftables"]), len(after["nftables"])],
        "ignored_counter_deltas": sorted(changes, key=lambda change: change["path"]),
    }


class Experiment:
    def __init__(self, driver, source_commit):
        self.driver = driver
        self.owner = secrets.token_hex(16)
        self.tag = secrets.token_hex(5)
        self.r = f"hnr3r-{self.tag}"
        self.s = f"hnr3s-{self.tag}"
        self.run_dir = Path(tempfile.mkdtemp(
            prefix="HN-AISS-R3-2C-DISPOSABLE-", dir=Path.home()))
        self.run_dir.chmod(0o700)
        # The exact executed qualification program is part of immutable evidence.
        (self.run_dir / "r3_2c.py").write_bytes(Path(__file__).resolve().read_bytes())
        self.created = set()
        self.inodes = {}
        self.results = {"code": source_commit, "started_utc": stamp(),
                        "run_id": "HN-AISS-R3-2C-" + datetime.now(timezone.utc).strftime("%Y%m%d") + "-" + self.tag,
                        "python_version": sys.version,
                        "receiver": self.r, "sender": self.s,
                        "owner": self.owner, "ttl_seconds": TTL,
                        "scope": "new-disposable-namespaces-only", "real_worker": "NOT_USED",
                        "qualification_version": "R3-2C-HOST-NFT-COUNTER-ONLY-V1",
                        "prior_run_is_preserved": True}
        self.log = self.run_dir / "commands.log"
        self.log.write_text("# Explicit namespace-scoped R3-2C qualification\n")

    def call(self, args, *, name=None, input_text=None, allow_failure=False,
             timeout=MAX_CMD_SECONDS):
        with self.log.open("a") as stream:
            stream.write(f"\n[{stamp()}] $ {shlex.join(args)}\n")
        result = raw(args, input_text=input_text, timeout=timeout)
        with self.log.open("a") as stream:
            stream.write(f"exit={result.returncode}\n")
        if name:
            (self.run_dir / f"{name}.stdout").write_text(result.stdout)
            (self.run_dir / f"{name}.stderr").write_text(result.stderr)
        if result.returncode != 0 and not allow_failure:
            raise RuntimeError(f"{name or 'command'} returned {result.returncode}: "
                               f"{result.stderr.strip()[:300]}")
        return result

    def sudo(self, args, *, ns=None, **kw):
        if args[0] == NFT_EXE:
            if ns is None and tuple(args) != NFT_SNAPSHOT:
                raise RuntimeError("host nftables is restricted to a read-only snapshot")
            if ns is not None and ns != self.r and tuple(args) != NFT_SNAPSHOT:
                raise RuntimeError("nftables writes require the disposable receiver")
        if ns is not None:
            if ns not in self.created or ns not in self.inodes:
                raise RuntimeError("namespace is not an owned disposable namespace")
            if Path("/run/netns", ns).lstat().st_ino != self.inodes[ns]:
                raise RuntimeError("disposable namespace identity changed")
            args = [NETNS_EXE, "netns", "exec", ns, *args]
        return self.call(["sudo", "-n", *args], **kw)

    def inventory_namespace(self, ns, prefix):
        for typ, argv in (
            ("links", [NETNS_EXE, "-n", ns, "-j", "-d", "link", "show"]),
            ("addresses", [NETNS_EXE, "-n", ns, "-j", "-4", "addr", "show"]),
            ("routes4", [NETNS_EXE, "-n", ns, "-j", "-4", "route", "show", "table", "all"]),
            ("routes6", [NETNS_EXE, "-n", ns, "-j", "-6", "route", "show", "table", "all"]),
        ):
            r = self.sudo(argv, name=f"{prefix}-{typ}")
            (self.run_dir / f"{prefix}-{typ}.json").write_text(r.stdout)

    def nft_json(self, ns, name):
        result = self.sudo(NFT_SNAPSHOT,
                           ns=ns, name=name)
        data = json.loads(result.stdout)
        if set(data) != {"nftables"} or not isinstance(data["nftables"], list):
            raise RuntimeError("unexpected nftables JSON root")
        (self.run_dir / f"{name}.json").write_text(result.stdout)
        return data

    @staticmethod
    def nft_objects(data):
        return [(k, v) for x in data["nftables"]
                for k, v in x.items() if k != "metainfo"]

    def test_parser(self, data, *, active):
        # Read-only invocation of the EXACT production verifier, against
        # observed kernel JSON rather than a hand-created test fixture.
        k = self.driver.Kernel(-1, -1)
        k.objects = lambda: self.nft_objects(data)
        try:
            handles = k.owned_handle(self.owner, active_ttl=TTL if active else None)
            return {"ok": True, "handles": handles}
        except Exception as exc:
            return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}

    def ping(self, name):
        return self.sudo(["/usr/bin/timeout", "7", PING_EXE, "-n", "-I",
                          "ha-s0", "-c", "3", "-i", "0.2", "-W", "1",
                          "10.250.42.20"], ns=self.s, name=name,
                         allow_failure=True, timeout=11)

    @staticmethod
    def replies(text):
        # Arch Linux iputils: "3 packets transmitted, 3 received, ..."
        m = re.search(r"\b3 packets transmitted, (\d+) received\b", text)
        return int(m.group(1)) if m else None

    def check_worker(self, stage):
        result = self.call(
            WORKER_STATUS,
            name=f"worker-{stage}", allow_failure=True,
        )
        self.results[f"worker_{stage}_inactive"] = result.returncode == 0 and result.stdout.strip() == "inactive"
        if not self.results[f"worker_{stage}_inactive"]:
            raise RuntimeError(f"production worker inactivity not established ({stage})")

    def prepare(self):
        self.check_worker("before")
        for ns in (self.r, self.s):
            if os.path.lexists(Path("/run/netns", ns)):
                raise RuntimeError(f"refusing existing namespace {ns}")
        self.call(["sudo", "-v"], name="sudo-check")
        launch_inode = os.stat(SELF_NETNS).st_ino
        self.results["launch_netns_inode"] = launch_inode
        host_stat = self.sudo(HOST_NETNS_STAT, name="host-inode")
        if re.fullmatch(r"[1-9][0-9]*\n?", host_stat.stdout) is None:
            raise RuntimeError("invalid PID 1 network namespace inode output")
        host_inode = int(host_stat.stdout)
        self.results["host_pid1_netns_inode"] = host_inode
        if launch_inode != host_inode:
            raise RuntimeError("launch namespace differs from PID 1 network namespace")
        self.call(["git", "rev-parse", "HEAD"], name="git-commit")
        self.call(["uname", "-r"], name="kernel-version")
        self.call([NFT_EXE, "--version"], name="nft-version")
        self.call([NETNS_EXE, "-Version"], name="ip-version")
        host_nft = self.sudo(NFT_SNAPSHOT,
                             name="host-before-nft").stdout
        if not compare_host_nft(host_nft, host_nft)["equal"]:
            raise RuntimeError("invalid host nftables baseline")
        self.sudo([NETNS_EXE, "-j", "-d", "link", "show"],
                  name="host-before-links")
        self.sudo([NETNS_EXE, "-j", "route", "show", "table", "all"],
                  name="host-before-routes")
        for ns in (self.r, self.s):
            self.sudo([NETNS_EXE, "netns", "add", ns], name=f"create-{ns}")
            self.created.add(ns)
            inode = int(self.sudo(["/usr/bin/stat", "-Lc", "%i", f"/run/netns/{ns}"],
                                  name=f"inode-{ns}").stdout.strip())
            self.inodes[ns] = inode
        if len({host_inode, *self.inodes.values()}) != 3:
            raise RuntimeError("new namespace aliases host or peer")
        self.results["inodes"] = {**self.inodes, "host_pid1": host_inode}
        self.write_emergency()
        print(f"EVIDENCE_DIR={self.run_dir}", flush=True)
        print(f"DISPOSABLE_RECEIVER={self.r}", flush=True)
        print(f"DISPOSABLE_SENDER={self.s}", flush=True)
        print(f"EMERGENCY_PROCEDURE={self.run_dir / 'emergency.sh'}", flush=True)
        self.sudo([NETNS_EXE, "link", "add", "ha-r0", "type", "veth",
                   "peer", "name", "ha-s0", "netns", self.s],
                  ns=self.r, name="create-internal-veth")
        for ns, iface, addr in (
            (self.r, "ha-r0", "10.250.42.20/24"),
            (self.s, "ha-s0", "10.250.42.10/24"),
        ):
            self.sudo([NETNS_EXE, "link", "set", "lo", "up"], ns=ns)
            self.sudo([NETNS_EXE, "addr", "add", addr, "dev", iface], ns=ns)
            self.sudo([NETNS_EXE, "link", "set", iface, "up"], ns=ns)
        self.inventory_namespace(self.r, "receiver")
        self.inventory_namespace(self.s, "sender")
        self.assert_isolated()
        if self.nft_objects(self.nft_json(self.r, "receiver-empty-before")):
            raise RuntimeError("disposable receiver nft baseline is not empty")
        if self.nft_objects(self.nft_json(self.s, "sender-empty-before")):
            raise RuntimeError("disposable sender nft baseline is not empty")
        self.results["isolated_topology"] = True

    def assert_isolated(self):
        for ns, label, iface, addr in (
            (self.r, "receiver", "ha-r0", "10.250.42.20"),
            (self.s, "sender", "ha-s0", "10.250.42.10"),
        ):
            links = json.loads((self.run_dir / f"{label}-links.json").read_text())
            addresses = json.loads((self.run_dir / f"{label}-addresses.json").read_text())
            if {l["ifname"] for l in links} != {"lo", iface}:
                raise RuntimeError(f"{label}: unexpected network interfaces")
            veth = next(x for x in links if x["ifname"] == iface)
            if veth.get("linkinfo", {}).get("info_kind") != "veth" or "UP" not in veth.get("flags", []):
                raise RuntimeError(f"{label}: expected connected UP veth")
            values = {(it["ifname"], a["local"], a["prefixlen"])
                      for it in addresses for a in it.get("addr_info", [])}
            if values != {("lo", "127.0.0.1", 8), (iface, addr, 24)}:
                raise RuntimeError(f"{label}: IPv4 address mismatch")
            routes = json.loads((self.run_dir / f"{label}-routes4.json").read_text())
            routes += json.loads((self.run_dir / f"{label}-routes6.json").read_text())
            if any(x.get("dst") in (None, "default") or x.get("gateway") or x.get("nexthops")
                   for x in routes):
                raise RuntimeError(f"{label}: non-isolated route/gateway")

    def write_emergency(self):
        lines = ["#!/usr/bin/env bash", "set -euo pipefail",
                 "# Use this ONLY to delete the uniquely created disposable namespaces.",
                 "# It NEVER deletes or flushes host nftables rules."]
        for ns in (self.r, self.s):
            expected = self.inodes[ns]
            lines.extend([
                f"if [ -e /run/netns/{ns} ]; then",
                f"  n=$(sudo /usr/bin/stat -Lc %i /run/netns/{ns})",
                f"  [ \"$n\" = {expected} ] || {{ echo 'namespace name reused: stop'; exit 1; }}",
                f"  sudo /usr/bin/ip netns del {ns}",
                "fi",
            ])
        lines.append("echo 'DISPOSABLE_NAMESPACE_CLEANUP_COMPLETE'")
        p = self.run_dir / "emergency.sh"
        p.write_text("\n".join(lines) + "\n")
        p.chmod(0o700)

    def qualify(self):
        before = self.ping("ping-before")
        self.results["before_replies"] = self.replies(before.stdout)
        if before.returncode != 0 or self.results["before_replies"] != 3:
            raise RuntimeError("benign baseline was not 3/3; no nft install attempted")

        candidate = self.run_dir / "candidate.nft"
        candidate.write_text(self.driver.transaction(self.owner, TTL))
        check = self.sudo([NFT_EXE, "--check", "-f", str(candidate)],
                          ns=self.r, name="nft-check")
        if check.returncode != 0:
            raise RuntimeError("nft --check failed, install forbidden")
        self.results["nft_check"] = "PASS"

        self.check_worker("before_install")
        # Only inside the newly created disposable receiver.
        start = time.monotonic()
        self.sudo([NFT_EXE, "-f", str(candidate)], ns=self.r, name="nft-install")
        self.results["kernel_install_completed"] = True
        data = self.nft_json(self.r, "receiver-active")
        active = self.test_parser(data, active=True)
        self.results["production_parser_active"] = active
        blocked = self.ping("ping-during")
        self.results["during_replies"] = self.replies(blocked.stdout)
        self.results["during_exit"] = blocked.returncode
        # Do NOT abort before the expiry probe on a parser/ping failure.
        seconds_left = TTL + 3 - (time.monotonic() - start)
        if seconds_left > 0:
            time.sleep(seconds_left)
        after = self.ping("ping-after-expiry")
        self.results["after_expiry_replies"] = self.replies(after.stdout)
        self.results["after_expiry_exit"] = after.returncode
        final_data = self.nft_json(self.r, "receiver-after-expiry")
        final = self.test_parser(final_data, active=False)
        self.results["production_parser_expired"] = final
        self.results["kernel_expiry_observed"] = (
            blocked.returncode == 1 and self.results["during_replies"] == 0 and
            self.results["after_expiry_replies"] == 3 and after.returncode == 0
        )

        if active["ok"] and final["ok"] and final["handles"] == active["handles"]:
            # Use the same deletion statement as the production Kernel.remove,
            # only inside the new disposable receiver namespace.
            delete = self.run_dir / "owned-delete.nft"
            delete.write_text(f"delete table ip handle {active['handles'][0]}\n")
            try:
                self.sudo([NFT_EXE, "--check", "-f", str(delete)],
                          ns=self.r, name="owned-delete-check")
                self.sudo([NFT_EXE, "-f", str(delete)], ns=self.r,
                          name="owned-delete-apply")
                empty = self.nft_json(self.r, "receiver-after-owned-delete")
                self.results["owned_delete_verified"] = not self.nft_objects(empty)
            except Exception as exc:
                self.results["owned_delete_verified"] = False
                self.results["owned_delete_error"] = str(exc)
        else:
            self.results["owned_delete_verified"] = False
            self.results["owned_delete_skipped"] = "production parser or recorded handles disagreed"
        # Whether parser succeeds or fails, finally tears down both exact
        # disposable namespaces. Never fall back to the host nft namespace.

    def cleanup(self):
        failures = []
        for ns in (self.r, self.s):
            if ns not in self.created:
                continue
            p = Path("/run/netns", ns)
            if not p.exists():
                continue
            try:
                identity = int(self.sudo(["/usr/bin/stat", "-Lc", "%i", str(p)],
                                         name=f"cleanup-inode-{ns}").stdout.strip())
                if identity != self.inodes.get(ns):
                    raise RuntimeError("name reused / namespace identity changed")
                self.sudo([NETNS_EXE, "netns", "del", ns], name=f"delete-{ns}")
            except Exception as exc:
                failures.append(f"{ns}: {exc}")
        self.results["namespaces_deleted"] = not any(
            Path("/run/netns", ns).exists() for ns in self.created
        )
        if failures:
            self.results["cleanup_errors"] = failures
        try:
            self.check_worker("after")
        except Exception as exc:
            self.results["worker_postcheck_error"] = str(exc)
        if not (self.run_dir / "host-before-routes.stdout").is_file():
            return
        try:
            self.sudo(NFT_SNAPSHOT,
                      name="host-after-nft")
            self.sudo([NETNS_EXE, "-j", "-d", "link", "show"],
                      name="host-after-links")
            self.sudo([NETNS_EXE, "-j", "route", "show", "table", "all"],
                      name="host-after-routes")
            self.results["host_nft_bytes_equal"] = (
                (self.run_dir / "host-before-nft.stdout").read_bytes() ==
                (self.run_dir / "host-after-nft.stdout").read_bytes()
            )
            nft = compare_host_nft(
                (self.run_dir / "host-before-nft.stdout").read_text(),
                (self.run_dir / "host-after-nft.stdout").read_text(),
            )
            self.results["host_nft_semantic"] = nft
            self.results["host_nft_semantic_equal"] = nft["equal"]
            self.results["host_links_bytes_equal"] = (
                (self.run_dir / "host-before-links.stdout").read_bytes() ==
                (self.run_dir / "host-after-links.stdout").read_bytes()
            )
            semantic = host_links_semantic_comparison(
                (self.run_dir / "host-before-links.stdout").read_text(),
                (self.run_dir / "host-after-links.stdout").read_text(),
            )
            self.results["host_links_semantic"] = semantic
            self.results["host_links_semantic_equal"] = semantic["equal"]
            routes_before = json.loads((self.run_dir / "host-before-routes.stdout").read_text())
            routes_after = json.loads((self.run_dir / "host-after-routes.stdout").read_text())
            self.results["host_routes_json_equal"] = routes_before == routes_after
        except Exception as exc:
            self.results["host_postcheck_error"] = str(exc)

    def finish(self):
        self.results["finished_utc"] = stamp()
        (self.run_dir / "result.json").write_text(
            json.dumps(self.results, indent=2, sort_keys=True) + "\n")
        with (self.run_dir / "SHA256SUMS").open("w") as stream:
            for path in sorted(self.run_dir.iterdir()):
                if path.is_file() and path.name != "SHA256SUMS":
                    digest = hashlib.sha256(path.read_bytes()).hexdigest()
                    stream.write(f"{digest}  {path.name}\n")
        for path in self.run_dir.iterdir():
            path.chmod(0o500 if path.name == "emergency.sh" else 0o400)
        self.run_dir.chmod(0o500)
        print(json.dumps({k: v for k, v in self.results.items()
                          if k in ("before_replies", "during_replies", "after_expiry_replies",
                                   "production_parser_active", "production_parser_expired",
                                   "kernel_expiry_observed", "owned_delete_verified",
                                   "namespaces_deleted", "host_nft_bytes_equal", "host_nft_semantic", "qualification_result",
                                   "host_links_bytes_equal", "host_links_semantic",
                                   "host_links_semantic_equal", "host_routes_json_equal", "error")},
                         indent=2), flush=True)
        print(f"EVIDENCE_DIR={self.run_dir}", flush=True)


def qualification_passed(results, successful):
    return successful and not any(
        results.get(k) for k in ("error", "cleanup_errors", "host_postcheck_error", "worker_postcheck_error")
    ) and all(results.get(k) is True for k in (
        "isolated_topology", "kernel_install_completed", "kernel_expiry_observed",
        "owned_delete_verified", "namespaces_deleted", "host_nft_semantic_equal",
        "host_links_semantic_equal", "host_routes_json_equal",
        "worker_before_inactive", "worker_before_install_inactive", "worker_after_inactive",
    ))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    g = parser.add_mutually_exclusive_group(required=True)
    g.add_argument("--preflight", action="store_true", help="read-only version/code checks")
    g.add_argument("--execute-disposable", action="store_true",
                   help="explicitly create and modify only NEW disposable netns")
    parser.add_argument("--expected-commit", required=True, help="full independently reviewed Git SHA")
    args = parser.parse_args()
    if not re.fullmatch(r"[0-9a-f]{40}", args.expected_commit):
        parser.error("expected commit must be a full lowercase Git SHA")
    driver = assert_baseline(args.expected_commit)
    if args.preflight:
        print("SOURCE_COMMIT_VERIFIED=" + args.expected_commit)
        print("TRANSACTION_PREVIEW_ONLY:\n" + driver.transaction("0"*32, TTL))
        for cmd in ([NFT_EXE, "--version"], [NETNS_EXE, "-Version"]):
            result = raw(cmd)
            print(shlex.join(cmd), result.stdout.strip(), result.stderr.strip())
            if result.returncode != 0:
                raise RuntimeError(f"version check failed: {shlex.join(cmd)}")
        worker = raw(WORKER_STATUS)
        if worker.returncode != 0 or worker.stdout.strip() != "inactive":
            raise RuntimeError("production worker inactivity not established")
        print("PRODUCTION_WORKER_INACTIVE")
        print(f"LAUNCH_NETNS_INODE={os.stat(SELF_NETNS).st_ino}")
        print("PREFLIGHT_COMPLETE_NO_MUTATION")
        return 0
    e = Experiment(driver, args.expected_commit)
    print("Qualification scope: two new isolated netns, no existing lab or host nft actions.")
    print(f"EVIDENCE_DIR={e.run_dir}", flush=True)
    successful = False
    try:
        e.prepare()
        e.qualify()
        successful = True
    except BaseException as exc:
        e.results["error"] = f"{type(exc).__name__}: {exc}"
        print(f"QUALIFICATION_STOP: {exc}", file=sys.stderr, flush=True)
    finally:
        try:
            e.cleanup()
        except Exception as exc:
            e.results["cleanup_errors"] = [f"{type(exc).__name__}: {exc}"]
        passed = qualification_passed(e.results, successful)
        e.results["qualification_result"] = "QUALIFICATION_PASS" if passed else "NO_GO_PRESERVE_EVIDENCE"
        e.finish()
    print("R3_2C_RESULT=" + e.results["qualification_result"])
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
