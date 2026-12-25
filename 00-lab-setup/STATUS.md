# Project 00 — Advanced Infrastructure Status

**Status date:** 2026-12-25 (live read-only verification run `P00-AGENT001-20261225T130454Z`)

**Overall Advanced Project 00 status:** **IN PROGRESS — NOT ACCEPTED**

**Progress (validated, not aspirational):**
- P00-01..P00-18 checklist: **13/18 PASS = 72.2%** strict; **83.3%** weighted
  (`PASS=1`, `PARTIAL=0.5`; 4 partial, 1 optional `NOT RUN`).
- Mandatory Project 00 plan acceptance criteria (`P00-AC-01..10`, excluding optional
  AC-06/AC-09): **4/10 PASS = 40.0%** strict; **50.0%** weighted (2 partial, 4 not run).
- Core Wazuh foundation checklist subset (P00-02..06, P00-12): **6/6 PASS = 100%**.

**Latest evidence:** [evidence/runs/P00-AGENT001-20261225T130454Z](evidence/runs/P00-AGENT001-20261225T130454Z/)
([acceptance results](evidence/runs/P00-AGENT001-20261225T130454Z/validation/acceptance-results.md)).

Project 00 is not complete merely because the Wazuh foundation is healthy. The
Advanced-specific acceptance items for Kali internal inventory, route/capture
visibility, network-health telemetry, Advanced backup/recovery and the optional
Tracecat integration remain partial or not run.

## Status labels used in Project 00

| Label | Meaning |
|---|---|
| `VERIFIED LIVE` | Directly observed on the named host during the 2026-12-25 run (or named timestamp). |
| `VERIFIED OPERATIONAL` | Live functional check passed end-to-end (for example real event delivery). |
| `DOCUMENTED FOUNDATION BASELINE` | Supported by a dated Foundation repository record; not rechecked live in this run. |
| `RUNNING — FUNCTIONALITY UNVERIFIED` | Service/container runs and basic health is observed, but full intended function is not proven. |
| `UNVERIFIED` | No reliable live evidence for the current state. |
| `PLANNED` | Intended extension; not implemented or not accepted. |
| `BLOCKED` | Required dependency cannot currently be satisfied/verified (for example access denied, approval required). |
| `NOT REQUIRED` | Not needed for the current documented scope (including optional extensions not required for core Wazuh). |
| `FAILED` | Observed non-operational/failed component. |

## 2026-12-25 live verification summary

### Agent 001 recovery finding

- Pre-change state already differed from the reported outage: on `my-agent`,
  `wazuh-agentd` was running as PID `1276`, stale PID file
  `/var/ossec/var/run/wazuh-agentd-1266.pid` was absent, PID `1266` was not running,
  and Agent `001` was `connected` to `192.168.122.178:1514/TCP`.
- Confirmed root-cause timeline from journald: VM reboot at 2026-12-25 12:44:14 CET
  (11:44:14 UTC); `wazuh-control` logged deletion of the unused stale PID file
  `wazuh-agentd-1266.pid` at 12:44:21 CET; the Agent started cleanly with
  `wazuh-agentd` PID `1276` at 12:44:22 CET. **No manual repair was applied in this
  run**; per instruction the state was reassessed and verified as post-recovery.
- Evidence gap: no pre-deletion backup or SHA-256 exists for the stale PID file
  because it was removed automatically during boot before this session. Documented
  in [backups/README.md](evidence/runs/P00-AGENT001-20261225T130454Z/backups/README.md),
  not fabricated.

### Real event delivery — `VERIFIED OPERATIONAL`

- Test ID/user: `p00-001-evt-20261225T130637Z`.
- Source: Fedora `192.168.122.1` → `my-agent` `192.168.122.208:22`, one harmless
  failed SSH public-key login for a non-existent user (exit 255), generated at
  `2026-12-25T13:06:38Z`.
- Endpoint journald (`my-agent`): `2026-12-25T14:06:38.607905+01:00` and
  `.620506+01:00`, `sshd`: invalid user / connection closed `[preauth]`; collected by
  existing `journald` input (no `/var/log/auth.log` input added).
