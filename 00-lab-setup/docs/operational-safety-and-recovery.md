# Operational Safety and Recovery — Project 00

**Reconciled:** 2026-12-25 (live read-only verification run
`P00-AGENT001-20261225T130454Z`; evidence under
[../evidence/runs/P00-AGENT001-20261225T130454Z/](../evidence/runs/P00-AGENT001-20261225T130454Z/))

**Status:** safety and recovery policies derived from the canonical Foundation
documentation plus findings from the 2026-12-25 read-only run. No host change,
credential rotation, service restart, firewall/Caddy/Compose change or Advanced
backup/restore test was performed in that run (Agent `001` had already auto-recovered
during boot before the session). Optional Tracecat/Temporal stack function remains
`RUNNING — FUNCTIONALITY UNVERIFIED`; MCP is `FAILED`/stopped.

This document states the boundaries that apply to all Advanced Project 00 work. It
does not add new host changes or claim that recovery tests were re-executed.

## 0. 2026-12-25 safety and recovery findings

- **Agent `001` stale PID:** prior outage involved
  `/var/ossec/var/run/wazuh-agentd-1266.pid` referencing unrelated PID 1266. Live
  timeline: VM reboot 2026-12-25 12:44:14 CET; `wazuh-control` removed unused stale
  PID file at 12:44:21 CET; `wazuh-agentd` started as PID `1276` at 12:44:22 CET;
  service active 12:44:24 CET. **No manual deletion/restart by this task.** No
  pre-deletion backup/SHA-256 exists because removal occurred automatically before
  the run (evidence gap documented; see
  [../evidence/runs/P00-AGENT001-20261225T130454Z/backups/README.md](../evidence/runs/P00-AGENT001-20261225T130454Z/backups/README.md)).
- **Future stale-PID handling if it recurs (proposal only, requires approval):**
  verify PID ownership/daemon state, stop and take a metadata-preserving root-only
  backup of the exact stale PID file with SHA-256, remove only confirmed stale PID
  file, restart `wazuh-agent` via systemd once, verify new PID/connection/event
  delivery. Do not kill unrelated processes or repeatedly restart.
- **Credential exposure:** previous diagnostic output displayed a Wazuh API
  credential/key and Agent `001` client key. Values were not reproduced in this run.
  Rotation requires separate approval; see
  [security-review-2026-12-25.md](security-review-2026-12-25.md) and
  [proposals/credential-rotation.md](proposals/credential-rotation.md).
- **Firewall/exposure:** both VMs have host firewalls inactive (`my-server`: UFW/
  firewalld inactive, 136 nft lines from Docker/libvirt tables; `my-agent`: UFW/
  firewalld inactive, 0 nft lines). Exposure relies on isolated libvirt NAT.
  `my-server` listens on lab interfaces 443/8080/1514/1515; API/Indexer
  55000/9200/9300 remain loopback-only. Tracecat UI/API on 8080 is HTTP only.
- **Optional stack:** MCP fails with `Issuer URL must be HTTPS` and is stopped;
  LiteLLM sampled high CPU (51–101%); five Tracecat worker/executor containers lack
  healthchecks; Temporal error bursts observed. Do not repair/restart/recreate without
  approval; proposals exist under `docs/proposals/`.
- **Zeek:** Foundation P06-owned Zeek `9.0.2` is crashed/stale; not restarted.

## 1. Access and exposure principles

- Keep management access restricted to the isolated lab network and authorized
  operators. Never expose SSH, Wazuh Dashboard, Indexer or Wazuh API to the Internet.
- The Wazuh API (`TCP/55000`) is documented bound to `127.0.0.1` only. Do not change
  the bind address or expose TCP/55000 externally to simplify an integration.
- Direct API administration from Fedora uses an SSH local forward such as
  `ssh -N -L 55000:127.0.0.1:55000 aralrez@192.168.122.178` and then
  `https://127.0.0.1:55000`; keep the tunnel session controlled and close it when
  done.
- Restrict operational use of Agent enrollment TCP/1515 to the lab network; review any
  broader exposure separately rather than changing policy ad hoc.
