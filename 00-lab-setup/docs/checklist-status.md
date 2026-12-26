# Project 00 — Component, Tool and Acceptance Status

**Reconciled:** 2026-12-26 (baseline run
`P00-FINAL-20261226T093000Z`; historical Zeek/Suricata recheck
`P00-SENSORS-20261226T094855Z`; supplemental Zeek lifecycle validation
`P00-ZEEK-AUTOSTART-20261226T182339Z`; evidence under
[../evidence/runs/P00-FINAL-20261226T093000Z/](../evidence/runs/P00-FINAL-20261226T093000Z/)
and
[../evidence/runs/P00-SENSORS-20261226T094855Z/](../evidence/runs/P00-SENSORS-20261226T094855Z/))

**Overall status:** **PARTIAL — NOT COMPLETE**
(virtual-lab mandatory criteria verified; physical-server onboarding deferred and
unverified per operator instruction)

Status labels follow [../STATUS.md](../STATUS.md): `VERIFIED LIVE`,
`VERIFIED OPERATIONAL`, `DOCUMENTED FOUNDATION BASELINE`,
`RUNNING — FUNCTIONALITY UNVERIFIED`, `UNVERIFIED`, `PLANNED`, `DEFERRED`,
`FAILED`. Result labels for checklist/acceptance: `PASS`, `PARTIAL`, `FAIL`,
`BLOCKED`, `NOT RUN`.

## 1. Component inventory and tool status

| Component / capability | Host / scope | Version / detail | Status (2026-12-26) |
|---|---|---|---|
| Wazuh Manager | `my-server` | `4.14.10-1`, held, active/enabled; restarted once for rule `100100`; all daemons active after | `VERIFIED LIVE` |
| Wazuh Indexer | `my-server` | `4.14.10-1`, held; HTTPS `200`, cluster `green`, 1 node, 149 active shards, 0 unassigned | `VERIFIED LIVE` |
| Wazuh Dashboard | `my-server` | `4.14.10-1`, held; HTTPS `443` → `302` | `VERIFIED LIVE` (visual login not performed) |
| Wazuh API | `my-server` | `4.14.10-1`; `127.0.0.1:55000`, unauth `401`, remote unreachable; failure paths tested | `VERIFIED LIVE`; AC-07 `PASS` |
| Filebeat | `my-server` | `7.10.2-2`, held; `test config` OK, `test output` OK (server `7.10.2`); live alert indexed | `VERIFIED LIVE` |
| Wazuh Agent `001` (`my-agent`) | `my-agent` | `4.14.10-1`, held, active/enabled; all daemons running; TCP connected to `.178:1514`; Active on Manager | `VERIFIED LIVE` |
| SSH journald telemetry | `my-agent` → `my-server` | journald input present; no `/var/log/auth.log` duplicate localfile; live network-health/SSH events delivered | `VERIFIED LIVE` / `VERIFIED OPERATIONAL` |
| Suricata | `my-agent` (`enp1s0`) | `8.0.9`, active/enabled, PID `1228`, AF_PACKET on `enp1s0`; EVE fresh `2026-12-26T09:48:55Z`; Wazuh ingests `eve.json`; high-volume SID `2200121` (`SURICATA Ethertype unknown`) observed, unchanged | `VERIFIED LIVE` (Foundation P06-owned; rechecked `P00-SENSORS-20261226T094855Z`) |
| Zeek | `my-agent` (`enp1s0`) | `9.0.2`; enabled `zeek.service`; ZeekControl running after Agent restart and guest reboot; systemd starts Zeek before Wazuh Agent; JSON inputs include conn/http/dns/ssh/ssl | `VERIFIED OPERATIONAL` (Foundation P06-owned; `P00-ZEEK-AUTOSTART-20261226T182339Z`) |
| Auditd | `my-agent` | `1:3.1.2-2.1ubuntu0.1`, active/enabled | `VERIFIED LIVE` |
| Apache2 | `my-agent` | `2.4.58-1ubuntu8.21`, active/enabled, `*:80`; access/error inputs configured | `VERIFIED LIVE` |
| CUPS | `my-agent` | `2.4.7-1.2ubuntu7.17`, active/enabled, loopback `631` | `VERIFIED LIVE` |
| Network tools | Fedora/`my-server`/`my-agent`/Kali | `tcpdump` present on `my-server`/`my-agent`/Kali; `traceroute` absent on `my-server`; `mtr` absent on Kali; `tshark` absent on `my-agent` | `VERIFIED LIVE` (tool/absence recorded) |
| Network-health collector + ingestion | `my-agent` → `my-server` | Schema `1.0`; collector installed; additive localfile; rule `100100`; live event `P00-NH-20261226T093700Z` → 1 Manager alert → 1 Indexer hit | `VERIFIED OPERATIONAL` 2026-12-26 |
| Advanced health detection rule | `my-server` | `06_advanced_network_health_rules.xml`, rule `100100`, alert-only (no AR) | `VERIFIED LIVE` 2026-12-26 |
| Advanced backup/restore test | `my-agent`/`my-server` | Exact backups with SHA-256; isolated restore hash/XML check; Manager rules tar extract/compare | `PASS` 2026-12-26 (selected configs; not full DR/HA) |
| Physical-server onboarding | Advanced scope | No live inventory collected; operator deferred | `DEFERRED / NOT VERIFIED` (blocks overall closeout) |
| Optional Tracecat stack | `my-server` Docker | 15 running containers; Tracecat `1.3.0`, Temporal `1.27.1`; MCP failed/stopped; LiteLLM high CPU; 5 worker/executor containers lack healthchecks | `RUNNING — FUNCTIONALITY UNVERIFIED` (not a Wazuh dependency) |
| Optional Tracecat ↔ Wazuh integration/workflows | Advanced scope | Not implemented/tested | `NOT RUN` / `PLANNED` (optional) |
| YARA, Velociraptor, TheHive, Shuffle, Prometheus, Grafana, Docker on `my-agent` | Scenario-specific/optional | No deployment evidence; not required for Project 00 core | `PLANNED` / NOT REQUIRED |
| CyberChef | Operator-side | Not infrastructure | NOT REQUIRED |

