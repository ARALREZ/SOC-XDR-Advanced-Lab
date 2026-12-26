# Evidence Run — P00-FINAL-20261226T093000Z

**Date:** 2026-12-26 (UTC)  
**Scope:** Project 00 shared infrastructure fresh verification for the VM lab
(Fedora operator host, `my-server`, `my-agent`, Kali). The physical server was
intentionally deferred per operator instruction.  
**Integrity:** All retained files are listed in [SHA256SUMS](SHA256SUMS); verify from
this directory with `sha256sum -c SHA256SUMS`.

## Result summary

- **Overall Project 00:** **PARTIAL — NOT COMPLETE / NOT ACCEPTED** because
  physical-server onboarding is deferred and unverified (required closeout gate).
- Mandatory plan acceptance criteria (`P00-AC-01..05`, `07`, `08`, `10..12`):
  **10/10 PASS**. Optional `P00-AC-06`/`P00-AC-09`: `NOT RUN`.
- Checklist P00-01..18: **15/18 PASS**, weighted **88.9%**, 2 PARTIAL (P00-09,
  P00-14), 1 optional NOT RUN (P00-13).
- Full results: [validation/acceptance-results.md](validation/acceptance-results.md).
  Final report: [validation/final-report.md](validation/final-report.md).

## Evidence layout

| Path | Contents |
|---|---|
| `metadata_start_utc.txt` | Run start timestamp UTC and repository baseline identifier |
| `fedora/host-network-libvirt.txt` | Fedora OS/kernel/interfaces/routes/time, libvirt network/domains/vnet mapping (identifiers redacted) |
| `fedora/route-dns-connectivity.txt` | Fedora ping/traceroute/MTR/DNS baseline to `.178/.208/.112` |
| `fedora/final-verification.txt` | Final Fedora host/libvirt/reachability/tool recheck (identifiers redacted) |
| `my-server/host-network-time.txt` | `my-server` OS/kernel/resources/interfaces/routes/time (identifiers redacted) |
| `my-server/wazuh-services.txt` | Wazuh service state, package versions/holds, Agent 001 status, API/Indexer health |
| `my-server/package-versions.txt` | Package and tool versions/holds |
| `my-server/route-dns-connectivity.txt` | `my-server` ping/MTR/DNS baseline (`traceroute` absent) |
| `my-server/api-firewall-checks.txt` | API loopback/remote checks and firewall/listener state |
| `my-server/logs-exposure.txt` | Listeners, Docker/container presence, log/service exposure checks |
| `my-server/network-correlation-rules.txt` | Existing custom rules relevant to network/SSH correlation (read-only) |
| `my-server/network-health-deploy.txt` | Pre-change Manager rules backup hash, additive rule install hash, XML/ID validation, Manager restart and health |
| `my-server/rules-active-response.txt` | Live Active Response blocks and rules read-only capture |
| `my-server/rules-list.txt` | Existing custom rule inventory/ID list |
| `my-server/post-change-health.txt` | Post-change Dashboard HTTPS, Indexer green health, Filebeat config/output and filtered ossec.log error check |
| `my-server/final-verification.txt` | Final host/service/Agent/listener/rule/API/AR check |
| `my-agent/host-network-time.txt` | `my-agent` OS/kernel/resources/interfaces/routes/time (identifiers redacted) |
| `my-agent/services-wazuh.txt` | Agent/service/package state and daemons |
| `my-agent/wazuh-config-ssh-policy.txt` | Agent Manager endpoint, localfiles, SSH policy and `client.keys` stat only (no content) |
| `my-agent/sensors-logs-firewall.txt` | Suricata/Zeek/Auditd/firewall/log-source state |
| `my-agent/additional-services.txt` | Apache2/CUPS service state, package versions, listeners, log sources, recent Agent connectivity |
| `my-agent/tool-firewall-inventory.txt` | Network tool presence/versions, iptables/nft/UFW state |
| `my-agent/route-dns-connectivity.txt` | `my-agent` ping/traceroute/MTR/DNS baseline |
| `my-agent/network-health-deploy.txt` | Exact `ossec.conf` backup hash, collector hash, additive localfile diff, XML validation, Agent restart/connectivity |
| `my-agent/final-verification.txt` | Final host/service/Agent/telemetry/sensor/firewall check |
| `kali/host-network-time.txt` | Kali OS/kernel/resources/interfaces/routes/time/tools (identifiers redacted) |
| `kali/route-dns-connectivity.txt` | Kali ping/traceroute/DNS baseline (`mtr` absent) |
| `kali/final-verification.txt` | Final Kali host/route/reachability check |
| `physical-server/not-verified.txt` | Truthful deferral note: no physical-server inventory collected |
| `validation/acceptance-results.md` | Per-criterion and checklist acceptance results |
| `validation/final-report.md` | Final run report, metrics, changes, risks and decision |
| `validation/network-health-schema-validation.txt` | Schema validation of collected JSONL event against `configs/network/network-health.schema.json` |
| `validation/network-health-event.jsonl` | Collected single JSONL network-health event (`P00-NH-20261226T093700Z`) |
| `validation/network-health-e2e.txt` | Collector → Agent JSONL → Manager alert evidence and parsed fields |
| `validation/network-health-manager-alert.jsonl` | Manager `alerts.json` matches for the test ID (rule 100100 plus sudo audit alert) |
| `validation/network-health-indexer.txt` | Indexer confirmation, exact `match_phrase` query = 1 hit, alert `D1a1saIBxLFp34Yo089P` |
| `validation/failure-path-api.txt` | AC-07 invalid credentials/malformed input/invalid token/empty result/timeout tests |
| `validation/packet-visibility.txt` | AC-04 capture setup, filter, window, stderr, decoded packets, link-layer check and PCAP hash |
| `validation/packet-visibility-capture.log` | Raw tcpdump stderr from the bounded capture |
| `validation/packet-visibility-my-agent.pcap` | Retained sanitized Linux cooked v1 PCAP (7 packets, SLL source address zeroed) |
| `validation/backup-restore-test.txt` | AC-10 isolated `ossec.conf` backup/restore and Manager rules tar extract/compare check |
| `validation/active-response-review.txt` | Read-only Project 01 rule `100005`/`firewall-drop` applicability review; not executed |
| `validation/sanitization-and-secret-scan.txt` | Post-sanitization identifier/secret checks and Git/doc review checks |

## Live changes recorded

- `my-agent`: installed `/usr/local/bin/p00-network-health-collector.py`, created
  `/var/ossec/logs/network-health/network-health.jsonl`, merged one additive JSON
  localfile into `/var/ossec/etc/ossec.conf` after exact backup, restarted only
  `wazuh-agent`.
- `my-server`: added alert-only rule `100100` in
  `/var/ossec/etc/rules/06_advanced_network_health_rules.xml` after exact rules tar
  backup, restarted only `wazuh-manager`, verified all foundation services and Agent.
- No other host/service/firewall/DNS/Docker/Zeek/credential/rule/AR changes.

## Sanitization

No passwords, tokens, API secrets, private keys or `client.keys` content are included.
MAC addresses, machine/boot IDs, hardware UUID/model fields, disk model identifiers
and IPv6 link-local addresses were redacted from retained host evidence. The PCAP is
a Linux-cooked copy whose SLL source link-layer address was zeroed; no Ethernet MACs
are retained.
