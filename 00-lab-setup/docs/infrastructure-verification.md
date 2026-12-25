# Infrastructure Verification — Project 00

**Created:** 2026-12-24 (updated 2026-12-25)

**Run status:** **PARTIAL** — live read-only verification was performed 2026-12-25
under run `P00-AGENT001-20261225T130454Z` for Fedora/`my-server`/`my-agent` (and
Kali reachability only). Agent `001` was already auto-recovered before the run; no
host/configuration/service/container/firewall change was applied. Evidence is under
[../evidence/runs/P00-AGENT001-20261225T130454Z/](../evidence/runs/P00-AGENT001-20261225T130454Z/).
Remaining unverified items: Kali authenticated internal inventory (SSH auth denied),
full traceroute/MTR/DNS route baseline, bounded packet-capture visibility proof,
network-health telemetry, Advanced backup/restore test, optional Tracecat–Wazuh
integration/workflows.

**Purpose:** provide a concise, repeatable, read-only baseline check for the shared
Advanced infrastructure and record results with provenance. This is not a replacement
for the Foundation validation scripts; it complements them.

## 1. Status summary

| Check area | Status | Evidence |
|---|---|---|
| Live host identity/OS/kernel/memory/disk on Fedora, `my-server`, `my-agent`, Kali | `VERIFIED LIVE` for Fedora/`my-server`/`my-agent`; Kali `BLOCKED`/`UNVERIFIED` (SSH auth denied; ping/TCP22 reachable) | `metadata/host-baseline.md`, `metadata/fedora-libvirt-time.txt`, `my-server/host-state.txt`, `my-agent/agent-after.txt`, `validation/kali-readonly-check.txt` |
| Interface, address, route and time sync | Fedora/`my-server`/`my-agent` `VERIFIED LIVE` (all synchronized, NTP active; Fedora RTC local-time warning); Kali `UNVERIFIED` | `metadata/fedora-libvirt-time.txt`, `my-server/host-state.txt`, `my-agent/agent-after.txt` |
| Fedora libvirt network/bridge/tap inventory | `VERIFIED LIVE` 2026-12-25 (`qemu:///system`: NAT default, `virbr0 192.168.122.1/24`, `vnet7/9/10` ↔ 3 running domains) | `metadata/fedora-libvirt-time.txt` |
| Wazuh service/version/Agent `001` health | `VERIFIED LIVE` 2026-12-25 (services active/enabled; held; Agent `001` Active/connected PID 1276; stale PID absent; auto-recovered before run) | `my-server/wazuh-health.txt`, `my-server/agent-control-before.txt`, `my-server/agent-control-after.txt`, `my-agent/agent-before.txt`, `my-agent/agent-after.txt`, `my-agent/pid-state-before.txt` |
| Real endpoint-to-Manager event delivery | `VERIFIED OPERATIONAL` 2026-12-25 (1 journald event → 1 alert rule `5710` → 1 Indexer hit; no duplicate) | `my-agent/event-generation.txt`, `my-agent/agent-logs.txt`, `my-server/event-receipt.txt`, `my-server/indexer-event-check.txt` |
| Filebeat output | `VERIFIED LIVE` 2026-12-25 (config/output OK, registry fresh, no recent errors) | `my-server/wazuh-health.txt` |
| Wazuh API loopback binding and remote refusal | `VERIFIED LIVE` 2026-12-25 (`127.0.0.1:55000`, unauth 401, remote TCP/55000 unreachable; authenticated read-only API 200 with secrets in memory only) | `my-server/exposure.txt`, `my-server/wazuh-api-auth.txt`, `metadata/fedora-libvirt-time.txt` |
| Optional Tracecat/Temporal stack inventory/health | `VERIFIED LIVE` inventory; `RUNNING — FUNCTIONALITY UNVERIFIED` for function (15 running containers, API/UI 200, Postgres/Redis/MinIO healthy, Temporal SERVING/752 workflows, error bursts, MCP failed, LiteLLM high CPU, 5 worker healthchecks missing) | `my-server/docker-inventory.txt`, `my-server/docker-networks-volumes-health.txt`, `my-server/temporal-tracecat-focused.txt`, `my-server/temporal-tracecat.txt`, `my-server/temporal-errors.txt`, `my-server/litellm-mcp-temporal-recent.txt` |
| Tracecat/Temporal authenticated integration and Wazuh workflows | `UNVERIFIED` / `NOT RUN` (optional extension; not attempted) | — |
| Caddy/exposure/host firewall | `VERIFIED LIVE` 2026-12-25 (my-server 0.0.0.0:443/8080/1514/1515; loopback 55000/9200/9300; UFW/firewalld inactive, 136 nft lines Docker tables; my-agent UFW inactive, 0 nft lines; Fedora reachability matrix captured) | `my-server/exposure.txt`, `my-agent/adv01-readiness.txt`, `metadata/fedora-libvirt-time.txt` |
| Packet-capture visibility proof | `UNVERIFIED` / NOT RUN | — |
| Control-known-test flow from Kali to Agent | `UNVERIFIED` / NOT RUN (Kali internal access blocked; no PCAP) | — |

