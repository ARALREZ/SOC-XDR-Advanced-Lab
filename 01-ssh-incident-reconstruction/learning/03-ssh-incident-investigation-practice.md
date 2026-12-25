# Learning 03 — SSH Incident Investigation for a SOC Analyst

**Level:** Beginner to intermediate  
**Practice target:** The physical Linux server in ADV-01  
**Goal:** Learn to move from raw authentication events to a defensible incident timeline

## 1. What you are learning

A SOC analyst should be able to answer five questions:

1. What happened?
2. Which host was targeted?
3. Which source attempted the connection?
4. Which account was used, and did authentication succeed?
5. What evidence supports the conclusion, and what remains unknown?

Do not jump from an alert title to the conclusion that a host was compromised. An alert is a detection result that must be validated against source logs and context.

## 2. SSH authentication basics

SSH is a remote administration protocol. An SSH authentication event commonly has:

- **Timestamp:** when the daemon recorded the event.
- **Source address:** client IP observed by the target.
- **Destination:** the server and listening port, usually TCP/22 unless changed.
- **Username:** account presented by the client.
- **Authentication method:** password, public key, or another configured method.
- **Result:** accepted or failed.
- **Process context:** daemon process/PID and sometimes session information.

A source address is not automatically a person or device identity. NAT, VPNs, proxies, jump hosts, and shared networks can affect attribution.

A failed authentication does not prove malicious intent. A successful authentication does not prove malicious access. Context and correlation matter.

## 3. Understand the event source before querying it

Linux distributions differ in SSH service naming and log routing. Common systemd unit names include `ssh.service` and `sshd.service`. Some systems write authentication events to journald; others also use files such as `/var/log/auth.log` or `/var/log/secure`.

For this lab, do not add another SSH log source blindly. The existing Basic Lab used journald and intentionally avoided adding `/var/log/auth.log` where it could duplicate ingestion. First establish what the physical server actually emits and what the Wazuh Agent already collects.

Inspect service state:

```bash
systemctl status ssh.service --no-pager -l
systemctl status sshd.service --no-pager -l
```

One command may report that a unit does not exist. Identify the real unit rather than treating that as an SSH failure.

Inspect recent SSH journal events:

```bash
sudo journalctl -u ssh.service -u sshd.service \
    --since '30 minutes ago' --utc --no-pager
```

Follow events live during a planned test:

```bash
sudo journalctl -f -u ssh.service -u sshd.service
```

Use a bounded time range when exporting evidence. Do not clear the journal.

## 4. Beginner skill: read an authentication event

For each event, record:

| Field | Question |
|---|---|
| Timestamp | When did it happen? Is the timezone explicit? |
| Target | Which host recorded it? |
| Source IP | Where did the server observe the client? |
| Username | Which account was presented? |
| Result | Failed or accepted? |
| Method | Password, public key, or other? |
| Context | Is this expected administration, a lab test, or unexplained activity? |

Do not infer the authentication method if the event does not state it. Do not treat an IP address as a confirmed human identity.

## 5. Intermediate skill: build a timeline

A useful incident timeline combines more than one data source:

| Source | What it establishes |
|---|---|
| SSH journal on target | Authentication outcome and daemon context |
| Wazuh alert | Rule match, agent, fields, and detection timestamp |
| Wazuh Agent logs/status | Whether endpoint telemetry is being delivered |
| Kali client record | What the operator intentionally attempted |
| Firewall state | Whether a response changed packet handling |
| Zeek/Suricata/PCAP | Network-flow context, only if capture visibility is established |

Normalize times to UTC before comparing hosts. Record the original timezone if the source uses local time. A few minutes of clock drift can create a false event order.

Useful time checks:

```bash
date --iso-8601=seconds
date -u --iso-8601=seconds
timedatectl status
```

## 6. Understand the lab's existing SSH rules

The Basic Lab Project 01 documentation describes the following rules. Always inspect the current XML before relying on thresholds or matching fields.

