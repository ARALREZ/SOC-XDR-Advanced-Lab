# Operational Safety and Recovery — Project 00

**Reconciled:** 2026-12-26 (live verification run `P00-FINAL-20261226T093000Z`;
evidence under
[../evidence/runs/P00-FINAL-20261226T093000Z/](../evidence/runs/P00-FINAL-20261226T093000Z/))

**Status:** safety and recovery policies derived from Foundation documentation plus
findings from the 2026-12-25 and 2026-12-26 runs. The 2026-12-26 run made two narrow,
reviewed additive live changes: a network-health collector and additive localfile on
`my-agent`, and alert-only Manager rule `100100` on `my-server`, each with exact
backups and rollback. No existing custom rules, Active Response configuration,
firewall/DNS/Caddy, packages, Docker containers/volumes or credentials were changed
in the baseline `P00-FINAL` run. A separate, backed-up Zeek systemd/Agent-log
integration was subsequently implemented and validated on 2026-12-26; see
[docs/zeek-agent-autostart.md](zeek-agent-autostart.md). Physical-server onboarding
is `DEFERRED / NOT VERIFIED`.

## 0. Latest safety and recovery findings (2026-12-26)

- **Agent `001` health:** active/enabled, all daemons running, connected
  `192.168.122.208 → 192.168.122.178:1514`. The 2026-12-25 stale-PID incident
  (`wazuh-agentd-1266.pid`, auto-cleaned during the 2026-12-25 12:44 CET boot) had no
  manual repair or pre-deletion backup; historical evidence is retained and the gap
  documented.
- **Future stale-PID handling if it recurs (proposal only, requires approval):**
  verify PID ownership/daemon state, stop and take a metadata-preserving root-only
  backup of the exact stale PID file with SHA-256, remove only confirmed stale PID
  file, restart `wazuh-agent` via systemd once, verify new PID/connection/event
  delivery. Do not kill unrelated processes or repeatedly restart.
- **Credential exposure S-01:** prior diagnostic output displayed a Wazuh API
  credential/key and Agent `001` client key. Values were not reproduced in this run.
  Rotation requires separate approval; see
  [security-review-2026-12-25.md](security-review-2026-12-25.md) and
  [proposals/credential-rotation.md](proposals/credential-rotation.md). On
  2026-12-26 API/Indexer credentials were read from the root-only archive into process
  memory only; evidence recorded status codes/counts/IDs, never secrets.
- **Firewall/exposure:** both VMs have host firewalls inactive (`my-server`: UFW/
  firewalld inactive, 136 nft lines from Docker/libvirt tables; `my-agent`: UFW/
  firewalld inactive, nft 0 lines, iptables `v1.8.10 (nf_tables)` default ACCEPT).
  `my-server` listens on lab interfaces 443/8080/1514/1515 (and SSH 22);
  API/Indexer 55000/9200/9300 loopback-only. `my-agent` listens on SSH 22 and
  Apache2 `*:80`, with CUPS loopback `631` and local DNS stub. Tracecat on 8080 is
  HTTP only. Prior claim that `my-agent` only listened on TCP/22 was inaccurate.
- **Optional stack:** 15 containers running; MCP failed/stopped
  (`Issuer URL must be HTTPS`); LiteLLM previously sampled high CPU (51–101%); five
  Tracecat worker/executor containers lack healthchecks; Temporal error bursts
  observed. Do not repair/restart/recreate without approval; proposals exist under
  `docs/proposals/`.
- **Zeek:** Foundation P06-owned Zeek `9.0.2` was recovered into a systemd-managed
  lifecycle. `zeek.service` is enabled and starts before Wazuh Agent; Agent restart
  and guest reboot tests passed. Previous crash root cause remains undetermined.
- **New additive changes and rollback paths (2026-12-26):**
  - `my-agent`: pre-change `/var/ossec/etc/ossec.conf` backup
    `/var/backups/p00-final-20261226T093000Z/my-agent/ossec.conf.before-network-health`
    SHA-256 `5c1b7c2fee9c1580bb62102c2331bbeaf80efff86e8375d945acc097fe74b9a8`;
    post-change SHA-256 `dfbdc342cb468445dac1d8fd5620b88a1341f1d211dffa9c75064db9f5a9fa21`;
    collector `/usr/local/bin/p00-network-health-collector.py` SHA-256
    `0ad552907db8482f1e6f4c7139b7b0fc1350af14fe08946da415200dfe7a6e00`;
    data `/var/ossec/logs/network-health/network-health.jsonl`. Rollback: restore
    backup to `/var/ossec/etc/ossec.conf`, restart `wazuh-agent` once; optionally
    remove collector and data directory.
  - `my-server`: pre-change rules backup
    `/var/backups/p00-final-20261226T093000Z/my-server/manager-rules-before-network-health.tar.gz`
    SHA-256 `7b24bbf4afd46a9fb17c8b61eab5871c050cc020b13c1f99c7bb5413063fbb20`;
    added `/var/ossec/etc/rules/06_advanced_network_health_rules.xml`
    SHA-256 `e0505acf93a1a2dc96d8de0f6ef8dc800fd037072fc1ec1504664fc928c467f6`
    (rule `100100`, alert-only). Rollback: remove that rule file (or restore the
    pre-change rules tar), restart `wazuh-manager` once, verify Manager/Indexer/
    Dashboard/Filebeat and Agent `001`.
  - Prepared silent JSON decoder lines `ERROR: Too many fields for JSON decoder`
    existed/observed in `ossec.log`; post-change error review filtered those and
    found no new non-decoder errors. No decoder was changed.
