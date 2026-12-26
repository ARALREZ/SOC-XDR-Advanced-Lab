# Infrastructure Verification — Project 00

**Created:** 2026-12-24 (updated 2026-12-26)

**Run status:** **PARTIAL — NOT COMPLETE.** The 2026-12-26 live run
`P00-FINAL-20261226T093000Z` verified Fedora, `my-server`, `my-agent` and Kali live
and completed the mandatory virtual-lab checks: route/DNS baseline, bounded
packet-capture proof, Wazuh API failure paths, network-health telemetry end-to-end,
hash-verified backup/isolated restore check and documentation reconciliation.
Evidence is under
[../evidence/runs/P00-FINAL-20261226T093000Z/](../evidence/runs/P00-FINAL-20261226T093000Z/).
A historical read-only Zeek/Suricata recheck is recorded under
[../evidence/runs/P00-SENSORS-20261226T094855Z/](../evidence/runs/P00-SENSORS-20261226T094855Z/).
The later Zeek Agent-restart and guest-boot validation is recorded under
[../evidence/runs/P00-ZEEK-AUTOSTART-20261226T182339Z/](../evidence/runs/P00-ZEEK-AUTOSTART-20261226T182339Z/).
The **physical server was deliberately deferred per operator instruction** and
remains unverified; overall Project 00 cannot be marked COMPLETE until it is
onboarded with real evidence. Optional Tracecat–Wazuh integration/workflow criteria
(`P00-AC-06`, `P00-AC-09`) remain `NOT RUN` and are not required for the Wazuh
foundation. Prior 2026-12-25 evidence is retained at
[../evidence/runs/P00-AGENT001-20261225T130454Z/](../evidence/runs/P00-AGENT001-20261225T130454Z/).

**Purpose:** provide a concise, repeatable baseline check for the shared Advanced
infrastructure and record results with provenance. This complements the Foundation
validation scripts and does not replace them.

## 1. Status summary — 2026-12-26

