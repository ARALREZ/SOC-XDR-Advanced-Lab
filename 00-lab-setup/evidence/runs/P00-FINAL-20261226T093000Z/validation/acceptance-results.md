# Acceptance Results — P00-FINAL-20261226T093000Z

**Run ID:** `P00-FINAL-20261226T093000Z`  
**Date:** 2026-12-26 (UTC)  
**Repository:** `SOC-XDR-Advanced-Lab`, branch `main`, starting commit `34420cd`  
**Scope:** Project 00 shared infrastructure verification. Fresh VM evidence for
Fedora, `my-server`, `my-agent` and Kali. Physical server intentionally deferred per
operator instruction.  
**Result labels:** `PASS`, `PARTIAL`, `FAIL`, `BLOCKED`, `NOT RUN`.

## Overall decision

**Project 00 result: PARTIAL — NOT COMPLETE / NOT ACCEPTED.**

All mandatory **virtual-lab** acceptance criteria and all 10 mandatory plan criteria
passed. However, physical-server onboarding is a required closeout gate and was
deferred/unverified per explicit operator instruction. No physical-server inventory,
management path, recovery path, connectivity or Agent enrollment evidence exists.
Optional Tracecat/SOAR integration criteria (`P00-AC-06`, `P00-AC-09`) were not run
and are not required for the Wazuh foundation.

## Plan acceptance criteria (`P00-AC-01..12`)

| ID | Result | Evidence and summary |
|---|---|---|
| P00-AC-01 Host/network inventory accurate | **PASS** (virtual-lab scope) | `fedora/host-network-libvirt.txt`, `my-server/host-network-time.txt`, `my-agent/host-network-time.txt`, `kali/host-network-time.txt`; OS/kernel/interfaces/routes/time/resources and service versions captured live. Physical server excluded/deferred (`physical-server/not-verified.txt`). |
| P00-AC-02 Fedora/libvirt topology understood | **PASS** | `fedora/host-network-libvirt.txt`, `fedora/final-verification.txt`: NAT `default`, `virbr0 192.168.122.1/24`, domains `Kali vnet0`, `ubuntu-desktop vnet1`, `Ubuntu-Server vnet2`; `fedora` shut off. |
| P00-AC-03 Route baseline reproducible | **PASS** | `{fedora,my-server,my-agent,kali}/route-dns-connectivity.txt`: ping/traceroute/MTR/DNS from four vantage points. Tool absences recorded (`traceroute` absent on `my-server`, `mtr` absent on Kali). DNS differs by vantage: Kali NOERROR via `192.168.122.1`; Fedora NXDOMAIN; Ubuntu guests SERVFAIL. |
| P00-AC-04 Packet capture point valid | **PASS** | `validation/packet-visibility.txt`, `validation/packet-visibility-my-agent.pcap`: bounded tcpdump on `my-agent` (`-i any -y LINUX_SLL`, filter `host 192.168.122.112 and host 192.168.122.208 and tcp port 22`, 10 s timeout) observed one Kali→`my-agent:22` connect: 7 packets, 0 drops, SYN/SYN-ACK/ACK/FIN/SSH banner/RST. Sanitized SLL source address zeroed. SHA-256 `380a2284093aa6136ec5d9fe22e5ea49936955cd6534df85d6546f26c079cdbd`. |
| P00-AC-05 Wazuh foundation healthy | **PASS** | `my-server/{wazuh-services,package-versions,post-change-health,final-verification}.txt`, `my-agent/{services-wazuh,final-verification}.txt`: Manager/Indexer/Dashboard `4.14.10-1`, Filebeat `7.10.2-2`, all held/active/enabled; Indexer HTTPS 200, cluster green, 1 node, 149 shards, 0 unassigned; Dashboard HTTPS 302; API loopback 401 unauth; Agent 001 Active, all daemons running, TCP `.208→.178:1514`; plus live network-health event. Visual Dashboard login not performed. |
| P00-AC-06 *OPTIONAL* Tracecat reads Wazuh securely | **NOT RUN** | Optional extension not attempted; no integration accounts/workflows. Not required for Wazuh foundation. |
| P00-AC-07 Failure paths handled | **PASS** | `validation/failure-path-api.txt`: invalid credentials 401; malformed Basic/JSON 401; invalid token 401; authenticated malformed query `limit`/`select` 400; empty result 200 with 0 items; control Agent 001 200 active; controlled local non-responsive listener timeout 2.03 s handled. No brute force/outage induced. |
| P00-AC-08 Network health event reaches Wazuh | **PASS** | Assets under `00-lab-setup/configs/`; schema validation `validation/network-health-schema-validation.txt` (0 errors, 15 required fields, 0 extra); `validation/network-health-e2e.txt`, `validation/network-health-indexer.txt`: event `P00-NH-20261226T093700Z` (JSONL SHA-256 `4393f16abdd8f90cdebd4febf850bb9aecae6916b6dfbe54ef588c74a66c6939`) → Agent JSONL → Manager alert rule `100100` level 5 ID `1798277810.553080` at `2026-12-26T09:36:50.493+0000` → exact Indexer `match_phrase` query 1 hit `D1a1saIBxLFp34Yo089P` in `wazuh-alerts-4.x-2026.12.26`, Manager `alerts.json` rule count 1. |
| P00-AC-09 *OPTIONAL* Workflow actions auditable | **NOT RUN** | Optional workflow auditability not implemented/tested; not required for baseline. |
| P00-AC-10 Backup and recovery tested | **PASS** (controlled configuration restore check) | `validation/backup-restore-test.txt`, `my-agent/network-health-deploy.txt`, `my-server/network-health-deploy.txt`: exact pre-change backups with SHA-256 on-host under `/var/backups/p00-final-20261226T093000Z/`; `my-agent/ossec.conf` backup/source/isolated restore hash match `dfbdc342…f5a9fa21`, XML parse ok, 17 localfiles, 1 network-health entry; pre-change backup `5c1b7c2f…4b9a8` XML parse ok with 0 network-health entries; Manager rules backup `7b24bbf4…63fbb20` tar integrity ok, 8 files extracted/parsed/compared identical to unchanged live rules; cleanup done, live config not overwritten. Not full DR/HA or Indexer data restore. |
| P00-AC-11 Documentation matches reality | **PASS** | Project 00 README, STATUS, inventory, topology, network architecture, verification runbook, safety/recovery, physical-server onboarding, checklist, plan, evidence register and acceptance results reconciled to 2026-12-26. Discrepancies documented: physical-server deferral; `my-agent` Apache `:80`/CUPS `:631`; Zeek failed; DNS vantage differences; Project 01 README names `my-agent` while intended architecture names physical server (Project 01 not modified). |
| P00-AC-12 Git changes reviewed | **PASS** | Scoped `git status`/`git diff --check`/`git diff --stat`; only `00-lab-setup/` changed; no stage/commit/push; secret/identifier/link scans clean; `SHA256SUMS` verified with `sha256sum -c`. |

