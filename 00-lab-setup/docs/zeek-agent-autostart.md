# Zeek 9.0.2 — Wazuh Agent lifecycle integration

**Host:** `my-agent` (`192.168.122.208`, interface `enp1s0`)  
**Date:** 2026-12-26  
**Status:** `VERIFIED OPERATIONAL` — Zeek Agent-restart and guest-boot acceptance passed.  
**Sensor owner:** Foundation Project 06 (Network Security Monitoring).  
**Documentation scope:** Advanced Project 00 records the shared-infrastructure integration and evidence; it does not take ownership of Foundation P06 rules or sensor policy.

## 1. Outcome and boundaries

Zeek 9.0.2 had previously been observed in `crashed` state with stale logs. On 2026-12-26 a systemd unit was installed and then refined so Zeek is started before `wazuh-agent.service`. An additive Wazuh Agent JSON localfile input was added for `ssh.log`.

The following were verified:

- `zeek.service` is enabled.
- ZeekControl reports `running` after restarting the Wazuh Agent.
- During the Agent restart, Zeek stops with the Agent and is deployed again before the Agent starts.
- After an Ubuntu guest reboot, Zeek starts before Wazuh Agent.
- A real Zeek process exists on `enp1s0`; `conn.log`, `dns.log` and `ssh.log` exist.
- Wazuh Agent `001` is `connected`; its event buffer is `0`.
- `wazuh-logcollector` is running and the Agent configuration contains JSON localfiles for `conn.log`, `http.log`, `dns.log`, `ssh.log` and `ssl.log`.

The cause of the earlier Zeek crash was not established. This recovery proves the service lifecycle and observed operation; it does not establish a root cause for the original crash, long-term reliability, or network-wide visibility.

The earlier explicit DNS test query was not found in `dns.log` during its immediate check. No test-specific DNS capture is claimed by this run.

## 2. Systemd unit

Current unit: `/etc/systemd/system/zeek.service`

```ini
[Unit]
Description=Zeek Network Security Monitor (ZeekControl)
Documentation=https://docs.zeek.org/en/v9.0.2/tutorial/invoking-zeekctl.html
Wants=network-online.target
After=network-online.target
Before=wazuh-agent.service
PartOf=wazuh-agent.service

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory=/opt/zeek
ExecStartPre=/usr/bin/test -x /opt/zeek/bin/zeekctl
ExecStartPre=/usr/bin/test -e /sys/class/net/enp1s0
ExecStart=/opt/zeek/bin/zeekctl deploy
ExecStop=/opt/zeek/bin/zeekctl stop
TimeoutStartSec=180
TimeoutStopSec=90

[Install]
WantedBy=wazuh-agent.service
```

### Dependency semantics

| Directive | Operational effect |
|---|---|
| `Wants=network-online.target` + `After=network-online.target` | Request network-online and order Zeek after it. |
| `Before=wazuh-agent.service` | Makes Zeek startup precede Wazuh Agent startup. |
| `PartOf=wazuh-agent.service` | Propagates stop/restart operations from Wazuh Agent to Zeek. |
| `WantedBy=wazuh-agent.service` | The enabled symlink pulls Zeek in when Wazuh Agent starts. |

The enabled symlink observed on the Agent is:

`/etc/systemd/system/wazuh-agent.service.wants/zeek.service`

The unit uses `Type=oneshot` with `RemainAfterExit=yes`. Therefore, `systemctl` can correctly show `ActiveState=active`, `SubState=exited` after the `zeekctl deploy` command exits. This is the unit's control state, not the Zeek process state. Always verify the actual sensor independently with:

```bash
sudo /opt/zeek/bin/zeekctl status
sudo cat /opt/zeek/spool/zeek/.pid
ps -p "$(sudo cat /opt/zeek/spool/zeek/.pid)" -o pid,ppid,user,stat,cmd
```

## 3. Wazuh Agent log inputs

The following input was added to `/var/ossec/etc/ossec.conf`:

```xml
<localfile>
  <log_format>json</log_format>
  <location>/opt/zeek/logs/current/ssh.log</location>
</localfile>
```

The existing Zeek JSON inputs were retained:

- `/opt/zeek/logs/current/conn.log`
- `/opt/zeek/logs/current/http.log`
- `/opt/zeek/logs/current/dns.log`
- `/opt/zeek/logs/current/ssl.log`

The SSH input is additive. The complete `ossec.conf` was not replaced with a fragment. No `/var/log/auth.log` duplicate was introduced.

## 4. Validation record

Evidence run: [`P00-ZEEK-AUTOSTART-20261226T182339Z`](../evidence/runs/P00-ZEEK-AUTOSTART-20261226T182339Z/README.md).

### 4.1 Agent restart

The operator restarted `wazuh-agent.service` on `my-agent`.

Observed sequence:

