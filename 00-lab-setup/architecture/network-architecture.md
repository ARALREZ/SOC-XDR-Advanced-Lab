# Project 00 — Network Architecture

**Reconciled:** 2026-12-25 (live read-only verification run
`P00-AGENT001-20261225T130454Z`; evidence under
[../evidence/runs/P00-AGENT001-20261225T130454Z/](../evidence/runs/P00-AGENT001-20261225T130454Z/))

**Basis:** live read-only checks on Fedora, `my-server` and `my-agent` plus preserved
Foundation records. Kali internal network state is `UNVERIFIED` (SSH auth denied).
No network, firewall, Caddy or route configuration was changed.

## 1. Live-verified addressing and interfaces

| Host | Live address/interface | Route | Status |
|---|---|---|---|
| Fedora operator host | `wlp194s0 192.168.200.56/24`; `virbr0 192.168.122.1/24`; `enp195s0` DOWN; `docker0`/`br-699208df5812` DOWN | default via `192.168.200.1` on `wlp194s0`; `192.168.122.0/24` dev `virbr0`; `ip route get` to `.178/.208/.112` selects `dev virbr0 src 192.168.122.1` | `VERIFIED LIVE` 2026-12-25 |
| `my-server` | `enp1s0 192.168.122.178/24`; Docker bridges `172.18.0.1/16`, `172.19.0.1/16`, `172.20.0.1/16`, `172.21.0.1/16`; `docker0 172.17.0.1/16` DOWN; many `veth*` | default via `192.168.122.1` dev `enp1s0` | `VERIFIED LIVE` 2026-12-25 |
| `my-agent` | `enp1s0 192.168.122.208/24` | default via `192.168.122.1`; `192.168.122.0/24` direct dev `enp1s0` | `VERIFIED LIVE` 2026-12-25 |
| `kali` | Documented `192.168.122.112`; internal interfaces not verified | Not captured (authenticated SSH denied) | Reachability `VERIFIED LIVE`; internal state `UNVERIFIED` |
| Libvirt default gateway | Fedora `virbr0 192.168.122.1/24` | Default NAT network, `<forward mode='nat'>`, DHCP range `192.168.122.2–254` | `VERIFIED LIVE` 2026-12-25 |

### Address interpretation corrections

- Fedora's live management address is `192.168.200.56/24`, not the Foundation-recorded
  `172.16.62.231`; treat `172.16.62.231` as historical/unverified.
- `192.168.122.1` is the host-side libvirt bridge/NAT gateway address observed by
  guests on `virbr0`; it is not Fedora's management address and not a separate
  physical host.
- Guests on `192.168.122.0/24` route directly within the subnet and use
  `192.168.122.1` as default gateway.
- Optional physical-server onboarding remains preparation only (`UNVERIFIED`).

## 2. Routing and VM networking (live)

- Fedora `virsh -c qemu:///system` shows one libvirt network `default`: active,
  autostart yes, persistent yes; NAT forward; bridge `virbr0`; gateway
  `192.168.122.1/255.255.255.0`; DHCP `192.168.122.2–192.168.122.254`.
- Running libvirt domains: `Ubuntu-Server` (ID 9) on `vnet7`, `Kali` (ID 11) on
  `vnet9`, `ubuntu-desktop` (ID 12) on `vnet10`; each interface type `network`,
  source `default`, model `virtio`. Domain `fedora` is shut off. These map to
  `my-server`, Kali and `my-agent` respectively in the Foundation inventory.
- Bridge members observed: `vnet7`, `vnet9`, `vnet10`.
- The default `virsh` URI without `-c` is `qemu:///session` and showed no lab
  network/domains; lab inspection must use `qemu:///system`.
- No bridge mirror, VLAN, route, NAT or interface configuration was changed or is
  proposed by this document.

## 3. Required connectivity (live verified)

From Fedora to lab hosts (TCP/connect checks, 2026-12-25):

| Destination | Result | Purpose / interpretation |
|---|---|---|
| `192.168.122.178:22` | reachable | `my-server` SSH management |
| `192.168.122.178:443` | reachable | Wazuh Dashboard HTTPS (HTTP 302 observed locally and on interface) |
| `192.168.122.178:8080` | reachable | Tracecat UI/API via Caddy HTTP (`/` 200, `/api/health` 200, `/mcp` 502) — lab-only HTTP |
| `192.168.122.178:1514` | reachable | Wazuh Agent event ingestion; Agent `001` has established connection |
| `192.168.122.178:1515` | reachable | Wazuh Agent enrollment listener; lab-only |
| `192.168.122.178:55000` | unreachable | Wazuh API loopback-only (`127.0.0.1:55000`); preserves security binding |
| `192.168.122.178:9200` | unreachable | Wazuh Indexer REST loopback-only |
| `192.168.122.178:9300` | unreachable | Wazuh Indexer transport loopback-only |
| `192.168.122.208:22` | reachable | `my-agent` SSH; used for harmless failed-login event test |
| `192.168.122.112:22` | reachable | Kali SSH listener; authenticated read-only attempt denied |
| ICMP to `.178`, `.208`, `.112` | all reply (ping ok) | Basic IP reachability on lab subnet |
| Fedora → `192.168.122.1` contexts | local `virbr0` | Gateway/host-side address, not remote target |

