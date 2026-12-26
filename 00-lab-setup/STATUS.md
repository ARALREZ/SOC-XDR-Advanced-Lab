# Project 00 — Advanced Infrastructure Status

**Status date:** 2026-12-26 (baseline `P00-FINAL-20261226T093000Z`; supplemental Zeek lifecycle run `P00-ZEEK-AUTOSTART-20261226T182339Z`)

**Overall Advanced Project 00 status:** **PARTIAL — NOT COMPLETE**
(virtual-lab mandatory acceptance criteria verified; physical-server onboarding
deferred per operator instruction)

**Progress (validated, not aspirational):**
- P00-01..P00-18 checklist: **15/18 PASS = 83.3%** strict; **88.9%** weighted
  (`PASS=1`, `PARTIAL=0.5`; 2 partial, 1 optional `NOT RUN`).
- Mandatory plan acceptance criteria (`P00-AC-01..05`, `07`, `08`, `10..12`):
  **10/10 PASS = 100%**.
- All 12 plan criteria including optional `P00-AC-06` / `P00-AC-09`:
  **10/12 PASS = 83.3%** (2 optional `NOT RUN`).
- Core Wazuh Foundation checklist subset (`P00-02..06`, `P00-12`): **6/6 PASS**.
- Physical-server onboarding gate: **DEFERRED / NOT VERIFIED** — blocks overall
  Project 00 `COMPLETE`.

**Latest evidence and acceptance results:**
- [Evidence register](evidence/runs/P00-FINAL-20261226T093000Z/README.md)
- [Acceptance results](evidence/runs/P00-FINAL-20261226T093000Z/validation/acceptance-results.md)
- [SHA256SUMS](evidence/runs/P00-FINAL-20261226T093000Z/SHA256SUMS)
- Historical supplemental sensor recheck: [evidence/runs/P00-SENSORS-20261226T094855Z/README.md](evidence/runs/P00-SENSORS-20261226T094855Z/README.md)
  and [SHA256SUMS](evidence/runs/P00-SENSORS-20261226T094855Z/SHA256SUMS)
- Latest Zeek lifecycle validation: [evidence/runs/P00-ZEEK-AUTOSTART-20261226T182339Z/README.md](evidence/runs/P00-ZEEK-AUTOSTART-20261226T182339Z/README.md)
  and [SHA256SUMS](evidence/runs/P00-ZEEK-AUTOSTART-20261226T182339Z/SHA256SUMS)
- Prior baseline evidence retained at
  [evidence/runs/P00-AGENT001-20261225T130454Z](evidence/runs/P00-AGENT001-20261225T130454Z/).

## Status labels used in Project 00

| Label | Meaning |
|---|---|
| `VERIFIED LIVE` | Directly observed on the named host during the named run. |
| `VERIFIED OPERATIONAL` | Live functional check passed end-to-end (for example real event delivery). |
| `DOCUMENTED FOUNDATION BASELINE` | Supported by a dated Foundation repository record; not rechecked live in this run. |
| `RUNNING — FUNCTIONALITY UNVERIFIED` | Service/container runs and basic health is observed, but full intended function is not proven. |
| `UNVERIFIED` | No reliable live evidence for the current state. |
| `PLANNED` | Intended extension; not implemented or not accepted. |
| `DEFERRED` | Explicitly postponed by the operator; not verified and still a closeout gate. |
| `FAILED` | Observed non-operational/failed component. |

## 2026-12-26 live verification summary

### Virtual-lab baseline — verified

- **Fedora operator host:** Fedora Linux 45, kernel `7.3.9-300.fc45.x86_64`;
  `wlp194s0 192.168.200.56/24`, default via `192.168.200.1`; `virbr0
  192.168.122.1/24`; libvirt `qemu:///system` default NAT network active/autostart;
  running domains `Kali` (`vnet0`), `ubuntu-desktop` (`vnet1`), `Ubuntu-Server`
  (`vnet2`), `fedora` shut off. `vnet` numbers changed since 2026-12-25 and are
  dynamic. NTP synchronized/active; RTC local-time warning remains.
