# Project 00 — Logical Lab Topology

**Reconciled:** 2026-12-26 (live verification run `P00-FINAL-20261226T093000Z`;
sanitized evidence under
[../evidence/runs/P00-FINAL-20261226T093000Z/](../evidence/runs/P00-FINAL-20261226T093000Z/))

**Status of this document:** documents the live-verified Fedora/libvirt topology,
host roles, Manager–Agent relationship and trust boundaries. Kali internal state was
verified live with authenticated read-only inventory; packet-capture visibility was
proven with a bounded sanitized PCAP. The physical server was **deferred per operator
instruction** and remains unverified; no values are inferred for it.

## 1. Live-verified hosts and roles

| Host | Address | Role | Status |
|---|---|---|---|
| `my-server` (`Ubuntu-Server` domain) | `192.168.122.178/24` (`enp1s0`) | Wazuh Manager, Indexer, Dashboard and Filebeat; separately hosts optional independent Tracecat/Temporal Compose stack (`/opt/tracecat/docker-compose.yml`) | `VERIFIED LIVE` 2026-12-26; Wazuh core `VERIFIED OPERATIONAL`; optional stack `RUNNING — FUNCTIONALITY UNVERIFIED`, not a Wazuh dependency |
| `my-agent` (`ubuntu-desktop` domain) | `192.168.122.208/24` (`enp1s0`) | Monitored Ubuntu endpoint; Wazuh Agent `001`; journald SSH telemetry; Apache2 (`*:80`) and CUPS (loopback); Foundation P06 Suricata active; Zeek 9.0.2 managed by `zeek.service`; Auditd active | Agent `001` and Suricata `VERIFIED LIVE`; Zeek autostart/restart `VERIFIED OPERATIONAL` 2026-12-26 (Foundation P06-owned) |
| `kali` (`Kali` domain) | `192.168.122.112/24` (`eth0`) | Authorized testing workstation / controlled test source | `VERIFIED LIVE` 2026-12-26 (authenticated internal inventory, tools, routes, DNS) |
| Fedora workstation (`fedora`) | Management `wlp194s0 192.168.200.56/24`; libvirt `virbr0 192.168.122.1/24` | Operator workstation, Git administration, KVM/libvirt host | `VERIFIED LIVE` 2026-12-26 (RTC local-time warning) |
| VM gateway / host-side address | `192.168.122.1` on Fedora `virbr0` | Libvirt default NAT gateway / host-side address observed by guests; not a separate physical host | `VERIFIED LIVE` 2026-12-26 |
| Physical server | Not onboarded | Intended primary SSH incident target in the new architecture | `DEFERRED / NOT VERIFIED` per operator instruction; blocks overall Project 00 closeout |

## 2. Diagram (live-verified relationship)

```text
Fedora operator host (fedora)
  wlp194s0 192.168.200.56/24 -- default via 192.168.200.1 (management/upstream)
  virbr0   192.168.122.1/24   -- libvirt default network, NAT, DHCP .2-.254
    |
    +-- vnet2 -> Ubuntu-Server (my-server)   192.168.122.178  [Wazuh all-in-one + optional Tracecat/Temporal]
    +-- vnet0 -> Kali                        192.168.122.112  [authorized test source]
    +-- vnet1 -> ubuntu-desktop (my-agent)   192.168.122.208  [Agent 001 -> Manager 192.168.122.178:1514/TCP]

Fedora operator browser/terminal -> my-server 192.168.122.178:443 (Wazuh Dashboard), :8080 (Tracecat via Caddy), :22
Remote API/Indexer access blocked by design: 55000/9200/9300 bound to 127.0.0.1 on my-server
Physical server (intended SSH target) -- NOT ONBOARDED / NOT VERIFIED (deferred 2026-12-26)
```

Fedora's `default` libvirt network was verified with `virsh -c qemu:///system`:
`forward mode='nat'`, bridge `virbr0`, IP `192.168.122.1`, netmask
`255.255.255.0`, range `192.168.122.2–192.168.122.254`, autostart/persistent.
Running domains are `Kali` (ID 1, `vnet0`), `ubuntu-desktop` (ID 2, `vnet1`) and
`Ubuntu-Server` (ID 3, `vnet2`), all `network default`/`virtio`; domain `fedora` is
shut off. The `vnet` names changed since 2026-12-25 (`vnet7/9/10`) and are dynamic;
always re-check `virsh -c qemu:///system domiflist`. The default `virsh` connection
without `-c` is `qemu:///session` and does not show the lab domains.

Historical note: old Advanced docs listed Fedora as `192.168.122.1`. Foundation
correction and live evidence confirm that `192.168.122.1` is the VM-side libvirt
gateway/host-side source address, while Fedora's observed management address is
`192.168.200.56` (previously recorded `172.16.62.231`, historical).

## 3. Manager–Agent relationship

- Agent `001` name `my-agent`, endpoint `192.168.122.208`, Manager `my-server`
  `192.168.122.178`.
- Live Agent state 2026-12-26: `wazuh-agent` active/enabled; all Agent daemons
  running; established TCP `192.168.122.208 -> 192.168.122.178:1514`.
