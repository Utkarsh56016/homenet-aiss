# S2 — Single-laptop isolated network design and gate preparation

**Created:** 2026-12-01
**Status:** DESIGN PROPOSED / NO NETWORK MUTATION OR PHYSICAL ISOLATION YET
**Prerequisite:** `LAPTOP_S1_PREFLIGHT_ACCEPTED`, accepted 2026-12-01
**Operator host:** Archcraft Linux 7.3.6-arch1-1 x86_64; Cloudflare WARP policy routing and enabled host IPv4 forwarding observed in S1
**Control:** [Hands-on validation protocol](../HANDS_ON_VALIDATION_PROTOCOL.md), [roadmap](../LAPTOP_ONLY_CONTROLLED_TESTBED_ROADMAP.md)

## Objective and boundaries

Validate real **owned** traffic between two Linux network namespaces on one laptop, with an isolated observer namespace used for passive capture in S3. The default host namespace and its `wlan0`, `CloudflareWARP`, `docker0`, `virbr0` and routing/firewall/forwarding configuration must remain untouched.

Design only: no `sudo`, `ip netns add`, `ip link add`, traffic generation or capture during initial S2 review. Every future R2 command requires the project owner's explicit scoped approval, pre-state snapshot, rollback and independent route/isolation proof.

## Proposed L2 topology (not implemented)

```text
    [HOST / DEFAULT NETWORK NAMESPACE]
    wlan0 | CloudflareWARP | docker0 | virbr0 | host IPv4 forwarding=1
                    X   NO VETH / BRIDGE / ROUTE / NAT LINK   X

     [hn-aiss-sender]                      [hn-aiss-receiver]
      test client                               lab service
         veth-s                                  veth-r
             \                                  /
              \ two isolated veth pair links  /
               [hn-aiss-observer / switch netns]
                    veth-ob-a  +  veth-ob-b
                             |
                       internal br-lab
                             |
                  passive capture process
                writes PCAP/JSONL to local
                   filesystem evidence path
```

- Three dedicated **network namespaces**: sender, receiver, observer/switch. No move/attach of any physical, Docker or libvirt interface.
- Two **veth pairs** connect sender->observer and receiver->observer; the bridge exists **only inside observer namespace**, and has no uplink. Both pair endpoints must ultimately be outside the default host namespace.
- Endpoint namespaces receive only their respective lab-facing veth, loopback and narrowly specified lab IPv4 addresses. No default gateway, DNS forwarding, host bridge, masquerading or Internet route. Address range/name selection is **provisional**, subject to collision inspection.
- Observer has the two internal veth ports and `br-lab`; passive capture can observe a specified observer veth ingress. Capture writes evidence to a local filesystem mount accessible to the process; this shares files, **not a network path** to the host.
- Host `ip_forward=1` and WARP policy routing are existing facts; without an interface/link into the host, they should not provide connectivity. This **must be experimentally verified**, not presumed. Also validate IPv6 routes/link-local behavior, not just IPv4.
- Start/stop and interface move semantics must be reviewed against actual kernel/iproute2 capabilities before privileged commands. Creation of temporary veth devices might briefly involve the initial namespace if implemented carelessly; do not claim zero host-side exposure without an audited command design.

## Design-time test and acceptance contract

1. **Baseline before actions:** record redacted links/addresses, named namespaces, physical and virtual interfaces, policy routing, host forwarding, tools and existing port/bridge names.
2. **Isolation proof before test traffic:** every veth/bridge endpoint lives in the expected lab namespace; no host namespace endpoint, default route, physical uplink or cross-namespace gateway; DNS/IPv6 behavior explicitly checked. Names not colliding with pre-existing namespaces/devices.
3. **Owned traffic only:** after isolation checks, send bounded benign packets sender<->receiver and independently confirm local reachability and lack of external reachability; route lookup alone is insufficient.
4. **Observation path:** retain named interfaces/timestamps/packet counts; capture occurs **in S3**, after S2 isolation is accepted. A received packet does not imply a canonical 115-feature vector.
5. **Cleanup:** stop all lab processes, remove only newly created lab namespace objects using exact names, independently verify the original host link/routes remain and no lab resources remain.
6. **Failure handling:** missing namespaces, unexpected routes to host, physical bridge membership, inability to stop/undo, or changes to WARP/Wi-Fi abort the gate. No automatic `iptables`/`nftables` fixes or routing sysctl changes on the host.

