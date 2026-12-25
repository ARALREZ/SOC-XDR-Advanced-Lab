# Project 00 — Logical Lab Topology

**Reconciled:** 2026-12-25 (live read-only verification run
`P00-AGENT001-20261225T130454Z`; evidence under
[../evidence/runs/P00-AGENT001-20261225T130454Z/](../evidence/runs/P00-AGENT001-20261225T130454Z/))

**Status of this document:** documents the live-verified Fedora/libvirt topology,
host roles and Manager–Agent relationship plus preserved historical notes. Kali
internal inventory and packet-capture visibility remain limitations.

## 1. Live-verified hosts and roles

| Host | Address | Role | Status |
|---|---|---|---|
| `my-server` (`Ubuntu-Server` domain) | `192.168.122.178/24` (`enp1s0`) | Wazuh Manager, Indexer, Dashboard and Filebeat; separately hosts optional independent Tracecat/Temporal Compose stack (`/opt/tracecat/docker-compose.yml`) | Wazuh core `VERIFIED LIVE` 2026-12-25 (event pipeline `VERIFIED OPERATIONAL`); optional stack `RUNNING — FUNCTIONALITY UNVERIFIED`, not a Wazuh dependency |
| `my-agent` (`ubuntu-desktop` domain) | `192.168.122.208/24` (`enp1s0`) | Monitored Ubuntu endpoint; Wazuh Agent `001`; Foundation P06 Suricata active; Zeek installed/crashed | Agent `001` and Suricata `VERIFIED LIVE` 2026-12-25; Zeek `FAILED` (crashed, logs stale); Foundation P06-owned |
| `kali` (`Kali` domain) | `192.168.122.112` | Authorized testing workstation / controlled test source | Reachable from Fedora (ping + TCP/22); authenticated internal inventory `BLOCKED`/`UNVERIFIED` 2026-12-25 |
| Fedora workstation (`fedora`) | Management `wlp194s0 192.168.200.56/24`; libvirt `virbr0 192.168.122.1/24` | Operator workstation, Git administration, KVM/libvirt host | `VERIFIED LIVE` 2026-12-25 (management address changed from Foundation-recorded `172.16.62.231`) |
| VM gateway / selected trusted source | `192.168.122.1` on Fedora `virbr0` | Libvirt default NAT gateway / host-side address observed by guests; not a separate physical server | `VERIFIED LIVE` 2026-12-25 |

## 2. Diagram (live-verified relationship)

```text
Fedora operator host (fedora)
  wlp194s0 192.168.200.56/24 -- default via 192.168.200.1 (management/upstream)
  virbr0   192.168.122.1/24   -- libvirt default network, NAT, DHCP .2-.254
    |
    +-- vnet7  -> Ubuntu-Server (my-server)   192.168.122.178  [Wazuh all-in-one + optional Tracecat/Temporal]
    +-- vnet9  -> Kali                        192.168.122.112  [authorized test source; internal state unverified]
    +-- vnet10 -> ubuntu-desktop (my-agent)   192.168.122.208  [Agent 001 -> Manager 192.168.122.178:1514/TCP]

Fedora operator browser/terminal -> my-server 192.168.122.178:443 (Wazuh Dashboard), :8080 (Tracecat via Caddy), :22
Remote API/Indexer access blocked by design: 55000/9200/9300 bound to 127.0.0.1 on my-server
```

Fedora's `default` libvirt network was verified with `virsh -c qemu:///system`:
`forward mode='nat'`, bridge `virbr0`, IP `192.168.122.1`, netmask
`255.255.255.0`, range `192.168.122.2–192.168.122.254`, autostart/persistent.
Running domains are `Ubuntu-Server` (`vnet7`), `Kali` (`vnet9`) and
`ubuntu-desktop` (`vnet10`), all `network default`/`virtio`; domain `fedora` is
shut off. The default `virsh` connection without `-c` is `qemu:///session` and does
not show the lab domains; use `qemu:///system`.

Historical note: old Advanced docs listed Fedora as `192.168.122.1`. Foundation
correction and 2026-12-25 live evidence confirm that `192.168.122.1` is the VM-side
libvirt gateway/host-side source address, while Fedora's observed management address
is now `192.168.200.56` (previously recorded `172.16.62.231`).

