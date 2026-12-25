# Acceptance Results — P00-AGENT001-20261225T130454Z

**Run:** 2026-12-25T13:04:54Z–13:25Z UTC  
**Scope:** Agent `001` post-recovery verification, real event-delivery test, read-only
infrastructure checks and Project 00 documentation closeout.  
**Overall Project 00 status:** **IN PROGRESS — NOT ACCEPTED** (mandatory acceptance
criteria remain partial/unrun).

## 1. P00 checklist results

Status values: `PASS`, `PARTIAL`, `FAIL`, `BLOCKED`, `NOT RUN`.

| ID | Requirement | Result | Evidence and notes |
|---|---|---|---|
| P00-01 | Host inventory and topology | **PARTIAL** | Fedora, `my-server`, `my-agent` OS/kernel/interfaces/routes/time/resources verified live; libvirt NAT network and vnet mapping verified. Kali ping/TCP22 verified from Fedora, but authenticated Kali inventory was denied, so its internal OS/interface/route/time state is `UNVERIFIED`. Evidence: `metadata/host-baseline.md`, `metadata/fedora-libvirt-time.txt`, `my-server/host-state.txt`, `my-agent/agent-after.txt`, `validation/kali-readonly-check.txt`. |
| P00-02 | Wazuh version baseline | **PASS** | Manager/Indexer/Dashboard `4.14.10-1` held; Filebeat `7.10.2-2` held; Agent `4.14.10-1` held and active. Evidence: `my-server/wazuh-health.txt`, `my-server/host-state.txt`, `my-agent/agent-after.txt`. |
| P00-03 | Manager, Indexer and Dashboard health | **PASS** | Services active/enabled; Manager daemons running; Indexer cluster `green`, 1 node, 146 active shards, 0 unassigned, pending tasks 0; Dashboard HTTPS 302 local and on `192.168.122.178:443`; unauth API 401, authenticated read-only API 200. Limitation: visual authenticated Dashboard UI login not performed. Evidence: `my-server/wazuh-health.txt`, `my-server/wazuh-api-auth.txt`, `my-server/host-state.txt`. |
| P00-04 | Agent 001 identity and communication | **PASS** | Agent `001` name `my-agent` (`192.168.122.208`) Active; `wazuh-agent` active/enabled; `wazuh-agentd` PID `1276`; stale `-1266.pid` absent; state `connected`, fresh keepalive/ack, `msg_buffer=0`; established TCP to `192.168.122.178:1514`. Evidence: `my-agent/agent-before.txt`, `my-agent/agent-after.txt`, `my-server/agent-control-before.txt`, `my-server/agent-control-after.txt`. |
| P00-05 | Real Agent-to-Manager event delivery | **PASS** | Harmless failed SSH login for non-existent user `p00-001-evt-20261225T130637Z` generated at `2026-12-25T13:06:38Z` from `192.168.122.1` to `my-agent:22`; endpoint journald lines at `14:06:38.607905+01:00`/`.620506+01:00`; Manager `alerts.json` exactly 1 alert, rule `5710`, level 5, alert ID `1798203999.1780893`, timestamp `2026-12-25T13:06:39.722+0000`; Indexer exact lookup exactly 1 hit (`_id cAVPraIBPiAo1PebjYIv`), no duplicate. Evidence: `my-agent/event-generation.txt`, `my-agent/agent-logs.txt`, `my-server/event-receipt.txt`, `my-server/indexer-event-check.txt`. |
| P00-06 | Filebeat output | **PASS** | Filebeat active/enabled; `test config` = `Config OK`; `test output` DNS/TLS/talk OK, server `7.10.2`; registry fresh (`Dec 25 13:07`); no recent error lines; indexed alert confirms pipeline delivery. Evidence: `my-server/wazuh-health.txt`, `my-server/indexer-event-check.txt`. |
| P00-07 | Docker Compose inventory | **PASS** | `tracecat` Compose project at `/opt/tracecat/docker-compose.yml`; 15 running containers, 2 exited one-shots (`migrations`, `minio-init`), 1 failed optional container (`tracecat-mcp-1`); 5 project networks and 5 volumes inventoried without modification. Evidence: `my-server/docker-inventory.txt`, `my-server/docker-networks-volumes-health.txt`. |
| P00-08 | Tracecat API and UI | **PASS** | Caddy root `/` HTTP 200 (UI HTML), `/api/health` HTTP 200 `{"status":"ok"}`, `/mcp` HTTP 502; `api`, `ui`, Postgres, Redis, MinIO, LiteLLM containers running/healthy; 5 Tracecat worker/executor containers running (no healthcheck); LiteLLM CPU high (51–101% samples). Limitation: no authenticated workflow/UI functional test; functional depth remains `RUNNING — FUNCTIONALITY UNVERIFIED`. Evidence: `my-server/exposure.txt`, `my-server/temporal-tracecat-focused.txt`, `my-server/litellm-mcp-temporal-recent.txt`. |
| P00-09 | Temporal processing and persistence | **PARTIAL** | Cluster health `SERVING`; namespaces `temporal-system` and `default` registered; task queue `tracecat-task-queue` backlog 0 with active workflow/activity pollers; 752 workflows completed/incrementing (`semantic-search-dispatch` every 10 s); Temporal PostgreSQL accepting connections. However, logs show 416 error lines in bursts at 11:42 (1), 11:47 (34) and 13:00 UTC (381), including matching-engine/task-queue lock and context-canceled errors; recent post-13:01:30 scan returned 0 error lines, but reliability is not fully proven. No DB reset/recreation performed. Evidence: `my-server/temporal-tracecat-focused.txt`, `my-server/temporal-errors.txt`, `my-server/temporal-tracecat.txt`, `my-server/litellm-mcp-temporal-recent.txt`. |
| P00-10 | MCP investigation and classification | **PASS** | Root cause confirmed: `Issuer URL must be HTTPS` (12 occurrences); `tracecat-mcp-1` exited with code 1, restarts 3, last finished 2026-10-30; kept stopped; classified optional `FAILED` component, not repaired. Evidence: `my-server/temporal-tracecat-focused.txt`, `my-server/temporal-tracecat.txt`. |
| P00-11 | Caddy exposure | **PASS** | Caddy publishes `0.0.0.0:8080->8080/tcp`; 443 Wazuh Dashboard node listener; 8080 HTTP route `/` 200 and `/api/health` 200, `/mcp` 502; `my-server` UFW/firewalld inactive with 136 nft lines (Docker/libvirt tables); Fedora reaches `my-server:22/443/8080/1514/1515`; `55000/9200/9300` unreachable from Fedora; `my-agent` UFW inactive, 0 nft lines. No firewall/Caddy change made. Evidence: `my-server/exposure.txt`, `metadata/fedora-libvirt-time.txt`, `my-agent/adv01-readiness.txt`. |
| P00-12 | Wazuh API security | **PASS** | Listener bound `127.0.0.1:55000` only; loopback unauthenticated request HTTP 401; direct Fedora TCP/55000 unreachable; authenticated read-only API calls over loopback returned HTTP 200 with credentials/token handled in memory only and never persisted. Binding unchanged. Evidence: `my-server/exposure.txt`, `my-server/indexer-event-check.txt`, `my-server/wazuh-api-auth.txt`, `metadata/fedora-libvirt-time.txt`. |
| P00-13 | Tracecat–Wazuh integration status | **NOT RUN** | Optional extension; no integration, dedicated accounts, connector secrets or workflows were created or tested because that is outside this task's authorization and not required for the core Wazuh Foundation. Remains `PLANNED`/`UNVERIFIED`. Evidence: `my-server/temporal-tracecat-focused.txt` (stack inventory only). |
| P00-14 | Missing healthchecks | **PARTIAL** | Core Wazuh services and most containers have active healthchecks; 5 Tracecat worker/executor containers (`tracecat-worker-1`, `tracecat-background-worker-1`, `tracecat-agent-worker-1`, `tracecat-agent-executor-1`, `tracecat-executor-1`) have `has_healthcheck=no` and `health=none`; MCP exited/no healthcheck. Prior compose backup/patch exists in prior evidence; no further Compose modification was authorized or performed. Evidence: `my-server/docker-networks-volumes-health.txt`, prior `evidence/P00-20261225T114436Z/before/compose-backup-and-patch.txt`. |
| P00-15 | Backup and rollback documentation | **PARTIAL** | Existing Foundation backup/restore references and documentation are preserved; prior-session host backup of `/opt/tracecat/docker-compose.yml` is recorded outside Git evidence. No host changes were made this run so no new host backup was required. Evidence gap: no pre-deletion backup/SHA-256 exists for the auto-removed stale PID file. Advanced-specific backup/restore test remains unrun. Evidence: `backups/README.md`, `my-agent/backup-artifacts-search.txt`, `my-agent/pid-state-before.txt`. |
| P00-16 | Evidence and SHA-256 verification | **PASS** | Sanitized evidence retained under this run directory; `SHA256SUMS` generated over all retained evidence; `sha256sum -c SHA256SUMS` passed (see final report). Evidence: `SHA256SUMS`, `metadata/checksum-verification.txt`. |
| P00-17 | Documentation consistency | **PASS** | Project 00 docs under permitted `00-lab-setup/` scope updated consistently with live results, labels, limitations and links; out-of-scope root README stale statements remain explicitly noted. Evidence: final Git review. |
| P00-18 | Scoped Git review | **PASS** | `git status`/`git diff --check`/relative-link check/secret scan performed on Advanced repo; only `00-lab-setup/` content edited by this task, pre-existing files outside scope preserved, Foundation repository untouched; no stage/commit/push. Evidence: `metadata/git-closeout.txt` and final report. |