- **Kali:** authenticated internal inventory succeeded. Kali GNU/Linux Rolling
  `2026.4`, kernel `7.2.15+kali-amd64`, `eth0 192.168.122.112/24`, default via
  `192.168.122.1`; NTP synchronized/active; timezone America/New_York. Tools:
  `traceroute`, `ping`, `dig`, `nc`, `tcpdump`, `sshpass` present; `mtr` absent.
  Resolves `my-server` → `192.168.122.178` and `my-agent` → `192.168.122.208`
  through libvirt DNS `192.168.122.1`.
- **`my-server`:** Ubuntu 24.04.5 LTS, kernel `6.8.0-155-generic`, 7.8 GiB RAM
  (≈5.5 GiB used), `/` 98G 40% used; `enp1s0 192.168.122.178/24`, default via
  `192.168.122.1`; Docker bridges `172.18–172.21.0.1/16` UP, `docker0` DOWN;
  NTP synchronized/active, RTC UTC.
- **`my-agent`:** Ubuntu 24.04.5 LTS, kernel `7.0.0-44-generic`, 7.7 GiB RAM
  (≈1.4 GiB used), `/` 78G 19% used; `enp1s0 192.168.122.208/24`, default via
  `192.168.122.1`; NTP synchronized/active, RTC UTC. Additional live services
  observed: `apache2 2.4.58-1ubuntu8.21` active/enabled on `*:80` and CUPS active
  on loopback `631`. Host firewall `ufw` inactive, `firewalld` inactive, `nft` 0
  lines, iptables `v1.8.10 (nf_tables)` default ACCEPT.
- **Route/DNS baseline:** Fedora, `my-server`, `my-agent` and Kali all reach selected
  adjacent hosts in one hop with 0% loss via ping/traceroute/MTR where installed.
  `traceroute` is absent on `my-server`; `mtr` is absent on Kali. DNS differs by
  vantage point: Fedora upstream resolver returns `NXDOMAIN`; Ubuntu guests return
  `SERVFAIL` via local stub; Kali resolves libvirt lease names. No network/DNS
  configuration was changed.
- **Packet-capture visibility (P00-AC-04):** bounded capture on `my-agent` during one
  harmless Kali → `my-agent:22` TCP connect (`2026-12-26T09:40:38Z`) captured 7
  packets with 0 drops in Linux cooked v1 format; SYN/SYN-ACK/ACK/FIN/SSH banner/RST
  observed. Retained PCAP is sanitized (SLL hardware address zeroed) and hashed;
  no Ethernet MAC addresses retained.

### Wazuh foundation and network-health — verified operational

- **Services/versions/holds:** Wazuh Manager, Indexer, Dashboard `4.14.10-1`;
  Filebeat `7.10.2-2`; Wazuh Agent `4.14.10-1`; all held and active/enabled.
  Indexer HTTPS `200`, cluster `green`, 1 node, 149 active shards, 0 unassigned;
  Dashboard HTTPS `302`; Filebeat `test config`/`test output` OK.
- **API and security:** API loopback-only `127.0.0.1:55000`; unauthenticated `401`;
  remote TCP/55000 unreachable from Fedora; Indexer `9200/9300` loopback-only.
- **Agent `001`:** `my-agent` Active, connected `192.168.122.208 → 192.168.122.178:1514`;
  `wazuh-agent` active/enabled, all daemons running.