Acceptance result fields used: `PASS`, `FAIL`, `BLOCKED`, `NOT RUN` (plus `PARTIAL`
for mixed evidence in [checklist-status.md](checklist-status.md)). Never convert
`NOT RUN` or a configuration file into `PASS`.

## 2. Safety preconditions

Before running any check:

- Confirm this is the owned isolated lab; never target third-party systems.
- Run read-only commands only. Do not install, restart, reconfigure or change firewall
  or network state.
- Record UTC timestamps (`date -u --iso-8601=seconds`) and the host/vantage point.
- Sanitize output: no passwords, tokens, agent keys (`client.keys`), private keys or
  unredacted captures.
- Do not run `docker system prune`, volume/network deletion or broad cleanup.
- Preserve existing uncommitted work in both repositories.

## 3. Per-host read-only discovery (Phase 00.0)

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

Record: hostname, OS/kernel, interfaces, addresses, default gateway, route selection
and source address, DNS resolver configuration, timezone/NTP sync state and disk/memory.

### Fedora / libvirt (read-only)

```bash
virsh net-list --all
virsh list --all
ip -br link
```

For each libvirt network, inspect `virsh net-dumpxml <network>` read-only and record
bridge name, forward mode (NAT/routed/isolated), DHCP range and any host routes.
Do not modify networks.

### `my-server`

```bash
systemctl is-active wazuh-manager wazuh-indexer wazuh-dashboard filebeat
systemctl is-enabled wazuh-manager wazuh-indexer wazuh-dashboard filebeat
dpkg-query -W -f='${binary:Package} ${Version} ${Status}\n' \
  wazuh-manager wazuh-indexer wazuh-dashboard filebeat
apt-mark showhold | sort
sudo ss -lntup | grep -E ':(443|1514|1515|55000|9200|9300)\b'
sudo cat /var/ossec/api/configuration/api.yaml   # verify host: ['127.0.0.1']; sanitize credentials if any
docker ps --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}'
docker network ls
docker volume ls
```

Record the Wazuh versions/holds/listeners and the optional independent Tracecat/Temporal
Docker inventory without modifying it. Do not display secrets or API credentials.
The 2026-12-25 read-only check observed 15 running containers and 3 exited in the
`tracecat` Compose project; this is presence evidence only, not health/integration
acceptance.

### `my-agent`

```bash
systemctl is-active wazuh-agent ssh suricata
systemctl is-enabled wazuh-agent ssh suricata 2>/dev/null
dpkg-query -W -f='${binary:Package} ${Version}\n' wazuh-agent suricata 2>/dev/null
/opt/zeek/bin/zeek --version 2>/dev/null || record "Zeek not present/available"
apt-mark showhold | sort
sudo ss -lntup | head
sudo grep -E '<address>|<port>|<protocol>' /var/ossec/etc/ossec.conf
sudo grep -E 'log_format|localfile' /var/ossec/etc/ossec.conf | head -40
systemctl is-active auditd 2>/dev/null || true
ip -br addr show dev enp1s0
```

Verify: Agent Manager endpoint is `192.168.122.178`, port `1514`, protocol `tcp`; SSH
authentication events are available in journald and are not duplicated via a second
authentication-log input; Zeek/Suricata versions and active capture interface match
documented values. Do not print `client.keys`.

Reference for sensor state:
[Foundation P06 README](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/06-network-security-monitoring/README.md).

### Kali

```bash
date -u --iso-8601=seconds
ip -br addr
ip route
ip route get 192.168.122.208
ip route get 192.168.122.178
```

Record the selected source address and route. Do not run attack simulations during
read-only discovery.

## 4. Wazuh health and exposure recheck

On `my-server` (using existing Foundation scripts or documented read-only checks):

```bash
cd /path/to/Wazuh-SOC-Lab/00-wazuh-installation-and-agent-deployment
sudo bash scripts/verify-wazuh-versions.sh server   # use documented role/expected version
sudo bash scripts/verify-baseline.sh               # existing checker; inspect before use
sudo /var/ossec/bin/agent_control -lc
```

