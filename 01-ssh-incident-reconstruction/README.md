# ADV-01 — SSH Incident Reconstruction

**Repository:** `ARALREZ/SOC-XDR-Advanced-Lab`  
**Status:** DESIGN — NOT RUN  
**Document date:** 2026-12-24  
**Foundation:** [`ARALREZ/Wazuh-SOC-Lab`](https://github.com/ARALREZ/Wazuh-SOC-Lab)

## 1. Purpose

ADV-01 turns the completed Basic Project 01 SSH detections into an analyst-led incident investigation.

The objective is not to repeat a brute-force rule test. The objective is to reconstruct a controlled SSH security incident from independent evidence sources, assess whether the authentication activity indicates possible account compromise, evaluate the existing response, and document recovery.

The analyst must answer:

1. Which source initiated the SSH activity?
2. Which account was targeted?
3. What happened before and after the successful authentication?
4. Which events are visible in Wazuh, journald, Zeek and Suricata?
5. Can the records be correlated by timestamp, source/destination tuple and, when available, Community ID?
6. Did the existing Wazuh response block new connections from the test source?
7. Was the block automatically removed after its configured timeout?
8. Was SSH access restored without changing unrelated firewall state?

**This project does not claim that a real compromise occurred.** It is a controlled simulation using a dedicated test account and a lab-only source.

## 2. Verified foundation and configuration reuse

The following is the state documented in the public Basic repository when this plan was prepared. It is not a substitute for checking the live hosts immediately before the test.

| Component | Documented state | ADV-01 use |
|---|---|---|
| Wazuh Manager / Indexer / Dashboard | `my-server`, Wazuh `4.14.10-1` | Central analysis and alert storage |
| Wazuh Agent | `my-agent`, Agent ID `001`, `192.168.122.208`, Wazuh `4.14.10-1` | Endpoint event collection |
| Test source | Kali, `192.168.122.112` | Controlled SSH test source |
| Fedora | Management workstation observed as `172.16.62.231`; selected VM-side traffic can be observed as `192.168.122.1` | Administration and recovery console |
| SSH event source | `journald` | Authentication evidence |
| Suricata | `8.0.8`, documented on `my-agent`, interface `enp1s0` | Network-level observations |
| Zeek | `9.0.2`, documented on `my-agent`, interface `enp1s0` | Connection metadata |
| Zeek connection log | `/opt/zeek/spool/zeek/conn.log`; `/opt/zeek/logs/current/conn.log` was also observed as a source path | Flow metadata |
| Suricata EVE | `/var/log/suricata/eve.json` | IDS/network metadata |

References in the foundation repository:

- [Basic Project 01 README](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/01-ssh-brute-force/README.md)
- [Basic P01 architecture](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/01-ssh-brute-force/architecture/architecture.md)
- [Basic P01 detection flow](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/01-ssh-brute-force/architecture/detection-flow.md)
- [Basic P01 test results](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/01-ssh-brute-force/reports/test-results.md)
- [Basic P01 evidence register](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/01-ssh-brute-force/evidence/README.md)
- [Basic Project 06 — Zeek and Suricata](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/06-network-security-monitoring/README.md)
- [Basic Project 00 — infrastructure baseline](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/00-wazuh-installation-and-agent-deployment/STATUS.md)

### 2.1 Existing SSH rules — do not duplicate them

| Rule | Existing purpose | ADV-01 treatment |
|---|---|---|
| `100001` | Soft detection: three matching failed authentication events within 120 seconds from the same source IP | Expected initial signal |
| `100002` | Confirmed brute force; XML uses `frequency=4`, `timeframe=120`, same source and username; the accepted test report observed the custom alert on the fifth matching failure | Must not be reached in the primary sequence |
| `100003` | Failed public-key authentication | Optional separate observation; not required for the primary scenario |
| `100004` | Password spraying: five different usernames from one source within 300 seconds | Not part of the primary scenario |
| `100005` | Successful authentication correlated with prior `100001` for the same source IP and username within 300 seconds | Primary incident trigger |
| `100010` | Trusted-source identification for `192.168.122.1` as observed by the Agent | Used to interpret the trusted-source exception |
| `100011` | Hidden `no_log` correlation anchor for failed SSH authentication | Internal rule; not a user-facing incident alert |

The `100002` XML configuration and observed alert threshold are described separately in the Basic project. Do not change the rule or reinterpret its count during ADV-01. Use the already-tested three-failures-then-success sequence for the primary scenario.

### 2.2 Existing Active Response — reuse, do not reconfigure

Basic P01 documents these active responses:

| Trigger rule | Command | Location | Timeout |
|---|---|---|---:|
| `100002` | `firewall-drop` | `local` | 600 seconds |
| `100004` | `firewall-drop` | `local` | 600 seconds |
| `100005` | `firewall-drop` | `local` | 600 seconds |

Rules `100001`, `100003`, `100010` and internal rule `100011` are not configured to block automatically.

The primary ADV-01 sequence is designed to reach `100005` without intentionally generating five failed password attempts. The `100005` response blocks subsequent new connections from the Kali source for the configured timeout. It does not prove that an already-established SSH session has been terminated.

Basic P01 records historical PASS results for all three response rules. The evidence register also notes that the retained per-rule artifacts for `100005` do not independently show a complete `delete` and post-expiry recovery capture. ADV-01 must create one fresh, test-ID-linked evidence set for the `100005` lifecycle.

## 3. Scope and exclusions

### Included

- Read-only readiness checks on Fedora, Manager, Agent and Kali.
- Baseline verification of time, routes, SSH logging and sensor activity.
- A dedicated non-privileged SSH test account.
- One primary sequence: three failed password authentications followed by one successful authentication using the same account and Kali source.
- Wazuh alert investigation for `100001` and `100005`.
- Correlation with the Agent journal, Zeek connection records, Suricata EVE and a bounded PCAP capture, where the capture tool and interface are available.
- Verification of the existing `100005` Active Response `add`, actual firewall state, blocked new TCP/22 connection, automatic `delete` and restored access.
- An incident timeline, investigation report, evidence register and SHA-256 manifest.

### Excluded

- Rebuilding or upgrading Wazuh.
- Adding a new Wazuh Manager or Agent.
- Creating another VM, VLAN, bridge, router or switch.
- Installing a second network sensor.
- Editing Basic Project 01 rules or Active Response configuration.
- Enabling Active Response for Project 06 rules.
- Modifying SSH authentication policy globally merely to make the exercise work.
- Running Hydra or a bulk brute-force script in the primary scenario.
- Using Fedora as the untrusted attack source.
- Connecting to the Wazuh API remotely on TCP/55000. Basic P00 documents the API bound to `127.0.0.1`; ADV-01 does not need remote API access.
- Integrating Tracecat into the incident path. It is not a prerequisite for this scenario.

## 4. Architecture and data flow

```text
Kali — 192.168.122.112
  |
  | Controlled SSH authentication sequence
  | TCP/22
  v
my-agent — 192.168.122.208 / Agent 001
  |
  +-- sshd / journald -------------------------+
  |                                            |
  +-- Zeek conn.log ----------------------------+--> Wazuh Agent
  |                                            |       |
  +-- Suricata eve.json ------------------------+       | TCP/1514
  |                                                    v
  +-- bounded tcpdump PCAP (if available)         my-server
                                                  Wazuh Manager
                                                        |
                                              existing P01 rules
                                               100001 / 100005
                                                        |
                                              Active Response 100005
                                                        |
                                               firewall-drop ADD
                                                        |
                                             my-agent local firewall
                                                        |
                                           automatic DELETE after 600 s
```

**Important interpretation limits:**

- SSH application data is encrypted. PCAP is useful for connection timing, TCP flags, endpoints, ports and flow behaviour; it does not reveal the password or authenticated username.
- Zeek connection metadata describes a network connection. It does not independently prove a successful SSH authentication.
- Suricata may record SSH protocol metadata or network alerts. It does not replace sshd/journald as the source for authentication success or failure.
- Wazuh rule `100069` in Basic P06 is not accepted as live-validated. ADV-01 must not depend on it. Correlate independently using event time, endpoints, ports and Community ID where both sensors provide it.
- A source address seen by a guest may differ from Fedora's management address. The Basic P01 trusted source is `192.168.122.1` as observed by the Agent. Kali should be independently verified as the source seen by the Agent before testing.

## 5. Execution phases

All phases begin as `NOT RUN`. Do not change a phase to `PASS` because a configuration file exists or a synthetic `wazuh-logtest` case passes.

### Phase 0 — Change control and safety

**Where:** Fedora.

1. Confirm the local repository and branch.
2. Review `git status --short --branch`; preserve all existing changes.
3. Create a unique test ID, for example `ADV01-SSH-20261224TXXXXXXZ`.
4. Record the test start and end in UTC.
5. Keep a Fedora/libvirt console or another trusted administrative path available to `my-agent`.
6. Confirm that Kali is the only intended untrusted source for this exercise.
7. Do not run any bulk attack script.

**Expected result:** test ID, approved host scope, recovery path and a cleanly recorded starting Git state. Existing unrelated changes are allowed and must be preserved.

**Stop conditions:** unexpected Git changes, unknown source address, missing console/recovery path, or an active firewall block from an earlier test.

### Phase 1 — Read-only infrastructure and telemetry baseline

**Where:** Fedora, `my-server`, `my-agent`, Kali.

Record:

- OS, kernel, hostname and UTC time.
- NTP/time-synchronization state.
- Interface addresses and routes.
- Kali-to-Agent route and the source address selected by Kali.
- Agent ID `001` state on the Manager.
- `wazuh-manager`, `wazuh-agent`, Indexer, Dashboard and Filebeat service states, as applicable.
- SSH daemon state and effective authentication policy.
- Existing journald SSH records.
- Zeek process/log freshness and the actual `conn.log` path.
- Suricata process/service state, capture interface and EVE log freshness.
- `tcpdump` availability and capture-interface visibility.
- Available disk space for a short PCAP and evidence output.

Do not reconfigure anything during this phase. Do not add `/var/log/auth.log` as a second Wazuh input: the Basic P01 design uses journald and duplicate authentication ingestion must be avoided.

**Expected result:** a timestamped baseline and a list of `PASS`, `UNVERIFIED` or `BLOCKED` dependencies.

**Stop conditions:** Agent is not `Active`, SSH events are not collected, Zeek/Suricata logs are stale, time is not sufficiently aligned for the planned timeline, or the capture interface cannot be identified.

### Phase 2 — Test-account readiness

**Where:** `my-agent`.

1. Check whether a dedicated ADV-01 test account already exists.
2. If not, create one non-privileged local account through the approved operator procedure.
3. Set its password interactively. Never put passwords in shell arguments, scripts, Git or evidence.
4. Confirm the account is not in `sudo` or another privileged group.
5. Confirm the existing SSH daemon already supports the intended password-authentication test.
6. Do not change global `sshd_config` or enable password authentication merely to make the exercise pass. If the required authentication method is disabled, stop and document the blocker for a separately approved change.

**Expected result:** one isolated, non-privileged account suitable for the controlled sequence.

**Cleanup:** lock the test account after evidence collection. Remove it only after confirming that it was created solely for ADV-01 and that no evidence or required files remain in its home directory.

### Phase 3 — Capture preparation

**Where:** `my-agent`.

1. Confirm the live interface name. Basic P06 recorded `enp1s0`; do not assume it is still correct.
2. Confirm `tcpdump` exists. If it is unavailable, record the gap; do not install packages without a separately approved change.
3. Start a narrowly filtered capture for `host <KALI_IP> and tcp port 22` on the confirmed interface.
4. Store the PCAP in a temporary location first. Stop the capture immediately after the short test sequence.
5. Record file size, packet count if available and SHA-256.
6. Check that the capture contains the expected TCP/22 flow before treating it as evidence.

**Expected result:** a small PCAP that covers only the test window and source/destination flow.

**Limit:** PCAP is not proof of password contents or successful authentication. Use journald for that.

### Phase 4 — Primary incident sequence

**Where:** Kali, targeting `my-agent`.

Use the dedicated test account and the same Kali source IP for every step.

1. Start a fresh SSH connection with password authentication explicitly selected and key authentication disabled.
2. Enter one intentionally incorrect password.
3. Repeat as a separate SSH connection until there are exactly three failed password attempts.
4. Within the existing rule correlation window, make one successful login using the valid test-account password.
5. Run only harmless read-only commands in the successful session, such as `id`, `hostname` and `date -u`.
6. Record the client-side result and exact UTC timestamps.

The expected detection path is:

```text
Failed authentication events
        |
        v
Rule 100011 — internal anchor (no_log)
        |
        v
Rule 100001 — soft detection
        |
        v
Successful authentication for same source/user
        |
        v
Rule 100005 — critical detection
        |
        v
Existing firewall-drop Active Response
```

Do not add extra failed attempts to “make the rule fire”. The Basic P01 test report documents three failures followed by successful authentication as the validated `100005` sequence.

**Stop conditions:**

- Rule `100002` fires before the intended `100005` path.
- The observed source IP is not the Kali address.
- The test account or username differs between failed and successful attempts.
- The test creates an unexpected privileged session or affects a non-lab host.
- The Agent loses Manager connectivity.

If the expected alert does not occur, preserve the observations and stop. Do not alter rules or thresholds during the test.

### Phase 5 — Investigation and cross-source correlation

**Where:** Manager and Agent; analysis on Fedora.

Collect a bounded time range covering the test:

| Source | Evidence to collect | What it can prove |
|---|---|---|
| Wazuh `alerts.json` | Rule IDs, timestamps, Agent, source IP, username fields and original log | Detection and Manager-side event interpretation |
| Agent journald | `Invalid user`, `Failed password`, PAM failure, `Accepted password`, session open/close where present | Authentication outcome and local chronology |
| Zeek `conn.log` | Origin/responder addresses and ports, protocol, connection state, duration, Community ID if present | Network connection metadata |
| Suricata EVE | `event_type`, flow tuple, SSH metadata/alerts, Community ID if present | Network sensor observations |
| PCAP | TCP handshake, direction, timing, retransmissions and connection termination | Packet-level network timeline |
| Active Response log | Trigger rule, `add`/`delete`, target IP and timestamps | Response execution record |
| Firewall state | Relevant source-IP DROP entry before/after response | Actual enforcement state |

Normalize the incident timeline to UTC. Preserve original timestamps and timezone information in the raw evidence.

Do not infer that multiple sshd journal records necessarily mean multiple independent SSH connections. One connection may produce several related log messages. Use source port/flow data, connection times and the client-side record to distinguish attempts.

**Expected result:** a defensible timeline with explicit source attribution and documented uncertainty.

### Phase 6 — Containment and recovery verification

**Where:** Agent, Manager and Kali.

For the existing `100005` response:

1. Confirm the Manager alert for rule `100005`.
2. Confirm Active Response `add` on Agent 001.
3. Inspect the actual firewall state with read-only commands.
4. Attempt one new TCP/22 connection from Kali and record that it is blocked.
5. Do not manually remove the block or call `firewall-drop` by hand.
6. Observe the configured 600-second timeout and automatic `delete`.
7. Confirm the relevant firewall DROP entry has disappeared.
8. Test TCP/22 reachability and a fresh SSH authentication after recovery.
9. Confirm the trusted administrative path remains available.
10. Record whether an already-established SSH session survived the block. Do not claim that IP blocking terminates existing sessions unless the test demonstrates it.

Use the existing read-only inspection logic from Basic P01 (`scripts/inspect_firewall.sh`) as a reference. It inspects iptables and nftables and does not change firewall state.

**Expected result:** one complete, test-ID-linked chain:

`100005 alert → Active Response add → actual DROP → blocked new connection → automatic delete → firewall cleanup → restored TCP/22 and SSH`.

If the expected lifecycle fails, mark the phase `FAIL` or `BLOCKED`, preserve evidence and use the documented console/recovery path. Do not improvise global firewall changes.

### Phase 7 — Closeout

**Where:** Fedora.

1. Sanitize usernames or unrelated data while preserving technical meaning.
2. Preserve raw evidence separately from analyst notes.
3. Generate `SHA256SUMS` for retained evidence.
4. Complete `incident-timeline.md`, `investigation-report.md` and the evidence register.
5. Record findings, limitations and false-positive considerations.
6. Lock the test account after evidence review.
7. Review `git status`, `git diff --check` and the staged diff before committing.
8. Do not claim `COMPLETE` if any acceptance item lacks evidence.

## 6. Expected deliverables

```text
01-ssh-incident-reconstruction/
├── README.md
├── architecture/
│   └── incident-data-flow.md
├── learning/
│   ├── 01-ssh-investigation-fundamentals.md
│   └── 02-linux-ssh-terminal-skills.md
├── tests/
│   └── TEST-PLAN.md
├── evidence/
│   └── README.md
└── reports/
    └── README.md
```

During a real run, create a unique evidence directory under `evidence/runs/<TEST_ID>/` with host-separated raw output, PCAP, a timeline extract and a SHA-256 manifest. Do not commit credentials, private keys, passwords, Wazuh `client.keys`, API tokens or unredacted sensitive data.

## 7. Acceptance criteria

| ID | Requirement | Required proof |
|---|---|---|
| ADV01-AC-01 | Scope and source address are confirmed | Test metadata and Agent-observed Kali source |
| ADV01-AC-02 | Time baseline is suitable | UTC timestamps and synchronization status from hosts |
| ADV01-AC-03 | Existing telemetry sources are active | Journald, Zeek and Suricata log freshness |
| ADV01-AC-04 | Primary sequence is reproduced | Three failed attempts followed by a successful test-account login |
| ADV01-AC-05 | Existing Wazuh detections are observed | Manager records for `100001` and `100005`, correctly attributed to Agent 001 |
| ADV01-AC-06 | Cross-source timeline is supported | Journal, Wazuh, Zeek, Suricata and PCAP records correlated by time/tuple where available |
| ADV01-AC-07 | `100005` response is verified | Active Response `add`, actual firewall DROP and blocked new TCP/22 connection |
| ADV01-AC-08 | Recovery is verified | Automatic `delete`, firewall cleanup, TCP/22 and SSH restored |
| ADV01-AC-09 | Evidence integrity is recorded | Evidence register and SHA-256 manifest |
| ADV01-AC-10 | Findings are communicated | Incident timeline, investigation report and limitations |
| ADV01-AC-11 | No unrelated system was affected | Test-scope review and trusted administrative access check |
| ADV01-AC-12 | Repository changes are controlled | Reviewed Git diff; no secrets or unrelated modifications |

Use `PASS`, `FAIL`, `BLOCKED` or `NOT RUN`. A synthetic `wazuh-logtest` result is not proof of live ingestion or response.

## 8. Known limitations to report honestly

- An SSH PCAP does not reveal the password or authenticated username.
- Zeek connection metadata does not prove authentication success.
- Suricata network metadata does not replace sshd/journald authentication records.
- An IP block is not proof that an existing session was terminated.
- A Wazuh alert is not proof that a firewall rule was installed.
- The Basic P06 `100069` live correlation remains unverified; ADV-01 must not describe it as operational.
- Historical Basic P01 evidence and fresh ADV-01 evidence are different test runs. Never combine them into one fabricated timeline.
- A successful controlled login is not evidence that the endpoint was fully compromised.

## 9. Status

**ADV-01: DESIGN — NOT RUN.**

No new infrastructure has been installed or configured by this document. The next action is the read-only readiness phase, followed by a separately approved test-account preparation step.
