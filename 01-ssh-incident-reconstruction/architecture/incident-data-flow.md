# ADV-01 — Incident Data Flow and Correlation Model

## 1. Source roles

| Source | Primary role | Authoritative for |
|---|---|---|
| Kali SSH client | Test execution record | What the operator attempted and when |
| Agent journald / sshd | Authentication records | Failed/successful authentication and session messages |
| Wazuh Agent / Manager | Collection and detection | Agent identity, decoded events, matched rule IDs and alert timestamps |
| Zeek | Connection metadata | Flow tuple, service, duration, connection state and Community ID when present |
| Suricata | Network IDS / EVE | Observed network events, flow tuple, protocol metadata and alerts |
| PCAP | Packet-level capture | TCP handshake, direction, timing, retransmissions and teardown at the selected interface |
| Active Response log | Response execution | Add/delete events and target address |
| Firewall inspection | Enforcement state | Whether the relevant DROP rule is present or absent |

## 2. Correlation fields

Use the following fields where available:

- `test_id`
- UTC timestamp
- Agent ID and Agent name
- source IP as observed on `my-agent`
- destination IP and port
- source port
- protocol
- username from the authentication log
- Wazuh rule ID
- Zeek Community ID
- Suricata Community ID
- Active Response action and target

Do not force a join where a field is missing. Mark the relationship as probable or unconfirmed and explain why.

## 3. Correlation limits

1. SSH application data is encrypted; PCAP does not reveal the password or account name.
2. A Zeek connection does not establish authentication outcome.
3. A Suricata SSH event does not replace sshd authentication logs.
4. One sshd connection can create several journal messages.
5. A timestamp match alone is insufficient to identify one flow.
6. Community ID is useful only when both records contain the same valid value.
7. NAT or host routing may change the source address seen by the Agent.
8. Basic P06 rule `100069` is not accepted as live-validated. ADV-01 uses analyst-side correlation and must not claim that rule fired.

## 4. Primary sequence

```text
Kali / same test account
  |
  +-- failed authentication 1
  +-- failed authentication 2
  +-- failed authentication 3
  |       |
  |       +--> Rule 100001 (soft detection)
  |
  +-- successful authentication
          |
          +--> Rule 100005 (critical correlation)
                   |
                   +--> Existing firewall-drop ADD
                            |
                            +--> actual local firewall DROP
                                     |
                                     +--> new TCP/22 connection blocked
                                              |
                                              +--> timeout 600 s
                                                       |
                                                       +--> automatic DELETE
                                                                |
                                                                +--> firewall cleanup
                                                                         |
                                                                         +--> SSH access restored
```

The diagram is a planned sequence. The live test must establish each stage with retained evidence before the stage is marked PASS.

## 5. Suggested timeline schema

| Field | Description |
|---|---|
| `test_id` | Unique run identifier |
| `timestamp_utc` | Normalized UTC timestamp |
| `source_host` | Host providing the record |
| `source_file` | Original log or evidence file |
| `event_type` | Authentication failure, success, flow, alert, AR add, DROP, AR delete, recovery |
| `src_ip` / `src_port` | Source tuple, if available |
| `dst_ip` / `dst_port` | Destination tuple, if available |
| `username` | Account name from authentication evidence, if present |
| `rule_id` | Wazuh rule ID, if present |
| `community_id` | Flow identifier, if present |
| `interpretation` | Analyst explanation |
| `confidence` | Confirmed / probable / unconfirmed |
| `limitations` | Missing fields or unresolved ambiguity |

## 6. Decision standard

Do not label the incident “account compromised” merely because rule `100005` fired. Use a classification such as:

- `Suspicious SSH authentication — controlled test`
- `Successful authentication after correlated failures`
- `Potential credential compromise — further investigation required`

A stronger compromise conclusion requires independent evidence of unauthorized use or malicious follow-on activity.