- Manager `my-server`: exactly **1** matching alert in
  `/var/ossec/logs/alerts/alerts.json` (line 1946), timestamp
  `2026-12-25T13:06:39.722+0000`, alert ID `1798203999.1780893`, rule `5710`
  (`sshd: Attempt to login using a non-existent user`), level 5, agent `001`
  `my-agent` `192.168.122.208`.
- Indexer: exact query returned **1** hit (`_index wazuh-alerts-4.x-2026.12.25`,
  `_id cAVPraIBPiAo1PebjYIv`), no duplicate ingestion.
- Evidence: [event-generation.txt](evidence/runs/P00-AGENT001-20261225T130454Z/my-agent/event-generation.txt),
  [agent-logs.txt](evidence/runs/P00-AGENT001-20261225T130454Z/my-agent/agent-logs.txt),
  [event-receipt.txt](evidence/runs/P00-AGENT001-20261225T130454Z/my-server/event-receipt.txt),
  [indexer-event-check.txt](evidence/runs/P00-AGENT001-20261225T130454Z/my-server/indexer-event-check.txt).

## Current infrastructure status

### Core Wazuh Foundation

| Capability | Host / location | Status | Evidence |
|---|---|---|---|
| Wazuh Manager, Indexer, Dashboard (`4.14.10-1`) and Filebeat (`7.10.2-2`) | `my-server` (`192.168.122.178`) | `VERIFIED LIVE` 2026-12-25 | Services active/enabled, held; Indexer cluster green (1 node, 146 active shards, 0 unassigned); Dashboard HTTPS 302; `wazuh-health.txt`, `host-state.txt` |
| Agent `001` (`my-agent`) identity and connection | `my-agent` (`192.168.122.208`) | `VERIFIED LIVE` 2026-12-25 | `wazuh-agent` active/enabled; `4.14.10-1` held; `wazuh-agentd` PID 1276; state `connected`; keepalive current; TCP/1514 established; stale PID absent |
| Real Agent-to-Manager event delivery | `my-agent` → `my-server` | `VERIFIED OPERATIONAL` 2026-12-25 | One endpoint journald event, one Manager alert, one Indexer hit, no duplicate |
| Wazuh API security/binding | `my-server` | `VERIFIED LIVE` 2026-12-25 | Bound `127.0.0.1:55000`; unauth HTTP 401; remote TCP/55000 unreachable from Fedora; authenticated read-only API 200 with credentials handled in memory only |
| Filebeat output | `my-server` | `VERIFIED LIVE` 2026-12-25 | `test config` OK, `test output` OK (server 7.10.2), registry fresh `Dec 25 13:07`, no recent errors |
| Package holds | `my-server`, `my-agent` | `VERIFIED LIVE` 2026-12-25 | Holds confirmed for Filebeat/Dashboard/Indexer/Manager and Agent `4.14.10-1`; APT source-disabled marker not rechecked (`DOCUMENTED FOUNDATION BASELINE`) |
| SSH telemetry via journald (no `/var/log/auth.log` duplicate input) | `my-agent` → `my-server` | `VERIFIED LIVE` 2026-12-25 | Event test; selected existing logcollector config shows journald input only for auth events |
| FIM rule `100030` on `/opt/wazuh-fim-lab/watch` | `my-agent` → `my-server` | `DOCUMENTED FOUNDATION BASELINE` | Foundation P00 2026-12-17; not retested here |
| Active-path configuration restore/recovery | `my-server`/`my-agent` | `DOCUMENTED FOUNDATION BASELINE` | Foundation P00 2026-12-17; not retested here |
| Auditd | `my-agent` | `VERIFIED LIVE` 2026-12-25 | `auditd` package installed and service active/enabled |

### Optional network sensors and extensions

