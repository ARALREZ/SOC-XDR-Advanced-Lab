# Project 00 — Network Architecture

**Reconciled:** 2026-12-26 (live verification run `P00-FINAL-20261226T093000Z`;
sanitized evidence under
[../evidence/runs/P00-FINAL-20261226T093000Z/](../evidence/runs/P00-FINAL-20261226T093000Z/))

**Basis:** live checks on Fedora, `my-server`, `my-agent` and Kali, plus preserved
Foundation records. No network, firewall, DNS, Caddy or route configuration was
changed in this run.

## 1. Live-verified addressing and interfaces

| Host | Live address/interface | Route | Status |
|---|---|---|---|
| Fedora operator host | `wlp194s0 192.168.200.56/24`; `virbr0 192.168.122.1/24`; `enp195s0` DOWN; `docker0`/`br-699208df5812` DOWN | default via `192.168.200.1` on `wlp194s0`; `192.168.122.0/24` dev `virbr0`; `ip route get` to `.178/.208/.112` selects `dev virbr0 src 192.168.122.1` | `VERIFIED LIVE` 2026-12-26 |
| `my-server` | `enp1s0 192.168.122.178/24`; Docker bridges `172.18–172.21.0.1/16` UP; `docker0 172.17.0.1/16` DOWN | default via `192.168.122.1` dev `enp1s0` | `VERIFIED LIVE` 2026-12-26 |
| `my-agent` | `enp1s0 192.168.122.208/24` | default via `192.168.122.1`; `192.168.122.0/24` direct dev `enp1s0` | `VERIFIED LIVE` 2026-12-26 |
| `kali` | `eth0 192.168.122.112/24` | default via `192.168.122.1`; `192.168.122.0/24` direct dev `eth0`; `ip route get` to `.178/.208` selects `dev eth0 src 192.168.122.112` | `VERIFIED LIVE` 2026-12-26 |
| Libvirt default gateway | Fedora `virbr0 192.168.122.1/24` | NAT forward, DHCP `192.168.122.2–254`, persistent/autostart | `VERIFIED LIVE` 2026-12-26 |

### Address interpretation corrections

- Fedora's live management address is `192.168.200.56/24`, not the Foundation-recorded
  `172.16.62.231`; treat `172.16.62.231` as historical/unverified.
- `192.168.122.1` is the host-side libvirt bridge/NAT gateway address observed by
  guests on `virbr0`; it is not Fedora's management address and not a separate
  physical host.
- Guests on `192.168.122.0/24` route directly within the subnet and use
  `192.168.122.1` as default gateway.
- The physical server is not onboarded or verified. Its intended placement and
  approval gates are described in
  [../docs/physical-server/PHYSICAL-SERVER-ONBOARDING.md](../docs/physical-server/PHYSICAL-SERVER-ONBOARDING.md).

## 2. Routing and VM networking (live)

- Fedora `virsh -c qemu:///system` shows one libvirt network `default`: active,
  autostart yes, persistent yes; NAT forward; bridge `virbr0`; gateway
  `192.168.122.1/255.255.255.0`; DHCP `192.168.122.2–192.168.122.254`.
- Running libvirt domains: `Kali` (ID 1) on `vnet0`, `ubuntu-desktop` (ID 2) on
  `vnet1`, `Ubuntu-Server` (ID 3) on `vnet2`; each interface type `network`,
  source `default`, model `virtio`. Domain `fedora` is shut off. These map to Kali
  `192.168.122.112`, `my-agent` `192.168.122.208` and `my-server` `192.168.122.178`.
  The `vnet` names changed from `vnet7/9/10` on 2026-12-25 and are dynamic.
- Bridge members observed: `vnet0`, `vnet1`, `vnet2`.
- The default `virsh` URI without `-c` is `qemu:///session` and does not show the lab
  network/domains; lab inspection must use `qemu:///system`.
- No bridge mirror, VLAN, route, NAT or interface configuration was changed or is
  proposed by this document.

