# Lab Host Inventory — Project 00

**Last reconciled:** 2026-12-25 (live read-only verification run
`P00-AGENT001-20261225T130454Z`, evidence under
[evidence/runs/P00-AGENT001-20261225T130454Z/](../evidence/runs/P00-AGENT001-20261225T130454Z/))

**Live verification summary:** Fedora host/libvirt topology, `my-server` and
`my-agent` were verified live read-only on 2026-12-25. Kali
(`192.168.122.112`) was reachable on ICMP and TCP/22 from Fedora, but the
authenticated read-only SSH inventory attempt was denied, so Kali internal
OS/interface/route/time state remains `UNVERIFIED`/`BLOCKED`.

## Verified live hosts

| Hostname | Address | Role | Live OS / kernel | Status | Evidence |
|---|---|---|---|---|---|
| `my-server` | `192.168.122.178/24` on `enp1s0` | Wazuh Manager, Indexer, Dashboard, Filebeat (all-in-one). Separately hosts optional independent Tracecat/Temporal Docker Compose stack (`/opt/tracecat/docker-compose.yml`). | Ubuntu 24.04.5 LTS, `6.8.0-155-generic`; 4 vCPU, 7.8 GiB RAM (~4.8 GiB used), 98G disk 42% used; NTP synchronized/active | `VERIFIED LIVE` 2026-12-25 (Wazuh core `VERIFIED OPERATIONAL` for event delivery; optional stack `RUNNING — FUNCTIONALITY UNVERIFIED`) | `my-server/host-state.txt`, `my-server/wazuh-health.txt`, `my-server/docker-inventory.txt`, `my-server/docker-networks-volumes-health.txt` |
| `my-agent` | `192.168.122.208/24` on `enp1s0` | Monitored endpoint; Wazuh Agent `001`; Foundation P06 Suricata on `enp1s0`; Zeek `9.0.2` installed/standalone (crashed). | Ubuntu 24.04.5 LTS, `7.0.0-44-generic`; NTP synchronized/active | `VERIFIED LIVE` 2026-12-25 (Agent `001`/Suricata); Zeek `FAILED` (crashed, logs stale) | `my-agent/agent-after.txt`, `my-agent/zeek-and-sensors.txt`, `my-agent/adv01-readiness.txt` |
| `fedora` (operator host) | Management `wlp194s0 192.168.200.56/24`; libvirt bridge `virbr0 192.168.122.1/24` | Operator workstation, Git administration, libvirt/KVM host; not a guest target | Fedora Linux 45 (Workstation Edition), `7.3.9-300.fc45.x86_64`; 16 vCPU, 61 GiB RAM (~19 GiB used), root disk 259G 77% used, `/mnt/SOC-LAB` 469G 43% used; NTP synchronized/active (RTC local-time warning) | `VERIFIED LIVE` 2026-12-25 | `metadata/fedora-libvirt-time.txt`, `metadata/host-baseline.md` |
| `kali` | `192.168.122.112` | Authorized testing workstation / controlled test source | Foundation docs: Kali Linux (`DOCUMENTED FOUNDATION BASELINE`); live internal OS/kernel not verified | ICMP and TCP/22 `VERIFIED LIVE` from Fedora; authenticated inventory `BLOCKED`/`UNVERIFIED` 2026-12-25 | `validation/kali-readonly-check.txt` |
| VM gateway / selected trusted source | `192.168.122.1` on Fedora `virbr0` | Host-side libvirt default NAT network gateway; used as source observed by guests; not a separate physical server | Linux bridge/NAT on Fedora | `VERIFIED LIVE` 2026-12-25 | `metadata/fedora-libvirt-time.txt`, `my-agent/agent-after.txt` |

## Address interpretation rules

- Fedora's **management/workstation address changed** from the Foundation-recorded
  observation `172.16.62.231` to live `192.168.200.56/24` on `wlp194s0`. Default
  route is via `192.168.200.1`. Do not use the old `172.16.62.231` value as current.
- `192.168.122.1` is Fedora's `virbr0` host address and libvirt NAT gateway observed
  inside guests; it is **not** Fedora's management address and not a separate
  physical server.
- `ip route get 192.168.122.178`, `.208` and `.112` on Fedora select `dev virbr0
  src 192.168.122.1`. Guests route `192.168.122.0/24` directly and default via
  `192.168.122.1` on their respective interfaces.
- Previous Advanced-doc address `192.168.122.1` for Fedora was the VM-side gateway
  confusion; preserved here as a historical correction.
- Old Advanced notes listed additional `172.17.0.1`, `172.18.0.1`, `172.19.0.1`,
  `172.20.0.1`, `172.21.0.1` on `my-server`. Live check confirms `my-server` has
  Docker bridge addresses `172.18.0.1/16`, `172.19.0.1/16`, `172.20.0.1/16`,
  `172.21.0.1/16` (`br-c3d6850b8e72`, `br-553ea9f1dfee`, `br-849533760e6a`,
  `br-a5c9126a82bc`) and `docker0 172.17.0.1/16` DOWN.
