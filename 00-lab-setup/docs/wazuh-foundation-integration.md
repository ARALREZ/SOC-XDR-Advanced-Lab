# Wazuh Foundation Integration — Project 00

**Reconciled:** 2026-12-26 (live verification run
`P00-FINAL-20261226T093000Z`; evidence under
[../evidence/runs/P00-FINAL-20261226T093000Z/](../evidence/runs/P00-FINAL-20261226T093000Z/);
prior 2026-12-25 run retained under
[../evidence/runs/P00-AGENT001-20261225T130454Z/](../evidence/runs/P00-AGENT001-20261225T130454Z/))

**2026-12-26 update:** the same Wazuh baseline was re-verified live (services active,
holds intact, Indexer cluster `green` with 1 node/149 active shards/0 unassigned,
Agent `001` connected). Two reviewed additive Project 00 changes were made with exact
backups: network-health JSON localfile on `my-agent` and alert-only Manager rule
`100100`; end-to-end event delivery was proven (1 alert, 1 Indexer hit). Physical
server onboarding remains `DEFERRED / NOT VERIFIED`.

**Basis:** Project 00 does not install or operate a second Wazuh stack. It references
and verifies the existing Foundation Wazuh deployment. Core platform health and real
event delivery were verified live on 2026-12-25; Agent `001` had already
auto-recovered before this run. Foundation historical records remain the baseline for
items not retested.

## 1. Architecture inherited from the Foundation (live status)

| Component | Host | Version | Role | Status |
|---|---|---|---|---|
| Wazuh Manager | `my-server` (`192.168.122.178`) | `4.14.10-1` (held) | Event reception TCP/1514, enrollment TCP/1515, analysis/rules, API loopback TCP/55000 | `VERIFIED LIVE` 2026-12-26 (active/enabled; Manager daemons running) |
| Wazuh Indexer | `my-server` | `4.14.10-1` (held) | Alert/event indexing/search; REST TCP/9200, transport TCP/9300 loopback-only | `VERIFIED LIVE` 2026-12-26 (cluster `green`, 1 node, 149 active shards, 0 unassigned) |
| Wazuh Dashboard | `my-server` | `4.14.10-1` (held) | Web UI HTTPS TCP/443; points to local API `https://127.0.0.1:55000` | `VERIFIED LIVE` 2026-12-26 (HTTPS 302 local and on `192.168.122.178:443`; authenticated visual UI login not performed) |
| Filebeat | `my-server` | `7.10.2-2` (held) | Ships Wazuh alerts to Indexer; separate version scheme compatible with Indexer 4.14.10 | `VERIFIED LIVE` 2026-12-26 (active/enabled; config/output tests OK; live alert indexed) |
| Wazuh Agent `001` | `my-agent` (`192.168.122.208`) | `4.14.10-1` (held) | Endpoint collection/delivery to Manager `192.168.122.178:1514/TCP` | `VERIFIED LIVE` 2026-12-26 (active/enabled; all Agent daemons running; established TCP to Manager; Active on Manager) |

Historical Wazuh `4.9.2` references in old Advanced files are obsolete.

Sources:
[server installation](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/00-wazuh-installation-and-agent-deployment/docs/02-server-installation.md),
[agent installation](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/00-wazuh-installation-and-agent-deployment/docs/03-agent-installation.md),
[version policy](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/00-wazuh-installation-and-agent-deployment/docs/05-version-pinning-and-upgrade-policy.md),
[health report 2026-12-17](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/00-wazuh-installation-and-agent-deployment/reports/infrastructure-health-2026-12-17.md).

## 2. Agent enrollment, identity and recent recovery history

- Agent ID `001`; name `my-agent`; live IP `192.168.122.208`; Manager `my-server`;
  Manager `agent_control -i 001` reports `Active`, client version `Wazuh v4.14.10`;
  API `GET /agents?agents_list=001` returned HTTP 200 with `status=active`.
- Live Agent state: `status='connected'`, current keepalive/ack, `msg_buffer='0'`;
  established TCP `192.168.122.208 → 192.168.122.178:1514` from `wazuh-agentd` PID
  `1276`; service active since 2026-12-25 12:44:24 CET.
- **Recovery timeline (automatic, before this session):** previous outage evidence
  reported stale `/var/ossec/var/run/wazuh-agentd-1266.pid` referencing PID `1266`
  (reused by an unrelated `sd-pam`), causing startup control to assume `agentd` was
  running. Journald/VM records show reboot at 2026-12-25 12:44:14 CET (11:44:14 UTC);
  `wazuh-control` logged deletion of unused `wazuh-agentd-1266.pid` at 12:44:21 CET;
  `wazuh-agentd` PID `1276` started at 12:44:22 CET and service became active at
  12:44:24 CET. **No manual deletion/restart was performed in the 2026-12-25 run.**
  No pre-deletion backup/SHA-256 of the stale PID file exists (documented evidence
  gap; not fabricated).
- `/var/ossec/etc/client.keys` exists on the Agent and contains the authentication
  key; never print, copy or commit its contents. A previous diagnostic exposure of
  this key is recorded as security finding S-01; rotation proposal pending approval.
