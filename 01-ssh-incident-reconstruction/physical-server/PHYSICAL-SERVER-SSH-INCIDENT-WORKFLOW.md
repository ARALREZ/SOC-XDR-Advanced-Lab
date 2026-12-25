# ADV-01 — Physical Server SSH Incident Reconstruction

**Project:** 01 — SSH Incident Reconstruction  
**Target:** Newly built physical Linux server (identity and network details are pending verification)  
**Status:** Planned — execution is blocked until Project 00 onboarding is verified  
**Primary detection path:** SSH journal → Wazuh Agent → existing Wazuh Manager → alert → Active Response (only after a separate safety gate)

## 1. Objective

Reconstruct a controlled SSH authentication incident against the physical server and determine whether the observed sequence represents suspicious authentication activity. The exercise demonstrates event collection, detection, timeline reconstruction, response validation, and evidence handling.

The exercise is not intended to compromise the server, test arbitrary credentials, or perform an uncontrolled brute-force attack. A successful login to a dedicated lab account is a deliberately generated test event, not proof of a real compromise.

## 2. Architecture

| Role | System | Responsibility |
|---|---|---|
| Incident target | New physical server | Runs SSH, emits authentication logs, hosts the Wazuh Agent |
| Detection and analysis | Existing Wazuh Manager (`192.168.122.178`, verify live) | Receives events, evaluates rules, stores alerts, coordinates response |
| Test source | Kali VM (`192.168.122.112`, verify live) | Generates a small, manually controlled SSH sequence |
| Operator | Fedora workstation | Controls the test, records evidence, reviews Git documentation |
| Optional telemetry | Existing Zeek/Suricata deployment or endpoint capture | Adds network context only if its visibility is verified |

The physical server is the target for this scenario. VMs remain useful for disposable systems and tests that require snapshots or strong isolation.

## 3. Dependencies and stop conditions

Do not execute the incident sequence until all prerequisites are checked.

### Project 00 prerequisites

- [ ] Physical server OS, hostname, IP, interface, gateway, and firewall are documented.
- [ ] Local-console or out-of-band recovery is available.
- [ ] Kali can reach the physical server over the intended private lab path.
- [ ] The physical server can reach the existing Wazuh Manager on the required agent port.
- [ ] The physical server has a unique Wazuh Agent identity and is shown as active.
- [ ] SSH authentication events from the physical server arrive at the Manager.
- [ ] No duplicate SSH log ingestion has been introduced.
- [ ] Time synchronization and timezone on all participating hosts are checked.

### Scenario-specific prerequisites

- [ ] A dedicated, non-privileged local test account exists on the physical server.
- [ ] The account is not reused for personal or administrative access.
- [ ] Its password is entered interactively and is not placed in shell history or evidence.
- [ ] The existing rule definitions and effective Active Response configuration have been inspected.
- [ ] It is confirmed that rule `100005` is intended to invoke `firewall-drop` for this new agent.
- [ ] The firewall backend and actual response behavior are understood.
- [ ] A second management path is available in case the test source is blocked.

**Stop immediately** if a rule other than the expected detection fires unexpectedly, a trusted/allowlist rule changes the expected path, the test source is not the expected IP, SSH telemetry is duplicated, or recovery access is uncertain.

## 4. Expected detection behavior

The Basic Lab Project 01 documentation describes these existing rules:

| Rule | Documented intent | Expected in this exercise |
|---|---|---|
| `100001` | Initial SSH failure threshold | May alert on the controlled failures |
| `100002` | Confirmed SSH brute-force threshold | Must not be reached by the deliberately bounded sequence |
| `100004` | Password spraying across multiple users | Must not be triggered; use one test username only |
| `100005` | Successful authentication after prior failures for the same source/user | Primary incident correlation to validate |
| `100010` | Trusted source classification | Must be checked against the actual source address; do not assume the new path is trusted |

