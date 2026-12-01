# S1 — Host and repository baseline inspection

**Observed by:** Project owner, pasted terminal output
**Recorded:** 2026-12-01
**Gate:** S1 LAPTOP_AND_OFFLINE_PREFLIGHT = **PARTIAL / NOT ACCEPTED**
**Mode:** Read-only R0. No code, host network, model artifact, experiment or firewall modifications are implied.
**Repository remote at review:** `main` = `484f456219fad96915741ba47f749063b9e0cdfb` at time of this documentation update's parent; **local laptop HEAD not established**.

## Observations from the operator's pasted output (sanitized)

| Check | Observed | Interpretation / caveat |
|---|---|---|
| OS | Archcraft, Linux `7.3.6-arch1-1`, `x86_64` | Laptop is Linux x86_64; specific lab prerequisites not yet confirmed |
| User privileges | `id -u` -> `1000` | Executing as non-root; privileged network operations need separate operator approval |
| Network tooling | `command -v ip` -> `/usr/bin/ip` | `iproute2` command available |
| Loopback | `lo` up | Normal host loopback |
| Wired NIC | `eno1` down / no carrier | Present; do not modify it |
| Virtual networks | `virbr0` and `docker0` show DOWN/no-carrier state | Existing virtual infrastructure; do not assume unused or remove/reconfigure it |
| Primary uplink | `wlan0` UP, default IPv4 route through WLAN | Physical network is active, must remain excluded from lab |
| VPN/tunnel | `CloudflareWARP` interface present, UP | Policy routing/IPv6/forwarding still unknown; must investigate read-only |
| Named network namespaces | `ip netns list` produced no entries | No **named** namespaces listed; does not rule out unnamed namespaces |
| Git worktree | Exactly 16 tracked modified manuscript-related files shown | Pre-existing uncommitted manuscript changes; preserve untouched |
| Git HEAD | `git log -1` value was not present in pasted output | Must inspect with `git rev-parse HEAD`; do not assume local HEAD matches remote |

Raw local MAC addresses, interface identifiers tied to physical hardware, gateway address and local private IP are **intentionally not committed** to the public repository. The interface names and redacted route roles are sufficient for this checkpoint.

## Hypotheses and unknowns

- **H-S1-01 (unverified):** Linux routing policy and active WARP configuration may alter how traffic reaches the physical uplink. A single `ip route show default` cannot prove lab isolation.
- **H-S1-02 (unverified):** Existing Docker/libvirt virtual bridges may have forwarding/firewall rules or addresses independent of link carrier state.
- **H-S1-03 (unverified):** The user's current checkout may lag behind origin/main documentation commits. Dirty manuscript files must not be overwritten.
- **Unknown:** IPv4/IPv6 policy rules and all routing tables, host forwarding sysctls, exact local Git SHA, namespace permissions, free disk/RAM, trusted artifact/model preflight, accepted offline launcher replay.
- **Prohibited inference:** No laboratory isolation, controlled live capture, full-vector extraction or actual network enforcement has been verified.

## Next bounded inspection — S1 inspection 2 (R0 only)

Run from the repository in a non-root terminal; output may include private route IPs and policy-routing configuration, so redact those before sharing publicly. **Do not run `sudo`, `ip link add`, `ip netns add`, `iptables`, `nft` or modify WARP/Docker/libvirt.**

```bash
cd /home/mishaz/Documents/homenet-aiss || exit 1
echo '========== LOCAL GIT HEAD =========='
git rev-parse --verify HEAD
git branch --show-current

echo '========== IPv4 POLICY RULES =========='
ip -4 rule show
echo '========== IPv6 POLICY RULES =========='
ip -6 rule show

echo '========== IPv4 ALL ROUTE TABLES =========='
ip -4 route show table all
echo '========== IPv6 ALL ROUTE TABLES =========='
ip -6 route show table all

echo '========== FORWARDING SETTINGS =========='
sysctl net.ipv4.ip_forward net.ipv6.conf.all.forwarding
```

**Why these commands:** confirm the exact checked-out commit; enumerate policy-routing tables that default-route output omits; determine whether Linux forwarding is enabled. The healthy pre-lab result is *interpretable host state*, not necessarily `ip_forward=0`: VPNs/virtualization may validly change host routing. We are only mapping it now, not changing it. If any command errors, preserve stderr and stop before dependent conclusions. No rollback is required for read-only commands.

**Gate decision:** remain S1 PARTIAL until this evidence is reviewed and further runtime/offline preflight checks pass. No S2 namespace creation yet.

---

## S1 inspection 2 — Git revision, policy routing and kernel forwarding (2026-12-01)

**Source:** Operator-pasted output from the exact read-only block above; 359 lines (large WARP route tables). This is a derived, privacy-sanitized summary rather than raw log preservation in this public repository.

