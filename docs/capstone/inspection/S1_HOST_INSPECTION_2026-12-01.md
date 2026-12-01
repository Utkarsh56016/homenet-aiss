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