- Dashboard HTTPS (`TCP/443`) and Agent event receiver (`TCP/1514`) are documented on
  `0.0.0.0` in the Foundation baseline. Do not broaden exposure further without an
  approved review.
- Do not weaken authentication or firewall policy for documentation convenience.
- Record console/out-of-band recovery paths before any change that could affect remote
  access (firewall, SSH policy, Active Response).

Reference:
[Foundation network exposure and hardening](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/00-wazuh-installation-and-agent-deployment/docs/08-network-exposure-and-hardening.md).

## 2. Least privilege and credentials

- If the optional Tracecat ↔ Wazuh integration is later implemented, use dedicated,
  least-privilege accounts beginning with read-only permissions. Tracecat/Temporal
  are not required for Wazuh foundation operation.
- Store secrets in the appropriate secret store (for example Tracecat secrets), never
  in Git, scripts, screenshots, command arguments, evidence or Markdown.
- Never print, copy or commit `/var/ossec/etc/client.keys`, API passwords, tokens,
  private keys, certificates or installer credential archives.
- 2026-12-25 run control: Wazuh API credentials were read from the root-only archive
  `/home/aralrez/wazuh-install-files.tar` into process memory; only sanitized HTTP
  status/fields were saved. No token/password values appear in evidence/docs.
- Record the prior exposure of a Wazuh API credential/key and Agent `001` client key
  as open security finding S-01; rotation proposal is
  [proposals/credential-rotation.md](proposals/credential-rotation.md). Do not rotate
  without approval.
- Redact sensitive IPs/identifiers where not needed; preserve originals privately and
  work on sanitized copies.
- Preserve existing users/credentials; do not rotate or disable accounts without a
  verified change and rollback.

## 3. Configuration ownership and safe change

- Foundation repository owns Wazuh installation, pinned packages, existing Agent
  enrollment, existing rules/decoders and Active Response validation.
- Never replace a full `ossec.conf` with a fragment. Inspect current configuration,
  take a timestamped backup of the exact file with SHA-256, merge only the minimum
  additive fragment, validate, and record rollback.
- Never modify custom Wazuh rules, custom rule IDs or Active Response configuration as
  part of Project 00 documentation or infrastructure work.
- Do not change detection thresholds or enable a firewall-block/host-isolation action
  from Project 00.
- Time-synchronize hosts before comparing timestamps across PCAP, journald, Auditd
  and Wazuh (and Tracecat only if optional integration is implemented).

## 4. Docker and optional-service preservation

- Live read-only inspection on 2026-12-25 observed the independent optional
  Tracecat/Temporal Docker Compose stack (`tracecat`, `/opt/tracecat/docker-compose.yml`):
  Tracecat `1.3.0`, Temporal `1.27.1`, PostgreSQL, Redis, MinIO, Caddy and worker
  containers/named volumes. Inventory and core health were verified; full function
  remains `RUNNING — FUNCTIONALITY UNVERIFIED`. MCP is `FAILED`/exited
  (`Issuer URL must be HTTPS`), LiteLLM samples showed high CPU (51–101%), and five
  worker/executor containers lack healthchecks.
- Tracecat and Temporal are **not mandatory dependencies** of the Wazuh infrastructure.
  The Wazuh foundation must remain operational if they are stopped or removed in a
  future approved change.
- Do not run `docker system prune`, `docker volume prune`, `docker compose down -v`,
  broad container/network/volume deletion or indiscriminate re-creation.
- Inspect existing containers, Compose projects, networks and volumes read-only before
  any integration change.
- Do not disrupt running containers or volumes during approved Wazuh maintenance;
  however, do not make Wazuh recovery depend on Tracecat/Temporal availability.
- Prior session Compose backup is outside Git evidence at
  `/var/backups/p00-remediation-P00-20261225T114436Z/docker-compose.yml.orig`
  (SHA-256 `81283777a984e30a9035ad3b13c72c02a3b16704edb043fac9a6bf573431360c`);
  no further Compose edit was made in the 2026-12-25 run.