Only run commands you have reviewed; quote script paths relative to the canonical
Foundation repository. Expected values from Foundation 2026-11-21/12-17:
`4.14.10-1`/`7.10.2-2`, Agent `001` Active, API `127.0.0.1:55000`, Indexer loopback
`9200/9300`, Dashboard TLS `443`.

Authenticated Dashboard/API plugin verification remains a manual human check; an
HTTP response alone does not prove authenticated application health.

References:
[Foundation baseline status](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/00-wazuh-installation-and-agent-deployment/STATUS.md),
[network exposure verification](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/00-wazuh-installation-and-agent-deployment/docs/08-network-exposure-and-hardening.md).

## 5. Time alignment and packet-visibility proof (Phase 00.1)

1. Compare UTC time and NTP synchronization state across all hosts; record any offset.
2. Generate one short, harmless, test-ID-labelled TCP/22 flow from Kali to
   `my-agent` only after baseline review (do not alter SSH auth policy).
3. If proving capture visibility, run a bounded capture on the proposed interface
   (for example `my-agent/enp1s0`) and confirm the flow is visible. Do not assume
   Fedora sees VM-to-VM unicast; do not enable promiscuous mode or change bridge
   configuration without approval.
4. Hash retained sanitized PCAP/output and record tool, filter, interface and time
   window.

## 6. Evidence recording template

For each verification run record:

- Test ID, date/time in UTC, operator, repository commit and working-tree state.
- Host/vantage point, command, exit status and relevant sanitized output.
- Expected documented value vs observed value; `PASS`/`FAIL`/`BLOCKED`/`NOT RUN`.
- Any discrepancy with Foundation docs and how it was reconciled.
- SHA-256 of retained evidence files.

Store actual evidence only after a run under an evidence directory; do not create
placeholder evidence claiming execution.

## 7. Current known discrepancies to recheck

| Discrepancy | Documented/live interpretation | Live status |
|---|---|---|
| Old Advanced Wazuh `4.9.2` vs Foundation `4.14.10-1` | `4.14.10-1` is canonical baseline | `VERIFIED LIVE` 2026-12-25: Manager/Indexer/Dashboard/Agent `4.14.10-1`, Filebeat `7.10.2-2`, all held |
| Old Advanced Suricata `7.0.3` on `my-server` vs Foundation P06 Suricata on `my-agent` | Foundation P06 places Suricata on `my-agent`, live `8.0.9` (earlier `8.0.8`) | `VERIFIED LIVE` 2026-12-25: Suricata `8.0.9` active/enabled on `my-agent`, EVE fresh; not on `my-server` |
| Old Advanced Fedora `192.168.122.1` | Fedora observed `192.168.200.56` (previously Foundation record `172.16.62.231`); `192.168.122.1` is Fedora `virbr0` gateway/trusted source on the VM subnet | `VERIFIED LIVE` 2026-12-25 |
| Zeek listed TODO/not installed vs Foundation P06 Zeek `9.0.2` on `my-agent` | Foundation P06 documents Zeek `9.0.2` | Installed but `FAILED`: live `zeekctl status` crashed, logs stale since `2026-12-23 18:54 CET`; Foundation P06-owned, not restarted |
| Optional Tracecat `1.3.0`/Temporal `1.27.1` stack on `my-server` | Not a Wazuh dependency; inspect read-only, no unauthorized changes | `VERIFIED LIVE` inventory/core health 2026-12-25; `RUNNING — FUNCTIONALITY UNVERIFIED`; MCP `FAILED` (`Issuer URL must be HTTPS`); LiteLLM high CPU; worker healthchecks missing; Temporal partial due log error bursts |
| Kali internal inventory | Foundation documented Kali Linux/address | `BLOCKED`/`UNVERIFIED` by SSH auth denial; ping/TCP22 from Fedora `VERIFIED LIVE` |
| Advanced repository root README stale statements | Out of scope for this task; not modified | Documented gap |
| Agent `001` stale PID outage | Prior finding `wazuh-agentd-1266.pid` referenced `sd-pam` PID 1266 | Auto-recovered at 2026-12-25 12:44 CET boot by `wazuh-control` stale-PID cleanup; PID 1276 connected; no manual repair; no pre-deletion backup |
| Previous credential exposure | Wazuh API key/Agent `001` client key appeared in prior diagnostic output | Recorded security finding S-01; values not reproduced; rotation proposal pending approval, no rotation done |
| Missing healthchecks | Prior session added some Compose healthchecks; live coverage rechecked | 5 Tracecat worker/executor containers still `has_healthcheck=no`; no further modification authorized |