**S1 gate verdict:** **PARTIAL / NOT ACCEPTED**. Inspection 2 is complete; offline preflight, resource validation and lab isolation are not established.

### Facts directly observed

| Field | Observation | Consequence |
|---|---|---|
| Local repository revision | `c1b7e7946edbace20c99705935edbeec8de37486`, branch `main` | Local checkout is behind the documentation-only remote `main` at `2a02cc319ddd39a0a09929407cc191f3e885f7ea` at the time of this checkpoint. No update or merge was attempted. |
| IPv4 policy rule | Priority 32765: `not fwmark 0x100cf lookup 65743`; then main at 32766, default at 32767 | Unmarked route lookup may use WARP table 65743 before the main table. A matching mark excludes that policy rule; outcome still depends on remaining routes/rules. |
| IPv6 policy rule | Same WARP rule at priority 32765, then main at 32766 | IPv6 policy routing also requires isolation review. No IPv6 default rule at 32767 was shown. |
| WARP table 65743 | Very large sets of IPv4 and IPv6 prefixes direct to `CloudflareWARP` | Tunnel/policy routing is nontrivial. No packet flow or connectivity was tested. |
| IPv4 main table | Physical WLAN default route; Docker `docker0` and libvirt `virbr0` private connected routes (reported linkdown) | WLAN is the active physical uplink; do not attach the lab to these existing interfaces. |
| IPv6 main table | WLAN link-local and several private ULA/RA routes; WARP tunnel route prefixes in table 65743 | Private IPv6 routing also exists. The route list alone does not prove any forward/escape path from a proposed namespace. |
| IPv4 forwarding | `net.ipv4.ip_forward = 1` | **Safety-relevant:** host is able to forward IPv4 when route, firewall and connectivity permit. No isolated bridge/veth should be placed in the host namespace until design and enforcement are reviewed. |
| IPv6 forwarding | `net.ipv6.conf.all.forwarding = 0` | General IPv6 forwarding disabled at the observed setting; not by itself proof of laboratory isolation. |

### Interpretation and hypotheses

- **Observed:** WARP intercepts broad route ranges through table 65743; a policy mark exempts matching traffic. **Unknown:** effective route for particular flows, source/mask interactions, per-interface firewall policies and forwarding conditions.
- **Observed:** IPv4 forwarding enabled. **Not established:** packet forwarding from hypothetical future lab namespaces into Wi-Fi/WARP. Never infer isolation simply because Docker/libvirt links show DOWN.
- **Observed:** local HEAD is the accepted offline sprint `c1b7e794`. The two newer commits at checkpoint are documentation only, but **dirty manuscript changes are still treated as protected** based on inspection 1; current worktree changes were not rechecked during inspection 2.
- **Design implication for S2 (not authorized yet):** Prefer a fully disconnected pair of veth endpoints **entirely inside two new namespaces**, with no host endpoint or bridge/NAT/physical uplink, subject to a separately reviewed topology and reversible privileged setup. No network namespace was created in S1.

### Next bounded read-only inspection — S1 inspection 3

Purpose: determine the **effective selected egress interfaces** for ordinary versus WARP-exempt route lookups without transmitting packets, recheck current worktree safety, and inventory a few network-namespace/capture tools.

```bash
cd /home/mishaz/Documents/homenet-aiss || exit 1

echo "========== WORKTREE STATUS =========="
git status --short

echo "========== UNMARKED IPv4 ROUTE LOOKUP (NO PACKETS) =========="
ip -4 route get 1.1.1.1

echo "========== MARKED IPv4 ROUTE LOOKUP (NO PACKETS) =========="
ip -4 route get 1.1.1.1 mark 0x100cf

echo "========== UNMARKED IPv6 ROUTE LOOKUP (NO PACKETS) =========="
ip -6 route get 2606:4700:4700::1111

echo "========== NAMESPACE / CAPTURE UTILITIES =========="
for tool in unshare nsenter tcpdump ping; do
    command -v "$tool" || echo "$tool: NOT FOUND"
done
```

**Why:** `ip route get` performs kernel route selection for the specified destination but sends no actual packets; comparison of marked/unmarked cases helps confirm WARP routing selection. The address targets are public resolvable addresses used only as lookup keys, not contacted. Tool lookup tests presence only, not namespace privileges or packet-capture functionality. `git status` helps establish that the protected manuscript edits remain intact and no unintended source changes exist.

**Expected:** Command outputs are observable; route lookup may legitimately fail for IPv6 or marked paths, and failures must be retained rather than replaced with guessed routes. Redact any `src`, `via`, or user identifying details before sharing; leave route interface names and rule/mark details. **No sudo, no network mutation, no capture, no rollback.** Do not run a `git pull`/reset while manuscript changes exist without a separate clean-update plan.

**Stop condition:** S1 remains PARTIAL after this inspection until package/runtime, model artifact preflight and offline acceptance are reverified. No S2 topology construction or B6-B2 execution.
