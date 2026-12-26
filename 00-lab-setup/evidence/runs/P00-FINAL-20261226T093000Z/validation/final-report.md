# Final Report — P00-FINAL-20261226T093000Z

**Date:** 2026-12-26 UTC  
**Repository:** `~/Projects/SOC-XDR-Advanced-Lab` (`main`, baseline `34420cd`,
working tree left uncommitted/unstaged/unpushed)  
**Scope:** Project 00 shared infrastructure verification and reconciliation.

## 1. Decision

**Overall Project 00: PARTIAL — NOT COMPLETE / NOT ACCEPTED.**

- All mandatory **virtual-lab** acceptance criteria passed: `P00-AC-01..05`, `07`,
  `08`, `10..12` = **10/10 (100%)**.
- Optional `P00-AC-06` and `P00-AC-09` = `NOT RUN` (optional, not required for Wazuh
  baseline).
- Checklist P00-01..18 = **15 PASS, 2 PARTIAL, 1 optional NOT RUN** → strict
  **83.3%**, weighted **88.9%**.
- **Blocking gate:** physical-server onboarding was explicitly deferred per operator
  instruction and is `DEFERRED / NOT VERIFIED`; no live inventory or enrollment
  evidence exists. Project 00 cannot honestly be marked COMPLETE without it.
- ADV-01 was not started; Active Response was not executed.

## 2. Per-host verified state

| Host | Verified status |
|---|---|
| Fedora operator host | Fedora Linux 45, kernel `7.3.9-300.fc45.x86_64`; `wlp194s0 192.168.200.56/24`, default via `192.168.200.1`; `virbr0 192.168.122.1/24`; libvirt `default` NAT active/autostart/persistent; running domains `Kali`/`vnet0`, `ubuntu-desktop`/`vnet1`, `Ubuntu-Server`/`vnet2`; `fedora` shut off; NTP synchronized/active; RTC local-time warning remains. |
| `my-server` | Ubuntu 24.04.5 LTS, kernel `6.8.0-155-generic`; `enp1s0 192.168.122.178/24`; Wazuh Manager/Indexer/Dashboard `4.14.10-1`, Filebeat `7.10.2-2`, all active/enabled/held; Indexer HTTPS 200 green/1 node/149 shards/0 unassigned; Dashboard 302; API `127.0.0.1:55000` unauth 401; Agent 001 Active; UFW/firewalld inactive, nft 136 lines (Docker tables); 15 optional Tracecat/Temporal containers running. |
| `my-agent` | Ubuntu 24.04.5 LTS, kernel `7.0.0-44-generic`; `enp1s0 192.168.122.208/24`; Wazuh Agent `4.14.10-1` active/held, all daemons running, connected `.178:1514`; Suricata `8.0.9` active/fresh EVE; Zeek `9.0.2` crashed/stale (not restarted); Auditd active; Apache2 `*:80` active/enabled; CUPS loopback `631` active/enabled; UFW/firewalld inactive, nft 0 lines, iptables default ACCEPT; no `/var/log/auth.log` localfile; new network-health localfile present. |
| Kali | Kali GNU/Linux Rolling `2026.4`, kernel `7.2.15+kali-amd64`; `eth0 192.168.122.112/24`; NTP active; `traceroute`/`ping`/`dig`/`nc`/`tcpdump`/`sshpass` present, `mtr` absent; resolves `my-server`/`my-agent` via `192.168.122.1` (NOERROR). |
| Physical server | `DEFERRED / NOT VERIFIED`; no inventory/connectivity/enrollment evidence. |

## 3. Key results

- **Route/DNS baseline (AC-03):** all four hosts captured ping/traceroute/MTR where
  installed and DNS checks; adjacent lab hosts reachable in 1 hop/0% loss. DNS differs
  by vantage: Kali NOERROR via libvirt DNS; Fedora NXDOMAIN; Ubuntu guests SERVFAIL.
- **Packet visibility (AC-04):** 7-packet sanitized Linux cooked v1 PCAP (0 drops) of
  Kali→`my-agent:22`; SYN/SYN-ACK/ACK/FIN/SSH banner/RST; SHA-256
  `380a2284093aa6136ec5d9fe22e5ea49936955cd6534df85d6546f26c079cdbd`.
- **Failure paths (AC-07):** 401 invalid creds/malformed/invalid token; 400
  authenticated malformed query fields; 200 empty result (0 items); control Agent 001
  active (200); controlled timeout 2.03 s handled.