| Check area | Status | Evidence (under latest run unless noted) |
|---|---|---|
| Live host identity/OS/kernel/memory/disk on Fedora, `my-server`, `my-agent`, Kali | `VERIFIED LIVE` 2026-12-26 | `fedora/host-network-libvirt.txt`, `my-server/host-network-time.txt`, `my-agent/host-network-time.txt`, `kali/host-network-time.txt`, `*/final-verification.txt` |
| Interface, address, route and time sync | `VERIFIED LIVE` 2026-12-26 (all four hosts NTP synchronized/active; Fedora RTC local-time warning) | same host files |
| Fedora libvirt network/bridge/tap inventory | `VERIFIED LIVE` 2026-12-26 (`qemu:///system`: NAT default, `virbr0 192.168.122.1/24`, `vnet0/1/2` ↔ 3 running domains) | `fedora/host-network-libvirt.txt`, `fedora/final-verification.txt` |
| Route/DNS baseline | `PASS` 2026-12-26 (ping/traceroute/MTR/DNS from four hosts; tool absence recorded; DNS behavior documented) | `fedora/route-dns-connectivity.txt`, `my-server/route-dns-connectivity.txt`, `my-agent/route-dns-connectivity.txt`, `kali/route-dns-connectivity.txt` |
| Packet-capture visibility | `PASS` 2026-12-26 (7 packets, 0 drops; sanitized Linux cooked PCAP) | `validation/packet-visibility.txt`, `validation/packet-visibility-my-agent.pcap` |
| Wazuh service/version/Agent `001` health | `VERIFIED LIVE` 2026-12-26 (Manager/Indexer/Dashboard `4.14.10-1`, Filebeat `7.10.2-2`, all held and active/enabled; Agent `001` Active/connected) | `my-server/wazuh-services.txt`, `my-server/package-versions.txt`, `my-server/final-verification.txt`, `my-agent/services-wazuh.txt`, `my-agent/final-verification.txt` |
| Real endpoint-to-Manager event delivery | `VERIFIED OPERATIONAL` 2026-12-26 (network-health rule `100100`, 1 alert, 1 Indexer hit); prior SSH `5710` delivery retained 2026-12-25 | `validation/network-health-e2e.txt`, `validation/network-health-indexer.txt`; prior run files |
| Filebeat output | `VERIFIED LIVE` 2026-12-26 (`test config` OK, `test output` OK, server `7.10.2`) | `my-server/post-change-health.txt`, `my-server/wazuh-services.txt` |
| Wazuh API loopback binding and remote refusal | `VERIFIED LIVE` 2026-12-26 (`127.0.0.1:55000`, unauth 401, remote unreachable) | `my-server/final-verification.txt`, `my-server/api-firewall-checks.txt` |
| Wazuh API failure paths (`P00-AC-07`) | `PASS` 2026-12-26 (invalid creds 401, malformed input 401/400, invalid token 401, empty result 200/0 items, controlled timeout 2.03 s) | `validation/failure-path-api.txt` |
| Network-health collector/schema/ingestion (`P00-AC-08`) | `PASS` 2026-12-26 (schema 1.0 validation 0 errors; collector → Agent JSONL → Manager alert → 1 Indexer hit) | `validation/network-health-e2e.txt`, `validation/network-health-schema-validation.txt`, `validation/network-health-indexer.txt` |
| Backup and isolated restore (`P00-AC-10`) | `PASS` 2026-12-26 (exact backups with SHA-256; isolated restore hash/XML check; Manager rules tar extract/compare unchanged; live config not overwritten) | `validation/backup-restore-test.txt`, `my-agent/network-health-deploy.txt`, `my-server/network-health-deploy.txt` |
| Active Response applicability review | `REVIEWED — NOT EXECUTED` (rule `100005` → `firewall-drop`, local, 600 s; `my-agent` iptables `v1.8.10 (nf_tables)`, 0 nft rules; physical server unverified) | `validation/active-response-review.txt` |
| Sensor state (`my-agent`) | Suricata `8.0.9` `VERIFIED LIVE` (active/enabled, AF_PACKET `enp1s0`, EVE fresh at baseline recheck; high-volume SID `2200121` observed, unchanged); Zeek `9.0.2` `VERIFIED OPERATIONAL` (`zeek.service` enabled; ZeekControl running after Agent restart and guest reboot; starts before Wazuh Agent; Foundation P06-owned) | Historical state: `P00-SENSORS-20261226T094855Z`; current lifecycle proof: `evidence/runs/P00-ZEEK-AUTOSTART-20261226T182339Z/` |
| Additional `my-agent` services | Apache2 `2.4.58-1ubuntu8.21` active/enabled on `*:80`; CUPS `2.4.7-1.2ubuntu7.17` active on loopback `631` | `my-agent/additional-services.txt`, `my-agent/tool-firewall-inventory.txt` |
| Optional Tracecat/Temporal stack inventory/health | Inventory 15 running containers; `RUNNING — FUNCTIONALITY UNVERIFIED`; MCP failed; LiteLLM high CPU; 5 workers lack healthchecks (2026-12-25 functional detail retained) | `my-server/logs-exposure.txt`; prior run files |
| Tracecat/Temporal authenticated integration and Wazuh workflows | `NOT RUN` / `PLANNED` (optional; not required) | — |
| Physical-server onboarding | `DEFERRED / NOT VERIFIED` per operator instruction | `physical-server/not-verified.txt` |

Result labels: `PASS`, `FAIL`, `BLOCKED`, `NOT RUN` (plus `PARTIAL` for mixed
evidence in [checklist-status.md](checklist-status.md)). Never convert `NOT RUN` or a
configuration file into `PASS`.

## 2. Safety preconditions

Before running any check:

- Confirm this is the owned isolated lab; never target third-party systems.
- Start read-only. Any approved configuration change requires an exact backup with
  SHA-256, a minimal additive edit (never overwrite full `ossec.conf`), validation,
  one controlled restart of only the affected service, post-change health checks and a
  documented rollback path.
- Record UTC timestamps (`date -u --iso-8601=seconds`) and host/vantage point.
- Sanitize output: no passwords, tokens, agent keys (`client.keys`), private keys,
  API passwords or unredacted captures. Redact MAC addresses, hardware identifiers,
  UUIDs and IPv6 link-local addresses from retained evidence.
