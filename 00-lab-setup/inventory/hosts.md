# Lab Host Inventory — Project 00

**Last reconciled:** 2026-12-26 (live verification run
`P00-FINAL-20261226T093000Z`; sanitized evidence under
[evidence/runs/P00-FINAL-20261226T093000Z/](../evidence/runs/P00-FINAL-20261226T093000Z/))

**Live verification summary:** Fedora, `my-server`, `my-agent` and Kali were
verified live on 2026-12-26, including authenticated Kali internal inventory and a
bounded packet-visibility proof. The physical server was explicitly deferred per
operator instruction and is **not onboarded or verified**; no inventory values are
inferred for it.

## Verified live hosts

| Hostname | Address / interface | Role | Live OS / kernel | Resources / time | Status |
|---|---|---|---|---|---|
| `my-server` (`Ubuntu-Server` domain) | `192.168.122.178/24` on `enp1s0`; default via `192.168.122.1` | Wazuh Manager, Indexer (REST/transport loopback-only), Dashboard, Filebeat, API; separately optional independent Tracecat/Temporal Compose stack | Ubuntu 24.04.5 LTS, `6.8.0-155-generic` | 7.8 GiB RAM (≈5.5 GiB used), `/` 98G 40% used; NTP synchronized/active, RTC UTC | `VERIFIED LIVE`; Wazuh core `VERIFIED OPERATIONAL`; optional stack `RUNNING — FUNCTIONALITY UNVERIFIED` |
| `my-agent` (`ubuntu-desktop` domain) | `192.168.122.208/24` on `enp1s0`; default via `192.168.122.1` | Monitored endpoint; Wazuh Agent `001`; SSH journald input; Apache2 (`*:80`); CUPS loopback; Suricata on `enp1s0`; Zeek 9.0.2 managed by `zeek.service`; Auditd | Ubuntu 24.04.5 LTS, `7.0.0-44-generic` | 7.7 GiB RAM (≈1.4 GiB used), `/` 78G 19% used; NTP synchronized/active, RTC UTC | `VERIFIED LIVE`; Suricata `VERIFIED LIVE`; Zeek autostart/restart `VERIFIED OPERATIONAL` (Foundation P06-owned) |
| `kali` (`Kali` domain) | `192.168.122.112/24` on `eth0`; default via `192.168.122.1` | Authorized testing workstation / controlled test source | Kali GNU/Linux Rolling `2026.4`, `7.2.15+kali-amd64` | 3.8 GiB RAM (≈479 MiB used), `/dev/vda1` 47G 46% used; NTP synchronized/active; timezone America/New_York | `VERIFIED LIVE` 2026-12-26 |
| `fedora` (operator host) | Management `wlp194s0 192.168.200.56/24`, default via `192.168.200.1`; libvirt bridge `virbr0 192.168.122.1/24` | Operator workstation, Git and libvirt/KVM administration, evidence review | Fedora Linux 45 Workstation, `7.3.9-300.fc45.x86_64` | 16 vCPU, 61 GiB RAM (≈19 GiB used), `/` 259G 77% used, `/mnt/SOC-LAB` 469G 43% used; NTP synchronized/active; RTC local-time warning | `VERIFIED LIVE` 2026-12-26 |
| VM gateway / libvirt host address | `192.168.122.1` on Fedora `virbr0` | Default NAT gateway/host-side address observed by guests; not a separate physical server | Linux bridge/NAT on Fedora | n/a | `VERIFIED LIVE` 2026-12-26 |
| Physical server | Not onboarded | Intended primary SSH incident target in the new architecture | Not verified | Not verified | `DEFERRED / NOT VERIFIED` 2026-12-26 per operator instruction |

Hardware serials, MAC addresses, machine/boot IDs and filesystem/domain UUIDs were
redacted from retained evidence; the retained PCAP uses a sanitized Linux-cooked
link-layer copy with the link-layer address zeroed.

## Additional live service details

### `my-server`

- Wazuh Manager/Indexer/Dashboard `4.14.10-1`, Filebeat `7.10.2-2`; all held,
  active and enabled.
- After loading new alert-only rule `100100`: Indexer HTTPS `200`, cluster `green`,
  1 node, 149 active shards, 0 unassigned; Dashboard HTTPS `302`; Filebeat
  `test config` = `Config OK`, `test output` = OK (server `7.10.2`).
- Agent `001` `my-agent` Active, Wazuh `v4.14.10`; keepalive current.
- Listeners: `0.0.0.0:22,443,8080,1514,1515`; loopback `127.0.0.1:55000`,
  `127.0.0.1:9200`, `127.0.0.1:9300`; `containerd` loopback `35881`.
- Docker bridges `br-c3d6850b8e72` (`172.18.0.1/16`), `br-553ea9f1dfee`
  (`172.19.0.1/16`), `br-849533760e6a` (`172.20.0.1/16`), `br-a5c9126a82bc`
  (`172.21.0.1/16`) UP; `docker0 172.17.0.1/16` DOWN.