- **Network-health telemetry (AC-08):** schema `1.0` validation 0 errors/15 required
  fields; test `P00-NH-20261226T093700Z` event JSONL SHA-256
  `4393f16abdd8f90cdebd4febf850bb9aecae6916b6dfbe54ef588c74a66c6939`; Manager alert
  rule `100100` level 5 ID `1798277810.553080`; Indexer exact match 1 hit
  `D1a1saIBxLFp34Yo089P`; no duplicate. Collector uses only approved single
  destination and bounded `ping`/route/DNS.
- **Backup/restore (AC-10):** exact on-host backups with SHA-256; isolated restored
  `my-agent/ossec.conf` matched current hash and parsed XML with 17 localfiles/1
  network-health entry; pre-change backup parsed with 0 network-health entries;
  Manager rules tar passed integrity and 8 extracted rules matched unchanged live
  files; cleanup done. Not full DR/HA.
- **Active Response review:** rule `100005` uses `firewall-drop` (ELF, `iptables`),
  `location=local`, timeout 600, enabled, no agent restriction; `my-agent` has
  iptables `v1.8.10 (nf_tables)`, nft 0 lines, default ACCEPT; physical server
  unverified. No Active Response test executed.

## 4. Changes applied (minimal, backed up, rollback documented)

1. **`my-agent`:** backup `/var/ossec/etc/ossec.conf` →
   `/var/backups/p00-final-20261226T093000Z/my-agent/ossec.conf.before-network-health`
   (`5c1b7c2f…4b9a8`); installed `/usr/local/bin/p00-network-health-collector.py`
   (`0ad55290…7a6e00`); created `/var/ossec/logs/network-health/network-health.jsonl`;
   merged one additive JSON localfile (validated XML; new hash
   `dfbdc342…f5a9fa21`); restarted only `wazuh-agent`.
2. **`my-server`:** backup rules to
   `/var/backups/p00-final-20261226T093000Z/my-server/manager-rules-before-network-health.tar.gz`
   (`7b24bbf4…63fbb20`); added
   `/var/ossec/etc/rules/06_advanced_network_health_rules.xml` (`e0505acf…28c467f6`,
   rule `100100`, alert-only); validated XML/unique ID; restarted only
   `wazuh-manager`; all foundation services and Agent verified healthy after.
3. Repo artifacts: `00-lab-setup/configs/network/network-health.schema.json`,
   `configs/network/network-health-collector.py`,
   `configs/wazuh/agent/network-health.localfile.xml`,
   `configs/wazuh/manager/100100_advanced_network_health_rules.xml`.

No existing custom rules, Active Response config, firewall, DNS, packages, Docker
containers/volumes, Zeek state or credentials were changed. No stage/commit/push.

## 5. Discrepancies and documentation reconciliation

- Corrected `my-agent` listener documentation: Apache2 `*:80` and CUPS loopback `631`
  are live in addition to SSH `22`.
- Documented dynamic libvirt vnet mapping change (`vnet0/1/2` replacing
  `vnet7/9/10`); `fedora` domain shut off.
- Documented DNS vantage behavior; no DNS change.
- Documented physical-server deferral as a closeout blocker.
- Documented Project 01 README target discrepancy (`my-agent` vs physical server);
  Project 01 not modified.
- Recorded prior credential-exposure finding S-01 rotation still pending and
  `my-server` JSON-decoder error lines pre-existing/filtered.
- Updated README, STATUS, inventory, topology, network architecture, verification
  runbook, safety/recovery, physical-server onboarding, checklist status, plan
  progress, evidence register and acceptance results.

## 6. Risks, limitations and next actions

1. **Physical server not onboarded** — blocking; execute onboarding checklist with
   live evidence when authorized.
2. **Project 01 target mismatch** — reconcile before starting ADV-01.
3. **Active Response not tested** — requires separately authorized lifecycle test
   with console recovery and firewall-backend verification.
4. **Optional stack reliability** — MCP failed, LiteLLM CPU, 5 worker healthchecks
   missing, Temporal partial; not Wazuh dependency; no changes without approval.
5. **Zeek crashed/stale** — Foundation P06-owned; recover separately.
6. **Credential rotation S-01** — approval-gated; not executed.
7. **No HA/full DR** — single Manager/Indexer node; backup test limited to selected
   configuration files.
8. **Dashboard visual login** and optional Tracecat integration not tested.

## 7. Evidence integrity

All retained evidence under this run directory is covered by `SHA256SUMS`, verified
with `sha256sum -c`; secret/identifier/link scans and scoped Git checks are recorded in
`validation/sanitization-and-secret-scan.txt`. Prior 2026-12-25 run remains unchanged
under `evidence/runs/P00-AGENT001-20261225T130454Z/`.