## 2. P00-01..P00-18 acceptance checklist (2026-12-26)

Full evidence mapping:
[../evidence/runs/P00-FINAL-20261226T093000Z/validation/acceptance-results.md](../evidence/runs/P00-FINAL-20261226T093000Z/validation/acceptance-results.md).

| ID | Requirement | Result | Summary |
|---|---|---|---|
| P00-01 | Host inventory and topology | **PASS** | Fedora, `my-server`, `my-agent`, Kali live-verified; libvirt NAT/vnet topology verified (dynamic `vnet0/1/2`). Physical server separately deferred/unverified. |
| P00-02 | Wazuh version baseline | **PASS** | Manager/Indexer/Dashboard/Agent `4.14.10-1`; Filebeat `7.10.2-2`; all holds confirmed. |
| P00-03 | Manager, Indexer and Dashboard health | **PASS** | Services active/enabled; post-change Indexer green/1 node/149 shards/0 unassigned; Dashboard `302`; API `401` unauth; Filebeat output OK. Visual UI login not performed. |
| P00-04 | Agent 001 identity and communication | **PASS** | Agent `001` `my-agent` Active; `wazuh-agent` active/enabled; all daemons running; TCP `.208 → .178:1514` established. |
| P00-05 | Real Agent-to-Manager event delivery | **PASS** | Live network-health event traced to Manager alert rule `100100` and exactly one Indexer hit; prior harmless SSH rule `5710` delivery retained in earlier evidence. |
| P00-06 | Filebeat output | **PASS** | `test config` OK, `test output` OK (version `7.10.2`), live event indexed. |
| P00-07 | Docker Compose inventory | **PASS** | 15 running containers observed (optional `tracecat` stack); no Docker modification or cleanup. |
| P00-08 | Tracecat API and UI | **PASS** | Prior run verified `/` 200 and `/api/health` 200; this run observed 15 containers running. No functional workflow claim. |
| P00-09 | Temporal processing and persistence | **PARTIAL** | Retained from 2026-12-25: temporal health/persistence verified but error bursts mean reliability not fully proven; not fully re-run 2026-12-26; no DB reset. |
| P00-10 | MCP investigation and classification | **PASS** | Retained: MCP failed with `Issuer URL must be HTTPS`, exit 1, kept stopped; optional component. |
| P00-11 | Caddy/exposure | **PASS** | `my-server` listeners `443/8080/1514/1515` lab reachable, `55000/9200/9300` loopback-only/unreachable; `my-agent` ports `22/80` and loopback `631`; host firewalls inactive; no firewall/Caddy change. |
| P00-12 | Wazuh API security | **PASS** | Loopback `127.0.0.1:55000`, unauth `401`, remote refused; AC-07 failure paths handled without exposing credentials. |
| P00-13 | Tracecat–Wazuh integration status | **NOT RUN** | Optional extension not attempted; remains `PLANNED`/not required for Wazuh baseline. |
| P00-14 | Missing healthchecks | **PARTIAL** | 5 Tracecat worker/executor containers still show `Up` without `(healthy)`; no Compose change authorized. |
| P00-15 | Backup and rollback documentation | **PASS** | Exact backups + SHA-256, rollback steps, isolated restore check for `my-agent/ossec.conf` and Manager rules backup; no live overwrite. Not full DR/HA. |
| P00-16 | Evidence and SHA-256 verification | **PASS** | Sanitized evidence; `SHA256SUMS` generated over all retained files and `sha256sum -c` passed. |
| P00-17 | Documentation consistency | **PASS** | Project 00 docs, register, checklist, plan and status reconciled to 2026-12-26 run; physical-server deferral and Project 01 target discrepancy documented. |
| P00-18 | Scoped Git review | **PASS** | Scoped status/diff/link/secret checks completed; only `00-lab-setup/` edited; no stage/commit/push. |

