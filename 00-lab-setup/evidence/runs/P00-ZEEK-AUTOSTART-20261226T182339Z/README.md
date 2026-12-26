# Evidence Register — Zeek / Wazuh Agent Autostart

**Run ID:** `P00-ZEEK-AUTOSTART-20261226T182339Z`  
**Date:** 2026-12-26  
**Host under test:** `my-agent` (`192.168.122.208`, Ubuntu 24.04.5 LTS)  
**Operator/control host:** Fedora (`virsh -c qemu:///system`)  
**Repository baseline:** local `main`, clean working tree before documentation edits  
**Result:** **PASS** — Agent restart ordering and guest-boot autostart verified.

## Provenance

`operator-console-extracts.md` contains curated, sanitized excerpts transcribed from the operator-provided terminal output in this session. It is not represented as a raw journal export or an independently captured host file. The excerpts preserve the observed commands/results and timestamps needed to substantiate the lifecycle checks. `SHA256SUMS` is generated locally over the retained run files.

## Acceptance

| ID | Test | Result | Evidence |
|---|---|---|---|
| ZEEK-AR-01 | Restart Wazuh Agent; confirm Zeek stop/start propagation and ordering | PASS | Agent restart excerpt; systemd journal timeline |
| ZEEK-AR-02 | Confirm ZeekControl process and Wazuh logcollector after Agent restart | PASS | `zeekctl status`, PID/process, logcollector PID |
| ZEEK-AR-03 | Confirm Agent reconnects to Manager and queue drains | PASS | `status='connected'`, `msg_buffer='0'` |
| ZEEK-BOOT-01 | Guest reboot; confirm Zeek enabled and auto-started | PASS | Fedora `virsh reboot` request; post-boot systemd status |
| ZEEK-BOOT-02 | Verify Zeek starts before Wazuh Agent | PASS | `systemd-analyze critical-chain` and boot journal |
| ZEEK-BOOT-03 | Confirm ZeekControl running and logs present after boot | PASS | PID `1404`; `conn.log`, `dns.log`, `ssh.log` listing |
| ZEEK-BOOT-04 | Confirm Agent remains connected after boot | PASS | Agent state file, `msg_buffer='0'` |

## Key observations

- On Agent restart, `wazuh-agent.service` stopped first, then Zeek stopped; Zeek deployed and reached successful completion before Wazuh Agent started again.
- On guest boot, Zeek systemd unit started at approximately `+4.226s`; Wazuh Agent became active at `+4.934s`.
- ZeekControl reported PID `1404`, started `26 Dec 19:24:28`.
- Zeek unit `enabled`; unit result `success`; Wazuh Agent `active` and `connected`.
- No secrets, agent keys, credentials, MAC addresses or hardware UUIDs are included.

## Limitations

- The original Zeek crash cause remains undetermined.
- An explicit DNS test query from an earlier step was not found in `dns.log` during its immediate check; this run does not claim that query as a captured DNS event.
- `ssh.log` was present after boot, but the post-boot listing does not prove a new SSH event after reboot.
- This is not a full Zeek performance, durability, sensor-coverage or ADV-01 Active Response acceptance test.
- The physical server remains deferred; overall Project 00 remains `PARTIAL — NOT COMPLETE`.
