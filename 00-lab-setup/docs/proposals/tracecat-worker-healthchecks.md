# Change Proposal — Tracecat Worker/Executor Healthchecks

**Status:** `BLOCKED` pending approval — **not executed**  
**Raised:** 2026-12-25 (`P00-AGENT001-20261225T130454Z`)  
**Owner:** Optional Tracecat extension owner

## 1. Root cause

Five running optional Tracecat containers have no Docker healthcheck configured:
`tracecat-worker-1`, `tracecat-background-worker-1`, `tracecat-agent-worker-1`,
`tracecat-agent-executor-1`, `tracecat-executor-1` (`has_healthcheck=no`,
`health=none`). Their process state is running/restarts 0, but health cannot be
assessed automatically. MCP is separately failed/exited; exited one-shots
(`migrations`, `minio-init`) are expected and not targeted.

## 2. Evidence

- `my-server/docker-networks-volumes-health.txt`
- `my-server/temporal-tracecat-focused.txt`
- Prior session compose patch/backup:
  `evidence/P00-20261225T114436Z/before/compose-backup-and-patch.txt` (baseline
  backup path and SHA-256 recorded in `backups/README.md`)

## 3. Minimal proposed change

Add lightweight, read-only process/worker healthchecks to the five services in
`/opt/tracecat/docker-compose.yml` (or document an approved external probe if image
lacks a suitable command), using image-provided tooling without installing packages.
No changes to Wazuh, Caddy, firewall, databases or the failed MCP service.

## 4. Service impact

Containers would be recreated/restarted by Compose to apply healthchecks, causing
brief optional Tracecat worker interruption. Wazuh Foundation and Agent `001` are
unaffected; they must remain operational without this stack.

## 5. Backup

Backup `/opt/tracecat/docker-compose.yml` exactly with metadata and SHA-256 before
edit; existing prior backup is `/var/backups/p00-remediation-P00-20261225T114436Z/docker-compose.yml.orig`
(SHA-256 `81283777a984e30a9035ad3b13c72c02a3b16704edb043fac9a6bf573431360c`).

## 6. SHA-256

- No new hash fabricated; record new backup and modified Compose SHA-256 at execution.

## 7. Rollback

Restore the exact Compose backup, recreate only affected optional services with the
approved Compose command (no `down -v`/volume deletion), confirm Wazuh service/event
delivery unaffected.

## 8. Validation plan

- `docker inspect` shows healthcheck configured; containers reach `healthy` (or
  documented `unhealthy` with reason) without restart loops; restarts remain 0.
- Tracecat API/UI health 200; Temporal workflows continue; Postgres/Redis/MinIO
  still healthy; LiteLLM CPU observed.
- Verify Wazuh core services and one harmless event delivery are unchanged; no
  secrets in compose diff/evidence.