- Enrollment path is TCP/1515; steady-state event path is TCP/1514. Do not enroll a
  new Agent or create a second Manager to work around an Advanced scenario; reuse
  Agent `001` unless separately approved.
- Evidence: `my-agent/agent-before.txt`, `my-agent/pid-state-before.txt`,
  `my-agent/agent-after.txt`, `my-server/agent-control-before.txt`,
  `my-server/agent-control-after.txt`, `my-server/wazuh-api-auth.txt`.

References:
[enrollment and validation](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/00-wazuh-installation-and-agent-deployment/docs/04-agent-enrollment-and-validation.md).

## 3. Manager–Agent communication and health verification (live)

2026-12-25 read-only checks:

- Services `wazuh-manager`, `wazuh-indexer`, `wazuh-dashboard`, `filebeat` on
  `my-server` and `wazuh-agent` on `my-agent`: all active/enabled; packages held.
- Manager `wazuh-control status`: analysis, remoted, authd, execd, syscheckd,
  logcollector, modulesd, monitord, db, apid, integratord running; mail/agentless/
  csyslog/clusterd not running (expected for this all-in-one lab).
- Indexer local authenticated `_cluster/health`: `green`, 1 node, 146 active
  primary/total shards, 0 unassigned, 0 relocating, 0 initializing, pending tasks 0,
  100% active shards. This differs in shard count from the 2026-12-17 baseline (120)
  due to normal data/time progression; no inconsistency in cluster health.
- Dashboard HTTPS `https://127.0.0.1:443` and
  `https://192.168.122.178:443` returned HTTP 302 (login redirect). HTTP 302 is
  availability evidence, not authenticated UI verification; visual login not tested.
- Wazuh API listener `127.0.0.1:55000` only; unauthenticated local request HTTP 401;
  direct TCP/55000 from Fedora unreachable. Authenticated read-only API check
  (credentials read from root-only installer archive into memory, token discarded)
  returned HTTP 200 for API root (`4.14.10`, hostname `my-server`), Agent `001`
  listing (active, IP `192.168.122.208`), and Manager info. No secrets persisted.
- Filebeat: `test config` = `Config OK`; `test output` DNS/TLS/talk OK, server
  `7.10.2`; registry refreshed `Dec 25 13:07`; no recent error lines.
- **Real event delivery `VERIFIED OPERATIONAL`:** one harmless failed SSH login for
  non-existent user `p00-001-evt-20261225T130637Z` from Fedora `192.168.122.1` to
  `my-agent:22` at `2026-12-25T13:06:38Z` (exit 255). Endpoint journald lines at
  `2026-12-25T14:06:38.607905+01:00` and `.620506+01:00`; Manager
  `/var/ossec/logs/alerts/alerts.json` had exactly 1 matching alert (line 1946),
  timestamp `2026-12-25T13:06:39.722+0000`, rule `5710`
  (`sshd: Attempt to login using a non-existent user`), level 5, alert ID
  `1798203999.1780893`, location `journald`, agent `001` `my-agent`
  `192.168.122.208`; Indexer exact query returned exactly 1 hit
  (`wazuh-alerts-4.x-2026.12.25`, `_id cAVPraIBPiAo1PebjYIv`). Archives had 0
  matching entries (archive-based receipt not relied on); no duplicate observed.
- Evidence: `my-server/wazuh-health.txt`, `my-server/wazuh-api-auth.txt`,
  `my-server/event-receipt.txt`, `my-server/indexer-event-check.txt`,
  `my-agent/event-generation.txt`, `my-agent/agent-logs.txt`.

## 4. Existing telemetry and duplicate-ingestion prevention

| Log source | Host | Collection path | Status |
|---|---|---|---|
| SSH authentication events | `my-agent` | Existing `journald` input → Wazuh Agent with built-in rules (`5710`, `5503` observed historically; `5710` verified live 2026-12-25) | `VERIFIED OPERATIONAL` 2026-12-25. Do **not** add `/var/log/auth.log` as a second input; selected existing `<localfile>` config confirms journald, Suricata, Zeek, audit etc. and no `/var/log/auth.log` input |
| File integrity monitoring (FIM) | `my-agent` | Syscheck/Whodata on `/opt/wazuh-fim-lab/watch` (rule `100030`, Project 03) | `DOCUMENTED FOUNDATION BASELINE` (Foundation P00 2026-12-17; not retested) |
| Suricata EVE | `my-agent` (`enp1s0`) | `/var/log/suricata/eve.json` | `VERIFIED LIVE` 2026-12-26: Suricata `8.0.9` active/enabled, EVE fresh `10:38 CET`. Foundation P06-owned |
| Zeek logs | `my-agent` (`enp1s0`) | `/opt/zeek/logs/current/{conn,http,dns,ssh,ssl}.log` JSON; each path configured as a Wazuh Agent localfile input | `VERIFIED OPERATIONAL`: Zeek `9.0.2` starts through `zeek.service` before Agent; restart and guest-boot lifecycle passed. Foundation P06-owned |
| Optional Tracecat/Temporal Docker stack | `my-server` | Independent Compose `/opt/tracecat/docker-compose.yml`; not Wazuh-managed telemetry and not a dependency | `RUNNING — FUNCTIONALITY UNVERIFIED` 2026-12-25 (core health verified; MCP failed; LiteLLM high CPU; worker healthchecks missing) |