- Manager `agent_control` lists `001 my-agent Active`; API read-only empty-result
  test confirmed control Agent `001` active with HTTP 200.
- Event delivery proven 2026-12-26 with the new Project 00 network-health path:
  collector event `P00-NH-20261226T093700Z` → Manager alert rule `100100` (alert
  `1798277810.553080`) → exactly one Indexer hit; JSON Schema validated with 0 errors.
- Earlier 2026-12-25 SSH event delivery (1 alert rule `5710`, 1 Indexer hit) remains
  in the prior evidence run.

## 4. Trusted network components and boundaries

- Lab VM subnet `192.168.122.0/24` is a NAT libvirt network on Fedora; guests use
  `192.168.122.1` as gateway. No public Internet exposure of lab services is
  documented or intended.
- Host firewalls on `my-server` (UFW/firewalld inactive; 136 nft lines from
  Docker/libvirt tables) and `my-agent` (UFW/firewalld inactive; 0 nft lines;
  iptables default ACCEPT) do not provide host-level filtering. Exposure relies on
  the isolated lab network plus service binding/publishing. `my-server`
  `127.0.0.1:55000/9200/9300` remain loopback-only; `0.0.0.0:443/8080/1514/1515`
  are lab-reachable. `my-agent` exposes SSH `22` and Apache `*:80`, with CUPS on
  loopback `631`. Review before broadening network scope; see security findings in
  [../STATUS.md](../STATUS.md).
- Optional Tracecat/Temporal containers run on `my-server` with their own Docker
  networks/volumes; they are not Wazuh-managed telemetry and are not required for the
  Wazuh foundation. MCP is stopped/failed; LiteLLM shows high CPU; workers lack
  healthchecks. Do not disrupt/delete without separate approval.
- DNS is vantage-dependent: Kali resolves `my-server`/`my-agent` via
  `192.168.122.1` (NOERROR); Fedora upstream resolver returns NXDOMAIN; Ubuntu
  guests' local stub returns SERVFAIL. No DNS configuration was changed.
- Intended physical-server role is documented in
  [../docs/physical-server/PHYSICAL-SERVER-ONBOARDING.md](../docs/physical-server/PHYSICAL-SERVER-ONBOARDING.md)
  but the host is not currently connected, inventoried or enrolled.

## 5. Operator access paths

- Operator manages from Fedora over the lab network and SSH to `my-server`,
  `my-agent` and Kali; read-only checks used existing lab credentials without printing
  them into evidence.
- Wazuh Dashboard is reachable on `https://192.168.122.178:443` (HTTP 302 to login);
  authenticated Dashboard visual UI login was not performed.
- Wazuh API must stay loopback-bound; use SSH local forwarding if direct API access is
  required. Do not expose TCP/55000.
- Tracecat UI/API on `http://192.168.122.178:8080` returned HTTP 200 for `/` and
  `/api/health` in the prior run; `/mcp` returned 502. HTTP on port 8080 is
  unencrypted and intended only for the isolated lab network; no TLS/firewall changes
  were made.

## 6. Verification status

| Topology item | Status | Evidence |
|---|---|---|
| Fedora interface/route/libvirt bridge/tap-NAT layout | `VERIFIED LIVE` 2026-12-26 | `fedora/host-network-libvirt.txt`, `fedora/final-verification.txt` |
| `my-server`, `my-agent` interfaces/routes/time | `VERIFIED LIVE` 2026-12-26 | `my-server/host-network-time.txt`, `my-agent/host-network-time.txt`, `*/final-verification.txt` |
| Kali internal OS/interfaces/routes/time/tools | `VERIFIED LIVE` 2026-12-26 | `kali/host-network-time.txt`, `kali/route-dns-connectivity.txt`, `kali/final-verification.txt` |
| Manager–Agent relationship | `VERIFIED LIVE` 2026-12-26 | `my-server/wazuh-services.txt`, `my-agent/services-wazuh.txt`, `my-server/final-verification.txt` |
| Live event delivery (network-health rule `100100`) | `VERIFIED OPERATIONAL` 2026-12-26 | `validation/network-health-e2e.txt`, `validation/network-health-indexer.txt` |
| Route/DNS baseline | `PASS` 2026-12-26 | `*/route-dns-connectivity.txt` |
| Packet-capture visibility / capture point | `PASS` 2026-12-26 (sanitized Linux cooked PCAP, 7 packets) | `validation/packet-visibility.txt`, `validation/packet-visibility-my-agent.pcap` |
| Physical-server onboarding | `DEFERRED / NOT VERIFIED` | `physical-server/not-verified.txt` |
| Optional Tracecat/Temporal topology and limitations | Inventory `VERIFIED LIVE` 2026-12-25; this run 15 running containers; function `RUNNING — FUNCTIONALITY UNVERIFIED` | `my-server/logs-exposure.txt` |

See [network-architecture.md](network-architecture.md) and
[../docs/infrastructure-verification.md](../docs/infrastructure-verification.md).
