# 00 — Advanced Lab Shared Infrastructure

Project 00 documents the **shared infrastructure foundation** used by every Advanced
scenario. It is a documentation and coordination layer over the canonical
[Wazuh-SOC-Lab](https://github.com/ARALREZ/Wazuh-SOC-Lab) foundation — it is **not**
a second Wazuh installation project.

> **Latest baseline verification:** 2026-12-26, run
> `P00-FINAL-20261226T093000Z` (evidence and `SHA256SUMS` under
> [evidence/runs/P00-FINAL-20261226T093000Z](evidence/runs/P00-FINAL-20261226T093000Z/)).
> Fedora, `my-server`, `my-agent` and Kali were verified live. The route/DNS
> baseline and a bounded packet-capture proof were completed; the Wazuh API
> failure-path matrix was tested; and a versioned network-health collector was
> deployed and traced end-to-end to one Manager alert and one Indexer hit.
> Hash-verified backups and an isolated restore check were completed.
>
> **Supplemental Zeek lifecycle validation:** 2026-12-26, run
> `P00-ZEEK-AUTOSTART-20261226T182339Z`; Zeek 9.0.2 was integrated with the
> Wazuh Agent lifecycle and verified across an Agent restart and Ubuntu guest
> reboot. Zeek starts before the Agent, remains enabled, and its JSON logs are
> configured as Agent inputs. See [the runbook](docs/zeek-agent-autostart.md)
> and [the evidence register](evidence/runs/P00-ZEEK-AUTOSTART-20261226T182339Z/README.md).
>
> **Overall Project 00 status: PARTIAL — NOT COMPLETE.** All 10 mandatory virtual-lab
> acceptance criteria (`P00-AC-01..05`, `07`, `08`, `10..12`) are `PASS`, but
> **physical-server onboarding is deferred and unverified** per operator instruction
> for this cycle. The physical server is a required closeout gate and has no live
> inventory or agent enrollment evidence. Optional Tracecat/SOAR criteria
> (`P00-AC-06`, `P00-AC-09`) remain `NOT RUN` and are not required for the Wazuh
> foundation. See [STATUS.md](STATUS.md).

## Canonical foundation

| Item | Reference |
|---|---|
| Source-of-truth repository | [ARALREZ/Wazuh-SOC-Lab](https://github.com/ARALREZ/Wazuh-SOC-Lab) |
| Local Foundation checkout | `~/Projects/Wazuh-SOC-Lab` |
| Canonical Wazuh platform docs | [Project 00 — Wazuh Installation and Agent Deployment](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/00-wazuh-installation-and-agent-deployment/README.md) |
| Canonical network sensor docs | [Project 06 — Network Security Monitoring](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/06-network-security-monitoring/README.md) |

The Foundation repository owns installation, enrollment, package pinning, platform
health, existing Wazuh rule IDs, Active Response acceptance and sensor deployment.
Advanced Project 00 references those records and must not contradict, duplicate or
silently recreate them.

## Current topology

| Host | Address | Responsibility | Status (2026-12-26) |
|---|---|---|---|
| `my-server` (`Ubuntu-Server` domain) | `192.168.122.178/24` (`enp1s0`) | Wazuh Manager, Indexer, Dashboard and Filebeat (all-in-one); separately hosts optional independent Tracecat/Temporal Docker stack (15 running containers). | `VERIFIED LIVE`; Wazuh core `VERIFIED OPERATIONAL`; Indexer cluster green; API loopback-only; optional stack `RUNNING — FUNCTIONALITY UNVERIFIED` (not a Wazuh dependency). |
| `my-agent` (`ubuntu-desktop` domain) | `192.168.122.208/24` (`enp1s0`) | Monitored Ubuntu endpoint, Wazuh Agent `001`; journald SSH input; Apache2 (port 80); Foundation P06 Suricata active on `enp1s0`; Zeek 9.0.2 managed by `zeek.service`; Auditd active. | `VERIFIED LIVE`; Agent and Suricata `VERIFIED LIVE`; Zeek autostart/restart lifecycle `VERIFIED OPERATIONAL` (Foundation P06-owned). |
| `kali` (`Kali` domain) | `192.168.122.112/24` (`eth0`) | Authorized testing workstation / controlled test source, network diagnostics and bounded traffic generation. | `VERIFIED LIVE` 2026-12-26 (OS, interfaces, route, time, tools and routes captured). |
| Fedora workstation | Management `wlp194s0 192.168.200.56/24`; libvirt bridge `virbr0 192.168.122.1/24` | Operator workstation, Git and libvirt/KVM administration, evidence review. | `VERIFIED LIVE` 2026-12-26; RTC local-time warning remains. |
| VM gateway | `192.168.122.1` | Libvirt default NAT gateway/host-side address observed by guests; not a separate physical host. | `VERIFIED LIVE` 2026-12-26. |
| Physical server | Not onboarded | Intended primary SSH incident target in the new architecture. | `DEFERRED / NOT VERIFIED` 2026-12-26 per operator instruction; blocks overall Project 00 closeout. |

The live libvirt NIC names changed since 2026-12-25: running domains are `Kali`
(ID 1, `vnet0`), `ubuntu-desktop` (ID 2, `vnet1`) and `Ubuntu-Server` (ID 3,
`vnet2`); domain `fedora` is shut off. Always re-check `virsh -c qemu:///system
domiflist`; do not assume previous `vnet` numbers.

Do not confuse the Fedora management address (`192.168.200.56`) with the VM gateway
(`192.168.122.1`). The old Foundation observation `172.16.62.231` is historical.
DNS for lab hostnames behaves differently by vantage point: Kali resolves
`my-server`/`my-agent` through libvirt's DNS at `192.168.122.1`; Fedora's resolver
(upstream `192.168.200.1`) returns `NXDOMAIN`; the Ubuntu guests' local stub returns
`SERVFAIL`. No DNS configuration was changed. See
[architecture/network-architecture.md](architecture/network-architecture.md).

## Documented Wazuh platform baseline

| Component | Host | Version | Status (2026-12-26) |
|---|---|---|---|
| Wazuh Manager | `my-server` | `4.14.10-1` | `VERIFIED LIVE` active/enabled, held; restarted once to load new alert-only rule `100100`; all services active afterwards. |
| Wazuh Indexer | `my-server` | `4.14.10-1` | `VERIFIED LIVE`; HTTPS `200`, cluster `green`, 1 node, 149 active shards, 0 unassigned. |
| Wazuh Dashboard | `my-server` | `4.14.10-1` | `VERIFIED LIVE`; HTTPS `443` returns `302` (visual login not performed). |
| Wazuh API | `my-server` | `4.14.10-1` | `VERIFIED LIVE`; bound `127.0.0.1:55000`, unauthenticated `401`, remote unreachable, failure paths tested. |
| Wazuh Agent `001` (`my-agent`) | `my-agent` | `4.14.10-1` | `VERIFIED LIVE`; active/enabled, held, connected to `192.168.122.178:1514`, all Wazuh agent daemons running. |
| Filebeat | `my-server` | `7.10.2-2` | `VERIFIED LIVE`; held, active; `test config` OK, `test output` OK (server `7.10.2`); alert indexed. |
| Suricata | `my-agent` | `8.0.9` | `VERIFIED LIVE`; active/enabled, AF_PACKET on `enp1s0`, EVE fresh `2026-12-26 09:48:55Z`; Wazuh ingests `eve.json`. Supplemental recheck: high-volume SID `2200121` (`SURICATA Ethertype unknown`, rule `86601`) observed; unchanged. |
| Zeek | `my-agent` | `9.0.2` | `VERIFIED LIVE` and `VERIFIED OPERATIONAL`: `zeek.service` enabled; ZeekControl running after Agent restart and guest reboot; ordered before `wazuh-agent.service`; Foundation P06-owned. |
| Auditd | `my-agent` | `1:3.1.2-2.1ubuntu0.1` | `VERIFIED LIVE` active/enabled. |
| Apache2 / CUPS | `my-agent` | Apache `2.4.58-1ubuntu8.21`; CUPS `2.4.7-1.2ubuntu7.17` | `VERIFIED LIVE` active/enabled; Apache listens `*:80`, CUPS loopback only. |
| Optional Tracecat/Temporal stack | `my-server` Docker | Tracecat `1.3.0`, Temporal `1.27.1` | 15 containers running; `RUNNING — FUNCTIONALITY UNVERIFIED`; MCP failed/stopped; LiteLLM high CPU; 5 worker/executor containers lack healthchecks; not a Wazuh dependency. |

Historical Advanced values Wazuh `4.9.2` and Suricata `7.0.3` are obsolete and are
not the baseline. See [docs/version-and-change-management.md](docs/version-and-change-management.md).

## Project 00 changes implemented

| Artifact | Purpose |
|---|---|
| [configs/network/network-health.schema.json](configs/network/network-health.schema.json) | Versioned JSON Schema `1.0` for network-health events. |
| [configs/network/network-health-collector.py](configs/network/network-health-collector.py) | Low-volume single-destination JSONL collector (`ping` + route + DNS result). |
| [configs/wazuh/agent/network-health.localfile.xml](configs/wazuh/agent/network-health.localfile.xml) | Additive Agent localfile fragment (merged only; never replaces `ossec.conf`). |
| [configs/wazuh/manager/100100_advanced_network_health_rules.xml](configs/wazuh/manager/100100_advanced_network_health_rules.xml) | Alert-only Advanced rule `100100` for validated network-health events; no Active Response. |
| [evidence/runs/P00-FINAL-20261226T093000Z/](evidence/runs/P00-FINAL-20261226T093000Z/) | Sanitized 2026-12-26 evidence, acceptance results, evidence register and `SHA256SUMS`. |
| [evidence/runs/P00-SENSORS-20261226T094855Z/](evidence/runs/P00-SENSORS-20261226T094855Z/) | Historical supplemental read-only Zeek/Suricata recheck evidence (2026-12-26), register and `SHA256SUMS` |
| [evidence/runs/P00-ZEEK-AUTOSTART-20261226T182339Z/](evidence/runs/P00-ZEEK-AUTOSTART-20261226T182339Z/) | Supplemental Agent-restart and guest-boot Zeek lifecycle validation; curated operator console extracts and `SHA256SUMS` |

During baseline run `P00-FINAL-20261226T093000Z`, deployment added one Agent
network-health localfile, installed the collector at
`/usr/local/bin/p00-network-health-collector.py`, and added Manager rule
`06_advanced_network_health_rules.xml` (rule ID `100100`). The later Zeek service
and Agent SSH-log integration are a separate supplemental lifecycle change recorded
in [docs/zeek-agent-autostart.md](docs/zeek-agent-autostart.md). Exact baseline
pre-change backups, SHA-256 hashes, rollback paths and the isolated restore test are recorded in
[evidence/runs/P00-FINAL-20261226T093000Z/validation/backup-restore-test.txt](evidence/runs/P00-FINAL-20261226T093000Z/validation/backup-restore-test.txt)
and [docs/operational-safety-and-recovery.md](docs/operational-safety-and-recovery.md).
No existing custom rules, Active Response configuration, firewall, packages, Docker
containers/volumes, Zeek state or credentials were changed.

## Project 00 documents

| Document | Purpose |
|---|---|
| [STATUS.md](STATUS.md) | Current Project 00 status, metrics, live facts, changes, gaps and blockers |
| [inventory/hosts.md](inventory/hosts.md) | Verified host, service and network inventory |
| [architecture/topology.md](architecture/topology.md) | Logical topology, roles, trust boundaries and operator access |
| [architecture/network-architecture.md](architecture/network-architecture.md) | Interfaces, routing, DNS behavior, connectivity, firewall and capture visibility |
| [docs/wazuh-foundation-integration.md](docs/wazuh-foundation-integration.md) | How Advanced reuses the Wazuh foundation and existing telemetry |
| [docs/version-and-change-management.md](docs/version-and-change-management.md) | Version pinning, upgrade policy, change control and lifecycle |
| [docs/infrastructure-verification.md](docs/infrastructure-verification.md) | Verification runbook, 2026-12-26 results and discrepancies |
| [docs/zeek-agent-autostart.md](docs/zeek-agent-autostart.md) | Zeek 9.0.2 systemd lifecycle, Wazuh Agent log inputs, restart/boot validation and rollback |
| [docs/operational-safety-and-recovery.md](docs/operational-safety-and-recovery.md) | Access, secrets, backup/restore, change rollback and response boundaries |
| [docs/00-ADVANCED-LAB-IMPLEMENTATION-PLAN.md](docs/00-ADVANCED-LAB-IMPLEMENTATION-PLAN.md) | Implementation plan, phase progress and acceptance criteria |
| [docs/checklist-status.md](docs/checklist-status.md) | Component matrix plus P00-01..18 and P00-AC-01..12 results |
| [docs/physical-server/PHYSICAL-SERVER-ONBOARDING.md](docs/physical-server/PHYSICAL-SERVER-ONBOARDING.md) | Physical-server readiness checklist and deferred status |
| [docs/installation/README.md](docs/installation/README.md) | Pointer to canonical installation references |
| [docs/security-review-2026-12-25.md](docs/security-review-2026-12-25.md) | Prior security findings preserved; rotation proposal pending |
| [docs/proposals/](docs/proposals/) | Separate approval-gated change proposals |
| [evidence/runs/P00-FINAL-20261226T093000Z/README.md](evidence/runs/P00-FINAL-20261226T093000Z/README.md) | Evidence register for the main verification run |
| [evidence/runs/P00-SENSORS-20261226T094855Z/README.md](evidence/runs/P00-SENSORS-20261226T094855Z/README.md) | Evidence register for the supplemental Zeek/Suricata recheck |
| [evidence/runs/P00-AGENT001-20261225T130454Z/](evidence/runs/P00-AGENT001-20261225T130454Z/) | Prior baseline evidence retained |

## Scope boundary and discrepancies

- **Foundation-owned:** Wazuh installation, Agent `001` enrollment, package holds and
  APT source policy, canonical rules/decoders, Active Response validation, Zeek and
  Suricata deployment on `my-agent`.
- **Advanced Project 00-owned:** verified shared inventory, topology/network baseline,
  network-health telemetry, backup/recovery documentation and evidence, and
  coordination of optional extensions. Tracecat/Wazuh integration and SOAR workflows
  remain optional and not required.
- **Project 01 target discrepancy (documented, not modified):**
  `01-ssh-incident-reconstruction/README.md` still describes `my-agent`
  (`192.168.122.208`) as the monitored endpoint and Active Response target, while the
  intended new architecture in `00-lab-setup/docs/physical-server/PHYSICAL-SERVER-ONBOARDING.md`
  designates the physical server as the primary SSH incident target. Project 01 was
  out of scope and was not edited. ADV-01 has not been started and no Active Response
  test was executed.
- **Physical-server deferral:** the operator instructed this cycle to focus on the
  existing VMs and ignore the physical server. No physical-server inventory was
  collected or inferred; onboarding remains `DEFERRED / NOT VERIFIED`.
- **Out-of-scope root README:** the repository root `README.md` still has stale
  statements; it was not modified.

## Progress

- P00 checklist strict PASS: **15/18 = 83.3%** (weighted **88.9%**; 2 partial, 1
  optional `NOT RUN`).
- Mandatory plan acceptance criteria (`P00-AC-01..05`, `07`, `08`, `10..12`):
  **10/10 PASS = 100%**.
- Optional criteria `P00-AC-06` / `P00-AC-09`: `NOT RUN` (optional, not required for
  Wazuh foundation).
- **Overall Project 00 is still PARTIAL / not complete** because physical-server
  onboarding is deferred/unverified.

## Safety summary

- Read-only discovery first; the only live changes in this run were the reviewed
  network-health collector/localfile/rule additions with exact backups and rollback.
- Do not disrupt the optional Tracecat/Temporal/PostgreSQL/Redis/MinIO/Caddy Docker
  containers or volumes; do not run broad Docker cleanup. No Docker change was made.
- Keep the Wazuh API bound to loopback (`127.0.0.1:55000`); do not expose TCP/55000.
- Never commit credentials, API tokens, agent keys (`client.keys`), private keys or
  unredacted sensitive captures. Evidence MAC/hardware identifiers were redacted and
  the retained PCAP uses a sanitized Linux-cooked link-layer copy.
- Do not overwrite complete `ossec.conf` files with fragments; merge approved changes
  after backup and review.