1. Wazuh Agent stopped.
2. Zeek stopped via the `PartOf=` relationship.
3. `zeek.service` started and `zeekctl deploy` checked and installed policies.
4. Zeek started.
5. `zeek.service` completed successfully.
6. Wazuh Agent started afterwards.

Observed local time: `2026-12-26 19:23:39–19:23:49 CET`.

Acceptance:

| Check | Observation | Result |
|---|---|---|
| systemd relationship | Agent `Wants` and `After` include `zeek.service`; Zeek `Before` and `PartOf` point to Agent | PASS |
| Zeek unit | `active`, `exited`, `Result=success`, `ExecMainStatus=0` | PASS |
| ZeekControl | `running`, PID `12241` | PASS |
| Real process | PID `12241`, interface `enp1s0` | PASS |
| Wazuh logcollector | Process PID `12353` present | PASS |
| Agent connection | `status='connected'`, `msg_buffer='0'` | PASS |
| Startup order | Zeek completed deployment before Wazuh Agent start | PASS |

The first immediate log-directory check ran before files had been recreated and reported `NO DATA YET`. Later post-boot verification confirmed the logs existed. The early empty check is retained as chronology, not treated as a final failure.

### 4.2 Guest reboot / autostart

The Fedora operator host requested an ACPI guest reboot with:

```bash
virsh -c qemu:///system reboot ubuntu-desktop
```

The subsequent `my-agent` boot was reported as `2026-12-26 19:24:18` local time.

Observed systemd critical chain:

```text
wazuh-agent.service +4.934s
└─zeek.service @4.226s +3.802s
  └─network-online.target @4.199s
```

The boot journal showed Zeek starting at `19:24:27`, completing successfully at `19:24:30`, and Wazuh Agent starting at `19:24:31` and completing at `19:24:35`.

Post-boot checks:

| Check | Observation | Result |
|---|---|---|
| `zeek.service` enabled | `enabled` | PASS |
| Zeek unit | `active (exited)`, `Result=success`, exit status `0` | PASS |
| ZeekControl | `running`, PID `1404`, start `19:24:28` | PASS |
| Actual process | PID `1404`, interface `enp1s0` | PASS |
| Wazuh Agent | `active` | PASS |
| Zeek log files | `conn.log`, `dns.log`, `ssh.log` present under `logs/current` | PASS |
| Agent connection | `status='connected'`, `msg_buffer='0'` | PASS |

The final post-boot listing reported `conn.log` at 9.3 KiB (19:27), `dns.log` at 17 KiB (19:26), and `ssh.log` at 507 bytes (19:24). The `ssh.log` result establishes file presence; it is not claimed to be a new SSH event after boot.

### 4.3 Scope exclusions

- No Manager rule, decoder, Active Response, firewall, Suricata configuration or Zeek policy was changed as part of this lifecycle documentation.
- This run does not execute ADV-01 and does not validate `firewall-drop`, DROP, delete/timeout, or access recovery.
- The physical server remains `DEFERRED / NOT VERIFIED`; overall Project 00 remains `PARTIAL`.
- The earlier Zeek/Suricata state in `P00-SENSORS-20261226T094855Z` is historical and was not overwritten.

## 5. Backup and rollback references

The operator reported that the host-side backup manifests were verified:

| Change | Host-side backup |
|---|---|
| Initial Zeek systemd setup | `/var/backups/zeek-systemd-20261226T180241Z/` |
| Zeek ordering refinement (`zeek.service` before Agent) | `/var/backups/zeek-order-20261226T182034Z/` (`zeek.service.before`) |
| Wazuh Agent `ossec.conf` before adding the `ssh.log` localfile | `/var/backups/wazuh-zeek-ssh-20261226T181037Z/` |

The backups are host-local and are intentionally not copied into Git. Their host-side `SHA256SUMS` files are the integrity references; no backup digest is invented or reproduced here.

Before rollback, inspect the exact backup filenames and verify the corresponding host-side manifest. A rollback must:

1. Stop/disable the Zeek unit and remove only its Agent `.wants` symlink if reverting the service integration.
2. Restore the pre-change `zeek.service` from the verified host backup.
3. Restore the pre-change `/var/ossec/etc/ossec.conf` from the verified Agent backup if reverting the added SSH localfile.
4. Run `systemctl daemon-reload`, validate the restored unit/configuration, and restart `wazuh-agent.service` once.
5. Verify the intended previous state, Wazuh Agent connectivity and service health.

Do not delete the backup directories or use a guessed backup filename. Do not restore the intermediate `zeek-order` snapshot as though it were the original pre-install state; it is specifically the backup made before the ordering refinement.

## 6. Ownership and follow-up

Zeek/Suricata deployment, their policies and Foundation P06 detection rules (`100062–100071`) remain owned by Foundation Project 06. Advanced Project 00 records shared infrastructure integration and verification only.

The former Zeek startup blocker is cleared by this validation. ADV-01 remains a separate, unstarted workflow with its own target reconciliation and full Active Response lifecycle acceptance.
