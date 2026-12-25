# Change Proposal — Zeek 9.0.2 Recovery (Foundation Project 06-Owned)

**Status:** `BLOCKED` pending Foundation Project 06 owner approval — **not executed**  
**Raised:** 2026-12-25 (`P00-AGENT001-20261225T130454Z`)  
**Owner:** Foundation Project 06 (Network Security Monitoring)

## 1. Root cause

Not determined in this run. `/opt/zeek/bin/zeekctl status` on `my-agent` reports
standalone node `zeek` **crashed**, no Zeek process running; current logs
(`/opt/zeek/logs/current/conn.log`, `dns.log`, `http.log`, `ssl.log`) have mtime
`2026-12-23 18:51–18:54 CET`. Cause requires read-only inspection of Zeek logs and
host state before any restart; do not assume.

## 2. Evidence

- `my-agent/zeek-and-sensors.txt` (version 9.0.2, crashed status, stale log mtimes)
- `my-agent/adv01-readiness.txt` (log freshness recheck; Suricata active/fresh)
- Foundation P06 ownership: `Wazuh-SOC-Lab/06-network-security-monitoring/README.md`
- [../security-review-2026-12-25.md](../security-review-2026-12-25.md) S-04 (optional
  component/sensor finding S-04 is MCP/LiteLLM; Zeek finding is tracked here and in
  STATUS.md)

## 3. Minimal proposed change

In an approved Foundation P06 maintenance window: inspect Zeek crash/rotation logs
and disk/config state read-only, determine root cause, then follow Foundation P06
procedure to restart/repair Zeek (`zeekctl` workflow) only if supported. Do not
change capture interface, promiscuous/bridge settings, Suricata, or Wazuh rules from
this Advanced task.

## 4. Service impact

Zeek network metadata unavailable until recovery; Suricata and Wazuh Agent remain
unaffected. Any restart is confined to `my-agent` Zeek processes/logs; no Manager
change.

## 5. Backup

Back up Zeek config/rotation state/log metadata and any file to be modified with
metadata-preserving copy and SHA-256 outside Git evidence; preserve existing crash
logs for diagnosis.

## 6. SHA-256

- No hash exists for a Zeek backup because no change/backup was made in this run; do
  not fabricate. Record hashes at execution time.

## 7. Rollback

If restart/repair fails or worsens state, stop Zeek changes, restore backed-up config,
return to prior documented crashed/stopped state, preserve logs and escalate to
Foundation P06 owner.

## 8. Validation plan

- `zeekctl status` running with fresh PID; `conn.log`/`dns.log`/`http.log`/`ssl.log`
  mtimes advance during a bounded harmless flow; log format/JSON and Community ID
  behavior consistent with Foundation P06; no changes to Wazuh rules/Active Response.
- Confirm Suricata remains active/fresh and Agent `001` remains connected.
- Capture sanitized timestamped evidence and SHA-256 under Foundation P06 or a new
  approved Advanced run; no secrets/raw PCAP committed.