- **Sensors (supplemental read-only recheck `P00-SENSORS-20261226T094855Z`):**
  - Suricata `8.0.9` active/enabled, PID `1228`, `AF_PACKET` capture on `enp1s0`
    (`p_raw` sockets); EVE `/var/log/suricata/eve.json` fresh
    (`2026-12-26T09:48:55Z`) with alert/flow/ssh/dns/http/tls/stats records; Wazuh
    ingests it via rule `86601`. Observed high-volume signature SID `2200121`
    (`SURICATA Ethertype unknown`, no src/dest IPs): 716 of 739 alerts in the
    sampled ~24-minute window and 816 Manager alerts in the last 60 minutes at
    check time; no rule/config change made.
  - **Historical Zeek state at the 09:48 UTC sensor recheck:** Zeek `9.0.2`
    was crashed with stale logs and no systemd unit. This was subsequently
    remediated in the separate lifecycle run
    `P00-ZEEK-AUTOSTART-20261226T182339Z`; the old state is retained here as
    a dated observation, not the current status.
  - **Current Zeek state:** `zeek.service` is enabled and starts ZeekControl
    before `wazuh-agent.service`; `zeekctl status` reports `running` after both
    an Agent restart and guest reboot. Current boot PID was `1404`; `conn.log`,
    `dns.log` and `ssh.log` exist under `/opt/zeek/logs/current/`. The Agent
    localfile configuration includes `conn.log`, `http.log`, `dns.log`, `ssh.log`
    and `ssl.log`. Agent `001` is connected and `msg_buffer=0`.
  - The Zeek startup/restart acceptance checks now **PASS**. This only clears
    the former Zeek-crashed readiness blocker; ADV-01 itself remains unstarted
    and requires its separate target/firewall/Active Response acceptance.
- **SSH telemetry:** journald input present; no `/var/log/auth.log` duplicate
  localfile (`auth_log_localfile_entries=0`); Apache access/error inputs present.
- **New network-health telemetry (P00-AC-08):** versioned schema `1.0`, collector
  `/usr/local/bin/p00-network-health-collector.py` on `my-agent`, additive Agent
  localfile for `/var/ossec/logs/network-health/network-health.jsonl`, alert-only
  Manager rule `100100` in `06_advanced_network_health_rules.xml` (no Active
  Response mapping).
  - Test `P00-NH-20261226T093700Z`, source `my-agent`, destination
    `192.168.122.178`: event `2026-12-26T09:36:50Z`, JSONL hash
    `4393f16a…a66c6939` (full hash in evidence).
  - Manager alert `2026-12-26T09:36:50.493+0000`, rule `100100`, level `5`, ID
    `1798277810.553080`, agent `001`.
  - Indexer exact `match_phrase` query returned **1** hit in
    `wazuh-alerts-4.x-2026.12.26` (`_id D1a1saIBxLFp34Yo089P`), no duplicate
    network-health alert. JSON Schema validation: 0 errors, 15 required fields,
    0 extra fields.
- **Failure-path handling (P00-AC-07):** API rejected invalid credentials `401`,
  malformed Basic/JSON `401`, invalid token `401`; authenticated malformed query
  parameters rejected with `400`; unknown agent list returned `200` with 0 items
  while control Agent `001` returned active; controlled local non-responsive listener
  timed out in 2.03 s and was handled. No brute force and no Wazuh outage induced.
- **Backup/restore (P00-AC-10):** exact backups stored on-host under
  `/var/backups/p00-final-20261226T093000Z/` (not in Git) with hashes recorded in
  evidence. `my-agent/ossec.conf` current backup and isolated restored copy matched
  SHA-256 `dfbdc342…f5a9fa21`, parsed as XML with 17 localfiles and 1 network-health
  entry; pre-change backup `5c1b7c2f…4b9a8` parsed with 0 network-health entries.
  Manager pre-change rules tar backup SHA-256 `7b24bbf4…63fbb20` passed tar
  integrity, extracted 8 rule files, all 8 parsed and matched the unchanged original
  live files. Live configuration was not overwritten by the restore test; no service
  restart was needed for the restore check. Post-change Wazuh foundation health was
  rechecked.
- **Active Response review (no execution):** Manager has `firewall-drop` attached to
  rules `100002,100004`, `100005`, `100026,100027` (local, timeout 600) and disabled
  `100068`; rule `100005` has no `agent_id` restriction. `firewall-drop` is an ELF
  binary invoking `iptables`; `my-agent` has iptables `v1.8.10 (nf_tables)`, nft
  `1.0.9`, default ACCEPT, 0 nft rules. Active Response was **not executed**.
  Applicability to the unverified physical server cannot be claimed.

### Changes applied in this run