- Do not run `docker system prune`, volume/network deletion or broad cleanup.
- Preserve existing uncommitted work in both repositories; do not stage/commit/push
  without authorization.
- Zeek/Suricata remain Foundation P06-owned. The Zeek service lifecycle change
  recorded in `docs/zeek-agent-autostart.md` is already implemented and verified;
  do not improvise further sensor changes outside the Foundation maintenance process.
- Do not execute Active Response or start ADV-01 from Project 00.

## 3. Per-host discovery commands

Run on each Linux host (Fedora, `my-server`, `my-agent`, Kali) as appropriate:

```bash
date -u --iso-8601=seconds
hostnamectl
cat /etc/os-release
uname -a
timedatectl
ip -br link
ip -br addr
ip route
ip route get 192.168.122.178
ip route get 192.168.122.208
ip route get 192.168.122.112
df -hT
free -h
```

Record hostname, OS/kernel, interfaces/addresses, default gateway, route selection and
source address, DNS resolver configuration, timezone/NTP sync state and disk/memory.

### Fedora / libvirt (read-only)

```bash
virsh -c qemu:///system net-list --all
virsh -c qemu:///system list --all
virsh -c qemu:///system net-dumpxml default
for d in Kali ubuntu-desktop Ubuntu-Server; do virsh -c qemu:///system domiflist "$d"; done
ip -br link
```

Record bridge, forward mode (NAT/routed/isolated), DHCP range, vnet mapping and host
routes. Use `qemu:///system`; the default `qemu:///session` does not show lab domains.
Do not modify networks. Redact domain UUIDs and MAC addresses from retained evidence.

### `my-server`

```bash
systemctl is-active wazuh-manager wazuh-indexer wazuh-dashboard filebeat
systemctl is-enabled wazuh-manager wazuh-indexer wazuh-dashboard filebeat
dpkg-query -W -f='${Package} ${Version}\n' \
  wazuh-manager wazuh-indexer wazuh-dashboard wazuh-agent filebeat 2>/dev/null
apt-mark showhold | sort
sudo ss -lntup
sudo grep -nE 'host:|port:' /var/ossec/api/configuration/api.yaml
curl -sk -o /dev/null -w '%{http_code}\n' https://127.0.0.1:55000/
docker ps --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}'
docker network ls
docker volume ls
```

### `my-agent`

```bash
systemctl is-active wazuh-agent ssh suricata apache2 cups auditd
systemctl is-enabled wazuh-agent ssh suricata apache2 cups auditd 2>/dev/null
dpkg-query -W -f='${Package} ${Version}\n' \
  wazuh-agent suricata apache2 apache2-bin cups auditd 2>/dev/null
/opt/zeek/bin/zeek --version 2>/dev/null || echo 'Zeek not available'
sudo /opt/zeek/bin/zeekctl status 2>/dev/null || true
apt-mark showhold | sort
sudo ss -lntp
sudo grep -nE '<address>|<port>|<protocol>|log_format|location' /var/ossec/etc/ossec.conf
ip -br addr show dev enp1s0
sudo iptables -V; sudo iptables -S
sudo ufw status; systemctl is-active firewalld; sudo nft list ruleset | wc -l
```

Verify Agent Manager endpoint `192.168.122.178:1514/tcp`, journald SSH input with no
duplicate `/var/log/auth.log` localfile, Apache/CUPS listeners and sensor state. Do
not print `client.keys`.

### Kali

```bash
date -u --iso-8601=seconds
hostnamectl
ip -br addr
ip route
ip route get 192.168.122.178
ip route get 192.168.122.208
for t in traceroute mtr ping dig nc tcpdump tshark; do command -v "$t" || echo "$t absent"; done
dig +short my-server @192.168.122.1
dig +short my-agent @192.168.122.1
```

## 4. Wazuh health and exposure recheck

```bash
sudo /var/ossec/bin/agent_control -lc
systemctl is-active wazuh-manager wazuh-indexer wazuh-dashboard filebeat
filebeat test config -c /etc/filebeat/filebeat.yml
filebeat test output -c /etc/filebeat/filebeat.yml
```

Authenticated API/Indexer checks must read credentials into memory only (never print
or save them); record status codes, counts and rule/test IDs only. Dashboard visual UI
login was not performed; HTTPS `302` is reachability, not authenticated UI health.

