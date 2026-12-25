# Change Proposal — MCP Startup Failure (`Issuer URL must be HTTPS`)

**Status:** `BLOCKED` pending approval — **not executed**; optional component kept
stopped/failed  
**Raised:** 2026-12-25 (`P00-AGENT001-20261225T130454Z`)  
**Owner:** Optional Tracecat extension owner

## 1. Root cause

`tracecat-mcp-1` fails startup because the configured public API URL/issuer uses
HTTP; the MCP server requires HTTPS (`Issuer URL must be HTTPS`). Container exited
code 1, restart count 3, last finish `2026-10-30T14:22:59Z`; `/mcp` returns HTTP 502.

## 2. Evidence

- `my-server/temporal-tracecat-focused.txt`
- `my-server/temporal-tracecat.txt`
- `my-server/litellm-mcp-temporal-recent.txt`
- `my-server/docker-networks-volumes-health.txt`
- [../security-review-2026-12-25.md](../security-review-2026-12-25.md) S-04

## 3. Minimal proposed change

Preferred: configure a valid HTTPS public API/issuer endpoint for MCP via an approved
TLS-terminated route with trusted certificate and matching configuration, then start
MCP. Do **not** weaken TLS/authentication validation or switch issuer checks off. If
HTTPS issuer cannot be provided on the isolated lab, leave MCP stopped/`FAILED` and
exclude it from optional acceptance; MCP is not required for core Wazuh.

## 4. Service impact

Optional Tracecat MCP integration outage only; restarting MCP does not affect Wazuh
Manager/Agent/Indexer/Dashboard. Caddy/Compose changes would affect optional stack
and must be scheduled.

## 5. Backup

Backup `/opt/tracecat/docker-compose.yml` and any MCP/Caddy configuration file before
change with metadata-preserving copy and SHA-256; keep secrets in secret store, not
Git/evidence. Prior host backup of the Compose file exists at
`/var/backups/p00-remediation-P00-20261225T114436Z/docker-compose.yml.orig`
(SHA-256 `81283777a984e30a9035ad3b13c72c02a3b16704edb043fac9a6bf573431360c`).

## 6. SHA-256

- Current run created no new backup/change; no new hash fabricated. Record new
  backup/changed-config SHA-256 at execution time.

## 7. Rollback

Restore backed-up Compose/config, stop MCP container again, restore prior published
route; confirm `/mcp` returns to prior 502/stopped state and core Wazuh/other
containers remain healthy.

## 8. Validation plan

- MCP starts without `Issuer URL must be HTTPS`; no TLS/auth weakening introduced.
- Confirm approved TLS issuer/certificate chain validates; `/mcp` responds as
  designed and no secrets appear in logs/evidence.
- Verify core Wazuh event delivery and Tracecat API/UI health remain unaffected.
- If validation fails, revert and keep MCP stopped.
