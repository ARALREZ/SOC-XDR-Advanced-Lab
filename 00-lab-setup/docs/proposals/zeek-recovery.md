# Zeek 9.0.2 Recovery — Closeout (Foundation Project 06-Owned)

**Status:** `IMPLEMENTED BY OPERATOR — OPERATIONALLY VALIDATED 2026-12-26**  
**Ownership:** Foundation Project 06 (Network Security Monitoring); ownership unchanged.  
**Raised:** 2026-12-25 (`P00-AGENT001-20261225T130454Z`)  
**Owner:** Foundation Project 06 (Network Security Monitoring)

## 1. Root cause

The original crash cause remains undetermined. The historical 2026-12-25/26
inspection found ZeekControl `crashed`, no running Zeek process, and stale logs
(last observed `2026-12-23 18:51–18:54 CET`). The later service recovery did not
establish why the prior process crashed; do not infer a root cause from successful
subsequent starts.

## 2. Evidence

- `my-agent/zeek-and-sensors.txt` (version 9.0.2, crashed status, stale log mtimes)
- `my-agent/adv01-readiness.txt` (log freshness recheck; Suricata active/fresh)
- Foundation P06 ownership: `Wazuh-SOC-Lab/06-network-security-monitoring/README.md`
- [../security-review-2026-12-25.md](../security-review-2026-12-25.md) S-04 (optional
  component/sensor finding S-04 is MCP/LiteLLM; Zeek finding is tracked here and in
  STATUS.md)

## 3. Minimal proposed change

Implemented on `my-agent` on 2026-12-26: installed `/etc/systemd/system/zeek.service`
using ZeekControl `deploy`/`stop`, enabled the unit for the Wazuh Agent lifecycle,
and ordered Zeek before `wazuh-agent.service`. Added an additive Wazuh Agent JSON
localfile for `/opt/zeek/logs/current/ssh.log`; retained existing Zeek log inputs.
The full unit and dependency semantics are documented in
[../zeek-agent-autostart.md](../zeek-agent-autostart.md). No Zeek policy, capture
interface, Suricata settings, Manager rule or Active Response configuration was
changed as part of this recovery.

## 4. Service impact

The earlier outage made Zeek metadata unavailable. The implemented systemd unit
now manages Zeek across Agent restart and guest boot. Suricata remains a separate
Foundation P06 sensor; no Manager rule or Active Response change was made.

## 5. Backup

Host-local backups were created and their `SHA256SUMS` manifests were verified:
- `/var/backups/zeek-systemd-20261226T180241Z/` — initial Zeek systemd setup.
- `/var/backups/zeek-order-20261226T182034Z/` — previous `zeek.service` before the
  dependency-order refinement (`zeek.service.before`).
- `/var/backups/wazuh-zeek-ssh-20261226T181037Z/` — Agent `ossec.conf` before the
  additive `ssh.log` localfile.
The backups remain on `my-agent`, outside Git. Their exact files and hashes are not
reproduced here; consult each host-side manifest.

## 6. SHA-256

- The operator verified the host-local backup manifests. No backup file or digest
  is copied into this repository; no digest is inferred or fabricated.

## 7. Rollback

Before rollback, inspect the backup directory and verify its `SHA256SUMS`. Stop and
disable the Zeek unit, remove only the Agent `.wants/zeek.service` symlink if reverting
the integration, restore the intended prior unit and (if required) the pre-change
`ossec.conf`, run `systemctl daemon-reload`, then restart the Agent once and verify
connectivity. Do not use the intermediate ordering backup as the original pre-install
state. Preserve the existing crash logs and escalate unresolved sensor-policy issues
to the Foundation P06 owner.

## 8. Validation plan

- **PASS:** `zeekctl status` reported `running` after Agent restart and guest reboot.
- **PASS:** real Zeek process PID `12241` after Agent restart and PID `1404` after
  guest boot; process command line showed capture interface `enp1s0`.
- **PASS:** `zeek.service` enabled; unit result `success`; dependency chain places Zeek
  before Wazuh Agent (`+4.226s` vs Agent active at `+4.934s`).
- **PASS:** `wazuh-logcollector` running; Agent state `connected`, `msg_buffer=0`.
- **PASS:** `conn.log`, `dns.log` and `ssh.log` present after guest boot; all five Zeek
  JSON paths are configured as Agent localfiles.
- See [the supplemental evidence register](../../evidence/runs/P00-ZEEK-AUTOSTART-20261226T182339Z/README.md).
- The original crash root cause and long-term reliability remain unverified.
