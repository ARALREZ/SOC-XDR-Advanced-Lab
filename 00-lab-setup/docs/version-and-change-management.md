# Version and Change Management — Project 00

**Reconciled:** 2026-12-26 (live verification run
`P00-FINAL-20261226T093000Z`; evidence under
[../evidence/runs/P00-FINAL-20261226T093000Z/](../evidence/runs/P00-FINAL-20261226T093000Z/);
prior 2026-12-25 run retained under
[../evidence/runs/P00-AGENT001-20261225T130454Z/](../evidence/runs/P00-AGENT001-20261225T130454Z/))

**Basis:** Foundation Project 00 version policy plus live package/hold/service
verification 2026-12-26. No upgrade, downgrade, package installation/unhold was
performed. The only live configuration changes were two reviewed additive Project 00
items with exact backups and rollback (network-health Agent localfile/collector and
Manager alert-only rule `100100`, documented in
[operational-safety-and-recovery.md](operational-safety-and-recovery.md)).

## 1. Current pinned platform baseline (live-verified 2026-12-26)

| Component | Host | Version | Pin state | Status |
|---|---|---|---|---|
| Wazuh Manager | `my-server` | `4.14.10-1` | held (`apt-mark showhold` confirmed) | `VERIFIED LIVE` 2026-12-26 |
| Wazuh Indexer | `my-server` | `4.14.10-1` | held confirmed | `VERIFIED LIVE` 2026-12-26 |
| Wazuh Dashboard | `my-server` | `4.14.10-1` | held confirmed | `VERIFIED LIVE` 2026-12-26 |
| Filebeat | `my-server` | `7.10.2-2` | held confirmed | `VERIFIED LIVE` 2026-12-26 |
| Wazuh Agent (`001`) | `my-agent` | `4.14.10-1` | held confirmed | `VERIFIED LIVE` 2026-12-26 |
| Suricata | `my-agent` | `8.0.9` | package installed | `VERIFIED LIVE` 2026-12-26 (active/enabled, EVE fresh 2026-12-26 10:38 CET; Foundation P06) |
| Zeek | `my-agent` | `9.0.2` | `/opt/zeek/bin/zeek` | `FAILED` (crashed, logs stale since 2026-12-23; Foundation P06-owned) |
| Optional Tracecat/Temporal stack | `my-server` | Tracecat `1.3.0`, Temporal `1.27.1` | Docker Compose `/opt/tracecat/docker-compose.yml` | `RUNNING — FUNCTIONALITY UNVERIFIED` (optional, not a Wazuh dependency; MCP failed; LiteLLM high CPU) |

- All central Wazuh components use the same version and patch level (`4.14.10-1`);
  Agent `001` matches. Filebeat uses its own version scheme (OSS `7.10.2` compatible
  with Indexer `4.14.10`).
- Old Wazuh `4.9.2` and Suricata `7.0.3` values are historical and not the target
  baseline.
- Disabled Wazuh APT source marker (`/etc/apt/sources.list.d/wazuh.list`) was not
  rechecked in the 2026-12-25 run; remains `DOCUMENTED FOUNDATION BASELINE`. Package
  holds were verified live.
- Agent `001` stale-PID recovery was an automatic boot-time runtime cleanup, not a
  package/version change; no manual repair was applied in this run.

Canonical references:
[Foundation version pinning policy](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/00-wazuh-installation-and-agent-deployment/docs/05-version-pinning-and-upgrade-policy.md),
[Foundation STATUS](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/00-wazuh-installation-and-agent-deployment/STATUS.md).

## 2. How pinning is implemented (Foundation-owned)

- `apt-mark hold` on `filebeat`, `wazuh-dashboard`, `wazuh-indexer`, `wazuh-manager`
  on `my-server`; `wazuh-agent` on `my-agent` — **live confirmed 2026-12-25**.
- `/etc/apt/sources.list.d/wazuh.list` contains the Wazuh source disabled with the
  `WAZUH-SOC-LAB DISABLED` marker on both VMs — documented Foundation baseline; not
  rechecked in the 2026-12-25 run.
- Foundation scripts:
  `00-wazuh-installation-and-agent-deployment/scripts/hold-wazuh-packages.sh`,
  `unhold-wazuh-packages.sh`, `verify-wazuh-versions.sh`, `verify-baseline.sh`.
- Pin state for holds was documented as confirmed on 2026-11-21 and live-confirmed
  2026-12-25; APT-source state is `DOCUMENTED FOUNDATION BASELINE`.

Do not unhold or re-enable sources casually; holds protect lab stability, they are not
an upgrade strategy.

## 3. Upgrade policy