References:
[Foundation P00 overview](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/00-wazuh-installation-and-agent-deployment/docs/00-overview-and-topology.md)
and [Foundation upgrade runbook](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/00-wazuh-installation-and-agent-deployment/docs/09-upgrade-and-rollback-runbook.md).

## 5. Backup and recovery references

| Foundation evidence | Scope | Limitation |
|---|---|---|
| Staged backup/restore 2026-12-04 | `/var/ossec/etc/local_internal_options.conf` copied and restored into a separate test directory; hashes matched | Active configuration not overwritten; no service restart; staged test only |
| Active-path restore 2026-12-17 (`p00-active-restore-20261217T081707Z`) | Active file backed up, comment canary applied, restored, metadata verified, Manager restarted, Agent `001` reconnected | Target file contained comments only; does not validate functional tuning rollback |
| Upgrade/rollback runbook | Documented procedure with snapshots and rollback decision points | Not executed; `UNVERIFIED` |

Advanced-specific backup scope still `PLANNED`/not tested:
- Advanced configuration fragments and collector scripts.
- Evidence manifests and SHA256SUMS for accepted tests (2026-12-25 run evidence has
  `SHA256SUMS` and verified copy; see
  [../evidence/runs/P00-AGENT001-20261225T130454Z/](../evidence/runs/P00-AGENT001-20261225T130454Z/)).
- Optional future Tracecat workflow exports/configuration, only if integration is
  implemented and accepted.
- Evidence gap: auto-removed stale PID file `wazuh-agentd-1266.pid` has no
  pre-deletion backup/hash; documented in `backups/README.md`, not fabricated. A
  future approved change must back up exact files before edit.

Host backups stay separate from Git evidence and must never include `client.keys`,
credential archives or secret `.env` values.

Recovery responsibilities:
- Operator/owner of the lab maintains VM snapshots and configuration backups.
- Any restore must be verified with service health, Agent connectivity and telemetry
  ingestion checks before declaring recovery.
- Document single points of failure: the current single-Manager/single-Indexer
  all-in-one topology is **not** high availability (HA). Do not describe it as HA.
- Do not delete `/var/ossec` as a cleanup shortcut; do not assume package version
  restoration alone restores Indexer data or certificates.

Reference:
[Foundation upgrade and rollback runbook](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/00-wazuh-installation-and-agent-deployment/docs/09-upgrade-and-rollback-runbook.md),
[Foundation evidence register](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/00-wazuh-installation-and-agent-deployment/evidence/README.md).

## 6. Git and evidence safety

- Preserve pre-existing modifications and untracked files in both repositories.
- Do not use `git reset --hard`, broad `git clean`, indiscriminate `git stash`, or
  branch switching without a specific reason.
- Do not commit or push without explicit authorization. (The 2026-12-25 closeout does
  not stage, commit or push; Foundation repo stays untouched.)
- Evidence must come from an actual run, with test ID, UTC timestamp, host, command
  and outcome; never fabricate or reuse old evidence as new. 2026-12-25 evidence is
  retained under
  [../evidence/runs/P00-AGENT001-20261225T130454Z/](../evidence/runs/P00-AGENT001-20261225T130454Z/)
  with `SHA256SUMS`.
- Keep raw sensitive material separate from sanitized repository evidence. Do not
  publish lab MAC addresses/hardware identifiers unnecessarily; they were omitted from
  the Fedora domain-interface evidence copy.
- Record `P00-AC-10` (Advanced backup/restore test) as **NOT RUN**; historical
  Foundation backup/restore references are not a substitute.

## 7. Response safety boundary

- A Wazuh alert is not automatically a reason to block or isolate. Automated response
  requires explicit rule IDs, validated input, allow-list scope, audit trail,
  idempotency/duplicate handling and tested recovery.
- For Advanced Project 00, optional SOAR response workflows remain disabled and are
  not accepted; no containment action is enabled by Project 00. Wazuh detection works
  without Tracecat/Temporal.
- Scenario-specific detection and response validation belongs to the relevant
  Advanced scenario or Foundation project, not to shared Project 00.