| Capability | Host / location | Status | Notes / evidence |
|---|---|---|---|
| Suricata | `my-agent` (`enp1s0`) | `VERIFIED LIVE` 2026-12-25 | Package `8.0.9` active/enabled; EVE `/var/log/suricata/eve.json` fresh (`Dec 25 14:18 CET`). Foundation P06-owned. |
| Zeek | `my-agent` (`enp1s0`) | `FAILED` (observed), Foundation P06-owned | `9.0.2`; `zeekctl status` = crashed, no process; current logs stale since `2026-12-23 18:54 CET`. Not restarted or modified; recovery proposal prepared. |
| Optional Tracecat/Temporal Docker Compose stack | `my-server` (`/opt/tracecat/docker-compose.yml`) | `RUNNING — FUNCTIONALITY UNVERIFIED` (core health verified) | 15 running containers, 2 one-shot exited, 1 failed (MCP); API/UI HTTP 200; Postgres/Redis/MinIO healthy; Temporal SERVING with active pollers and 752 completed workflows; LiteLLM high CPU; worker healthchecks missing. Not a Wazuh dependency. |
| Temporal | `my-server` Docker | `RUNNING — FUNCTIONALITY UNVERIFIED` / checklist PARTIAL | Namespaces registered, task queue backlog 0/pollers active, workflows completing, PostgreSQL ready; 416 error lines in bursts 11:42/11:47/13:00 UTC; recent reliability not fully proven. No DB reset. |
| Tracecat | `my-server` Docker | `RUNNING — FUNCTIONALITY UNVERIFIED` | API health `{"status":"ok"}`, UI HTTP 200; worker containers running but 5 have no healthcheck; authenticated workflow/UI function not tested. |
| MCP | `my-server` Docker | `FAILED` (optional component) | `tracecat-mcp-1` exited code 1 / restarts 3; `Issuer URL must be HTTPS` (12 occurrences); last attempt 2026-10-30. Kept stopped; `/mcp` HTTP 502. |
| LiteLLM | `my-server` Docker | `RUNNING — FUNCTIONALITY UNVERIFIED` / resource finding | Container healthy/restarts 0 but CPU 51.34%, 100.84%, 99.85% across 3 samples (prior 70/100%); ~570–617 MiB RAM. Needs approved investigation; not required for Wazuh. |
| Tracecat ↔ Wazuh read-only integration | `my-server` | `PLANNED` / `UNVERIFIED` | Not attempted; no dedicated accounts/secrets/workflows created. Optional and NOT REQUIRED for core Wazuh. |
| Optional workflows (`infrastructure-health-check`, `wazuh-alert-enrichment`, `agent-status-review`, `soc-incident-create`) | `my-server` | `PLANNED` | Not implemented/tested; `approved-response` remains disabled/approval-gated. |
| Network-health collector and Wazuh ingestion path | Advanced scope | `PLANNED` | Schema/collector/rule work not implemented; no network-health event test run. |
| Advanced-specific network-health detection rules | Advanced scope | `PLANNED` | Requires separate reviewed ID allocation; Foundation IDs must not be reused. |

### Host/network/security verification

