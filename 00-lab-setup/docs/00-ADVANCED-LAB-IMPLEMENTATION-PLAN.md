# Project 00 — Advanced Lab Foundation and Operating Plan

**Repository:** [SOC-XDR-Advanced-Lab](https://github.com/ARALREZ/SOC-XDR-Advanced-Lab)

**Foundation repository:** [Wazuh-SOC-Lab](https://github.com/ARALREZ/Wazuh-SOC-Lab)

**Document status:** PARTIAL — NOT COMPLETE (virtual-lab mandatory criteria verified live; physical-server onboarding deferred per operator instruction; **not accepted**)  \n**Plan date:** 2026-12-09  \n**Reconciled:** 2026-12-26 (`P00-FINAL-20261226T093000Z` verification run; evidence under [../evidence/runs/P00-FINAL-20261226T093000Z/](../evidence/runs/P00-FINAL-20261226T093000Z/))  \n**Acceptance progress:** P00 checklist strict PASS **15/18 (83.3%)**, weighted **88.9%**; mandatory plan acceptance criteria (excluding optional AC-06/AC-09) **10/10 (100%)**; all 12 criteria **10/12 (83.3%)** with 2 optional `NOT RUN`; physical-server onboarding gate `DEFERRED / NOT VERIFIED` — see [checklist-status.md](checklist-status.md) and [acceptance-results.md](../evidence/runs/P00-FINAL-20261226T093000Z/validation/acceptance-results.md)

**Scope:** Infrastructure, network observability, Wazuh integration, optional future Tracecat/SOAR workflows, operational reliability

---

## 1. Purpose

Project 00 establishes the shared infrastructure used by every later Advanced Lab scenario. It is not another Wazuh installation project and it is not an attack simulation.

The goal is to create a stable, observable and recoverable SOC lab in which an operator can:

1. identify every host, network, interface and service used by the lab;
2. measure basic connectivity and network paths using `traceroute`, `mtr`, `ping` and DNS diagnostics;
3. reuse the existing Wazuh Foundation from the Basic repository without duplicating or casually replacing it;
4. optionally, if separately approved and after the Wazuh baseline is verified, design and validate a Tracecat-to-Wazuh integration using dedicated credentials and tested workflows (optional future extension, not mandatory infrastructure);
5. collect and correlate infrastructure health data with security telemetry;
6. preserve configuration, evidence and recovery procedures;
7. provide a verified platform for Advanced Projects 01–10.

**Project 00 is not COMPLETE when packages are installed.** The shared Wazuh infrastructure baseline requires retained evidence for the network baseline, telemetry path, backup/recovery and operational safety. Tracecat/SOAR integration and workflows are optional future extensions and must not be required to accept the Wazuh foundation baseline or for Wazuh to operate.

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

The Foundation repository records Wazuh `4.14.10-1` (Manager, Indexer, Dashboard and Agent) and Filebeat `7.10.2-2` as its pinned platform baseline; live checks on 2026-12-26 confirmed those versions and package holds on `my-server` and `my-agent` (`VERIFIED LIVE`). Older Advanced documents contained a Wazuh `4.9.2` and Suricata `7.0.3` entry; those values are historical and must not be used as an installation target. Foundation Project 06 owns Zeek `9.0.2` and Suricata on `my-agent`; live checks on 2026-12-26 confirmed Suricata `8.0.9` active/enabled with fresh EVE, while Zeek `9.0.2` is `FAILED`/crashed with stale logs (not restarted). All of these are `DOCUMENTED FOUNDATION BASELINE` values except the rows explicitly marked `VERIFIED LIVE`. Do not upgrade or downgrade Wazuh merely to make two README files look consistent.

## 3. Lab host inventory and responsibilities

The addresses below are the currently recorded lab references, not a substitute for a fresh interface and routing check.

| Host | Recorded address | Main responsibility | Where work is performed |
|---|---|---|---|
| Fedora workstation / libvirt host | `192.168.200.56` on `wlp194s0` (`VERIFIED LIVE` 2026-12-26); prior recorded `172.16.62.231` is historical/unverified | Repository administration, VM/network administration, Wireshark/TShark, evidence review and operator workstation; `virbr0` `192.168.122.1/24` | Fedora terminal; local Git working copy |
| VM gateway / trusted source observed by guests | `192.168.122.1` on Fedora `virbr0` | Libvirt default NAT gateway/host-side address observed from guests; not Fedora's management IP and not a separate physical host | Verified with `ip`, `virsh -c qemu:///system` and `ip route get` 2026-12-26 |
| `my-server` (`Ubuntu-Server`) | `192.168.122.178` | Ubuntu 24.04.5; existing Wazuh Manager, Indexer, Dashboard and API; separately, optional independent Tracecat/Temporal Docker Compose stack on `/opt/tracecat/docker-compose.yml` (15 containers running, `RUNNING — FUNCTIONALITY UNVERIFIED`; MCP failed; not a Wazuh dependency) | Manager terminal; inspect Compose projects read-only |
| `my-agent` (`ubuntu-desktop`) | `192.168.122.208` | Ubuntu 24.04.5 endpoint; Wazuh Agent (Agent ID `001`), Apache2 `*:80` and CUPS loopback; Foundation P06 Suricata active/fresh and Zeek crashed/stale; Auditd active | Agent terminal |
| `kali` (`Kali`) | `192.168.122.112` | Kali Rolling 2026.4; authorized test source, network diagnostics, controlled traffic generation and PCAP replay; authenticated internal inventory `VERIFIED LIVE` 2026-12-26 (`mtr` absent; other tools present) | Kali terminal |
| Physical server (intended SSH target) | Not onboarded | Intended primary SSH incident target in the new architecture | `DEFERRED / NOT VERIFIED` per operator instruction 2026-12-26; closeout gate |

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
- An optional independent Tracecat/Temporal Docker Compose stack is present on `my-server` (container presence verified by read-only inspection 2026-12-25; health/integration `UNVERIFIED`). Do not treat it as a mandatory Wazuh dependency; any change requires separate approval.
- Inspect existing Docker/Compose projects read-only before any change.
- Add Suricata/Zeek integration only in the relevant later phase and only after confirming capture interface, throughput and resource headroom.
- Do not run broad Docker cleanup, prune commands, network deletion or database recreation. Do not disrupt running containers/volumes; the Wazuh foundation must remain fully operational if Tracecat/Temporal are absent or stopped.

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
| Tracecat | `my-server` — optional independent stack; container presence `VERIFIED LIVE` 2026-12-25, integration `PLANNED`/`UNVERIFIED` | Optional future workflow orchestration, alert enrichment, cases and approval gates; not required for Wazuh operation | Optional future extensions |
| `traceroute` | Fedora and Kali; optionally other hosts | Point-in-time route diagnosis | Network investigations |
| MTR | Fedora and Kali | Repeated latency/loss observations along a route | Network health and incident analysis |
| `iproute2` | All Linux hosts | Interfaces, routes, addresses and link state | All network scenarios |
| `ping` | Fedora, Kali and selected targets | Basic reachability and latency reference | Network troubleshooting |
| `dig` | Fedora and Kali | DNS resolution and resolver comparison | DNS hunting and malware investigations |
| Wireshark/TShark | Fedora; tcpdump on capture hosts | Validate capture visibility and inspect protocol traffic | SSH, Web, NSM and full-chain investigations |
| tcpdump | Fedora, `my-server`, `my-agent`, Kali as required | Low-overhead packet capture at a known vantage point | PCAP acquisition |
| Python | Fedora for development; run on a target only when justified | Normalize health-check results and automate repeatable checks | Collectors and test tooling |
| Docker/Compose | `my-server` (optional independent stack; presence verified 2026-12-25) | Inspect read-only; do not treat Tracecat/Temporal as mandatory Wazuh infrastructure | Optional later services |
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
- Tracecat, if adopted as an optional extension, orchestrates workflows. It does not replace Wazuh, a packet sensor or a metrics collector and is not required for Wazuh operation.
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

Phase results as of the 2026-12-26 verification run (`PASS` only where the phase's
expected evidence is retained and reviewed; optional/unrun work is never promoted to
PASS). The run made two reviewed additive changes with backups/rollback (network-health
collector/localfile on `my-agent`; alert-only rule `100100` on `my-server`).

| Phase | Status 2026-12-26 | Basis / remaining gap |
|---|---|---|
| 00.0 Discovery and safety baseline | **PASS** (virtual lab) | Fedora, `my-server`, `my-agent` and Kali OS/kernel/addresses/routes/time, package versions, services, Docker inventory, Suricata/Zeek/Apache/CUPS/Auditd state and Git status verified live. Physical server deferred/unverified (separate closeout gate). |
| 00.1 Network topology and route baseline | **PASS** (virtual lab) | Fedora `qemu:///system` NAT network, `virbr0`, dynamic `vnet0/1/2` mapping, interfaces/routes/reachability verified; ping/traceroute/MTR/DNS baseline from four vantage points; bounded packet-capture proof (`P00-AC-04`) with sanitized 7-packet PCAP and hash. |
| 00.2 Wazuh foundation verification | **PASS** | `VERIFIED LIVE` services/versions/holds, Agent `001` identity/connection, API loopback security and failure paths, Filebeat output, post-change health and live network-health event (1 alert, 1 Indexer hit). Limitation: Dashboard authenticated visual UI login not performed. |
| 00.3 Optional Tracecat/Wazuh integration | **NOT RUN** (`PLANNED`) | Optional extension; no integration accounts/secrets/workflows created or tested. |
| 00.4 Network health telemetry | **PASS** | Versioned schema `1.0`, collector, additive Agent localfile; schema validation 0 errors; event `P00-NH-20261226T093700Z` traced to Manager rule `100100` and exactly one Indexer hit. |
| 00.5 Operational workflows and notifications | **NOT RUN** (`PLANNED`) | Optional workflows not implemented/tested; `approved-response` disabled. |
| 00.6 Backup, recovery and reliability | **PARTIAL** | Exact on-host backups with SHA-256 and isolated restore/hash/XML/tar verification passed (`P00-AC-10`); post-change health verified; OSSEC log had pre-existing JSON-decoder error lines (filtered); not full DR/HA; single Manager/Indexer point of failure; optional-stack Temporal error bursts/LiteLLM CPU/5 missing healthchecks noted. |

Change a phase to PASS only after its acceptance evidence is stored and reviewed.
Physical-server onboarding remains `DEFERRED / NOT VERIFIED` and is required before
overall Project 00 can be marked COMPLETE.

### Phase 00.0 — Discovery and safety baseline

**Where:** Fedora, `my-server`, `my-agent`; read-only inspection first.

**Work**

- Check Git status and branch on Fedora. Preserve all local/untracked work.
- Record OS, kernel, IP addresses, routes, interfaces, DNS and time synchronization on each host.
- Record Wazuh Manager/Agent/Indexer/Dashboard versions and service state.
- Inventory Docker containers, Compose projects, networks, volumes and existing Tracecat/Temporal dependencies on `my-server`.
- Verify whether Suricata is installed, its version, service state, configuration path and capture interface.
- Inspect available CPU, RAM, disk space and network topology before allocating more services.
- Confirm the reconciled Advanced inventory against observed Foundation baseline `4.14.10-1` (and Foundation P06 sensor state); report any new discrepancy.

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

### Phase 00.3 — Optional extension: Tracecat and Wazuh integration

**Status:** `PLANNED` (optional future extension; not mandatory for the Wazuh infrastructure baseline).

**Where:** `my-server` hosts the optional Tracecat/Temporal Compose project (container presence verified live 2026-12-25; authenticated health/integration `UNVERIFIED`); Wazuh API on `my-server`; operator browser/terminal on Fedora.

**Tools:** Tracecat, Wazuh API, dedicated credentials/secrets, HTTPS and workflow run history.

**Work**

1. Inventory the optional Tracecat deployment and its backing services read-only before making changes; do not assume health from container presence.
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

**Where:** Optional Tracecat workflow host (only if the optional extension is approved); Wazuh API; optional notification channel only after a connector and access policy are reviewed.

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

- Define what must be backed up: Wazuh configuration fragments and custom rules, deployment metadata and required persistent data. If the optional Tracecat extension is adopted, include its workflow exports/configuration separately; this is not a Wazuh dependency.
- Keep secrets out of Git and out of unencrypted evidence.
- Document backup ownership, frequency, retention, integrity checks and restore steps.
- Restore a selected configuration or service component in a controlled test.
- Verify Wazuh event ingestion after recovery (and optional Tracecat workflow execution only if that extension is adopted).
- Document single points of failure. Do not describe the current single-Manager topology as high availability (HA).

**Expected result:** a repeatable recovery procedure with a measured test result.

**Evidence:** backup manifest and hashes, restore log, post-restore health checks and documented recovery limitations.

## 7. Project 00 acceptance criteria

Project 00 can be marked **COMPLETE** only when all mandatory rows are PASS and the evidence is retained. Rows marked `OPTIONAL EXTENSION` (Tracecat/SOAR) must not be required to accept the Wazuh infrastructure baseline; the Wazuh foundation must remain fully operational without Tracecat or Temporal.

| ID | Acceptance requirement | Required proof |
|---|---|---|
| P00-AC-01 | Host and network inventory is accurate | Verified OS/IP/interface/route/version inventory with timestamp |
| P00-AC-02 | Fedora/libvirt topology is understood | Bridge, tap, gateway and route diagram |
| P00-AC-03 | Route baseline is reproducible | Traceroute/MTR/ping/DNS outputs from documented vantage points |
| P00-AC-04 | Packet capture point is valid | Known test flow visible in PCAP at the selected interface |
| P00-AC-05 | Wazuh foundation is healthy | Manager/Indexer/Dashboard/API and Agent checks plus live event |
| P00-AC-06 | `OPTIONAL EXTENSION` — Tracecat reads Wazuh data securely | Successful read-only workflow with dedicated credentials; not required for Wazuh baseline |
| P00-AC-07 | Failure paths are handled (Wazuh baseline; optional integration failure paths if adopted) | Invalid credentials, timeout, empty result and malformed input tests |
| P00-AC-08 | Network health event reaches Wazuh | Validated JSONL event traced from collector to Manager |
| P00-AC-09 | `OPTIONAL EXTENSION` — Workflow actions are auditable | Run history, correlation ID, decision/result and operator identity; not required for Wazuh baseline |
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
- Do not use `docker system prune`, broad volume/network deletion or indiscriminate container recreation. Do not disrupt running containers/volumes; optional Tracecat/Temporal presence was verified live 2026-12-25, but the Wazuh foundation must remain fully operational without it.
- Do not use destructive Git commands such as `git reset --hard`, broad `git clean` or indiscriminate stash operations.
- Keep project evidence, local backups and unrelated Git changes intact.
- A Wazuh alert is not automatically a reason to block. Response must be justified by the detection's confidence and impact.
- Every stateful response requires a tested `add`/expiry/`delete` or an explicit recovery contract.
- Synchronize time before comparing timestamps from PCAP, Apache, Auditd and Wazuh (and Tracecat only if the optional integration is adopted).

## 9. How Project 00 supports Advanced Projects 01–10

Project 00 provides shared services and evidence discipline. The later projects create their own scenario-specific configurations, tests and reports. Tracecat/SOAR workflow references below are optional future extensions and are never prerequisites for the Wazuh foundation.

| Advanced project | Basic Lab dependency | Shared Project 00 capabilities |
|---|---|---|
| 01 — SSH Incident Reconstruction | Basic Project 01 | Host inventory, time baseline, packet capture, Wazuh API and Tracecat case workflow |
| 02 — Web Attack Traffic Analysis | Basic Project 02 | Valid HTTP capture point, DNS/routing baseline, Wazuh and Tracecat |
| 03 — Endpoint Forensics | Basic Projects 03–04 | Agent health, time synchronization, evidence storage and controlled DFIR access |
| 04 — Malware Network Investigation | Basic Project 05 | Isolated evidence handling, DNS/network observations, Wazuh and Tracecat |
| 05 — Network Security Monitoring & Threat Hunting | Basic Project 06 (`LIVE_VALIDATED_WITH_DOCUMENTED_LIMITATIONS`, 2026-12-23) | Capture visibility, network topology, existing Zeek `9.0.2`/Suricata on `my-agent` (`enp1s0`) and Wazuh ingestion reuse |
| 06 — Linux Attack Investigation | Basic Projects 03–04 and later 07 | Endpoint inventory, Auditd telemetry, time baseline and DFIR workflow |
| 07 — Lateral Movement Detection | Basic Projects 01/04/06 and relevant future identity/network projects | Multi-host topology, synchronized time, cross-host event correlation |
| 08 — Threat Intelligence Investigation | Basic Project 05 and network telemetry | Safe IOC handling, Wazuh enrichment and Tracecat workflows |
| 09 — Detection Engineering & Validation | Basic Projects 01–06 | Version control, repeatable tests, telemetry samples and workflow validation |
| 10 — Full Attack Chain & Incident Response | Advanced Projects 01–09 | Shared topology, SIEM, network telemetry, case orchestration, evidence and recovery |

A later project must not claim that a tool is installed merely because it appears in this plan. Its own README must record the actual host, version, configuration, validation and evidence.

## 10. Current status and next action

**Overall Project 00 status: PARTIAL — NOT COMPLETE / NOT ACCEPTED** (reconciled 2026-12-26).

The 2026-12-26 live run `P00-FINAL-20261226T093000Z` verified Fedora, `my-server`,
`my-agent` and Kali; completed the route/DNS baseline and a bounded sanitized
packet-capture proof; tested Wazuh API failure paths; implemented and traced a
versioned network-health path (collector → additive Agent localfile → Manager
alert-only rule `100100` → exactly one Indexer hit); and passed a hash-verified
isolated backup/restore check. Evidence and `SHA256SUMS` are under
[../evidence/runs/P00-FINAL-20261226T093000Z/](../evidence/runs/P00-FINAL-20261226T093000Z/);
prior 2026-12-25 evidence remains at
[../evidence/runs/P00-AGENT001-20261225T130454Z/](../evidence/runs/P00-AGENT001-20261225T130454Z/).

Progress: P00 checklist strict PASS **15/18 (83.3%)**, weighted **88.9%** (2 PARTIAL
P00-09/P00-14, 1 optional `NOT RUN` P00-13); mandatory acceptance criteria
(P00-AC-01..05, 07, 08, 10..12) **10/10 PASS (100%)**; all 12 criteria **10/12
(83.3%)** with optional AC-06/AC-09 `NOT RUN`. Core Wazuh Foundation checklist subset
`P00-02..06`, `P00-12`: **6/6 PASS**.

Blocking gap: **physical-server onboarding is `DEFERRED / NOT VERIFIED`** per
operator instruction (no inventory or enrollment collected); it is a required
closeout gate and keeps overall Project 00 PARTIAL. Other recorded items:
Project 01 README still names `my-agent` rather than the physical server as target
(documented, not edited; ADV-01 not started); Active Response rule `100005` /
`firewall-drop` reviewed read-only and not executed; optional Tracecat stack is
`RUNNING — FUNCTIONALITY UNVERIFIED` with MCP failed/LiteLLM CPU/5 missing
healthchecks; Zeek `9.0.2` crashed/stale (Foundation P06-owned, not restarted);
credential exposure S-01 rotation proposal pending; `my-agent` Apache `*:80` and
CUPS loopback exposed as documented; DNS behavior differs by vantage point.

### Immediate next action

When separately authorized, execute
[physical-server/PHYSICAL-SERVER-ONBOARDING.md](physical-server/PHYSICAL-SERVER-ONBOARDING.md)
to capture actual inventory, recovery, network, Manager connectivity, Agent enrollment
and SSH telemetry evidence, then update Project 00 status. Reconcile the Project 01
target-architecture discrepancy before starting ADV-01. Decide optional Tracecat
adoption and credential rotation separately. Do not reinstall Wazuh, recreate
Tracecat containers, rotate credentials or enable/execute Active Response without
separate approval.

See [../STATUS.md](../STATUS.md), [checklist-status.md](checklist-status.md),
[security-review-2026-12-25.md](security-review-2026-12-25.md),
[proposals/](proposals/), [../architecture/topology.md](../architecture/topology.md),
[../architecture/network-architecture.md](../architecture/network-architecture.md),
[infrastructure-verification.md](infrastructure-verification.md),
[../inventory/hosts.md](../inventory/hosts.md) and
[../evidence/runs/P00-FINAL-20261226T093000Z/](../evidence/runs/P00-FINAL-20261226T093000Z/)
for the reconciled baseline, proposals and verification evidence.

---

## 11. Reference documentation

- [Wazuh-SOC-Lab — foundation repository](https://github.com/ARALREZ/Wazuh-SOC-Lab)
- [Foundation Project 00 — Wazuh installation and agent deployment](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/00-wazuh-installation-and-agent-deployment/README.md)
- [Foundation Project 00 — infrastructure health report 2026-12-17](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/00-wazuh-installation-and-agent-deployment/reports/infrastructure-health-2026-12-17.md)
- [Foundation Project 06 — Network Security Monitoring](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/06-network-security-monitoring/README.md)
- [Wazuh API reference](https://documentation.wazuh.com/current/user-manual/api/reference.html)
- [Wazuh API getting started](https://documentation.wazuh.com/current/user-manual/api/getting-started.html)
- [Tracecat Wazuh integration](https://www.tracecat.com/integrations/wazuh)
- [Tracecat documentation](https://www.tracecat.com/docs)
- [Wireshark/TShark manual](https://www.wireshark.org/docs/man-pages/tshark.html)
- [Suricata EVE JSON documentation](https://docs.suricata.io/en/latest/output/eve/eve-json-output.html)