## 3. Required connectivity and route baseline (live verified)

From Fedora to lab hosts (2026-12-26):

| Destination | Result | Purpose / interpretation |
|---|---|---|
| `192.168.122.178:22` | reachable | `my-server` SSH management |
| `192.168.122.178:443` | reachable | Wazuh Dashboard HTTPS (HTTP 302 observed locally) |
| `192.168.122.178:8080` | reachable | Tracecat UI/API via Caddy HTTP (prior run; lab-only HTTP) |
| `192.168.122.178:1514` | reachable | Wazuh Agent event ingestion; Agent `001` connected |
| `192.168.122.178:1515` | reachable | Wazuh Agent enrollment listener; lab-only |
| `192.168.122.178:55000` | unreachable | Wazuh API loopback-only (`127.0.0.1:55000`) |
| `192.168.122.178:9200` | unreachable | Wazuh Indexer REST loopback-only |
| `192.168.122.178:9300` | unreachable | Wazuh Indexer transport loopback-only |
| `192.168.122.208:22` | reachable | `my-agent` SSH |
| `192.168.122.112:22` | reachable | Kali SSH |
| ICMP to `.178`, `.208`, `.112` | all reply | Basic IP reachability on lab subnet |

`ip route get` to `.178/.208/.112` on Fedora selects `dev virbr0 src 192.168.122.1`.
Guests route directly on `192.168.122.0/24` and default via `192.168.122.1`.

### Multi-vantage route/DNS baseline (P00-AC-03)

- **Route/latency:** Fedora ping/traceroute/MTR reaches `.178`, `.208`, `.112` in
  1 hop, 0% loss. `my-agent` ping/traceroute/MTR reaches `.178` and `.112` in 1 hop,
  0% loss. `my-server` ping/MTR reaches `.208` and `.112` in 1 hop, 0% loss
  (`traceroute` is absent on `my-server`). Kali ping/traceroute reaches `.178` and
  `.208` in 1 hop, 0% loss (`mtr` is absent on Kali).
- **DNS:** Kali (`nameserver 192.168.122.1`) resolves `my-server` → `.178` and
  `my-agent` → `.208` with `NOERROR`. Fedora's resolver (upstream `192.168.200.1`)
  returns `NXDOMAIN` for lab names. `my-server` and `my-agent` (systemd-resolved stub
  `127.0.0.53`) return `SERVFAIL` for those names via `dig`. No resolver, hosts or
  DHCP configuration was changed. Evidence: `*/route-dns-connectivity.txt`.

On `my-server`, loopback-only listeners are `127.0.0.1:55000` (Wazuh API),
`127.0.0.1:9200` and `127.0.0.1:9300` (Wazuh Indexer). Public-on-lab listeners are
`0.0.0.0:443` (Dashboard), `0.0.0.0:8080` (Docker proxy/Caddy Tracecat),
`0.0.0.0:1514` and `0.0.0.0:1515` (Wazuh), plus SSH `22`.
On `my-agent`, listeners are SSH `0.0.0.0:22`/`[::]:22`, Apache `*:80`, CUPS
loopback `127.0.0.1:631`/`[::1]:631`, and local DNS stub `127.0.0.53/54:53`.
Suricata captures on `enp1s0`; Zeek is not running (crashed).

## 4. Firewall and network boundaries (live)

- `my-server`: `ufw status` = **inactive**; `firewalld` inactive; `nft list ruleset`
  reports 136 lines (Docker/libvirt `nat`/`filter`/`raw` tables/chains, not a host
  input lockdown). Exposure is determined by bind addresses and Docker published
  ports over the isolated lab subnet.
- `my-agent`: `ufw status` = **inactive**; `firewalld` inactive; `nft list ruleset`
  0 lines; `iptables -V` = `v1.8.10 (nf_tables)` with default ACCEPT. Apache2 is
  active/enabled on `*:80` and CUPS on loopback `631`; prior documentation that only
  TCP/22 listened was inaccurate and is corrected here.