- UFW inactive, firewalld inactive, `nft` ruleset 136 lines (Docker tables).

### `my-agent`

- Wazuh Agent `4.14.10-1` held, active/enabled; connected
  `192.168.122.208 → 192.168.122.178:1514/TCP`; `wazuh-agentd`, `wazuh-execd`,
  `wazuh-logcollector`, `wazuh-syscheckd`, `wazuh-modulesd` running.
- Log inputs include journald (auth), Apache access/error, audit, Suricata EVE,
  Zeek logs, existing project fixtures, and new `/var/ossec/logs/network-health/network-health.jsonl`
  (`json`, only-future-events). No `/var/log/auth.log` localfile duplicate.
- SSH active/enabled: port 22, PAM yes, pubkey yes, password yes, root
  `without-password`, empty passwords no.
- Services: Suricata `8.0.9` active/enabled, PID `1228`, AF_PACKET capture on
   `enp1s0`, EVE `/var/log/suricata/eve.json` fresh `2026-12-26T09:48:55Z`;
   high-volume rule `86601`/SID `2200121` (`SURICATA Ethertype unknown`) observed.
   The earlier Zeek crash/no-unit condition was recovered in
   `P00-ZEEK-AUTOSTART-20261226T182339Z`: `zeek.service` is enabled and ZeekControl
   was `running` after Agent restart and guest reboot; Auditd
  `1:3.1.2-2.1ubuntu0.1` active/enabled; Apache2
  `2.4.58-1ubuntu8.21` active/enabled `*:80`; CUPS `2.4.7-1.2ubuntu7.17`
  active/enabled loopback `631`.
- Listeners: `0.0.0.0:22`, `[::]:22`, `*:80`, loopback `631`, local stub DNS
  `127.0.0.53/54:53`.
- Tools: `tcpdump 4.99.4`, `traceroute`, `mtr`, `ping`, `dig`, `nc` present;
  `tshark` absent. Firewall: UFW inactive, firewalld inactive, nft 0 lines,
  iptables `v1.8.10 (nf_tables)` policy ACCEPT.

### `kali`

- Tools: `traceroute`, `ping`, `dig`, `nc`, `tcpdump`, `sshpass` present; `mtr`
  absent.
- Network: `eth0 192.168.122.112/24`; default via `192.168.122.1`; direct route to
  `192.168.122.0/24`; `ip route get` to `.178`/`.208` selects `dev eth0 src
  192.168.122.112`.
- Timezone America/New_York (EST, `-0500`); `timedatectl` synchronized yes, NTP
  active, RTC not local.

## Recorded platform baseline (live-verified 2026-12-26)

| Component | Host | Version | Pin/state | Status |
|---|---|---|---|---|
| Wazuh Manager | `my-server` | `4.14.10-1` | hold confirmed | `VERIFIED LIVE` |
| Wazuh Indexer | `my-server` | `4.14.10-1` | hold confirmed | `VERIFIED LIVE` |
| Wazuh Dashboard | `my-server` | `4.14.10-1` | hold confirmed | `VERIFIED LIVE` |
| Filebeat | `my-server` | `7.10.2-2` | hold confirmed | `VERIFIED LIVE` |
| Wazuh Agent (`001`, `my-agent`) | `my-agent` | `4.14.10-1` | hold confirmed | `VERIFIED LIVE` |
| Suricata | `my-agent` (`enp1s0`) | `8.0.9` | package installed | `VERIFIED LIVE` |
| Zeek | `my-agent` (`enp1s0`) | `9.0.2` | `/opt/zeek/bin/zeek`; `zeek.service` / ZeekControl | `VERIFIED OPERATIONAL` (Agent restart + guest boot validated) |
| Auditd | `my-agent` | `1:3.1.2-2.1ubuntu0.1` | package installed | `VERIFIED LIVE` |
| Apache2 | `my-agent` | `2.4.58-1ubuntu8.21` | package installed | `VERIFIED LIVE` |
| CUPS | `my-agent` | `2.4.7-1.2ubuntu7.17` | package installed | `VERIFIED LIVE` |
| Optional Tracecat/Temporal stack | `my-server` | Tracecat `1.3.0`, Temporal `1.27.1` | Docker, 15 running | `RUNNING — FUNCTIONALITY UNVERIFIED`; not a Wazuh dependency |

Historical Wazuh `4.9.2` and Suricata `7.0.3` values in old Advanced files are
obsolete.

## Network topology facts (live-verified 2026-12-26)

- Fedora libvirt connection is `qemu:///system` (default `virsh` without `-c` is
  `qemu:///session` and does not show the lab domains):
  - Network `default`: active, persistent, autostart yes, `<forward mode='nat'>`,
    bridge `virbr0`, gateway `192.168.122.1/24`, DHCP `192.168.122.2–254`.
  - Running domains and NICs: `Kali` (ID 1, `vnet0`, network `default`, virtio) ↔
    `192.168.122.112`; `ubuntu-desktop` (ID 2, `vnet1`) ↔ `my-agent
    192.168.122.208`; `Ubuntu-Server` (ID 3, `vnet2`) ↔ `my-server
    192.168.122.178`. Domain `fedora` is shut off.
  - Bridge members `vnet0`, `vnet1`, `vnet2` observed. These names differ from the
    2026-12-25 run (`vnet7/9/10`); treat them as dynamic.
