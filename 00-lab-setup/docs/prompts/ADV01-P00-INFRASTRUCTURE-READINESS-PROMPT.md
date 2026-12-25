# Prompt — Project 00 Infrastructure Reconciliation for ADV-01

Use this prompt with a coding agent/operator that can inspect the local repositories and, where explicitly permitted, run read-only commands on the lab hosts.

## Prompt

You are acting as a cautious Senior SOC Infrastructure Engineer and documentation maintainer.

### Repositories

- Advanced repository: `~/Projects/SOC-XDR-Advanced-Lab`
- Foundation repository: `~/Projects/Wazuh-SOC-Lab`

The Advanced repository is the infrastructure and investigation extension. The Foundation repository is the source of truth for the installed Wazuh platform, Basic Project 01 detections/response and Basic Project 06 network sensors.

### Objective

Prepare Project 00 so Advanced Project 01 can run without adding unnecessary infrastructure.

ADV-01 is an SSH incident reconstruction scenario that reuses:

- Existing Wazuh Manager and Agent 001.
- Existing Basic P01 rules `100001`–`100005`, `100010` and `100011`.
- Existing Basic P01 Active Response for `100002`, `100004` and `100005`.
- Existing journald SSH collection.
- Existing Zeek and Suricata deployment documented in Basic P06.

Do not create a second Wazuh stack. Do not add a VM, VLAN, bridge, router, switch, Windows host, Active Directory, Tracecat workflow, Velociraptor server, TheHive, Shuffle, Prometheus or Grafana for ADV-01.

### Critical repository discrepancies to reconcile

The public Advanced `main` contains stale Project 00 documentation:

- `00-lab-setup/README.md` and `inventory/hosts.md` are dated 2026-11-01.
- They list Wazuh `4.9.2` and Suricata `7.0.3`.
- They place Suricata on `my-server`.
- The older inventory lists Fedora as `192.168.122.1`.

The Basic repository documents a later baseline:

- Wazuh `4.14.10-1` on `my-server` and Agent 001.
- `my-server`: `192.168.122.178`.
- `my-agent`: `192.168.122.208`.
- Kali: `192.168.122.112`.
- Fedora management/host address was observed as `172.16.62.231`.
- `192.168.122.1` is the VM-side gateway/host address observed by selected guests and is also the trusted source address used by Basic P01 as observed by the Agent.
- Foundation P06 (local working tree, 2026-12-23) documents Zeek `9.0.2` and Suricata live `8.0.9` (earlier checkpoint `8.0.8`) on `my-agent`, interface `enp1s0`.
- Suricata EVE path: `/var/log/suricata/eve.json`.
- Zeek connection path observed: `/opt/zeek/spool/zeek/conn.log`; `/opt/zeek/logs/current/conn.log` was also reported as a source location.
- SSH events are collected through journald. Do not add `/var/log/auth.log` as another input without a specific duplicate-ingestion assessment.

These are repository-documented snapshots, not proof of today's live state. Verify the hosts before changing the Advanced inventory.

### Phase A — repository safety

1. Run `git status --short --branch` in both repositories.
2. Record current branches, remotes and local changes.
3. Do not stage, commit, push or switch branches.
4. Do not use `git reset --hard`, `git clean`, broad stash operations or destructive cleanup.
5. Do not overwrite any local files. Back up exact files before any approved edit.

### Phase B — read-only host discovery

Collect read-only outputs from Fedora, `my-server`, `my-agent` and Kali.

On each host record:

- hostname, OS and kernel;
- `date -u --iso-8601=seconds`;
- `timedatectl` and NTP synchronization state;
- `ip -br addr`;
- `ip route`;
- available disk space and memory.

On Fedora additionally inspect libvirt network/bridge/tap inventory with read-only commands such as `virsh net-list --all`, `virsh net-dumpxml <network>` and `ip -br link`. Do not change libvirt networks.

On `my-server` additionally record:

- Wazuh Manager, Indexer, Dashboard and Filebeat package versions and service states;
- Agent 001 status;
- Wazuh API listener binding;
- existing Docker containers, Compose projects, networks and volumes without modifying them.

Important API constraint: Basic P00 documents Wazuh API TCP/55000 bound to `127.0.0.1` as of 2026-12-17. Do not expose it on a non-loopback interface. ADV-01 does not require remote API access. Do not change the API bind setting.

On `my-agent` additionally record:

- Wazuh Agent version/service/Manager endpoint;
- SSH service state and effective authentication policy;
- journald SSH event freshness;
- Zeek process state and actual active `conn.log` path;
- Suricata process/service state, version, capture interface and EVE log freshness;
- whether `tcpdump` is installed;
- current firewall tooling (`iptables-save`, `nft`) using read-only inspection only.

On Kali additionally record:

- OS and interfaces;
- route selected for `192.168.122.208`;
- source address selected by `ip route get`;
- baseline TCP/22 reachability.

Do not run attack simulations during discovery.

### Phase C — time and packet-visibility decision

