# Change Proposal — LiteLLM High CPU and Temporal Error-Burst Investigation

**Status:** `BLOCKED` pending approval — **not executed**  
**Raised:** 2026-12-25 (`P00-AGENT001-20261225T130454Z`)  
**Owner:** Optional Tracecat/Temporal extension owner

## 1. Root cause

Not determined in this run.

- **LiteLLM:** container `tracecat-litellm-1` is running/healthy/restarts 0, but CPU
  samples were 51.34%, 100.84%, 99.85% at ~2 s intervals (~570–617 MiB RAM) on a
  4-vCPU host also running Wazuh and Temporal; prior evidence also showed 70–100%.
  Suspected idle loop/model config/background work; requires read-only profiling/log
  analysis.
- **Temporal:** cluster is `SERVING`, namespaces registered, task queue backlog 0
  with active pollers, 752 workflows completed/incrementing, PostgreSQL ready, but
  416 error lines appeared in bursts at 11:42 (1), 11:47 (34), 13:00 (381) UTC,
  including matching-engine/task-queue lock and `context canceled` samples. Recent
  post-13:01:30 UTC scan returned 0 lines/errors, but reliability is not fully proven.
  Do not reset/recreate databases.

## 2. Evidence

- `my-server/litellm-mcp-temporal-recent.txt`
- `my-server/temporal-tracecat-focused.txt`
- `my-server/temporal-tracecat.txt`
- `my-server/temporal-errors.txt`
- `my-server/docker-networks-volumes-health.txt`

## 3. Minimal proposed change

Read-only investigation first: collect sanitized LiteLLM config/process behavior
(without printing env/secrets), Temporal error context and host load over a bounded
window. Only after root cause is identified and separately approved, apply minimal
config/resource fix (for example correct LiteLLM worker/model settings, or address
Temporal persistence/startup contention) without changing Wazuh, firewall or data
retention. Do not disable TLS/auth, prune volumes or reset/recreate Temporal
databases. If optional stack is not adopted, leave it untouched or plan an approved
shutdown after confirming Wazuh independence.

## 4. Service impact

Optional Tracecat/Temporal stack performance/availability only; Wazuh Foundation
must remain operational independently. A future restart could briefly interrupt
optional workflows but must not touch Wazuh services or Docker volumes.

## 5. Backup

Before any config edit: timestamped metadata-preserving backup and SHA-256 of exact
Compose/env/config files (secrets remain protected outside Git/evidence). Existing
Compose backup: `/var/backups/p00-remediation-P00-20261225T114436Z/docker-compose.yml.orig`
(SHA-256 `81283777a984e30a9035ad3b13c72c02a3b16704edb043fac9a6bf573431360c`). For DB,
take/restore via approved snapshot/backup plan, never broad volume deletion.

## 6. SHA-256

- No new hash fabricated; record new backup/modified file SHA-256 at execution time.
  Do not publish secret values.

## 7. Rollback

Restore exact backed-up config, restart only affected optional container(s) via
approved Compose flow, confirm prior state; if DB change is ever approved, use its
separate tested restore plan. Leave Wazuh untouched.

## 8. Validation plan

- Bounded CPU samples show LiteLLM load acceptable (document before/after) and host
  load stable; no Wazuh latency/event-delivery degradation.
- Temporal health SERVING, namespaces/task queue pollers active, PostgreSQL ready,
  workflow completion continues; error-burst rate documented and root cause addressed
  or explicitly accepted as limitation.
- Re-run Tracecat API/UI health and a harmless Wazuh event delivery test; no secrets
  in logs/evidence; no data loss.
