# Sensor Recheck — P00-SENSORS-20261226T094855Z

**Date:** 2026-12-26 (UTC)  
**Scope:** Read-only Zeek and Suricata recheck on `my-agent`, plus Manager-side
sensor alert visibility on `my-server`, after reviewing
`docs/prompts/ADV01-P00-INFRASTRUCTURE-READINESS-PROMPT.md`.

## Summary

- **Suricata:** `8.0.9` active/enabled; PID 1228; AF_PACKET capture on
  `enp1s0` (four `p_raw` sockets); `/var/log/suricata/eve.json` fresh
  (mtime 2026-12-26T09:48:55Z), EVE records include alerts, flow, ssh, dns, http,
  tls; Wazuh correctly ingests Suricata events via `/var/log/suricata/eve.json`.
  **Observation/risk:** EVE is dominated by rule `86601` / Suricata SID `2200121`
  `SURICATA Ethertype unknown` with no src/dest IP fields (716 of 739 alerts in
  the sampled 24-minute window; 816 Manager alerts in the last 60 minutes at
  check time), plus expected custom SSH/ICMP/SSH-scan signatures. No rule/config
  was changed.
- **Zeek:** `9.0.2` installed but `zeekctl status` = `crashed`; no Zeek
  process; no systemd unit; `/opt/zeek/logs/current/conn.log` (symlink to
  `/opt/zeek/spool/zeek/conn.log`) stale since `2026-12-23 18:54:50 CET`.
  Node config is standalone on `enp1s0`. Last crash diagnostics show no core
  file, no reporter.log, stderr only `listening on enp1s0`; stale `.pid 6078` /
  `.status RUNNING [run_loop]` from Dec 23. The host rebooted since then and
  Zeek has no systemd auto-start. **Not restarted or modified** per safety rules.
- **ADV-01 readiness per prompt:** **BLOCKED / NOT READY** because Zeek/Suricata
  freshness is not satisfied (Zeek stale/crashed). Suricata freshness passes.

## Evidence files

| File | Contents |
|---|---|
| `metadata_start_utc.txt` | Run start timestamp (UTC timestamp string) |
| `my-agent/zeek-suricata.txt` | Detailed read-only service/process/interface/EVE/Zeek/config/localfile evidence |
| `my-agent/zeek-diagnostics.txt` | Zeek spool/state/log/disk/mem/time diagnostics and package info |
| `my-agent/zeek-crash-cause-and-suricata-detail.txt` | Dec 23 crash diag, state files, dmesg grep, sample Suricata alert JSON |
| `my-agent/suricata-rate-detail.txt` | Sampled EVE window signature/rate/port-22 counts |
| `my-server/sensor-alert-check.txt` | Wazuh services, sensor rule visibility, non-decoder error check |
| `my-server/sensor-alert-rate-detail.txt` | Manager alert count for sensor rules in last 60 minutes |

## Safety

Read-only checks only; no service restart, configuration, rule, firewall, sensor,
Wazuh, Docker, Git staging/commit/push or credential change. No secrets or
hardware identifiers retained.

Verify integrity with `sha256sum -c SHA256SUMS`.
