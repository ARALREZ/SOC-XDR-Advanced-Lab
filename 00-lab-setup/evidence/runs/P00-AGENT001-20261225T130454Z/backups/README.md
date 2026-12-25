# Backups — P00-AGENT001-20261225T130454Z

## Host backup status for this run

**No host configuration change was made during this run**, so no new host backup was
created. Agent `001` was already recovered before the session began (automatic
`wazuh-control` stale-PID cleanup during the VM reboot at 2026-12-25 12:44 CET), and
repair steps were not re-applied.

## Agent 001 stale PID backup gap

- The stale file referenced in the prior findings was
  `/var/ossec/var/run/wazuh-agentd-1266.pid`.
- By the time this session performed pre-change verification, that file was already
  absent: `wazuh-control` logged at `2026-12-25 12:44:21 CET` that it was deleting
  `.../wazuh-agentd-1266.pid` because it was unused, and `wazuh-agentd` started as
  PID `1276`.
- No pre-deletion backup or SHA-256 (`my-agent/pid-backup.sha256`) exists and none is
  fabricated. `my-agent/backup-artifacts-search.txt` records the search for backup
  artifacts and the result (no stale-PID backup found).
- Evidence: `my-agent/pid-state-before.txt`, `my-agent/backup-artifacts-search.txt`.

## Existing host backup outside Git evidence

From the prior authorized run (`P00-20261225T114436Z`, recorded in
`evidence/P00-20261225T114436Z/before/compose-backup-and-patch.txt`):

- Path: `/var/backups/p00-remediation-P00-20261225T114436Z/docker-compose.yml.orig`
  (root-owned, mode `644`, size 48035 bytes) on `my-server`.
- SHA-256: `81283777a984e30a9035ad3b13c72c02a3b16704edb043fac9a6bf573431360c`
  for both the original `/opt/tracecat/docker-compose.yml` and the backup copy at
  the time of that prior patch.
- That backup belongs to the previous session's Compose healthcheck change and was not
  created, modified or re-validated as a restore test in this run.

## Policy

- Host backups remain outside Git evidence and outside the repository.
- Never back up `client.keys` or credential archives into evidence; never commit
  secrets.
- Recovery references for the Foundation platform remain in
  `docs/operational-safety-and-recovery.md` and
  `docs/version-and-change-management.md`.
- Any future approved host change must take a timestamped metadata-preserving backup
  of the exact file and record its SHA-256 before editing, along with a tested
  rollback path.
