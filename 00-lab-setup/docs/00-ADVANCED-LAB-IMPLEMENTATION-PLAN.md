# Project 00 — Advanced Lab Foundation and Operating Plan

**Repository:** [SOC-XDR-Advanced-Lab](https://github.com/ARALREZ/SOC-XDR-Advanced-Lab)  
**Foundation repository:** [Wazuh-SOC-Lab](https://github.com/ARALREZ/Wazuh-SOC-Lab)  
**Document status:** DESIGN — implementation has not been accepted  
**Plan date:** 2026-12-09  
**Scope:** Infrastructure, network observability, Wazuh integration, Tracecat workflows, operational reliability

---

## 1. Purpose

Project 00 establishes the shared infrastructure used by every later Advanced Lab scenario. It is not another Wazuh installation project and it is not an attack simulation.

The goal is to create a stable, observable and recoverable SOC lab in which an operator can:

1. identify every host, network, interface and service used by the lab;
2. measure basic connectivity and network paths using `traceroute`, `mtr`, `ping` and DNS diagnostics;
3. reuse the existing Wazuh Foundation from the Basic repository without duplicating or casually replacing it;
4. connect Tracecat to Wazuh using dedicated credentials and tested workflows;
5. collect and correlate infrastructure health data with security telemetry;
6. preserve configuration, evidence and recovery procedures;
7. provide a verified platform for Advanced Projects 01–10.

**Project 00 is not COMPLETE when packages are installed.** It is complete only after the network baseline, telemetry path, Tracecat integration, operational workflows, backup and recovery tests have retained evidence.

## 2. Relationship with Wazuh-SOC-Lab

The repositories have different responsibilities.

| Repository | Responsibility |
|---|---|
| [Wazuh-SOC-Lab](https://github.com/ARALREZ/Wazuh-SOC-Lab) | Canonical Wazuh foundation: Manager/Agent deployment, pinned platform baseline, core rules, endpoint telemetry, project-specific detection and validated response. |
| [SOC-XDR-Advanced-Lab](https://github.com/ARALREZ/SOC-XDR-Advanced-Lab) | Advanced investigations: packet analysis, Network Security Monitoring, DFIR, Threat Hunting, Threat Intelligence, Detection Engineering and cross-source Incident Response. |

### Rules for reusing the Basic repository

- Treat Project 00 in Wazuh-SOC-Lab as the source of truth for Wazuh installation, enrollment, package versions and baseline health.
- Reuse the existing Wazuh Manager, Indexer, Dashboard and enrolled Agent. Do not deploy a second Wazuh stack for Advanced Lab.
- Reuse Basic project detections by reference. Do not copy their complete configuration or silently fork their rule logic.
- Reference the Basic project, rule IDs, test result and relevant commit in each Advanced scenario.
- Advanced-specific rules must use a separately reviewed ID allocation. Never reuse IDs reserved by Wazuh-SOC-Lab.
- Treat files under `configs/wazuh/` as reviewed fragments or examples. Never replace the complete Agent or Manager `ossec.conf` with a project fragment.
- Any change to the shared Wazuh platform must have a reason, a backup, a rollback procedure and regression validation in the Basic repository first.

### Current version constraint

The Basic repository records Wazuh `4.14.10-1` as its current platform baseline. The older Advanced setup documents contain a `4.9.2` entry. That entry is historical and must not be used as an installation target.

Before changing anything, verify the live package and API versions on `my-server` and `my-agent`, then reconcile this repository's inventory. Do not upgrade or downgrade Wazuh merely to make two README files look consistent.

## 3. Lab host inventory and responsibilities

The addresses below are the currently recorded lab references, not a substitute for a fresh interface and routing check.

| Host | Recorded address | Main responsibility | Where work is performed |
|---|---|---|---|
| Fedora workstation / libvirt host | `172.16.62.231` observed host address | Repository administration, VM/network administration, Wireshark/TShark, evidence review and operator workstation | Fedora terminal; local Git working copy |
| VM gateway / trusted source observed by guests | `192.168.122.1` | Libvirt network gateway or host-side address as observed from selected VMs; not automatically Fedora's physical/management IP | Verify with `ip`, `virsh` and route checks |
| `my-server` | `192.168.122.178` | Ubuntu Server; existing Wazuh Manager, Indexer, Dashboard and API; Tracecat deployment location only if confirmed by the current service inventory | Manager terminal; existing container/Compose environment |
| `my-agent` | `192.168.122.208` | Ubuntu endpoint; Wazuh Agent (Basic records Agent ID `001`), endpoint logs and approved host-level telemetry | Agent terminal |
| `kali` | `192.168.122.112` | Authorized test source, network diagnostics, controlled traffic generation and PCAP replay | Kali terminal |

### Host responsibilities

**Fedora — operator and network observation point**

- Maintain the local Advanced repository and review Git diffs.
- Administer libvirt/KVM and document VM networks, bridges and tap interfaces.
- Install/use Wireshark, TShark, tcpdump, traceroute, MTR, dig and supporting analysis tools as needed.
- Store and inspect sanitized evidence and PCAP files.
- Run network-path checks from the Fedora vantage point.
- Do not assume Fedora can observe all VM-to-VM unicast traffic. Prove packet visibility before relying on a capture point.

**my-server — shared SOC services**

- Keep the existing Wazuh Manager, Indexer, Dashboard and Wazuh API operational.
- Verify API access and least-privilege integration accounts.
- Host Tracecat only if the existing deployment and resource inventory confirm this is its current location.
- Inspect existing Docker/Compose projects before any change.
- Add Suricata/Zeek integration only in the relevant later phase and only after confirming capture interface, throughput and resource headroom.
- Do not run broad Docker cleanup, prune commands, network deletion or database recreation. Preserve existing Tracecat, Temporal and supporting services.

**my-agent — monitored endpoint**

- Preserve the existing Wazuh Agent enrollment and Basic project telemetry.
- Provide endpoint-side logs and approved infrastructure health events.
- Use Auditd/FIM and other endpoint tools only where required by a specific scenario.
- Do not install packet sensors or forensic agents by default; justify each one and check resource impact first.
- Do not use the endpoint as a malware execution host.

**Kali — controlled test source**

- Generate authorized test traffic toward the lab targets.
- Run traceroute/MTR and DNS/connectivity diagnostics from the attacker-side vantage point.
- Execute only the scenario-specific test procedure and record its test ID and time window.
- Keep scans and attack simulations inside the isolated lab or another explicitly authorized scope.

## 4. Tool placement and purpose

| Tool | Primary location | Project 00 responsibility | Later use |
|---|---|---|---|
| Wazuh Manager/API | `my-server` | Central security telemetry and API access | All scenarios |
| Wazuh Agent | `my-agent` | Endpoint health and log collection | Endpoint investigations |
| Tracecat | Existing deployment — location to verify | Workflow orchestration, alert enrichment, cases and approval gates | Projects 01–10 |
| `traceroute` | Fedora and Kali; optionally other hosts | Point-in-time route diagnosis | Network investigations |
| MTR | Fedora and Kali | Repeated latency/loss observations along a route | Network health and incident analysis |
| `iproute2` | All Linux hosts | Interfaces, routes, addresses and link state | All network scenarios |
| `ping` | Fedora, Kali and selected targets | Basic reachability and latency reference | Network troubleshooting |
| `dig` | Fedora and Kali | DNS resolution and resolver comparison | DNS hunting and malware investigations |
| Wireshark/TShark | Fedora; tcpdump on capture hosts | Validate capture visibility and inspect protocol traffic | SSH, Web, NSM and full-chain investigations |
| tcpdump | Fedora, `my-server`, `my-agent`, Kali as required | Low-overhead packet capture at a known vantage point | PCAP acquisition |
| Python | Fedora for development; run on a target only when justified | Normalize health-check results and automate repeatable checks | Collectors and test tooling |
| Docker/Compose | Existing service host only | Inspect and maintain the existing Tracecat stack | Tracecat and optional later services |
| Git | Fedora | Version, review and preserve configuration/evidence | All projects |
| Ansible | Fedora control node, optional | Repeatable configuration after the baseline is understood | Later host automation |
| Prometheus/Grafana | Not required for initial acceptance | Optional future metrics layer; do not install during initial baseline | Extended observability |
| Suricata | Existing installation to verify; otherwise later NSM phase | Verify current state only; no forced reinstallation | Network IDS |
| Zeek | Later NSM phase; placement decided after capture/resource review | Not a Project 00 prerequisite | Network metadata and hunting |

### Important distinctions

- `traceroute` diagnoses a path. It does not configure routes, provide continuous monitoring or prove that a network is healthy.
- MTR adds repeated observations, but packet loss at an intermediate hop can be caused by ICMP rate limiting. Correlate it with destination reachability and repeated measurements.
- Wireshark/TShark analyze packet captures. They do not automatically see traffic that the selected interface never receives.
- Wazuh is the central security telemetry and detection layer. It is not a full network performance monitoring system.
- Tracecat orchestrates workflows. It does not replace Wazuh, a packet sensor or a metrics collector.
- Suricata and Zeek are not mandatory components of every scenario. Use them where network telemetry materially improves the investigation.

## 5. Repository locations — what belongs where

Use the existing structure shown in the working copy. Add new subdirectories only when an implementation needs them.

| Repository path | Content |
|---|---|
| `00-lab-setup/architecture/` | Logical/physical topology, data flows, trust boundaries, service dependencies and network capture points |
| `00-lab-setup/configs/network/` | Reviewed network inventory, route targets, interface notes and non-secret diagnostic configuration |
| `00-lab-setup/configs/wazuh/agent/` | Agent-side additive fragments and localfile collection examples |
| `00-lab-setup/configs/wazuh/manager/` | Manager-side additive fragments, API/integration references and Advanced-specific rules only after review |
| `00-lab-setup/configs/auditd/` | Reviewed Auditd rules needed for the shared baseline |
| `00-lab-setup/configs/suricata/` | Suricata configuration/rule references; keep runtime secrets and generated state out of Git |
| `00-lab-setup/scripts/verify/` | Read-only health checks, version checks, route checks and acceptance probes |
| `00-lab-setup/scripts/configure/` | Idempotent configuration helpers, only after the manual procedure is validated |
| `00-lab-setup/scripts/install/` | Installation scripts with pinned versions and explicit target host; no blind reinstallation |
| `00-lab-setup/inventory/hosts.md` | Verified hostnames, OS, IPs, roles, interfaces, package versions and last verification date |
| `00-lab-setup/docs/installation/` | Per-tool installation and rollback runbooks |
| `00-lab-setup/docs/notes/` | Investigation notes and decisions that are not yet accepted as runbooks |
| `00-lab-setup/docs/screenshots/` | Sanitized screenshots of dashboards, service status and verified configuration |
| `00-lab-setup/docs/` | Project plan, operating procedures, acceptance criteria and links to evidence |

Recommended evidence location when the first tests are run:

```text
00-lab-setup/
└── evidence/
    └── project-00-<test-id>/
        ├── README.md
        ├── manifest.sha256
        ├── fedora/
        ├── my-server/
        ├── my-agent/
        ├── kali/
        ├── network/
        └── tracecat/
```

Do not create empty evidence directories merely to make the tree look complete. Evidence must come from an actual test run.

## 6. Implementation phases

All phases begin as **NOT STARTED**. Change a phase to PASS only after its acceptance evidence is stored and reviewed.

### Phase 00.0 — Discovery and safety baseline

**Where:** Fedora, `my-server`, `my-agent`; read-only inspection first.

**Work**

- Check Git status and branch on Fedora. Preserve all local/untracked work.
- Record OS, kernel, IP addresses, routes, interfaces, DNS and time synchronization on each host.
- Record Wazuh Manager/Agent/Indexer/Dashboard versions and service state.
- Inventory Docker containers, Compose projects, networks, volumes and existing Tracecat/Temporal dependencies on `my-server`.
- Verify whether Suricata is installed, its version, service state, configuration path and capture interface.
- Inspect available CPU, RAM, disk space and network topology before allocating more services.
- Reconcile the stale Advanced Wazuh `4.9.2` entry with observed Basic baseline `4.14.10-1`.

**Expected result:** a verified inventory and a list of discrepancies. No service is reinstalled or reconfigured in this phase.

**Evidence:** command outputs, package/service inventory, sanitized container inventory, interface/route snapshots and Git status.

### Phase 00.1 — Network topology and route baseline

**Where:** Fedora is the operator/capture workstation; Kali is the test-source vantage point; run target-side checks from `my-server` or `my-agent` only when needed.

**Tools:** `iproute2`, `traceroute`, MTR, `ping`, `dig`, `tcpdump`, Wireshark/TShark.

**Work**

- Draw the Fedora/libvirt network and identify the actual bridge, tap interfaces and guest default routes.
- Distinguish Fedora's host/management address from the VM gateway address `192.168.122.1`.
- Test selected paths: Fedora→Manager, Kali→Agent, Kali→Manager, Agent→Manager and DNS resolver paths.
- Record route hops, RTT, packet loss, DNS results, test time and source host.
- Verify packet visibility by generating a known, harmless flow and capturing it from the proposed interface.
- If the required VM-to-VM traffic is invisible, choose a valid capture point (source/destination host capture or an explicitly configured bridge mirror). Do not assume promiscuous mode solves the visibility problem.

**Expected result:** reproducible route baseline and a documented capture-point decision.

**Evidence:** sanitized route/MTR output, interface map, a small test PCAP/PCAPNG and Wireshark/TShark verification. Hash all retained captures.

### Phase 00.2 — Wazuh foundation verification

**Where:** Manager checks on `my-server`; Agent checks on `my-agent`; operator review on Fedora.

**Tools:** Wazuh Dashboard, Wazuh API, Wazuh Agent status and existing Basic verification scripts.

**Work**

- Verify Manager, Indexer and Dashboard health.
- Verify Agent ID `001`, active status and last keep-alive.
- Verify that normal endpoint events reach the Manager and appear in the expected index/dashboard.
- Verify API reachability over the configured secure endpoint (default Wazuh API port is commonly `55000`; confirm the live configuration rather than assuming it).
- Verify time alignment across hosts.
- Reuse Basic validation. Do not re-run already accepted Basic tests unless a dependency changed or a regression needs to be checked.

**Expected result:** a healthy, version-pinned Wazuh foundation without duplicate installation.

**Evidence:** version output, service status, API health response, Agent status and one traceable live event.

### Phase 00.3 — Tracecat and Wazuh integration

**Where:** Tracecat's existing deployment host (confirm during Phase 00.0); Wazuh API on `my-server`; operator browser/terminal on Fedora.

**Tools:** Tracecat, Wazuh API, dedicated credentials/secrets, HTTPS and workflow run history.

**Work**

1. Inventory the current Tracecat deployment and its backing services before making changes.
2. Confirm supported Tracecat/Wazuh integration actions against the installed versions.
3. Create dedicated, least-privilege integration accounts. Start with read-only permissions.
4. Store credentials in Tracecat's secret store. Never store real API passwords, tokens or keys in Git, scripts, screenshots or evidence.
5. Connect read-only actions first: search alerts, inspect Agent status and retrieve approved context.
6. Test authentication failure, timeout, empty results and malformed input.
7. Only after read-only acceptance, design privileged workflows. Every state-changing action requires an explicit allow-list, approval gate, audit trail and rollback.

**Initial workflows**

| Workflow | Purpose | Initial permission |
|---|---|---|
| `infrastructure-health-check` | Collect and summarize approved host/service checks | Read-only |
| `wazuh-alert-enrichment` | Enrich an alert with Agent and rule context | Read-only |
| `agent-status-review` | Identify disconnected or unhealthy Agents | Read-only |
| `soc-incident-create` | Create/update an investigation record from a qualified alert | Controlled write to Tracecat case/workflow |
| `approved-response` | Execute a specific response after operator approval | Disabled until separately accepted |

**Expected result:** a successful, repeatable read-only Wazuh integration and workflow execution history. A successful connector setup alone is not proof of an operational SOC workflow.

**Evidence:** sanitized connector settings (no secrets), workflow definitions, successful and negative run history, API audit records and recovery notes.

Official references:
- [Tracecat Wazuh integration](https://www.tracecat.com/integrations/wazuh)
- [Tracecat documentation](https://www.tracecat.com/docs)
- [Wazuh API reference](https://documentation.wazuh.com/current/user-manual/api/reference.html)

### Phase 00.4 — Network health telemetry

**Where:** develop scripts on Fedora; execute a probe from the host whose network perspective is being measured; forward only approved structured results through an enrolled Wazuh Agent or a separately reviewed ingestion path.

**Tools:** traceroute/MTR, Python, JSON/JSONL, Wazuh Agent `localfile` only where appropriate.

**Work**

- Define a versioned JSON schema before implementing the collector.
- Include test ID, source host, destination, timestamp/time zone, tool, duration, route result, RTT/loss summary, DNS result and exit status.
- Write one JSON object per line; validate it before collection.
- Select a narrow, explicit set of targets. Do not turn the collector into an unrestricted scanner.
- Configure collection using an additive Wazuh fragment only after verifying the Agent's existing configuration.
- Create Advanced-specific detections only after sample events, positive/negative cases and false-positive review.
- Keep raw PCAP separate from the small structured health events.

**Expected result:** a repeatable, low-volume network-health event visible at the Manager and attributable to its source test.

**Evidence:** schema, sample JSONL, hash, collector output, Agent collection proof and Manager-side event.

### Phase 00.5 — Operational workflows and notifications

**Where:** Tracecat; Wazuh API; optional notification channel only after a connector and access policy are reviewed.

**Work**

- Build health-check and alert-enrichment workflows.
- Define thresholds using repeated observations and destination reachability, not a single missing traceroute hop.
- Prevent duplicate incidents with a stable correlation/test key.
- Log every workflow start, decision, action, result and failure.
- Keep firewall blocks, host isolation, account disablement and destructive actions disabled by default.
- Add explicit approval and rollback before any containment workflow.

**Expected result:** an analyst receives a useful, deduplicated and evidence-backed incident record without unsafe automatic response.

### Phase 00.6 — Backup, recovery and reliability

**Where:** configuration backups on the relevant host; protected backup destination; recovery validation performed in a controlled maintenance window.

**Work**

- Define what must be backed up: Wazuh configuration fragments and custom rules, Tracecat workflow exports/configuration, deployment metadata and required persistent data.
- Keep secrets out of Git and out of unencrypted evidence.
- Document backup ownership, frequency, retention, integrity checks and restore steps.
- Restore a selected configuration or service component in a controlled test.
- Verify Wazuh event ingestion and Tracecat workflow execution after recovery.
- Document single points of failure. Do not describe the current single-Manager topology as high availability (HA).

**Expected result:** a repeatable recovery procedure with a measured test result.

**Evidence:** backup manifest and hashes, restore log, post-restore health checks and documented recovery limitations.

## 7. Project 00 acceptance criteria

Project 00 can be marked **COMPLETE** only when all mandatory rows are PASS and the evidence is retained.

| ID | Acceptance requirement | Required proof |
|---|---|---|
| P00-AC-01 | Host and network inventory is accurate | Verified OS/IP/interface/route/version inventory with timestamp |
| P00-AC-02 | Fedora/libvirt topology is understood | Bridge, tap, gateway and route diagram |
| P00-AC-03 | Route baseline is reproducible | Traceroute/MTR/ping/DNS outputs from documented vantage points |
| P00-AC-04 | Packet capture point is valid | Known test flow visible in PCAP at the selected interface |
| P00-AC-05 | Wazuh foundation is healthy | Manager/Indexer/Dashboard/API and Agent checks plus live event |
| P00-AC-06 | Tracecat reads Wazuh data securely | Successful read-only workflow with dedicated credentials |
| P00-AC-07 | Failure paths are handled | Invalid credentials, timeout, empty result and malformed input tests |
| P00-AC-08 | Network health event reaches Wazuh | Validated JSONL event traced from collector to Manager |
| P00-AC-09 | Workflow actions are auditable | Run history, correlation ID, decision/result and operator identity |
| P00-AC-10 | Backup and recovery are tested | Hash-verified backup and successful restore check |
| P00-AC-11 | Documentation matches reality | README, inventory, status, runbooks and evidence register agree |
| P00-AC-12 | Git changes are reviewed | Clean, intentional diff; no secrets or unrelated project changes |

Use `PASS`, `FAIL`, `BLOCKED` or `NOT RUN`. Do not convert a planned check into PASS based on a configuration file or synthetic `wazuh-logtest` result alone.

## 8. Operational safety constraints

- Work only on the owned lab or explicitly authorized systems.
- Start with read-only discovery. Do not install, upgrade, restart or reconfigure shared services without a demonstrated need.
- Back up the exact file before every configuration change and record its checksum.
- Never overwrite the full `ossec.conf`; merge the minimum required fragment.
- Never commit secrets, credentials, API tokens, private keys or unredacted sensitive PCAP data.
- Do not use `docker system prune`, broad volume/network deletion or indiscriminate container recreation. Preserve the existing Tracecat/Temporal and supporting service stack.
- Do not use destructive Git commands such as `git reset --hard`, broad `git clean` or indiscriminate stash operations.
- Keep project evidence, local backups and unrelated Git changes intact.
- A Wazuh alert is not automatically a reason to block. Response must be justified by the detection's confidence and impact.
- Every stateful response requires a tested `add`/expiry/`delete` or an explicit recovery contract.
- Synchronize time before comparing timestamps from PCAP, Apache, Auditd, Wazuh and Tracecat.

## 9. How Project 00 supports Advanced Projects 01–10

Project 00 provides shared services and evidence discipline. The later projects create their own scenario-specific configurations, tests and reports.

| Advanced project | Basic Lab dependency | Shared Project 00 capabilities |
|---|---|---|
| 01 — SSH Incident Reconstruction | Basic Project 01 | Host inventory, time baseline, packet capture, Wazuh API and Tracecat case workflow |
| 02 — Web Attack Traffic Analysis | Basic Project 02 | Valid HTTP capture point, DNS/routing baseline, Wazuh and Tracecat |
| 03 — Endpoint Forensics | Basic Projects 03–04 | Agent health, time synchronization, evidence storage and controlled DFIR access |
| 04 — Malware Network Investigation | Basic Project 05 | Isolated evidence handling, DNS/network observations, Wazuh and Tracecat |
| 05 — Network Security Monitoring & Threat Hunting | Basic Project 06 (planned in Basic repository) | Capture visibility, network topology, Suricata/Zeek integration path and Wazuh ingestion |
| 06 — Linux Attack Investigation | Basic Projects 03–04 and later 07 | Endpoint inventory, Auditd telemetry, time baseline and DFIR workflow |
| 07 — Lateral Movement Detection | Basic Projects 01/04/06 and relevant future identity/network projects | Multi-host topology, synchronized time, cross-host event correlation |
| 08 — Threat Intelligence Investigation | Basic Project 05 and network telemetry | Safe IOC handling, Wazuh enrichment and Tracecat workflows |
| 09 — Detection Engineering & Validation | Basic Projects 01–06 | Version control, repeatable tests, telemetry samples and workflow validation |
| 10 — Full Attack Chain & Incident Response | Advanced Projects 01–09 | Shared topology, SIEM, network telemetry, case orchestration, evidence and recovery |

A later project must not claim that a tool is installed merely because it appears in this plan. Its own README must record the actual host, version, configuration, validation and evidence.

## 10. Current status and next action

**Overall Project 00 status: DESIGN — NOT STARTED / NOT ACCEPTED.**

The current Advanced repository contains an initial setup skeleton. Earlier inventory documents contain stale version and addressing information. No new installation or configuration change is authorized by this plan alone.

### Immediate next step — Phase 00.0 discovery

Run read-only checks on Fedora, `my-server`, `my-agent` and Kali. Capture the current Git status before modifying files. Produce a verified inventory and discrepancy list. Only then approve the Phase 00.1 network baseline.

Do not start by reinstalling Wazuh, recreating Tracecat containers or enabling new Active Response commands.

---

## 11. Reference documentation

- [Wazuh-SOC-Lab — foundation repository](https://github.com/ARALREZ/Wazuh-SOC-Lab)
- [Wazuh API reference](https://documentation.wazuh.com/current/user-manual/api/reference.html)
- [Wazuh API getting started](https://documentation.wazuh.com/current/user-manual/api/getting-started.html)
- [Tracecat Wazuh integration](https://www.tracecat.com/integrations/wazuh)
- [Tracecat documentation](https://www.tracecat.com/docs)
- [Wireshark/TShark manual](https://www.wireshark.org/docs/man-pages/tshark.html)
- [Suricata EVE JSON documentation](https://docs.suricata.io/en/latest/output/eve/eve-json-output.html)