- Fedora routes to `.178/.208/.112` via `virbr0 src 192.168.122.1`; guests route
  `192.168.122.0/24` directly and default via `192.168.122.1`.
- DNS behavior differs by vantage point:
  - Kali (`nameserver 192.168.122.1`): `dig` returns `NOERROR` with `my-server` →
    `192.168.122.178`, `my-agent` → `192.168.122.208`; `getent hosts` resolves both.
  - Fedora (upstream resolver `192.168.200.1`): `my-server.` and `example.invalid.`
    return `NXDOMAIN`; no lab hostname resolution.
  - `my-server` and `my-agent` (systemd-resolved stub `127.0.0.53`): `dig` for
    `my-server`/`my-agent` returns `SERVFAIL`; local `getent` returns loopback
    hostname only.
  - No resolver/hosts/DHCP changes were made.

## Reachability and capture baseline

- **Route/ping/traceroute/MTR:** Fedora reaches `.178/.208/.112` in 1 hop, 0% loss;
  `my-agent` reaches `.178/.112` in 1 hop, 0% loss; `my-server` ping/MTR reaches
  `.208/.112` in 1 hop, 0% loss (`traceroute` absent); Kali ping/traceroute reaches
  `.178/.208` in 1 hop, 0% loss (`mtr` absent).
- **TCP from Fedora:** `.178:22,443,8080,1514,1515` reachable;
  `.178:55000,9200,9300` unreachable; `.208:22` reachable; `.112:22` reachable.
- **TCP from Kali:** `.178:1514,1515,443` reachable; `.208:22,80` reachable (final
  verification confirmed `.208:22` and `.178:1514` open).
- **Packet capture proof:** `my-agent` captured Kali → `my-agent:22` on
  2026-12-26T09:40:38Z (`7` packets, `0` drops, Linux cooked v1);
  `packet-visibility-my-agent.pcap` is sanitized and hashed
  `380a2284093aa6136ec5d9fe22e5ea49936955cd6534df85d6546f26c079cdbd`.
  See [architecture/network-architecture.md](../architecture/network-architecture.md).

## Historical address corrections and deferrals

- Fedora's management address is `192.168.200.56/24`; old Foundation observation
  `172.16.62.231` is historical/unverified.
- `192.168.122.1` is the libvirt NAT gateway/host-side address, not Fedora's
  management IP and not a physical server.
- The physical server remains `DEFERRED / NOT VERIFIED` per operator instruction on
  2026-12-26. No hardware/OS/network/agent values are recorded for it.
- Project 01 documentation currently names `my-agent` as the target; the intended
  new architecture names the physical server. That discrepancy is documented in
  Project 00 only; Project 01 was not edited.

## Evidence mapping

| Area | Evidence (under `evidence/runs/P00-FINAL-20261226T093000Z/`) |
|---|---|
| Fedora identity/network/libvirt | `fedora/host-network-libvirt.txt`, `fedora/route-dns-connectivity.txt`, `fedora/final-verification.txt` |
| `my-server` host/Wazuh/API/health | `my-server/host-network-time.txt`, `wazuh-services.txt`, `package-versions.txt`, `route-dns-connectivity.txt`, `post-change-health.txt`, `final-verification.txt` |
| `my-agent` host/Wazuh/sensors/services | `my-agent/host-network-time.txt`, `services-wazuh.txt`, `wazuh-config-ssh-policy.txt`, `additional-services.txt`, `tool-firewall-inventory.txt`, `sensors-logs-firewall.txt`, `route-dns-connectivity.txt`, `final-verification.txt` |
| Supplemental Zeek/Suricata recheck (historical read-only) | `evidence/runs/P00-SENSORS-20261226T094855Z/my-agent/zeek-suricata.txt`, `zeek-diagnostics.txt`, `zeek-crash-cause-and-suricata-detail.txt`, `suricata-rate-detail.txt`; `my-server/sensor-alert-check.txt`, `sensor-alert-rate-detail.txt` |
| Zeek Agent lifecycle validation | `evidence/runs/P00-ZEEK-AUTOSTART-20261226T182339Z/README.md`, `operator-console-extracts.md`, `SHA256SUMS` |
| Kali identity/network/routes | `kali/host-network-time.txt`, `kali/route-dns-connectivity.txt`, `kali/final-verification.txt` |
| Physical-server deferral | `physical-server/not-verified.txt` |
| Network-health / PCAP / failure paths / backup-restore / AR review | `validation/` |

Use [../docs/infrastructure-verification.md](../docs/infrastructure-verification.md)
for procedures and [../STATUS.md](../STATUS.md) for current gaps.
