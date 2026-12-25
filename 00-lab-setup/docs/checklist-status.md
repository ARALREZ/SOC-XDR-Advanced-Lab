# Project 00 — Component, Tool and Acceptance Status

**Reconciled:** 2026-12-25 (live read-only verification run
`P00-AGENT001-20261225T130454Z`; evidence under
[../evidence/runs/P00-AGENT001-20261225T130454Z/](../evidence/runs/P00-AGENT001-20261225T130454Z/))

**Overall status:** **IN PROGRESS — NOT ACCEPTED**

This file replaces the stale 2026-11-01 checklist (which listed Wazuh `4.9.2` /
Suricata `7.0.3`) while preserving the reconciled Foundation baseline. Status labels
follow [../STATUS.md](../STATUS.md): `VERIFIED LIVE`, `VERIFIED OPERATIONAL`,
`DOCUMENTED FOUNDATION BASELINE`, `RUNNING — FUNCTIONALITY UNVERIFIED`, `UNVERIFIED`,
`PLANNED`, `BLOCKED`, `NOT REQUIRED`, `FAILED`.

## 1. Component inventory and tool status

| Component / capability | Host / scope | Version / detail | Status |
|---|---|---|---|
| Wazuh Manager | `my-server` | `4.14.10-1`, held, service active/enabled, Manager daemons running | `VERIFIED LIVE` 2026-12-25 |
| Wazuh Indexer | `my-server` | `4.14.10-1`, held; REST/transport loopback-only; cluster `green`, 1 node, 146 active shards, 0 unassigned | `VERIFIED LIVE` 2026-12-25 |
| Wazuh Dashboard | `my-server` | `4.14.10-1`, held; HTTPS 443 returns 302 locally and on `192.168.122.178` | `VERIFIED LIVE` 2026-12-25 (availability; visual authenticated UI login not performed) |
| Filebeat | `my-server` | `7.10.2-2`, held; `test config`/`test output` OK; registry fresh; no recent error lines | `VERIFIED LIVE` 2026-12-25 |
| Wazuh Agent `001` (`my-agent`) | `my-agent` | `4.14.10-1`, hold confirmed; active/enabled; PID `1276`; state `connected`; stale PID `-1266.pid` absent | `VERIFIED LIVE` 2026-12-25 (auto-recovered before run; no manual repair) |
| Wazuh API | `my-server` | `127.0.0.1:55000`; unauth 401; authenticated read-only API 200; remote unreachable | `VERIFIED LIVE` 2026-12-25 |
| SSH journald telemetry | `my-agent` → `my-server` | One harmless failed SSH login delivered as one alert (rule `5710`), one Indexer hit; no `/var/log/auth.log` duplicate input | `VERIFIED OPERATIONAL` 2026-12-25 |
| Suricata | `my-agent` (`enp1s0`) | live `8.0.9`; active/enabled; EVE `/var/log/suricata/eve.json` fresh `2026-12-25 14:18 CET` | `VERIFIED LIVE` 2026-12-25 (Foundation P06-owned) |
| Zeek | `my-agent` (`enp1s0`) | `9.0.2`; `zeekctl status` = crashed; no process; logs stale since `2026-12-23 18:54 CET` | `FAILED` (Foundation P06-owned; not restarted) |
| Auditd | `my-agent` | `1:3.1.2-2.1ubuntu0.1`; service active/enabled | `VERIFIED LIVE` 2026-12-25 |
| tcpdump | `my-agent` | `/usr/bin/tcpdump` `4.99.4` (libpcap 1.10.4) | `VERIFIED LIVE` (installed; no capture performed) |
| tshark / Wireshark | `my-agent` | absent | `UNVERIFIED` / not installed (proposal/decision only if needed) |
| mtr / traceroute / dig / nc | `my-agent` | present (`mtr`, `traceroute`, `dig`, `nc`) | `VERIFIED LIVE` (tool presence only; route baseline partial) |
| Optional Tracecat stack | `my-server` Docker | `tracecat` Compose `/opt/tracecat/docker-compose.yml`; 15 running containers, 2 one-shot exited, 1 failed; API/UI 200 | `RUNNING — FUNCTIONALITY UNVERIFIED` (not a Wazuh dependency) |
| Temporal | `my-server` Docker | `1.27.1`; health `SERVING`; namespaces `temporal-system`/`default`; queue backlog 0, active pollers; 752 workflows completed/incrementing; PostgreSQL ready; 416 error lines in bursts at 11:42/11:47/13:00 UTC | `RUNNING — FUNCTIONALITY UNVERIFIED` / PARTIAL (reliability not fully proven) |
| MCP | `my-server` Docker | `tracecat-mcp-1` exited code 1, restarts 3, last finish 2026-10-30; `Issuer URL must be HTTPS` ×12; `/mcp` HTTP 502 | `FAILED` (optional component; kept stopped) |
| LiteLLM | `my-server` Docker | container healthy/restarts 0; CPU 51–101% in three samples; ~570–617 MiB | `RUNNING — FUNCTIONALITY UNVERIFIED` / resource finding; optional |
| Worker healthchecks | `my-server` Docker | 5 Tracecat worker/executor containers have no healthcheck; MCP exited | Missing healthchecks documented; no Compose change authorized |
| Tracecat ↔ Wazuh integration | Advanced scope | no dedicated accounts/secrets/workflows created or tested | `PLANNED` / `UNVERIFIED` (optional, NOT REQUIRED for core Wazuh) |
| Optional SOAR workflows (`infrastructure-health-check`, `wazuh-alert-enrichment`, `agent-status-review`, `soc-incident-create`, `approved-response`) | Advanced scope | not implemented/tested; `approved-response` disabled/approval-gated | `PLANNED` |
| Network-health collector + Wazuh ingestion | Advanced scope | not implemented/tested | `PLANNED` |
| Advanced-specific detection rules | Advanced scope | requires reviewed ID allocation; never reuse Foundation IDs | `PLANNED` |
| Advanced backup/recovery test | Advanced scope | docs/prior Foundation refs; no Advanced restore test; stale PID backup gap | `PLANNED` / PARTIAL documentation |
| Physical-server onboarding | Advanced scope | checklist only; no live host verified | `UNVERIFIED` |
| YARA, Velociraptor, TheHive, Shuffle, Prometheus, Grafana, Docker on `my-agent` | Scenario-specific/optional | no evidence of deployment; not required for Project 00 core | `PLANNED` / NOT REQUIRED |
| CyberChef | Operator-side | not infrastructure | NOT REQUIRED |