| Item | Status | Notes / evidence |
|---|---|---|
| Fedora host and libvirt topology | `VERIFIED LIVE` 2026-12-25 | Fedora 45, `7.3.9-300.fc45.x86_64`; management `wlp194s0 192.168.200.56/24`, gateway `192.168.200.1`; `virbr0 192.168.122.1/24`; libvirt `qemu:///system` default NAT network, bridge `virbr0`, DHCP `192.168.122.2–254`; running domains Ubuntu-Server/Kali/ubuntu-desktop on vnet7/vnet9/vnet10; RTC local-time warning; NTP synchronized/active. |
| `my-server` live host state | `VERIFIED LIVE` 2026-12-25 | Ubuntu 24.04.5 LTS, kernel `6.8.0-155-generic`, 4 vCPU, 7.8 GiB RAM (≈4.8 GiB used), 98G disk 42% used; `enp1s0 192.168.122.178/24`, default via `192.168.122.1`; Docker bridges `172.18–172.21.0.1/16`; NTP synchronized. |
| `my-agent` live host state | `VERIFIED LIVE` 2026-12-25 | Ubuntu 24.04.5 LTS, kernel `7.0.0-44-generic`, `enp1s0 192.168.122.208/24`, default via `192.168.122.1`; NTP synchronized; `tcpdump 4.99.4` present; SSH password auth enabled, pubkey enabled. |
| Kali internal state | `BLOCKED` / `UNVERIFIED` | `192.168.122.112` ping and TCP/22 reachable from Fedora; authenticated read-only SSH attempt denied with current lab credential; OS/interfaces/route/time not live verified. |
| Fedora → lab reachability | `VERIFIED LIVE` 2026-12-25 | `my-server`: 22/443/8080/1514/1515 reachable; 55000/9200/9300 unreachable; `my-agent:22` reachable; Kali:22 reachable. |
| Host firewall/exposure | `VERIFIED LIVE` 2026-12-25 | `my-server`: UFW inactive, firewalld inactive, nft 136 lines (Docker/libvirt tables); listeners `0.0.0.0:443,8080,1514,1515` and loopback `55000,9200,9300`. `my-agent`: `ufw status` inactive, firewalld inactive, nft 0 lines, only port 22 listening. HTTP Tracecat UI on `0.0.0.0:8080` (lab network only; no TLS termination on that listener). No firewall/Caddy change made. |
| Time synchronization baseline | `VERIFIED LIVE` for Fedora/`my-server`/`my-agent` | `System clock synchronized: yes`, `NTP service: active`; Fedora RTC local-time warning noted. Kali unverified. |
| Packet-capture visibility proof | `UNVERIFIED` / NOT RUN | No bounded PCAP capture performed. |
| Evidence package integrity | `VERIFIED LIVE` 2026-12-25 | Sanitized evidence + `SHA256SUMS`; `sha256sum -c` passes. |

## Security findings

1. **Previous credential exposure (open, rotation pending):** prior diagnostic
   output exposed a Wazuh API credential/key and Agent `001` client key. Values were
   not reproduced in this run or in evidence. Rotation is proposed separately in
   [docs/proposals/credential-rotation.md](docs/proposals/credential-rotation.md) and
   has **not** been executed without approval. See
   [docs/security-review-2026-12-25.md](docs/security-review-2026-12-25.md).
2. **Host firewalls inactive on both lab VMs:** exposure relies on the isolated
   libvirt NAT network and service listener/publishing choices. Do not expose to
   public/untrusted networks; review before any network expansion.
3. **Optional Tracecat HTTP listener and resource use:** `my-server:8080` serves the
   Tracecat UI/API over HTTP on `0.0.0.0`; LiteLLM consumes high CPU. Keep on isolated
   lab network only; investigate via approved proposal.
4. **Wazuh API loopback preserved:** `127.0.0.1:55000` only; no remote exposure.
5. **Secrets handling in this run:** credentials/tokens read into memory only; no raw
   `ossec.conf`, `client.keys`, `.env` values or private keys persisted.

## Current gaps and next actions

1. Obtain authenticated read-only Kali inventory or explicitly record Kali as
   unavailable for this verification cycle (currently `BLOCKED` by credential/access).
2. Complete Phase 00.1 route baseline (traceroute/MTR/DNS from documented vantage
   points) and a bounded packet-visibility/capture-point proof (P00-AC-03/04).
3. Approve and implement credential rotation proposal (previous exposure), plus
   review host firewall/exposure policy.
4. Decide whether optional Tracecat/Temporal extension is adopted. If retained:
   investigate Temporal error bursts and LiteLLM high CPU (approved proposal), add or
   accept missing worker healthchecks, and classify MCP as disabled/failed unless a
   secure HTTPS issuer path is approved.
5. Keep Zeek recovery Foundation Project 06-owned; prepare/approve proposal before
   any restart.
6. Implement and test network-health telemetry (`P00-AC-07/08`) and Advanced
   backup/restore test (`P00-AC-10`); only then revisit broader acceptance.
7. Optional Tracecat ↔ Wazuh integration remains `PLANNED` / NOT RUN; not required
   for core Wazuh acceptance.
8. Out-of-scope root `README.md` still contains stale statements (mandatory Suricata
   for every scenario, old Fedora address); left untouched by design.

See [docs/checklist-status.md](docs/checklist-status.md) and
[evidence/runs/P00-AGENT001-20261225T130454Z/validation/acceptance-results.md](evidence/runs/P00-AGENT001-20261225T130454Z/validation/acceptance-results.md).