- **Backup/restore test (`P00-AC-10`, 2026-12-26):** exact backups with SHA-256;
  `my-agent/ossec.conf` backup matched source, isolated restored copy was
  content-identical and parsed as XML with 17 localfiles and 1 network-health entry;
  pre-change backup parsed with 0 network-health entries. Manager pre-change rules
  tar passed integrity, extracted 8 rule files, all parsed and matched unchanged live
  files. Isolated test cleanup completed; live configuration not overwritten. This was
  a controlled configuration restore check, **not** full disaster recovery or HA.

## 1. Access and exposure principles

- Keep management access restricted to the isolated lab network and authorized
  operators. Never expose SSH, Wazuh Dashboard, Indexer or Wazuh API to the Internet.
- API (`TCP/55000`) is bound to `127.0.0.1` only. Do not change the bind address or
  expose TCP/55000. Direct API administration from Fedora uses an SSH local forward
  such as `ssh -N -L 55000:127.0.0.1:55000 aralrez@192.168.122.178` then
  `https://127.0.0.1:55000`; close the tunnel when done.
- Restrict enrollment TCP/1515 and event receiver TCP/1514 to the lab network; do not
  broaden exposure without approved review.
- Do not weaken authentication or firewall policy for documentation convenience.
- Record console/out-of-band recovery paths before any change that could affect remote
  access (firewall, SSH policy, Active Response).

Reference:
[Foundation network exposure and hardening](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/00-wazuh-installation-and-agent-deployment/docs/08-network-exposure-and-hardening.md).

## 2. Least privilege and credentials

- If optional Tracecat ↔ Wazuh integration is later implemented, use dedicated,
  least-privilege read-only accounts first. Tracecat/Temporal are not required for the
  Wazuh foundation.
- Store secrets in an appropriate secret store, never in Git, scripts, screenshots,
  command arguments, evidence or Markdown.
- Never print, copy or commit `/var/ossec/etc/client.keys`, API passwords, tokens,
  private keys, certificates or installer credential archives.
- Record prior exposure of a Wazuh API credential/key and Agent `001` client key as
  open security finding S-01; rotation proposal is
  [proposals/credential-rotation.md](proposals/credential-rotation.md). Do not rotate
  without approval.
- Redact sensitive IPs/identifiers where not needed; preserve originals privately and
  work on sanitized copies. On 2026-12-26 MAC addresses, machine/boot IDs, hardware
  UUID/model fields and IPv6 link-local addresses were redacted; the retained PCAP
  uses a sanitized Linux-cooked link-layer copy with the SLL source address zeroed.
- Preserve existing users/credentials; do not rotate or disable accounts without a
  verified change and rollback.

## 3. Configuration ownership and safe change

- Foundation repository owns Wazuh installation, pinned packages, existing Agent
  enrollment, existing rules/decoders and Active Response validation.
- Never replace a full `ossec.conf` with a fragment. Inspect current configuration,
  take a timestamped backup of the exact file with SHA-256, merge only the minimum
  additive fragment, validate, record rollback and restart only the affected service
  once.
- Do not modify existing custom Wazuh rules (`100001–100071`), their IDs, or Active
  Response configuration as part of Project 00 documentation work. New Advanced
  rules must use reviewed new IDs (here `100100`, alert-only).
- Do not change detection thresholds or enable a firewall-block/host-isolation action
  from Project 00.
- Time-synchronize hosts before comparing timestamps across PCAP, journald, Auditd and
  Wazuh.

## 4. Docker and optional-service preservation

- The independent optional Tracecat/Temporal Docker Compose stack (`tracecat`,
  `/opt/tracecat/docker-compose.yml`) comprises Tracecat `1.3.0`, Temporal `1.27.1`,
  PostgreSQL, Redis, MinIO, Caddy and workers. Full function remains `RUNNING —
  FUNCTIONALITY UNVERIFIED`; MCP failed/stopped, LiteLLM high CPU, five
  worker/executor containers lack healthchecks.