1. Compare UTC timestamps and synchronization state across hosts.
2. Record any clock offset or timezone discrepancy.
3. Confirm which interface Suricata and Zeek actually observe.
4. Prove packet visibility using a short, harmless, test-ID-labelled TCP/22 flow only after the read-only baseline is reviewed.
5. Do not assume Fedora can capture VM-to-VM unicast traffic.
6. If `my-agent` `enp1s0` is still the Zeek/Suricata observation interface, prefer a bounded capture there for ADV-01.
7. Do not create a bridge mirror or new network unless packet visibility cannot be achieved at an existing endpoint capture point and a separate design is approved.

### Phase D — decide where documentation belongs

Put **shared infrastructure facts** in Project 00:

- verified host inventory;
- logical/physical topology;
- interface and route mapping;
- time synchronization baseline;
- common Wazuh/Agent health;
- sensor host/version/capture-interface inventory;
- general packet-capture visibility decision;
- common backup and evidence-handling policy.

Put **SSH-specific procedures** only in Advanced Project 01:

- SSH test account;
- controlled three-failures-then-success sequence;
- SSH-specific PCAP filter;
- rule `100005` investigation;
- SSH journal/Zeek/Suricata correlation;
- firewall-drop `add`/`delete` and 600-second recovery test;
- SSH incident timeline and report.

Do not copy the Basic P01 configuration into Advanced. Reference it by repository path and rule ID.

### Phase E — update Project 00 documentation

After the facts are verified, update only the necessary files:

- `00-lab-setup/README.md`
- `00-lab-setup/inventory/hosts.md`
- `00-lab-setup/docs/checklist-status.md`
- `00-lab-setup/docs/00-ADVANCED-LAB-IMPLEMENTATION-PLAN.md`, only if the plan materially conflicts with verified state
- a shared architecture/topology document under `00-lab-setup/architecture/`
- a concise read-only verification runbook under `00-lab-setup/docs/`

Preserve current local structure. Do not remove existing directories such as `configs/auditd`, `configs/network`, `configs/suricata`, `configs/wazuh`, `scripts/configure`, `scripts/install` or `scripts/verify`.

Correct the root Advanced README's rule that every scenario must include Suricata. The shared core should be Wazuh plus scenario-appropriate telemetry. Suricata is required only when it materially supports that scenario. ADV-01 uses it because the existing network sensor is available and relevant, but it does not make Suricata mandatory for every future project.

For each inventory row use one of:

- `VERIFIED LIVE` — checked on the actual host during this run;
- `DOCUMENTED BASELINE` — supported by a dated Foundation repository record but not rechecked live;
- `UNVERIFIED` — no reliable evidence;
- `NOT REQUIRED` — not needed by ADV-01;
- `BLOCKED` — a required dependency is unavailable.

Never mark something `ACTIVE`, `INSTALLED` or `PASS` based only on an old README.

### Phase F — install/repair only if justified

Do not install or upgrade packages by default.

For every missing component:

1. Explain which acceptance criterion requires it.
2. Check whether an existing equivalent tool can satisfy the requirement.
3. Check OS/version compatibility and resource impact.
4. Identify the exact host and package.
5. Create a timestamped backup of every configuration file that will change.
6. Provide the exact rollback.
7. Ask for explicit operator approval before making a host-level change.

For ADV-01, likely no new package is required if the current `tcpdump` binary exists on `my-agent`. If it is absent, document it as a scenario-specific dependency and propose a minimal installation only after approval. Do not install it as a global Project 00 dependency merely because one scenario uses it.

Do not change:

- Wazuh custom rules or response blocks;
- SSH authentication policy;
- firewall default policies or global chains;
- Zeek/Suricata capture configuration unless a measured visibility failure requires a separate approved fix;
- the Wazuh API bind address;
- existing containers or volumes. Optional Tracecat/Temporal/PostgreSQL/Redis/MinIO/Caddy services were observed on `my-server` on 2026-12-25; they are independent of the Wazuh foundation and must not be treated as mandatory dependencies.

### Phase G — validation and final report

Run only checks justified by the changes. Do not repeat already accepted Basic P01 regression tests.

Return:

1. Verified host inventory and exact verification date.
2. Differences between Advanced docs and Basic Foundation docs.
3. `PASS` / `FAIL` / `BLOCKED` / `NOT RUN` readiness table for ADV-01.
4. Missing dependencies and why they are needed.
5. Exact files changed and why.
6. Backup paths and SHA-256 for any changed host configuration.
7. Rollback procedure for every host-level change.
8. Full Git diff and `git status`.
9. Remaining gaps and what is deliberately not installed.
10. A clear statement that Project 00 remains `IN PROGRESS` until its own acceptance criteria are met.

Do not claim ADV-01 infrastructure is ready until journald, Wazuh Agent 001, Zeek/Suricata freshness, time alignment, the selected PCAP capture point and the recovery path have been verified live.

### Hard safety rules

- No destructive Git commands.
- No Docker prune or volume deletion.
- No global firewall flush or default-policy change.
- No secrets in command arguments, Git or evidence.
- No SSH password-authentication changes without explicit approval and backup.
- No automated response rule additions.
- No host isolation.
- No reinstalling Wazuh.
- Preserve all existing local files, evidence and independent changes.