1. `my-agent`: backed up `/var/ossec/etc/ossec.conf` (SHA-256
   `5c1b7c2fee9c1580bb62102c2331bbeaf80efff86e8375d945acc097fe74b9a8`), installed
   collector at `/usr/local/bin/p00-network-health-collector.py` (SHA-256
   `0ad552907db8482f1e6f4c7139b7b0fc1350af14fe08946da415200dfe7a6e00`), created
   `/var/ossec/logs/network-health/network-health.jsonl`, merged one additive JSON
   localfile, validated XML, restarted `wazuh-agent` once; new config SHA-256
   `dfbdc342cb468445dac1d8fd5620b88a1341f1d211dffa9c75064db9f5a9fa21`.
2. `my-server`: backed up `/var/ossec/etc/rules` as
   `/var/backups/p00-final-20261226T093000Z/my-server/manager-rules-before-network-health.tar.gz`
   (SHA-256 `7b24bbf4afd46a9fb17c8b61eab5871c050cc020b13c1f99c7bb5413063fbb20`), added
   `06_advanced_network_health_rules.xml` (SHA-256
   `e0505acf93a1a2dc96d8de0f6ef8dc800fd037072fc1ec1504664fc928c467f6`), validated
   XML and unique rule ID `100100`, restarted `wazuh-manager` once and verified all
   foundation services active.
3. No changes to existing rules `100001–100071`, Active Response configuration,
   firewalls, DNS, packages, Docker containers/volumes, Zeek or credentials.

**Rollback:**
- `my-agent`: restore `ossec.conf.before-network-health` to
  `/var/ossec/etc/ossec.conf`, restart `wazuh-agent` once; optionally remove
  `/usr/local/bin/p00-network-health-collector.py` and `/var/ossec/logs/network-health/`.
- `my-server`: remove `/var/ossec/etc/rules/06_advanced_network_health_rules.xml` or
  restore the pre-change rules tar backup, then restart `wazuh-manager` once and
  verify services/Indexer/Agent.

## Current component status

| Area | Status | Notes |
|---|---|---|
| Fedora, `my-server`, `my-agent`, Kali host/network/time inventory | `VERIFIED LIVE` 2026-12-26 | All four hosts verified; see [inventory/hosts.md](inventory/hosts.md). |
| Libvirt NAT / bridge / vnet topology | `VERIFIED LIVE` 2026-12-26 | `virbr0`, `vnet0/1/2` map; dynamic names. |
| Route baseline (ping/traceroute/MTR/DNS) | `PASS` 2026-12-26 | Vantage points and missing tools recorded. |
| Packet capture visibility | `PASS` 2026-12-26 | Sanitized PCAP, 7 packets, hash recorded. |
| Wazuh foundation (Manager/Indexer/Dashboard/API/Filebeat/Agent) | `VERIFIED LIVE` / `VERIFIED OPERATIONAL` | Includes post-change checks and live rule `100100` event. |
| Network-health collector/schema/ingestion | `VERIFIED OPERATIONAL` 2026-12-26 | Collector → Agent JSONL → Manager alert → Indexer hit. |
| Failure-path handling | `PASS` 2026-12-26 | Invalid credentials, malformed input, empty result, timeout. |
| Backup and isolated restore check | `PASS` 2026-12-26 | Selected config/rules; not full disaster recovery/HA. |
| Active Response | `NOT EXECUTED` | Existing config reviewed only; belongs to separately authorized ADV-01. |
| Physical-server onboarding | `DEFERRED / NOT VERIFIED` | No live inventory; blocks overall closeout. |
| Suricata | `VERIFIED LIVE` (rechecked `P00-SENSORS-20261226T094855Z`) | `8.0.9` active/enabled, AF_PACKET `enp1s0`, EVE fresh; high-volume `86601`/SID `2200121` noise observed, unchanged. |
| Zeek | `VERIFIED OPERATIONAL` (Foundation-owned; `P00-ZEEK-AUTOSTART-20261226T182339Z`) | `9.0.2`; enabled `zeek.service`; ZeekControl running after Agent restart and guest reboot; starts before Wazuh Agent; log inputs configured. |
| Optional Tracecat/Temporal stack | `RUNNING — FUNCTIONALITY UNVERIFIED` | 15 containers running; MCP failed/stopped; LiteLLM high CPU; 5 worker containers lack healthchecks; not a Wazuh dependency. |
| Optional Tracecat ↔ Wazuh integration/workflows | `NOT RUN` / `PLANNED` | `P00-AC-06`/`09`, optional and not required. |