**S2 acceptance condition:** `CONTROLLED_LAPTOP_LAB_ACCEPTED` only if an operator-approved implementation passes independent isolation, benign connectivity, cleanup and preservation of host configuration. This file authorizes **design/review only**; R2 permission to execute specific commands is not implied.

## S2 inspection 1 — Read-only topology and collision inventory (next operator block)

Run with ordinary user permissions. This does not create namespaces, interfaces or sockets.

```bash
cd /home/mishaz/Documents/homenet-aiss || exit 1

echo "========== NAMED NETWORK NAMESPACES =========="
ip netns list

echo "========== LINK INVENTORY AND BRIDGE NAMES =========="
ip -br link
ip -d link show type bridge

echo "========== HOST ADDRESSES (REDACT IF SHARED) =========="
ip -br -4 addr

echo "========== HOST MAIN IPv4 ROUTES =========="
ip -4 route show table main

echo "========== BRIDGE AND IP UTILITIES =========="
for tool in ip bridge ss; do
    command -v "$tool" || echo "$tool: NOT FOUND"
done
```

**Why:** check for pre-existing lab namespace/interface names, existing bridge ownership and lab subnet collision risk, with fresh evidence before drafting a precise privileged implementation. `ip -d link show type bridge` may list Docker/libvirt-related bridges; do not touch them. `bridge` binary presence alone does not prove available privileges or kernel support.

**Expected:** interpretable link/address/route output; possibly an empty `ip netns list`. Existing WARP/WLAN/Docker/libvirt objects are expected. The result does **not** prove isolation or permission to create a netns.

**Safety and failure meaning:** R0 read-only; no sudo, no traffic generation, no rollback. Redact any addresses or MACs before public sharing, but retain interface names, carrier/state, subnet prefix lengths and route roles for analysis. If commands fail, preserve exact stderr.

**After output:** inspect the evidence, choose collision-free names/subnets and write the minimal create/verify/rollback proposal. Do not execute privileged changes without a subsequent separate operator decision.

---

## S2 inspection 1 — Read-only network object / subnet inventory (2026-12-01)

**Source:** Operator-pasted `ip` and `bridge` output. **Verdict: PASS for the stated design-time inventory. S2-DESIGN IN PROGRESS; `CONTROLLED_LAPTOP_LAB_ACCEPTED` remains NOT ACCEPTED.**

### Observed facts

- `ip netns list`: empty output; no **named** namespaces listed at inspection time. Does not exclude anonymous namespaces.
- `ip -br link`: `lo`, `eno1`, `virbr0`, `docker0`, `wlan0`, `CloudflareWARP` only; no obvious existing `hn-aiss-*` or lab veth naming collision.
- `ip -d link show type bridge`: exactly two existing bridges, `virbr0` and `docker0`. Both reported DOWN/no carrier; `virbr0` has STP enabled, `docker0` STP disabled. These are **host infrastructure**, not available for repurposing.
- `ip -br -4 addr`: loopback `127.0.0.1/8`, host Wi-Fi private /20, Docker private /16, libvirt private /24, and WARP point-to-point/private /32. Host IP and MAC values intentionally omitted from public repository.
- `ip -4 route show table main`: normal WLAN default + connected Wi-Fi /20, Docker /16 and libvirt /24. These specific connected prefixes do not occupy the **proposed** `10.250.42.0/24` lab subnet, but host policy routing and extra routing-table overlaps have **not** been fully excluded by this check.
- `ip`, `bridge`, `ss` binaries found at `/usr/bin/`. Utility presence alone does not prove privileges or namespace/bridge functionality.
- The operator did not create a namespace, bridge or veth, run packet capture, send lab traffic, modify Wi-Fi/WARP or change forwarding policy.