- `my-server:8080` exposes Tracecat over plain HTTP to the lab subnet; Wazuh Dashboard
  uses HTTPS on 443. Do not expose either to the public Internet. No firewall/port
  policy was changed to make tests pass.
- Do not flush nftables/iptables, change default policies, alter Docker-managed
  chains, or expose TCP/55000. API access must use loopback/SSH tunnel or an approved
  private path.
- Active Response rule `100005` (`firewall-drop`, local, timeout 600) would invoke
  `iptables` on the triggering Agent. It was reviewed read-only and **not executed**.

## 5. Packet visibility and limitations

- Suricata `8.0.9` is active/enabled on `my-agent` with fresh
  `/var/log/suricata/eve.json` (`2026-12-26 10:38:39 CET`). Zeek `9.0.2`
  `zeekctl status` = **crashed**, no process, logs stale since `2026-12-23 18:54 CET`;
  Foundation Project 06 owns Zeek and no restart/modification was performed.
- **Bounded capture proof (P00-AC-04, 2026-12-26T09:40:36Z–09:40:39Z):** a 10-second
  tcpdump on `my-agent` (`-i any -y LINUX_SLL`, filter
  `host 192.168.122.112 and host 192.168.122.208 and tcp port 22`) captured one
  harmless Kali → `my-agent:22` TCP connect (`nc -vz`) in **7 packets, 0 drops**.
  SYN, SYN-ACK, ACK, FIN, SSH banner (`SSH-2.0-OpenSSH_9.6p1 Ubuntu`) and RST were
  visible. The retained PCAP
  `validation/packet-visibility-my-agent.pcap` uses link-type 113 (Linux cooked v1);
  its SLL source link-layer address was zeroed before retention. SHA-256:
  `380a2284093aa6136ec5d9fe22e5ea49936955cd6534df85d6546f26c079cdbd`.
- A sensor on `my-agent/enp1s0` sees traffic traversing that host. Do **not** assume
  Fedora can capture all VM-to-VM unicast traffic over `virbr0`; libvirt bridge
  switching may hide guest-to-guest unicast from host-side captures.
- No bridge mirror or promiscuous-mode change was made. Any future capture point must
  be proven again with a bounded flow, sanitized PCAP and SHA-256.
- Known P06 limitations (order-sensitive correlation, duplicate trigger alerts, no
  PCAP evidence) remain Foundation-documented and are not re-verified here.

## 6. Verification status

| Network item | Status |
|---|---|
| Live interfaces/addresses/routes on Fedora, `my-server`, `my-agent`, Kali | `VERIFIED LIVE` 2026-12-26 |
| Fedora libvirt bridge/tap/NAT layout | `VERIFIED LIVE` 2026-12-26 (`virbr0`, NAT, dynamic `vnet0/1/2`) |
| Fedora/VM reachability matrix | `VERIFIED LIVE` 2026-12-26 |
| Current host firewall state/listeners | `VERIFIED LIVE` 2026-12-26 (both VM host firewalls inactive; loopback API/Indexer intact; `my-agent` Apache `:80`, CUPS loopback) |
| Time synchronization | All four hosts `VERIFIED LIVE` (synchronized, NTP active); Fedora RTC local-time warning noted |
| Route baseline with ping/traceroute/MTR/DNS | `PASS` 2026-12-26 from all four vantage points; tool absences recorded; DNS differences documented |
| Packet-capture visibility proof | `PASS` 2026-12-26 (7-packet sanitized Linux cooked PCAP, hash recorded) |
| Physical-server network placement | `DEFERRED / NOT VERIFIED` |
| Optional Tracecat/Temporal network publishing | Inventory/probes `VERIFIED LIVE`; full function `RUNNING — FUNCTIONALITY UNVERIFIED`; MCP `/mcp` 502 `FAILED` |

See [../docs/infrastructure-verification.md](../docs/infrastructure-verification.md)
and [../STATUS.md](../STATUS.md) for remaining gaps.