Rule configuration is authoritative. Read the actual rules and manager Active Response configuration before the test; do not infer the effective threshold only from this summary. Do not change rules merely to make the exercise pass.

The current Basic Lab reports a 600-second timeout for the selected `firewall-drop` response. Re-verify the live timeout before execution.

## 5. Phase 0 — Baseline and readiness

### On the physical server (target)

```bash
printf '\n========== IDENTITY ==========\n'
hostnamectl
ip -br addr
ip route

printf '\n========== SSH SERVICE ==========\n'
systemctl is-active ssh.service 2>/dev/null || true
systemctl is-active sshd.service 2>/dev/null || true
sudo ss -lntp | grep -E '(:22[[:space:]]|:22$)' || true

printf '\n========== AGENT ==========\n'
systemctl is-active wazuh-agent 2>/dev/null || true

printf '\n========== TIME ==========\n'
date --iso-8601=seconds
timedatectl status
```

Confirm the SSH service is listening on the intended private interface and port. Do not enable password authentication globally as a shortcut. If the test account cannot authenticate using the already-approved lab policy, stop and review the test design.

### On Kali (test source)

Replace `<PHYSICAL_SERVER_IP>` with the verified target address:

```bash
ip -br addr
ip route

nc -vz -w 3 <PHYSICAL_SERVER_IP> 22
```

A successful TCP connection check proves reachability only; it does not prove that the correct SSH account or authentication method is configured.

### On the Manager

Verify the agent is active and that current alerts are being written. Use the Manager's actual configured paths and the existing runbooks. Do not restart the Manager for this test.

## 6. Phase 1 — Establish a clean evidence window

Record a unique test identifier, for example:

```text
ADV01-PHYSICAL-SSH-YYYYMMDDTHHMMSSZ
```

Record the following before generating events:

- UTC start time;
- physical target hostname and IP;
- Kali source IP;
- test username (not its password);
- Wazuh Agent ID;
- SSH daemon service name;
- expected rule IDs;
- current firewall state and independent recovery method.

Do not clear logs, truncate alert files, or reset firewall counters. Use time-bounded searches and preserve original logs.

## 7. Phase 2 — Generate the controlled sequence

Use exactly one dedicated test username and the Kali source address. The intended sequence is three deliberately incorrect password attempts followed by one successful authentication, all within the correlation window confirmed in the live rule definition.

From Kali, run one SSH client invocation at a time:

```bash
ssh -o PreferredAuthentications=password \
    -o PubkeyAuthentication=no \
    -o NumberOfPasswordPrompts=1 \
    -o ConnectTimeout=5 \
    <TEST_USER>@<PHYSICAL_SERVER_IP>
```

Enter an incorrect password for each of the first three attempts. Do not script or loop these attempts. Then run the same command once more and enter the correct password for the dedicated lab account. Record each attempt's timestamp and result without recording the password.

Close the successful test session after the required evidence is captured. Do not assume an Active Response rule has terminated an already-established SSH session.

If the live rule configuration shows a different threshold or matching condition, stop and revise the test plan before generating any events. Do not add more attempts to force a desired rule.

## 8. Phase 3 — Validate detection and event reconstruction

Correlate the following evidence by UTC timestamp, target hostname, source IP, username, and Wazuh Agent ID:

1. SSH daemon journal on the physical target — authoritative evidence of failed and successful authentication results.
2. Wazuh Agent status and logs — evidence that the endpoint is connected and collecting the configured source.
3. Wazuh `alerts.json` on the Manager — evidence of rule IDs, agent identity, source address, and event timestamps.
4. Optional Zeek/Suricata or packet-capture data — network context only when the sensor's capture point is verified.
5. Kali terminal record — evidence of the client-side test sequence.

Useful target-side journal query:

```bash
sudo journalctl -u ssh.service -u sshd.service \
    --since '<START_TIME>' --until '<END_TIME>' \
    --utc --no-pager
```

Replace the time values with the actual test interval. Some distributions use only one of these service names; an empty result from the unused unit is not evidence that SSH generated no logs. Confirm the daemon's actual unit and journal fields.