- Tracecat and Temporal are **not mandatory dependencies** of Wazuh; the Wazuh
  foundation must remain operational without them.
- Do not run `docker system prune`, `docker volume prune`, `docker compose down -v`,
  broad container/network/volume deletion or indiscriminate re-creation.
- Inspect existing containers, Compose projects, networks and volumes read-only before
  any integration change; do not disrupt running containers/volumes during approved
  Wazuh maintenance.
- Prior session Compose backup outside Git:
  `/var/backups/p00-remediation-P00-20261225T114436Z/docker-compose.yml.orig`
  (SHA-256 `81283777a984e30a9035ad3b13c72c02a3b16704edb043fac9a6bf573431360c`);
  no Compose edit was made in either run.

References:
[Foundation P00 overview](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/00-wazuh-installation-and-agent-deployment/docs/00-overview-and-topology.md)
and [Foundation upgrade runbook](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/00-wazuh-installation-and-agent-deployment/docs/09-upgrade-and-rollback-runbook.md).

## 5. Backup and recovery references

| Evidence | Scope | Limitation |
|---|---|---|
| Foundation staged backup/restore 2026-12-04 | `local_internal_options.conf` copied and restored into a separate test directory; hashes matched | Active config not overwritten; staged only |
| Foundation active-path restore 2026-12-17 | Active file backed up, comment canary applied, restored, metadata verified, Manager restarted, Agent reconnected | Target file comments only; not functional tuning rollback |
| Advanced `P00-FINAL-20261226T093000Z` isolated restore test | Exact `my-agent/ossec.conf` backup/restore hash/XML check; Manager pre-change rules tar integrity/extract/compare | Selected configs only; live config not overwritten; not full DR or Indexer data restore |
| Advanced evidence manifests | `SHA256SUMS` for 2026-12-25 and 2026-12-26 runs; `sha256sum -c` verified | Manifests verify integrity, not backup restore |

Host backups stay separate from Git evidence and must never include `client.keys`,
credential archives or secret `.env` values. Current backup root on lab hosts:
`/var/backups/p00-final-20261226T093000Z/` (host-local, not committed).

Recovery responsibilities:
- Operator/owner maintains VM snapshots and configuration backups.
- Any restore must be verified with service health, Agent connectivity and telemetry
  ingestion checks before declaring recovery.
- The single-Manager/single-Indexer all-in-one topology is **not** HA. Do not describe
  it as HA.
- Do not delete `/var/ossec` as a cleanup shortcut; package restoration alone does not
  restore Indexer data or certificates.

Reference:
[Foundation upgrade and rollback runbook](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/00-wazuh-installation-and-agent-deployment/docs/09-upgrade-and-rollback-runbook.md),
[Foundation evidence register](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/00-wazuh-installation-and-agent-deployment/evidence/README.md).

## 6. Git and evidence safety

- Preserve pre-existing modifications and untracked files in both repositories.
- Do not use `git reset --hard`, broad `git clean`, indiscriminate `git stash` or
  branch switching without reason.
- Do not stage, commit or push without explicit authorization. The 2026-12-26 closeout
  does not stage, commit or push; Foundation repo stays untouched.
- Evidence must come from an actual run, with test ID, UTC timestamp, host, command
  and outcome; never fabricate or reuse old evidence as new. Prior 2026-12-25 evidence
  is retained under `evidence/runs/P00-AGENT001-20261225T130454Z/`.
- Keep raw sensitive material separate from sanitized repository evidence. Redact MAC
  addresses/hardware identifiers/UUIDs; use link-layer-sanitized PCAP copies.
- `P00-AC-10` status is `PASS` for the controlled 2026-12-26 isolated backup/restore
  check only; full disaster recovery/HA remains `NOT RUN`/not claimed.

## 7. Response safety boundary

- A Wazuh alert is not automatically a reason to block or isolate. Automated response
  requires explicit rule IDs, validated input, allow-list scope, audit trail,
  idempotency/duplicate handling and tested recovery.
- For Project 00, optional SOAR response workflows remain disabled and not accepted;
  no containment action is enabled by Project 00. Wazuh detection works without
  Tracecat/Temporal.
- Active Response rule `100005` (`firewall-drop`, local, timeout 600) was reviewed
  read-only on 2026-12-26 and **not executed**. No `add`/DROP/`delete` lifecycle test
  was run. `my-agent` uses iptables `v1.8.10 (nf_tables)` with 0 nft rules and default
  ACCEPT; physical-server firewall backend and recovery path are unverified. Any test
  belongs to separately authorized ADV-01 after target reconciliation and console
  recovery verification.
- Scenario-specific detection and response validation belongs to the relevant
  Advanced scenario or Foundation project, not shared Project 00.