Rules for extending collection:

0. **Do not require Tracecat or Temporal for Wazuh operation.** They are optional
   independent extensions; the Wazuh Foundation must remain fully operational if they
   are absent or stopped.
1. **No duplicate input** for an existing log source. SSH events are collected through
   journald; do not add `/var/log/auth.log` blindly.
2. Before adding any `localfile`, confirm existing Agent `ossec.conf`/shared
   `agent.conf` with backup and review; merge only an additive fragment; never print
   raw config/keys or overwrite full files.
3. Keep Foundation native JSON decoding and existing P06 paths; do not rewrite
   `eve.json` or Zeek logs.
4. Any new Advanced-specific rule needs separately reviewed ID allocation; never
   reuse Foundation rule IDs (`100001–100071` ranges reserved per Foundation
   registry).
5. New sensors/capture points require demonstrated need, interface/resource review
   and approval.

Sources:
[SSH smoke test](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/00-wazuh-installation-and-agent-deployment/docs/06-ssh-event-ingestion-smoke-test.md),
[Foundation P06 README](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/06-network-security-monitoring/README.md),
[Foundation P06 architecture](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/06-network-security-monitoring/architecture/architecture.md),
`my-agent/logcollector-config.txt`.

## 5. Network sensors inherited from Foundation Project 06

- **Suricata:** `8.0.9` package active/enabled; systemd AF_PACKET on `enp1s0`; EVE
  fresh (`/var/log/suricata/eve.json`, `2026-12-25 14:18 CET`). Earlier Foundation
  checkpoints recorded `8.0.8`; live `8.0.9` is the verified baseline.
- **Zeek:** installed `9.0.2`; standalone ZeekControl node on `enp1s0`, managed
  by `/etc/systemd/system/zeek.service`. The unit is enabled and ordered before
  `wazuh-agent.service`; `PartOf=` propagates Agent stop/restart and `WantedBy=`
  pulls Zeek into Agent startup. The unit is `Type=oneshot` with
  `RemainAfterExit=yes`, so systemd showing `active (exited)` is expected; verify
  the actual sensor with `/opt/zeek/bin/zeekctl status` and its PID. Agent localfiles
  include `conn.log`, `http.log`, `dns.log`, `ssh.log` and `ssl.log` as JSON.
  Agent restart and guest boot both passed. Foundation P06 remains the owner.
  Runbook: [zeek-agent-autostart.md](zeek-agent-autostart.md); historical recovery
  proposal: [proposals/zeek-recovery.md](proposals/zeek-recovery.md).
- P06 is alert-only; no P06 Active Response enabled. It correlates same-flow
  Zeek/Suricata events under rule `100069` with documented order/duplicate
  limitations.
- Sensor placement on `my-agent` provides visibility only at `enp1s0`, not
  network-wide visibility. No bounded packet-capture visibility proof was performed
  in this run (`UNVERIFIED` / NOT RUN). See
  [../architecture/network-architecture.md](../architecture/network-architecture.md).

## 6. Configuration ownership and reuse rules

| Area | Owner |
|---|---|
| Wazuh Manager/Agent installation and package pinning | Foundation Project 00 |
| Wazuh custom rule IDs and existing detections | Foundation scenario projects (registry in Foundation README) |
| SSH response rules (`100001–100005`, `100010`, `100011`) and Active Response acceptance | Foundation Project 01 |
| Zeek/Suricata deployment, config and P06 rules (`100062–100071`) | Foundation Project 06 |
| Advanced shared topology, optional Tracecat workflows, network-health collector, Advanced evidence | Advanced Project 00 |
| Advanced scenario procedures and scenario-specific configuration | Advanced scenario projects (outside Project 00) |

Advanced integration must be additive and must not depend on Tracecat/Temporal. Any
change to shared Wazuh configuration requires a reason, backup, rollback and
regression validation in the Foundation repository first. No Wazuh rule/response or
configuration change was made in this run.

## 7. How Advanced projects reuse the stack

1. Treat Foundation Project 00 as the installation/enrollment/version baseline and
   Foundation Projects 01–06 as existing telemetry/detection baselines.
2. Reference existing configuration by repository path, rule ID and evidence date
   instead of copying it.
3. Use read-only Wazuh API access through loopback/SSH tunnel for integrations; do
   not change API bind or expose TCP/55000. Live status: loopback-only, remote
   unreachable.
4. Do not disrupt optional Tracecat/Temporal Docker stack on `my-server`; inspect
   read-only before any approved change. It is not a prerequisite for Wazuh
   operation; integration remains optional/`PLANNED`/NOT RUN.
5. Do not claim a component is installed or a workflow accepted until its own
   timestamped sanitized evidence exists under Advanced Project 00 or the relevant
   scenario. Current evidence and remaining gaps:
   [../STATUS.md](../STATUS.md),
   [checklist-status.md](checklist-status.md).