## 2. P00-01..P00-18 acceptance checklist (2026-12-25)

Result labels: `PASS`, `PARTIAL`, `FAIL`, `BLOCKED`, `NOT RUN`.
Full evidence mapping: [../evidence/runs/P00-AGENT001-20261225T130454Z/validation/acceptance-results.md](../evidence/runs/P00-AGENT001-20261225T130454Z/validation/acceptance-results.md).

| ID | Requirement | Result | Summary |
|---|---|---|---|
| P00-01 | Host inventory and topology | **PARTIAL** | Fedora/`my-server`/`my-agent` live-verified; libvirt NAT/vnet topology verified; Kali reachable but authenticated internal inventory denied (`UNVERIFIED`). |
| P00-02 | Wazuh version baseline | **PASS** | Manager/Indexer/Dashboard `4.14.10-1`; Filebeat `7.10.2-2`; Agent `4.14.10-1`; all holds confirmed live. |
| P00-03 | Manager, Indexer and Dashboard health | **PASS** | Services active/enabled, Indexer green/146 shards, Dashboard 302, API auth 200/unauth 401. Visual UI login not performed. |
| P00-04 | Agent 001 identity and communication | **PASS** | Agent `001` `my-agent` `192.168.122.208` Active/connected; PID 1276; stale PID gone; TCP/1514 established. |
| P00-05 | Real Agent-to-Manager event delivery | **PASS** | One harmless failed SSH login → 1 journald event → 1 Manager alert (`5710`, `1798203999.1780893`) → 1 Indexer hit; no duplicate. |
| P00-06 | Filebeat output | **PASS** | Active/enabled; config/output tests OK; registry fresh; no recent errors; indexed alert confirms delivery. |
| P00-07 | Docker Compose inventory | **PASS** | Project `tracecat`; 15 running, 2 one-shot exited, 1 failed MCP; 5 networks/5 volumes inventoried; no modification. |
| P00-08 | Tracecat API and UI | **PASS** | UI `/` 200, `/api/health` 200 `{"status":"ok"}`, `/mcp` 502; core containers/DB/Redis/MinIO healthy; worker healthchecks missing; LiteLLM CPU high; full workflow function unverified. |
| P00-09 | Temporal processing and persistence | **PARTIAL** | SERVING, namespaces, pollers, 752 completed workflows, PostgreSQL ready; 416 error lines in bursts (11:42/11:47/13:00 UTC); reliability not fully proven; no DB reset. |
| P00-10 | MCP investigation and classification | **PASS** | Confirmed `Issuer URL must be HTTPS` ×12, exit code 1, restarts 3; kept stopped; classified optional failed component. |
| P00-11 | Caddy exposure | **PASS** | 8080 public on lab, routes 200/200/502; 443 Dashboard; host firewalls inactive; 55000/9200/9300 unreachable remotely; no change made. |
| P00-12 | Wazuh API security | **PASS** | Loopback `127.0.0.1:55000`, unauth 401, remote refused, authenticated read-only check 200 with secrets in memory only; bind unchanged. |
| P00-13 | Tracecat–Wazuh integration status | **NOT RUN** | Optional extension not attempted/authorized; remains `PLANNED`/`UNVERIFIED`; not required for core Wazuh. |
| P00-14 | Missing healthchecks | **PARTIAL** | Most core/optional containers have healthchecks; 5 Tracecat worker/executor containers have none; no Compose change authorized. |
| P00-15 | Backup and rollback documentation | **PARTIAL** | Prior compose backup recorded; no new host change thus no new backup; no pre-deletion stale PID backup exists (gap documented); Advanced restore test unrun. |
| P00-16 | Evidence and SHA-256 verification | **PASS** | Sanitized evidence + `SHA256SUMS`; `sha256sum -c SHA256SUMS` passed. |
| P00-17 | Documentation consistency | **PASS** | Project 00 docs updated consistently; out-of-scope root README stale statements noted, not edited. |
| P00-18 | Scoped Git review | **PASS** | Status/diff check/relative-link check/secret scan clean for scope; only `00-lab-setup/` edited; Foundation untouched; no stage/commit/push. |