On `my-server`, loopback-only listeners are `127.0.0.1:55000` (Wazuh API),
`127.0.0.1:9200` and `127.0.0.1:9300` (Wazuh Indexer). Public-on-lab listeners are
`0.0.0.0:443` (Dashboard), `0.0.0.0:8080` (Docker proxy/Caddy Tracecat), `0.0.0.0:1514`
and `0.0.0.0:1515` (Wazuh). On `my-agent`, selected listener is only `0.0.0.0:22`/
`[::]:22` SSH; Suricata captures on `enp1s0`; Zeek is not running (crashed).

## 4. Firewall and network boundaries (live)

- `my-server`: `ufw status` = **inactive**; `firewalld` inactive; `nft list ruleset`
  reports 136 lines (Docker/libvirt `nat`/`filter`/`raw` tables/chains, not a host
  input lockdown). Exposure is therefore determined by bind addresses and Docker
  published ports over the isolated lab subnet.
- `my-agent`: `ufw status` = **inactive**; `firewalld` inactive; `nft list ruleset`
  0 lines. Only SSH port 22 is listening among selected ports.
- `my-server:8080` exposes Tracecat over plain HTTP to the lab subnet; Wazuh Dashboard
  uses HTTPS on 443. Do not expose either to the public Internet. No firewall/port
  policy was changed to make tests pass.
- Do not flush nftables/iptables, change default policies, alter Docker-managed
  chains, or expose TCP/55000 to simplify integration. Integration API access must use
  loopback/SSH tunnel or an approved private path.
- Previous documented Foundation API loopback hardening is preserved and re-verified.

## 5. Packet visibility and limitations

- Foundation P06 documented Zeek and Suricata on `my-agent` `enp1s0`; live check
  confirms Suricata `8.0.9` active/enabled with fresh
  `/var/log/suricata/eve.json` (updated `2026-12-25 14:18 CET`). Zeek `9.0.2`
  `zeekctl status` = **crashed**, no process, logs stale since `2026-12-23 18:54 CET`;
  Foundation Project 06 owns Zeek and no restart/modification was performed.
- A sensor on `my-agent/enp1s0` only sees traffic traversing that observation point.
  Do **not** assume Fedora can capture all VM-to-VM unicast traffic over `virbr0`;
  libvirt bridge switching may hide guest-to-guest unicast from host-side captures.
- No bounded packet capture/known-flow capture proof was performed in this run;
  capture visibility and target-side capture point remain `UNVERIFIED` / NOT RUN.
  Any capture point must be proven with a harmless bounded flow, sanitized PCAP and
  SHA-256; do not change bridge/mirror configuration without separate approval.
- Known P06 limitations (order-sensitive correlation, duplicate trigger alerts, no
  PCAP evidence) remain Foundation-documented and not re-verified here.

## 6. Verification status

| Network item | Status |
|---|---|
| Live interfaces/addresses/routes on Fedora, `my-server`, `my-agent` | `VERIFIED LIVE` 2026-12-25 |
| Fedora libvirt bridge/tap/NAT layout | `VERIFIED LIVE` 2026-12-25 (`virbr0`, NAT, `vnet7/9/10`) |
| Fedora → `my-server`/`my-agent`/Kali reachability matrix | `VERIFIED LIVE` 2026-12-25 |
| Current host firewall state/listeners | `VERIFIED LIVE` 2026-12-25 (both VM host firewalls inactive; loopback API/Indexer intact) |
| Time synchronization | Fedora/`my-server`/`my-agent` `VERIFIED LIVE` (synchronized, NTP active); Kali `UNVERIFIED`; Fedora RTC local-time warning noted |
| Kali internal interfaces/routes | `UNVERIFIED` / `BLOCKED` (SSH auth denied) |
| Route baseline with traceroute/MTR/DNS from all vantage points | `PARTIAL` / NOT RUN beyond route/ping/TCP checks |
| Packet-capture visibility proof | `UNVERIFIED` / NOT RUN |
| Optional Tracecat/Temporal network publishing | Inventory/HTTP probes `VERIFIED LIVE`; full function `RUNNING — FUNCTIONALITY UNVERIFIED`; MCP `/mcp` 502 `FAILED` |

See [../docs/infrastructure-verification.md](../docs/infrastructure-verification.md)
and [../STATUS.md](../STATUS.md) for remaining gaps.