- No additional physical server or endpoint is in the shared inventory. The
  physical-server onboarding checklist remains preparation only (`UNVERIFIED`).

## Recorded platform baseline (live-verified 2026-12-25)

| Component | Host | Version | Pin state | Status |
|---|---|---|---|---|
| Wazuh Manager | `my-server` | `4.14.10-1` | hold confirmed | `VERIFIED LIVE` |
| Wazuh Indexer | `my-server` | `4.14.10-1` | hold confirmed | `VERIFIED LIVE` |
| Wazuh Dashboard | `my-server` | `4.14.10-1` | hold confirmed | `VERIFIED LIVE` |
| Filebeat | `my-server` | `7.10.2-2` | hold confirmed | `VERIFIED LIVE` |
| Wazuh Agent (`001`, `my-agent`) | `my-agent` | `4.14.10-1` | hold confirmed | `VERIFIED LIVE` |
| Suricata | `my-agent` (`enp1s0`) | `8.0.9` | package installed | `VERIFIED LIVE` (active/enabled; EVE fresh) |
| Zeek | `my-agent` (`enp1s0`) | `9.0.2` | `/opt/zeek/bin/zeek` | `FAILED` (crashed; logs stale since 2026-12-23 18:54 CET; Foundation P06-owned) |
| Auditd | `my-agent` | `1:3.1.2-2.1ubuntu0.1` | package installed | `VERIFIED LIVE` (active/enabled) |
| Optional Tracecat/Temporal stack | `my-server` | Tracecat `1.3.0`, Temporal `1.27.1` (Compose `/opt/tracecat/docker-compose.yml`) | Docker containers | `RUNNING — FUNCTIONALITY UNVERIFIED` (core health verified; MCP failed; LiteLLM high CPU; optional, not a Wazuh dependency) |

Historical Wazuh `4.9.2` and Suricata `7.0.3` values in old Advanced files are
obsolete and must not be used as the baseline.

## Network topology facts (live-verified)

- Fedora libvirt connection **`qemu:///system`** (default `virsh` URI without `-c`
  was `qemu:///session`; use `-c qemu:///system` for the lab):
  - Network `default`: state `active`, autostart `yes`, persistent `yes`;
    `<forward mode='nat'>`, `<bridge name='virbr0'>`, gateway `192.168.122.1/24`,
    DHCP range `192.168.122.2–192.168.122.254`.
  - Running domains and NICs: `Ubuntu-Server` (ID 9, `vnet7`, `network default`,
    `virtio`) ↔ `my-server 192.168.122.178`; `Kali` (ID 11, `vnet9`) ↔
    `192.168.122.112`; `ubuntu-desktop` (ID 12, `vnet10`) ↔
    `my-agent 192.168.122.208`. Domain `fedora` is shut off (not an active guest).
  - Bridge members `vnet7`, `vnet9`, `vnet10` present.
- `my-server`: `enp1s0 192.168.122.178/24`, default via `192.168.122.1`; Docker
  bridges `172.18–172.21.0.1/16`; many `veth*` pairs; loopback only `55000/9200/9300`.
- `my-agent`: `enp1s0 192.168.122.208/24`, default via `192.168.122.1`; only TCP/22
  listening among selected ports.
- Kali: live route/internal state not captured (SSH auth denied).

## Verification metadata

| Field | Live result (2026-12-25 run) |
|---|---|
| Hostname/OS/kernel snapshot | `my-server` and `my-agent` Ubuntu 24.04.5; Fedora 45; Kali unverified |
| Interface/address inventory | Verified for Fedora/`my-server`/`my-agent`; Kali unverified |
| Route/default gateway | Verified via `ip route`/`ip route get`; my-server/agent default via `192.168.122.1`; Fedora default via `192.168.200.1` |
| Time synchronization | Fedora/`my-server`/`my-agent`: synchronized yes, NTP active; Fedora RTC local-time warning; Kali unverified |
| Wazuh versions/service states | Verified live active/enabled and held (see above) |
| Firewall/exposure | Verified live listeners/firewall status; Fedora → my-server/my-agent/Kali port matrix captured |
| Packet-capture visibility | `UNVERIFIED` / NOT RUN |
| Optional Tracecat/Temporal containers | Present/running with health details and limitations; see `my-server/` evidence |
| Evidence integrity | `SHA256SUMS` verified |

Use [../docs/infrastructure-verification.md](../docs/infrastructure-verification.md)
for the read-only verification runbook and [../STATUS.md](../STATUS.md) for gaps.