## 5. Time alignment and packet-visibility proof

1. Compare UTC time and NTP state across all hosts; all four were synchronized/active
   on 2026-12-26.
2. Generate one short harmless test-ID-labelled TCP/22 flow from Kali to `my-agent`;
   do not alter SSH auth policy.
3. Run a bounded capture on the proposed interface. On `my-agent`, use a
   link-layer-sanitized capture (`-i any -y LINUX_SLL`) so no hardware MAC is
   retained:
   `sudo timeout 10 tcpdump -i any -y LINUX_SLL -nn -s 0 -U -w /tmp/flow.pcap 'host 192.168.122.112 and host 192.168.122.208 and tcp port 22'`.
4. Confirm SYN/SYN-ACK/ACK/FIN and SSH banner; zero the SLL source address bytes in
   the retained copy; hash the sanitized PCAP and record tool/filter/interface/window.
5. Do not assume Fedora sees VM-to-VM unicast; do not change bridge/mirror config
   without approval.

## 6. Evidence recording template

For each run record: test ID, UTC timestamps, operator, repository commit and
working-tree state; host/vantage, command, exit status, sanitized output; expected vs
observed; result; discrepancies and reconciliation; SHA-256 of retained files.
Actual evidence only — never placeholder evidence. Retained sensitive identifiers must
be redacted and `SHA256SUMS` verified with `sha256sum -c`.

## 7. Current known discrepancies (2026-12-26)

| Discrepancy | Documented/live interpretation | Live status |
|---|---|---|
| Old Advanced Wazuh `4.9.2` vs Foundation `4.14.10-1` | `4.14.10-1` canonical; Filebeat `7.10.2-2` | `VERIFIED LIVE` 2026-12-26, all held |
| Old Advanced Suricata `7.0.3` on `my-server` vs Foundation P06 on `my-agent` | Suricata on `my-agent` `enp1s0` | `VERIFIED LIVE` 2026-12-26: `8.0.9` active/enabled, EVE fresh; not on `my-server` |
| Old Advanced Fedora `192.168.122.1` / `172.16.62.231` | Management `192.168.200.56`; `.122.1` is `virbr0` gateway | `VERIFIED LIVE` 2026-12-26 |
| Libvirt vnet names changed | Dynamic names; don't reuse old values | 2026-12-26: `Kali vnet0`, `ubuntu-desktop vnet1`, `Ubuntu-Server vnet2`; `fedora` shut off |
| Zeek previously listed TODO vs installed `9.0.2` | Foundation P06-owned | Historical crash state was superseded by `P00-ZEEK-AUTOSTART-20261226T182339Z`: `zeek.service` enabled; ZeekControl running after Agent restart and guest reboot; starts before Wazuh Agent |
| `my-agent` only TCP/22 listening (prior docs) | Observed Apache2 `*:80` and CUPS loopback `631` | Corrected in docs; services `VERIFIED LIVE` 2026-12-26 |
| Kali internal inventory/state | Prior 2026-12-25 SSH auth denied | `VERIFIED LIVE` 2026-12-26; `mtr` absent, other tools present |
| DNS resolution of lab names | Vantage-dependent | Kali NOERROR via `.122.1`; Fedora NXDOMAIN; Ubuntu guests SERVFAIL; no change made |
| Optional Tracecat stack | Not a Wazuh dependency | 15 running containers; `RUNNING — FUNCTIONALITY UNVERIFIED`; MCP failed; LiteLLM high CPU; 5 worker healthchecks missing |
| Physical server vs Project 01 target | Project 01 README names `my-agent`; new architecture intends physical server | Discrepancy documented in Project 00; Project 01 not modified; physical server deferred/unverified |
| Advanced repository root README stale statements | Out of scope; not modified | Documented gap |
| Previous credential exposure S-01 | API key / Agent `001` client key appeared in prior output | Values not reproduced; rotation proposal pending; no rotation done |
| `my-server` ossec.log JSON decoder errors | Pre-existing `Too many fields for JSON decoder` lines observed | Filtered in post-change error check; no new non-decoder errors after restart |