- Upgrade only in a planned maintenance window after reading release notes and the
  official upgrade guide for the exact installed-to-target path.
- Do not run blind `apt upgrade`, `apt full-upgrade` or blanket unhold operations.
- Required preconditions from the Foundation runbook include: compatibility matrix
  review, powered-off VM snapshots of `my-server` and `my-agent` with names/timestamps
  recorded, sufficient free disk space, configuration/certificate/data backup,
  recorded service/version/agent/Indexer/Dashboard/API state and console access.
  Presence of the optional Tracecat/Temporal stack on `my-server` was verified live on
  2026-12-25; do not disrupt its containers/volumes during a maintenance window, but
  do not make Wazuh operation or recovery depend on it.
- Follow the official component order (Indexer → Manager/Filebeat adjustments →
  Dashboard → Agents, per the Foundation policy) and verify each stage.
- Reapply holds and source policy after verified completion.

**Do not upgrade or reinstall the platform merely to reconcile documentation.**
Documentation reconciliation is not a change reason.

Reference:
[Foundation upgrade and rollback runbook](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/00-wazuh-installation-and-agent-deployment/docs/09-upgrade-and-rollback-runbook.md).

## 4. Rollback and recovery policy

- Stop the upgrade if health checks fail, Agent connectivity does not recover, custom
  detections regress, or Indexer/Dashboard cannot be restored within the window.
- Prefer the official version-specific rollback where supported; VM snapshot
  restoration is the lab recovery path when package rollback is unsupported or
  unreliable.
- Restore Manager and Agent snapshots as a coordinated pair unless official
  compatibility guidance permits the mixed versions.
- Prohibited shortcuts: `git reset --hard`, `git clean`, global stash, `docker system
  prune`, volume deletion, broad Docker cleanup, deleting `/var/ossec`, or assuming
  package versions alone restore Indexer data/certificates.
- No successful rollback may be claimed until services, Agent `001`, Dashboard,
  Indexer and project regressions are rechecked.

## 5. Change control for Advanced Project 00

Any Advanced-side change (configuration, integration, workflow, collector, host
change) requires:

1. A stated reason tied to an acceptance criterion and a demonstrated gap.
2. Read-only inspection first and a backup of every exact file to be touched, with
   checksum (`sha256sum`) and a known restore path.
3. A minimal additive change; never overwrite full `ossec.conf` or unrelated config.
4. Review of blast radius, privilege, resource impact and rollback.
5. Explicit operator approval before any host-level change, package install or
   service restart.
6. Post-change verification and sanitized evidence with timestamps, host, command and
   result.
7. Documentation updates kept consistent across README, STATUS, inventory, plan and
   verification records.

Changes to the shared Wazuh platform or existing detection/response logic must be
handled in the Foundation repository first with its own backup, rollback and
regression validation.

## 6. Service health and host inventory maintenance

- Verify service state and Agent `001` status before and after any maintenance
  window.
- Record health checks with UTC time, host and command output; do not reuse old
  snapshots as current state.
- Update `inventory/hosts.md` with verification date whenever an address, OS,
  interface, version or role changes.
- Keep Foundation and Advanced inventories consistent; where they differ, resolve
  with evidence and record the discrepancy rather than picking arbitrarily.

## 7. Backup and restoration references (evidence exists in Foundation)

- **Staged backup/restore test (2026-12-04):** `/var/ossec/etc/local_internal_options.conf`
  copied and restored into a separate test directory; original, backup and restored
  SHA256 matched; active file not overwritten and no service restart. See Foundation
  `evidence/backup-restore-2026-12-04/`.
- **Active-path restore test (2026-12-17):** `p00-active-restore-20261217T081707Z`
  backed up the active file, applied a comment-only canary, restored the active path,
  verified metadata/hashes, restarted Manager and confirmed Agent `001` reconnected.
  Scope limitation: the file contained comments only, so functional tuning rollback
  is not validated. See Foundation `evidence/active-restore-2026-12-17/`.
- **Upgrade/rollback:** not executed in the documented Foundation evidence; remains
  `UNVERIFIED`/not claimed.
- **2026-12-25 run:** no package/service/config change; Agent `001` auto-recovered on
  boot without manual repair; no new host backup needed. Prior session Compose backup
  path/hash recorded in
  [../evidence/runs/P00-AGENT001-20261225T130454Z/backups/README.md](../evidence/runs/P00-AGENT001-20261225T130454Z/backups/README.md).
  Stale PID pre-deletion backup gap documented; credential-rotation proposal pending
  approval.

These are Foundation results; Advanced Project 00 does not re-claim or re-run them.
Advanced-specific backup/recovery (collector config; optional future Tracecat
workflow exports) is `PLANNED` and untested.