| Rule | Documented role | Analyst interpretation |
|---|---|---|
| `100001` | Initial SSH failure threshold | A signal to investigate repeated failures |
| `100002` | Confirmed brute-force threshold | Stronger repeated-failure detection; selected for blocking in the Basic Lab |
| `100003` | Failed public-key authentication | Authentication-method context; not automatically a block by itself |
| `100004` | Password spraying across usernames | Multiple account names from one source; selected for blocking in the Basic Lab |
| `100005` | Success after previous failures for the same source/user | Possible credential compromise signal; selected for blocking in the Basic Lab |
| `100010` | Trusted source classification | Context/allowlist classification; not a reason to ignore unrelated evidence |
| `100011` | Internal failed-auth correlation anchor | Supporting correlation, not an operator-facing incident by itself |

Important: not every detection should cause Active Response. Initial failures, failed public-key attempts, trusted-source context, and internal correlation anchors should not automatically block a source unless the rule design and risk assessment explicitly require it.

## 7. Wazuh alert analysis

For an alert, inspect at least:

- `timestamp`;
- `rule.id`, `rule.level`, and `rule.description`;
- `agent.id` and `agent.name`;
- `data.srcip` or the actual source field in the event;
- username and authentication fields present in the event;
- `full_log` or the original event content, where available.

Do not assume all event decoders populate the same JSON paths. Inspect a real alert first, then write a narrow `jq` filter.

Example generic inspection (adjust field paths after looking at a real record):

```bash
jq '{timestamp, rule: .rule, agent: .agent, data: .data, full_log}' \
    /var/ossec/logs/alerts/alerts.json | less
```

For a focused search, use the observed values and actual fields. Avoid copying a filter from another event type without checking its structure.

## 8. Distinguish observation, detection, and conclusion

Use three separate statements in reports:

- **Observation:** “The target's SSH journal recorded three failed password attempts for the lab account followed by an accepted authentication from the same observed source address.”
- **Detection:** “Wazuh generated rule `100005` for the correlated sequence.”
- **Conclusion:** “This is a controlled suspicious-authentication sequence in the exercise. It demonstrates the detection path; it does not establish a real compromise.”

This wording prevents an alert from being overstated as confirmed compromise.

## 9. Active Response: what the analyst must prove

An Active Response result is not proven by a Wazuh alert alone. Validate every stage:

1. Alert matched the intended rule.
2. `add` was executed for the correct source and endpoint.
3. The target's actual firewall contains a matching DROP.
4. A new connection is blocked.
5. The timeout expires.
6. `delete` executes automatically.
7. The temporary DROP is removed.
8. A new connection succeeds again.

A test of an existing SSH session is not equivalent to a new TCP connection. Do not claim that the current session was terminated unless you actually observe that outcome.

## 10. Exercises

### Beginner exercises

1. Identify the physical server's SSH service unit.
2. Display the last 30 minutes of SSH events in UTC.
3. Find one failed event and record its source IP, username, timestamp, and result.
4. Find one accepted event and list what evidence confirms it was accepted.
5. Explain why a failed login alone is not proof of compromise.

### Intermediate exercises

1. Build a timeline from the SSH journal and Wazuh alert JSON.
2. Confirm that the alert's `agent.id` belongs to the physical server.
3. Verify that source IP and username match the original journal event.
4. Explain the difference between rules `100001` and `100005` using the actual rule definitions.
5. Determine whether an Active Response action is configured for the rule. Do not assume that every rule blocks.
6. Compare the firewall state before, during, and after the response timeout.
7. Write a short incident conclusion with separate observation, detection, impact, and uncertainty sections.

## 11. Minimum skills to retain

You should be able to perform these tasks without copying a long runbook:

- identify the host and current time;
- inspect a systemd service;
- query journald with a time range;
- filter logs with `grep` or `jq`;
- identify source IP, destination port, username, and authentication outcome;
- inspect a Wazuh alert and confirm the agent identity;
- compare timestamps in UTC;
- distinguish a rule alert from an actual response;
- preserve evidence and calculate SHA-256 checksums;
- write a factual conclusion without overstating compromise.

## 12. Recommended report structure

1. Executive summary
2. Scope and test authorization
3. Systems and time window
4. Event timeline (UTC)
5. Detection analysis
6. Active Response results (separate from detection)
7. Evidence register and SHA-256 manifest
8. Findings and limitations
9. Final assessment: PASS / PARTIAL / FAIL by phase
