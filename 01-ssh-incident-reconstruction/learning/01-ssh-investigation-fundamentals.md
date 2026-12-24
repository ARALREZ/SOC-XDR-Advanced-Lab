# Learning 01 — SSH Incident Investigation Fundamentals

**Audience:** beginner to early-intermediate Blue Team learner  
**Related scenario:** ADV-01 — SSH Incident Reconstruction  
**Status:** learning material; not evidence of completed lab work

This document explains what you should understand before running ADV-01. The goal is to understand why you collect each log and how to reason from multiple records.

## 1. SSH basics you must understand

SSH is an encrypted protocol commonly used for remote administration. A normal SSH login has several distinct stages:

1. TCP connection to the server, usually destination port 22.
2. SSH protocol negotiation and cryptographic key exchange.
3. Server and client authentication.
4. Authentication success or failure.
5. Session creation and remote command or shell activity.
6. Session termination.

These stages produce different evidence. A TCP connection to port 22 does not prove a login attempt. A completed SSH handshake does not prove authentication success. An authentication success does not prove that an attacker performed malicious actions after login.

### Terms to know

| Term | Meaning |
|---|---|
| SSH client | The machine initiating the connection; Kali in ADV-01 |
| SSH server / `sshd` | The service accepting connections; `my-agent` |
| Authentication | Verifying the user's identity |
| Password authentication | Authentication using an account password |
| Public-key authentication | Authentication using an SSH key pair |
| Pre-authentication | Activity before a user has successfully authenticated |
| Session | The authenticated SSH interaction after login |
| TCP 5-tuple | Source IP, source port, destination IP, destination port and protocol |
| NAT | Address translation that can make the address observed by a guest differ from the original host address |
| Community ID | A flow identifier that can help correlate network records from different sensors |
| IOC | Indicator of Compromise; an observable associated with suspicious or malicious activity |

## 2. Authentication log messages

Learn to distinguish these common messages. Exact wording depends on OpenSSH, PAM and the operating system.

| Message pattern | Typical interpretation | What it does not prove |
|---|---|---|
| `Invalid user` | The attempted username does not exist | That the source successfully accessed the host |
| `Failed password` | A password authentication attempt failed | That every related journal line is a separate connection |
| `Failed publickey` | Public-key authentication failed | That password authentication was attempted |
| `Accepted password` | Password authentication succeeded | That the account is privileged or that malicious activity followed |
| `Accepted publickey` | Public-key authentication succeeded | That the key owner is necessarily the expected human |
| `pam_unix(sshd:auth): authentication failure` | PAM authentication failed | That this is a unique independent SSH attempt |
| `session opened` | A session was opened after authentication | That the session performed suspicious commands |
| `session closed` | A session ended | Why the session ended, unless other records explain it |
| `Connection closed` / `Disconnected` | A connection ended | That authentication succeeded |

**Key lesson:** correlate related journal messages before counting attempts. One SSH connection can produce multiple messages.

## 3. Understand the Basic P01 Wazuh rules

Do not memorize only the IDs. Understand what each rule is designed to distinguish.

| Rule | What it means | Analyst interpretation |
|---|---|---|
| `100001` | Soft detection after three matching failures in 120 seconds from the same source | Suspicious authentication pattern; investigate |
| `100002` | Confirmed brute-force pattern for the same source and user | Stronger signal; existing IP response is configured |
| `100003` | Failed public-key authentication | Authentication anomaly; alert only |
| `100004` | Password spraying across different usernames | Different pattern from repeated attempts against one account |
| `100005` | Successful authentication correlated with previous suspicious failures for the same source and user | High-priority possible account compromise |
| `100010` | Trusted-source identification | Context, not an automatic block |
| `100011` | Hidden failed-authentication correlation anchor | Internal rule; normally not a user-facing alert |

### Why does `100005` matter?

A series of failed attempts can indicate guessing, a forgotten password, a broken automation job or a scanner. A successful authentication after suspicious failures raises the risk because the same source and username have now produced both failure and success.

It is still not proof of compromise. An analyst must inspect:

- whether the source is expected;
- whether the account is a test or administrator account;
- whether the login time is normal;
- whether the successful authentication used the expected method;
- whether follow-on commands or configuration changes occurred;
- whether the source address could be a NAT gateway or shared administrative host.

### Difference between brute force and password spraying

- **Brute force:** repeated attempts against one account, usually with different candidate passwords.
- **Password spraying:** a small number of attempts across many accounts, often using the same or a small number of candidate passwords.

The Basic P01 rule `100002` correlates the same source and username. Rule `100004` correlates the same source and different usernames. They are intentionally separate detections.

## 4. What each telemetry source can tell you

### Wazuh

Wazuh Manager stores processed alerts and assigns detection rule IDs. It helps answer:

- Which rule matched?
- Which Agent generated the event?
- What was the source IP?
- What time did the Manager process the event?
- What original log was used?

Wazuh is not the original source of every fact. Follow the alert back to the endpoint log and sensor record.

### journald / sshd