## Security findings carried forward

1. **Previous credential exposure (open, rotation pending):** prior diagnostic
   output exposed a Wazuh API credential/key and Agent `001` client key; values were
   not reproduced in this run or evidence. Rotation is proposed in
   [docs/proposals/credential-rotation.md](docs/proposals/credential-rotation.md) and
   has not been executed. The Wazuh API credentials used for read-only AC-07/Indexer
   checks were read into memory from the root-only archive; only status/field
   summaries were saved.
2. **Host firewalls inactive on lab VMs:** exposure relies on isolated libvirt NAT
   plus bind/publish choices. `my-server` exposes 443/8080/1514/1515 on the lab
   network; API/Indexer 55000/9200/9300 are loopback-only. `my-agent` now also
   exposes Apache port 80 on the lab network. Do not expand network scope without
   review.
3. **DNS inconsistency:** lab names resolve only via libvirt DNS from Kali; Fedora
   and Ubuntu guests do not resolve them consistently. Documented, not changed.
4. **Optional stack risks unchanged:** MCP failed/stopped, LiteLLM high CPU,
   missing worker healthchecks, Temporal partial reliability; lab-only HTTP 8080.
5. **Secrets/identifiers in evidence:** no credentials/keys/tokens; MAC addresses,
   IPv6 link-local derived identifiers and hardware UUIDs redacted; PCAP link-layer
   address zeroed.

## Current gaps and next actions

1. **Physical-server onboarding (blocking closeout):** deferred per operator
   instruction on 2026-12-26. When authorized, execute
   [docs/physical-server/PHYSICAL-SERVER-ONBOARDING.md](docs/physical-server/PHYSICAL-SERVER-ONBOARDING.md)
   and capture hardware/OS/network/console/firewall/Manager-connectivity/Agent
   enrollment/SSH telemetry/ARP-safety evidence before marking Project 00 complete.
2. **Project 01 target-architecture discrepancy:** `01-ssh-incident-reconstruction/README.md`
   still describes `my-agent` as the target, while the intended new architecture uses
   the physical server. Project 01 was not modified; reconcile before starting ADV-01.
3. **ADV-01 not started:** do not execute `100005`/`firewall-drop` Active Response
   until separately authorized and the target host, firewall backend, console
   recovery and full add/DROP/delete lifecycle are validated.
4. **Optional Tracecat/Wazuh integration** (`P00-AC-06`/`09`) remains `NOT RUN` and
   optional; optional-stack reliability findings (P00-09/14) remain `PARTIAL`.
5. **Zeek lifecycle recovery is operationally verified** under Foundation Project
   06 ownership. The original crash cause remains undetermined; the systemd
   integration and Wazuh Agent log inputs are documented in
   [docs/zeek-agent-autostart.md](docs/zeek-agent-autostart.md). ADV-01 is still
   unstarted and has independent acceptance gates. Suricata continues to produce
   high-volume `SURICATA Ethertype unknown` (SID `2200121`/rule `86601`) alerts;
   no tuning applied.
6. **Credential rotation proposal** remains approval-gated; not executed.
7. **Full disaster recovery/HA** is not claimed; the single Manager/Indexer node is a
   single point of failure. Restore test was a controlled isolated configuration
   restore, not a live functional rollback or Indexer data restore.

See [docs/checklist-status.md](docs/checklist-status.md),
[docs/00-ADVANCED-LAB-IMPLEMENTATION-PLAN.md](docs/00-ADVANCED-LAB-IMPLEMENTATION-PLAN.md),
[docs/operational-safety-and-recovery.md](docs/operational-safety-and-recovery.md) and
[evidence/runs/P00-FINAL-20261226T093000Z/validation/acceptance-results.md](evidence/runs/P00-FINAL-20261226T093000Z/validation/acceptance-results.md).