### Acceptance progress

- Mandatory plan criteria (excluding optional AC-06, AC-09): **10 / 10 PASS = 100%**.
- All 12 criteria: **10 / 12 PASS = 83.3%** (2 optional `NOT RUN`).
- Overall Project 00 **PARTIAL / NOT ACCEPTED** due to deferred physical-server
  onboarding gate.

## P00-01..P00-18 checklist results

| ID | Result | Summary |
|---|---|---|
| P00-01 | PASS | Inventory/topology live-verified for four VMs/operator host; physical server deferred. |
| P00-02 | PASS | `4.14.10-1` Manager/Indexer/Dashboard/Agent; Filebeat `7.10.2-2`; holds confirmed. |
| P00-03 | PASS | Services active/enabled; Indexer green; Dashboard 302; API 401 unauth; Filebeat output OK. |
| P00-04 | PASS | Agent 001 Active, connected, daemons running. |
| P00-05 | PASS | Live network-health event rule `100100` → 1 alert → 1 Indexer hit; prior SSH delivery retained. |
| P00-06 | PASS | Filebeat config/output OK and live event indexed. |
| P00-07 | PASS | 15 optional stack containers running; no Docker changes. |
| P00-08 | PASS | Prior Tracecat `/` 200 and `/api/health` 200 retained; this run containers running; function unverified. |
| P00-09 | PARTIAL | Temporal reliability previously mixed; not fully re-run; no reset. |
| P00-10 | PASS | Prior MCP failure (`Issuer URL must be HTTPS`) recorded; kept stopped; optional. |
| P00-11 | PASS | Exposure matrix: `my-server` 443/8080/1514/1515/22, loopback 55000/9200/9300; `my-agent` 22, Apache 80, loopback 631; host firewalls inactive. |
| P00-12 | PASS | API loopback-only; failure paths handled. |
| P00-13 | NOT RUN | Optional Tracecat–Wazuh integration not attempted. |
| P00-14 | PARTIAL | 5 worker/executor containers lack healthchecks; no Compose change. |
| P00-15 | PASS | Backups with SHA-256, rollback paths, isolated restore verification. |
| P00-16 | PASS | Sanitized evidence and verified `SHA256SUMS`. |
| P00-17 | PASS | Project 00 docs reconciled; discrepancies documented. |
| P00-18 | PASS | Scoped Git/link/secret review; only `00-lab-setup/` changed; no Git remote action. |

Checklist progress: **15/18 strict = 83.3%**; weighted **88.9%** (15 PASS, 2 PARTIAL,
1 optional NOT RUN). Core Wazuh Foundation subset (`P00-02..06`, `P00-12`): **6/6**.

## Scope and safety compliance

- Work confined to `00-lab-setup/` in `SOC-XDR-Advanced-Lab`; Project 01 read-only.
- No stage/commit/push; no destructive Git; no Docker cleanup/prune/volume deletion;
  no Wazuh reinstall; no unrelated service restart; no Zeek restart; no firewall/DNS/
  Caddy changes; no credential rotation.
- Two reviewed additive changes only: Agent network-health collector/localfile and
  Manager alert-only rule `100100`, with exact backups, SHA-256 and documented
  rollback.
- No secrets, API passwords/tokens, private keys or `client.keys` content in evidence;
  MAC addresses, machine/boot IDs, hardware UUID/model fields and IPv6 link-local
  addresses redacted; PCAP link-layer source address zeroed.
- Active Response rule `100005`/`firewall-drop` reviewed only; not executed; ADV-01 not
  started.