This is the key source for authentication outcome. It can show invalid usernames, failed passwords, accepted authentication and session events.

ADV-01 uses journald because Basic P01 documents it as the existing collection source. Do not add `/var/log/auth.log` as a second input without a specific duplicate-ingestion analysis.

### Zeek

Zeek produces connection and application metadata. For SSH, the connection log can help identify:

- origin and responder addresses;
- source and destination ports;
- protocol;
- connection duration;
- connection state;
- Community ID, when present.

Zeek does not know the password and does not independently prove that the SSH user authenticated successfully.

### Suricata

Suricata produces IDS/EVE records. Depending on the observed traffic and enabled parsers, it can record flow and SSH-related metadata or alerts.

A missing Suricata alert does not prove that no SSH connection occurred. Check whether the flow is present in EVE and whether the sensor saw the relevant interface.

### PCAP

A packet capture records packets at one observation point. With SSH, application payload is encrypted. A PCAP can help establish:

- when TCP/22 traffic began and ended;
- which endpoints and ports communicated;
- TCP handshake and teardown behaviour;
- retransmissions and resets;
- whether a new connection was attempted during a firewall block.

It cannot reveal the user's password or replace authentication logs.

## 5. Correlating events correctly

Use more than one field. A reasonable correlation set is:

1. Test ID and UTC time window.
2. Agent ID and hostname.
3. Source IP as observed by the Agent.
4. Destination IP and port.
5. Source port, when available.
6. Username from sshd/journald.
7. Wazuh rule ID.
8. Zeek and Suricata Community ID, when both sources expose it.

Do not rely only on a source IP. Several hosts may share an address after NAT. Do not rely only on a timestamp. Several unrelated events may occur in the same second.

### Timestamp handling

- Keep the original timestamp from every source.
- Record each host's timezone and synchronization status.
- Convert the analyst timeline to UTC.
- Do not silently add or remove an hour from a timestamp.
- If host clocks differ, record the measured difference and treat close event ordering as uncertain.

### One connection can create several log lines

For example, one failed login might produce an invalid-user message, a PAM failure, a failed-password message and a connection-close message. These are related records, not automatically four attempts.

Use the client-side test record and network flow data to count connections.

## 6. MITRE ATT&CK concepts relevant to this scenario

Basic P01 maps selected detections to:

| Technique | Why it is relevant |
|---|---|
| T1110.001 — Password Guessing | Repeated password attempts against an account |
| T1110.003 — Password Spraying | Attempts distributed across multiple usernames |
| T1078 — Valid Accounts | Successful use of valid credentials |
| T1021.004 — SSH | Remote services activity using SSH |

ATT&CK mapping describes behaviour. It does not prove that the behaviour was malicious. Explain why a mapping is relevant and what evidence supports it.

## 7. A practical SOC investigation method

Use this order when you receive a suspicious SSH alert:

1. **Validate the alert.** Check rule ID, Agent, source IP, username and original log.
2. **Scope the activity.** Find related failures and successes in the time window.
3. **Establish source context.** Is the IP Kali, a trusted administrator, a NAT gateway or an unknown system?
4. **Build the timeline.** Normalize timestamps and distinguish connections from log lines.
5. **Correlate sensors.** Compare journald, Wazuh, Zeek, Suricata and PCAP.
6. **Assess impact.** Determine whether authentication succeeded and whether there is evidence of follow-on activity.
7. **Evaluate response.** Verify the actual firewall state rather than relying only on an alert.
8. **Verify recovery.** Confirm the automatic removal and a fresh successful connection.
9. **Communicate.** State facts, uncertainty, impact and recommended next steps.

## 8. Questions you should be able to answer before ADV-01

- What is the difference between a TCP connection and an authenticated SSH session?
- What does `Accepted password` tell you?
- Why can one SSH connection produce several journal messages?
- What is the difference between brute force and password spraying?
- Why does `100005` have a higher severity than `100001`?
- Why is a successful login after failures suspicious but not conclusive proof of compromise?
- What does Zeek add that journald does not?
- What does Suricata add that Zeek does not?
- Why can an SSH PCAP not reveal the password?
- What is a TCP 5-tuple?
- Why is UTC normalization important?
- Why must you verify the source IP as observed by the Agent?
- What is the difference between Active Response `add` and `delete`?
- Why does a firewall DROP not necessarily terminate an existing SSH session?
- What evidence proves that access was restored?

## 9. Completion checklist

- [ ] I can explain the SSH connection and authentication stages.
- [ ] I can recognize failed and successful SSH authentication messages.
- [ ] I can distinguish brute force from password spraying.
- [ ] I can explain P01 rules `100001`–`100005`.
- [ ] I understand why `100011` is an internal correlation anchor.
- [ ] I know what Wazuh, journald, Zeek, Suricata and PCAP each prove.
- [ ] I can correlate events without treating every log line as a separate attempt.
- [ ] I can write a timeline in UTC and state uncertainty.
- [ ] I can explain the Active Response lifecycle and its limitations.
- [ ] I can write a short incident summary supported by evidence.
