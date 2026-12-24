# ADV-01 — Evidence Register

**Status:** Evidence not yet collected.

## 1. Evidence policy

- Preserve original timestamps and source context.
- Use one unique test ID for every run.
- Keep raw evidence separate from analyst interpretation.
- Keep timestamps in their original form and create a normalized UTC timeline separately.
- Hash retained evidence with SHA-256.
- Sanitize unrelated personal data and secrets.
- Never store passwords, private keys, Wazuh `client.keys`, API tokens or credential material.
- Do not present synthetic `wazuh-logtest` output as proof of live Agent ingestion or Active Response.
- Do not combine historical Basic P01 screenshots with fresh ADV-01 evidence as though they belonged to one run.

## 2. Suggested evidence layout

Create only after a real test run:

```text
evidence/
└── runs/
    └── ADV01-SSH-<UTC_TEST_ID>/
        ├── README.md
        ├── SHA256SUMS
        ├── metadata/
        │   ├── test-metadata.md
        │   └── host-time-baseline.md
        ├── fedora/
        │   └── git-and-topology.txt
        ├── kali/
        │   ├── route-baseline.txt
        │   └── ssh-client-results.txt
        ├── my-agent/
        │   ├── ssh-journal.jsonl
        │   ├── zeek-conn-extract.txt
        │   ├── suricata-eve-extract.jsonl
        │   ├── active-response-log.txt
        │   └── firewall-before-after.txt
        ├── my-server/
        │   ├── wazuh-alerts.jsonl
        │   └── agent-status.txt
        └── pcap/
            ├── ssh-flow.pcap
            └── pcap-analysis.txt
```

This is a proposed evidence layout, not a claim that any evidence file already exists.

## 3. Evidence acceptance

| Evidence | Required properties |
|---|---|
| Test metadata | Test ID, operator, host scope and UTC window |
| Host/time baseline | Hostname, address, UTC timestamp and time-sync state |
| Wazuh alerts | Agent ID 001, rule ID, timestamp, source and relevant original log |
| SSH journal | Relevant failed and successful authentication records |
| Zeek | Flow tuple, timing and Community ID if present |
| Suricata | Relevant EVE records, flow tuple and Community ID if present |
| PCAP | Correct source/destination filter and bounded test window |
| Active Response | `add` and `delete` linked to rule `100005` |
| Firewall | Actual DROP present and later absent |
| Recovery | New TCP/22 connection and fresh SSH login after automatic delete |
| Manifest | SHA-256 for every retained evidence file |

## 4. Evidence register table

| Test ID | Evidence item | Source host | SHA-256 | Status | Notes |
|---|---|---|---|---|---|
| NOT RUN | No ADV-01 evidence collected yet | — | — | NOT RUN | Populate after execution |

## 5. Historical Basic P01 references

Basic P01 has its own evidence register and historical response captures. Use them as implementation references only:

- [Basic P01 evidence register](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/01-ssh-brute-force/evidence/README.md)
- [Basic P01 test results](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/01-ssh-brute-force/reports/test-results.md)

The Basic evidence register specifically notes that retained per-rule `100005` screenshots do not independently show a complete `delete` and post-expiry recovery capture. ADV-01 must retain a fresh linked record for this lifecycle.