## 3. Manager–Agent relationship

- Agent `001` name `my-agent`, endpoint `192.168.122.208`, Manager `my-server`
  `192.168.122.178`.
- Live Agent state: `wazuh-agent` active/enabled; `wazuh-agentd` PID `1276`;
  state `status='connected'`, current keepalive/ack, `msg_buffer=0`; established TCP
  `192.168.122.208 -> 192.168.122.178:1514`.
- Manager `agent_control` lists `001 my-agent Active`; API `GET /agents?agents_list=001`
  returned HTTP 200 with `status=active`, IP `192.168.122.208`, version `Wazuh v4.14.10`.
- Management-side event test: one harmless failed SSH login on `my-agent` produced
  one Manager alert (rule `5710`) and one Indexer hit; no duplicates. See
  [STATUS.md](../STATUS.md) and
  [acceptance-results.md](../evidence/runs/P00-AGENT001-20261225T130454Z/validation/acceptance-results.md).

## 4. Trusted network components and boundaries

- Lab VM subnet `192.168.122.0/24` is a NAT libvirt network on Fedora; guests use
  `192.168.122.1` as gateway. No public Internet exposure of lab services is
  documented or intended.
- Host firewalls on `my-server` (UFW/firewalld inactive; 136 nft lines from Docker/
  libvirt tables) and `my-agent` (`ufw status` inactive; 0 nft lines) do not provide
  host-level filtering. Exposure relies on the isolated lab network plus service
  binding/publishing. `my-server` `127.0.0.1:55000/9200/9300` remain loopback-only;
  `0.0.0.0:443/8080/1514/1515` are lab-reachable. Review before broadening network
  scope; see security findings in [STATUS.md](../STATUS.md).
- Optional Tracecat/Temporal containers run on `my-server` with their own Docker
  networks/volumes; they are not Wazuh-managed telemetry and are not required for the
  Wazuh foundation. MCP is stopped/failed; LiteLLM shows high CPU; workers lack
  healthchecks. Do not disrupt/delete without separate approval.

## 5. Operator access paths

- Operator manages from Fedora over the lab network and SSH to
  `my-server`/`my-agent` (and attempts to Kali); read-only checks in this run used
  existing lab credentials without printing them.
- Wazuh Dashboard is reachable on `https://192.168.122.178:443` (HTTP 302 to login);
  authenticated Dashboard visual UI login was not performed.
- Wazuh API must stay loopback-bound; use SSH local forwarding if direct API access is
  required. Do not expose TCP/55000.
- Tracecat UI/API on `http://192.168.122.178:8080` returned HTTP 200 for `/` and
  `/api/health`; `/mcp` returned 502. HTTP on port 8080 is unencrypted and intended
  only for the isolated lab network; no TLS/firewall changes were made.

## 6. Verification status

| Topology item | Status | Evidence |
|---|---|---|
| Fedora interface/route/libvirt bridge/tap-NAT layout | `VERIFIED LIVE` 2026-12-25 | `metadata/fedora-libvirt-time.txt` |
| `my-server`, `my-agent` interfaces/routes/time | `VERIFIED LIVE` 2026-12-25 | `my-server/host-state.txt`, `my-agent/agent-after.txt` |
| Kali reachability from Fedora | `VERIFIED LIVE` 2026-12-25 | `metadata/fedora-libvirt-time.txt`, `validation/kali-readonly-check.txt` |
| Kali internal OS/interfaces/routes/time | `UNVERIFIED` / `BLOCKED` (SSH auth denied) | `validation/kali-readonly-check.txt` |
| Manager–Agent relationship and live event delivery | `VERIFIED OPERATIONAL` 2026-12-25 | `my-server/event-receipt.txt`, `my-server/indexer-event-check.txt`, `my-agent/agent-logs.txt` |
| Packet-capture visibility / capture point | `UNVERIFIED` / NOT RUN | — |
| Optional Tracecat/Temporal topology and limitations | `VERIFIED LIVE` inventory; `RUNNING — FUNCTIONALITY UNVERIFIED` function | `my-server/docker-networks-volumes-health.txt`, `my-server/temporal-tracecat-focused.txt` |

See [network-architecture.md](network-architecture.md) and
[../docs/infrastructure-verification.md](../docs/infrastructure-verification.md).