### Checklist progress

- Strict PASS: **15 / 18 = 83.3%**
- Weighted (`PASS=1`, `PARTIAL=0.5`, `NOT RUN=0`): **(15 + 1) / 18 = 88.9%**
- Breakdown: 15 PASS, 2 PARTIAL (P00-09, P00-14), 1 NOT RUN optional (P00-13).
- Core Wazuh Foundation subset (`P00-02`–`P00-06`, `P00-12`): **6 / 6 = 100%**.
- Physical-server onboarding is an additional closeout gate outside P00-01..18;
  it is `DEFERRED / NOT VERIFIED`, so overall Project 00 is not complete.

## 3. Project plan acceptance criteria (`P00-AC-01..12`)

| ID | Result | Note |
|---|---|---|
| P00-AC-01 | **PASS** | Fedora, `my-server`, `my-agent`, Kali live inventory with timestamps; physical server excluded per operator and tracked separately as deferred. |
| P00-AC-02 | **PASS** | Fedora/libvirt NAT bridge/gateway/vnet map and route diagram live-verified (`vnet0/1/2`). |
| P00-AC-03 | **PASS** | Ping/traceroute/MTR/DNS captured from documented vantage points; tool absence recorded on `my-server`/Kali; DNS difference documented. |
| P00-AC-04 | **PASS** | Known Kali → `my-agent:22` flow visible in bounded 7-packet sanitized PCAP on `my-agent`; hash recorded. |
| P00-AC-05 | **PASS** | Wazuh services/indexer/dashboard/API/Filebeat/Agent checks plus live network-health event; post-change health verified. |
| P00-AC-06 | **NOT RUN** | Optional Tracecat read-only Wazuh integration not attempted; not required for baseline. |
| P00-AC-07 | **PASS** | Invalid credentials `401`, malformed input `401`/`400`, empty result `200` 0 items, timeout handled in 2.03 s. |
| P00-AC-08 | **PASS** | Schema-validated JSONL event from collector on `my-agent` traced to Manager alert `100100` and one Indexer hit. |
| P00-AC-09 | **NOT RUN** | Optional workflow auditability not adopted/tested; not required for baseline. |
| P00-AC-10 | **PASS** | Hash-verified backups and isolated restore/parse checks; Manager rules backup extract/compare; rollback documented. Full DR/active-path functional rollback not claimed. |
| P00-AC-11 | **PASS** | README, inventory, architecture, status, verification, safety, physical-server and checklist documents reconciled with live evidence. |
| P00-AC-12 | **PASS** | Scoped Git review, link check and secret/identifier scan clean; no stage/commit/push; no unrelated project changes. |

### Acceptance-criteria progress

- Mandatory rows (excluding optional `P00-AC-06`, `P00-AC-09`): **10 / 10 PASS =
  100%**.
- All 12 rows: **10 / 12 PASS = 83.3%** strict and weighted (2 optional `NOT RUN`).
- **Overall Project 00 remains PARTIAL / not complete** because physical-server
  onboarding is deferred/unverified. Do not mark Project 00 COMPLETE until that
  host is onboarded with actual live evidence and all closeout gates are satisfied.