### Progress calculations

- **P00 checklist strict PASS:** 13 / 18 = **72.2%**
- **P00 checklist weighted** (`PASS=1`, `PARTIAL=0.5`, `NOT RUN=0`): 15 / 18 = **83.3%**
- **Core Wazuh Foundation subset** (`P00-02`–`P00-06`, `P00-12`): 6 / 6 = **100%**
- Breakdown: 13 PASS, 4 PARTIAL (P00-01/09/14/15), 1 NOT RUN optional (P00-13),
  0 FAIL, 0 BLOCKED.

## 3. Project plan acceptance criteria status (`P00-AC-01..12`)

| ID | Result | Note |
|---|---|---|
| P00-AC-01 | **PARTIAL** | Fedora/`my-server`/`my-agent` verified; Kali internal inventory blocked; packet visibility unproven. |
| P00-AC-02 | **PASS** | Fedora/libvirt NAT topology, bridge and vnet map verified live. |
| P00-AC-03 | **PARTIAL** | Routes/ping/TCP captured; full traceroute/MTR/DNS baseline not run; Kali route not captured. |
| P00-AC-04 | **NOT RUN** | No bounded PCAP/known-flow capture visibility proof. |
| P00-AC-05 | **PASS** | Wazuh foundation healthy + live correlated event. |
| P00-AC-06 | **NOT RUN** | Optional Tracecat read-only Wazuh integration not attempted; not required for core Wazuh. |
| P00-AC-07 | **NOT RUN** | Failure-path test matrix (invalid creds/timeout/empty/malformed) not run. |
| P00-AC-08 | **NOT RUN** | Network-health collector/schema/event not implemented. |
| P00-AC-09 | **NOT RUN** | Optional workflow auditability not adopted/tested. |
| P00-AC-10 | **NOT RUN** | Advanced backup/restore test not performed (Foundation historical refs only). |
| P00-AC-11 | **PASS** | Project 00 docs match live reality within permitted scope. |
| P00-AC-12 | **PASS** | Scoped Git review, secret scan, link check; no stage/commit/push. |

- Mandatory plan criteria (excluding optional `P00-AC-06`, `P00-AC-09`): 10 rows;
  strict PASS 4/10 = **40.0%**; weighted 5/10 = **50.0%** (2 PARTIAL, 4 NOT RUN).
- All 12 rows including optional: strict PASS 4/12 = **33.3%**; weighted 5/12 = **41.7%**.

## 4. Conclusion

Project 00 remains **IN PROGRESS — NOT ACCEPTED**. The core Wazuh Foundation
checklist subset is fully verified live, including real endpoint-to-Manager event
delivery. Mandatory Project 00 acceptance criteria still have partial/not-run items
(host inventory completeness, full route baseline, capture-point proof, failure-path
tests, network-health telemetry, backup/recovery test) and optional extensions remain
unverified/planned. Do not mark Project 00 COMPLETE.