On the Manager, filter the existing alert JSON by the test interval, agent ID, source address, and relevant rule IDs. Do not rely on a screenshot alone; retain the raw JSON lines or a documented export.

### Interpretation

A successful login following failures is a suspicious sequence that warrants investigation. In this controlled lab, the successful login was deliberately performed by the operator. Report it as a **controlled suspicious authentication sequence**, not as a real attacker compromise.

## 9. Phase 4 — Active Response validation (separate authorization gate)

This phase is optional and must not run until Project 00 and the Active Response safety requirements are satisfied.

The intended chain is:

1. Manager creates the expected alert for rule `100005`.
2. Active Response `add` is recorded for the correct agent and source IP.
3. The physical server's actual firewall shows a temporary DROP for the test source.
4. A **new** TCP/22 connection from Kali is blocked while the response is active.
5. The configured timeout expires (documented baseline: 600 seconds; re-verify).
6. Active Response `delete` is recorded.
7. The temporary firewall rule is absent.
8. A new TCP/22 connection and a fresh SSH login are possible again.

Do not test only the Wazuh alert. A successful alert without the actual firewall DROP is not a successful Active Response validation.

Do not manually delete the temporary firewall rule during the normal test. If emergency recovery is required, use the separately documented rollback procedure from the physical console and record the deviation; do not present that run as a successful automatic-delete test.

Capture firewall state using the backend actually in use. `nft list ruleset` and `iptables -S` are inspection commands; do not assume both are authoritative on every system.

## 10. Phase 5 — Evidence packaging

Create a run folder under the Project 01 evidence area, for example:

```text
evidence/runs/ADV01-PHYSICAL-SSH-<UTC-ID>/
```

Suggested files:

- `run-metadata.md`
- `target-ssh-journal.txt`
- `manager-alerts.jsonl`
- `agent-status.txt`
- `active-response.log`
- `firewall-before.txt`
- `firewall-during.txt`
- `firewall-after.txt`
- `kali-client-session.txt`
- `sha256sums.txt`

Capture only the minimum relevant time window. Preserve original output. Redact secrets and unrelated personal data. Add a SHA-256 manifest:

```bash
sha256sum <EVIDENCE_FILES...> > sha256sums.txt
sha256sum -c sha256sums.txt
```

The checksum verification must pass before the report references the package.

## 11. Acceptance criteria

### Detection-only run

- [ ] Three failed attempts and one success were generated manually from the documented source.
- [ ] The physical target's SSH journal contains the expected results.
- [ ] Wazuh received the endpoint events without unintended duplicate ingestion.
- [ ] The expected rule IDs and their fields are present in Manager evidence.
- [ ] The timeline is reconstructed using UTC timestamps.
- [ ] The report distinguishes controlled activity from a real compromise.
- [ ] Evidence files are hashed and verified.

### Active Response run

All detection-only criteria, plus:

- [ ] `add` is recorded for the correct source and endpoint.
- [ ] The actual firewall DROP is visible on the physical server.
- [ ] A new connection is blocked during the response window.
- [ ] `delete` occurs automatically after the configured timeout.
- [ ] The temporary rule is removed.
- [ ] A new connection and SSH login succeed after recovery.
- [ ] No manual intervention was needed for the automatic-delete claim.

A detection-only PASS does not imply Active Response PASS. Mark each phase independently.

## 12. Explicit non-goals

- No general-purpose brute-force campaign or password spraying.
- No SSH configuration weakening for convenience.
- No firewall flush, global firewall disable, or unreviewed route/bridge/NAT change.
- No public exposure of the test SSH service.
- No installation of additional sensors before the capture point is justified.
- No claims that PCAP reveals SSH usernames or passwords; SSH payload is encrypted.
- No claims that Zeek/Suricata saw traffic unless their actual capture location and matching events are evidenced.
- No changes to unrelated Wazuh projects or shared infrastructure.