### Revised provisional namespace/interface reservation

| Role | Proposed identifier | Notes |
|---|---|---|
| Sending endpoint | `hn-aiss-sender` (namespace), `ha-s0` (veth) | Provisional `10.250.42.10/24` |
| Receiving endpoint | `hn-aiss-receiver` (namespace), `ha-r0` (veth) | Provisional `10.250.42.20/24` |
| Isolated observer | `hn-aiss-observer` (namespace) | Internal `br-ha0` bridge, veth ends `ha-o0`/`ha-o1` |
| Lab IPv4 prefix | `10.250.42.0/24` | Provisional; never added to host namespace or host route table |
| Host networking | `wlan0`, `CloudflareWARP`, `virbr0`, `docker0` | Explicit no-touch boundary |

*Namespace names can be longer than Linux's 15-character interface-name limit; proposed interface names are deliberately short.*

**Safety reasoning:** A bridge internal to the observer namespace plus two private veth pairs gives the sender/receiver an L2 route to each other without any designed L2/L3 uplink to the host namespace. This is a hypothesis about the eventual constructed topology, **not experimentally proven isolation**. With host `net.ipv4.ip_forward=1` and WARP routing in place, verifying absence of any host-side lab interface, bridge port, default route or forwarding path is mandatory before traffic generation.

### S2 inspection 2 — Final R0 host-membership and prefix-overlap check

**Goal:** verify there are no currently attached bridge member ports or veth devices that affect our naming/design, then test candidate `10.250.42.0/24` against *host main-table route prefixes* without sending packets. The main-table overlap check deliberately does not claim WARP policy-route or broader global uniqueness.

```bash
cd /home/mishaz/Documents/homenet-aiss || exit 1

echo "========== EXISTING BRIDGE PORT MEMBERSHIP =========="
bridge link show

echo "========== EXISTING VETH INTERFACES =========="
ip -d -br link show type veth

echo "========== NETWORK NAMESPACE INODE (HOST ONLY) =========="
readlink /proc/self/ns/net

echo "========== CANDIDATE LAB SUBNET VS HOST MAIN ROUTES =========="
python3 - <<'PY'
import ipaddress
import subprocess
import sys

candidate = ipaddress.ip_network("10.250.42.0/24")
proc = subprocess.run(
    ["ip", "-4", "route", "show", "table", "main"],
    capture_output=True, text=True
)
if proc.returncode:
    print("ERROR inspecting main routes:", proc.stderr.strip())
    sys.exit(proc.returncode)

overlaps = []
for line in proc.stdout.splitlines():
    token = line.split()[0]
    if token == "default":
        continue
    try:
        prefix = ipaddress.ip_network(token, strict=False)
    except ValueError:
        continue
    if candidate.overlaps(prefix):
        overlaps.append(line)

print("CANDIDATE:", candidate)
print("MAIN_TABLE_PREFIX_OVERLAPS:", len(overlaps))
for line in overlaps:
    print("OVERLAP:", line)
print("NOTE: This is not proof of namespace isolation or WARP policy-routing independence.")
PY
```

**Healthy:** `bridge link show` and `ip -d -br link show type veth` return interpretable membership/device inventories (empty is fine); host namespace symlink resolves; candidate route check reports `MAIN_TABLE_PREFIX_OVERLAPS: 0`. Any overlap will require another private range or design review. The listed output may expose host private prefixes/ports; sanitize addresses before sharing publicly. **R0 only:** no sudo, interface creation, packet transmission, bridge modification, netns creation or rollback.

**Next:** Review results and write the exact bounded S2 create/verify/rollback procedure for separate *explicit operator authorization*. Under no circumstances infer `CONTROLLED_LAPTOP_LAB_ACCEPTED` from an R0 inventory.