### P00 checklist metrics

- Fully validated `PASS`: **13 / 18 = 72.2%**
- `PARTIAL`: 4; `NOT RUN`: 1 (optional integration); `FAIL`: 0; `BLOCKED`: 0
- Weighted (PASS = 1, PARTIAL = 0.5): **(13 + 2) / 18 = 83.3%**
- Core Wazuh Foundation checklist subset (`P00-02`–`P00-06`, `P00-12`):
  **6 / 6 = 100%**

## 2. Project 00 plan acceptance criteria (P00-AC-01..12)

| ID | Requirement | Result | Notes / evidence |
|---|---|---|---|
| P00-AC-01 | Host and network inventory is accurate | **PARTIAL** | Three hosts live-verified; Kali reachability only (authenticated inventory denied); no packet visibility proof. |
| P00-AC-02 | Fedora/libvirt topology is understood | **PASS** | `virsh -c qemu:///system`: default NAT network, `virbr0` `192.168.122.1/24`, DHCP `192.168.122.2–254`; vnet7/9/10 map to Ubuntu-Server/Kali/ubuntu-desktop. Evidence: `metadata/fedora-libvirt-time.txt`. |
| P00-AC-03 | Route baseline is reproducible | **PARTIAL** | Fedora route/`ip route get` and ping/TCP matrix captured; my-agent/my-server routes captured; no traceroute/MTR/DNS baseline from all documented vantage points and Kali internal route not captured. |
| P00-AC-04 | Packet capture point is valid | **NOT RUN** | No bounded PCAP/known-flow capture performed; visibility decision remains open. |
| P00-AC-05 | Wazuh foundation is healthy | **PASS** | Live service/indexer/API/Dashboard/Filebeat/Agent checks and one correlated real event. |
| P00-AC-06 | Optional Tracecat reads Wazuh data securely | **NOT RUN** | Optional extension not implemented/tested; not required for core Wazuh. |
| P00-AC-07 | Failure paths are handled | **NOT RUN** | Invalid credentials/timeout/empty/malformed integration tests not run; only Wazuh unauth 401 and MCP startup failure observed, not a full test matrix. |
| P00-AC-08 | Network health event reaches Wazuh | **NOT RUN** | Network-health collector/schema/detection not implemented. |
| P00-AC-09 | Optional workflow actions are auditable | **NOT RUN** | Optional Tracecat workflow integration not adopted/tested. |
| P00-AC-10 | Backup and recovery are tested | **NOT RUN** | Advanced-specific backup/restore test not performed; Foundation historical references only; stale PID backup gap recorded. |
| P00-AC-11 | Documentation matches reality | **PASS** | Project 00 docs updated with verified live state, labels, gaps; root README out-of-scope stale note preserved. |
| P00-AC-12 | Git changes are reviewed | **PASS** | Scoped diff/status, `git diff --check`, link and secret checks passed; no secret/unrelated changes; no stage/commit/push. |

### Acceptance-criteria progress

- Mandatory rows (excluding optional `P00-AC-06`, `P00-AC-09`): 10 rows.
- Fully `PASS`: 4 / 10 = **40.0%**; `PARTIAL`: 2; `NOT RUN`: 4.
- Weighted (PASS = 1, PARTIAL = 0.5): 5 / 10 = **50.0%**.
- All 12 rows including optional: strict PASS 4 / 12 = **33.3%**; weighted 5 / 12 = **41.7%**.
- Therefore Project 00 cannot be marked COMPLETE; remaining work is listed in final
  report section 20 and `../STATUS.md`.
