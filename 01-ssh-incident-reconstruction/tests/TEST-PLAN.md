# ADV-01 — Test Plan

**Status:** NOT RUN  
**Primary trigger:** Basic P01 rule `100005`  
**Expected Active Response timeout:** 600 seconds

## 1. Test cases

| Test ID | Case | Expected | Status |
|---|---|---|---|
| ADV01-T00 | Read-only readiness | Hosts, time, routes, Agent and sensors identified | NOT RUN |
| ADV01-T01 | Normal baseline SSH | One normal connection; no unjustified block | NOT RUN |
| ADV01-T02 | Three failed password attempts | Rule `100001` observed for the same source/user | NOT RUN |
| ADV01-T03 | Successful login after failures | Rule `100005` observed for Agent 001 | NOT RUN |
| ADV01-T04 | Network correlation | Zeek/Suricata/PCAP records correlated where fields are available | NOT RUN |
| ADV01-T05 | Active Response add | Rule `100005` response executes on Agent 001 | NOT RUN |
| ADV01-T06 | Actual firewall enforcement | Relevant source-IP DROP is present; new TCP/22 connection from Kali is blocked | NOT RUN |
| ADV01-T07 | Automatic delete | Existing 600-second timeout expires and `delete` is observed | NOT RUN |
| ADV01-T08 | Recovery | Firewall entry is removed; TCP/22 and a fresh SSH login work | NOT RUN |
| ADV01-T09 | Evidence integrity | Register and SHA-256 manifest are complete | NOT RUN |

## 2. Negative and boundary checks

These checks are not permission to change configuration.

| Case | Expected interpretation |
|---|---|
| One failed SSH authentication | No claim of brute force; retain as baseline event |
| Two failed attempts | Below the documented `100001` threshold |
| Three failures followed by success from the same source/user | Primary `100001` + `100005` path |
| Different source IP | Must not be attributed to the Kali test |
| Different username | Must not be attributed to the same-user `100005` correlation |
| Trusted source `192.168.122.1` | Interpret using Basic P01 trusted-source handling; do not use it as the attacker |
| Rule `100002` appears unexpectedly | Stop; primary sequence is no longer isolated |
| Agent loses Manager connection | Stop; preserve evidence and recover connectivity |
| Existing firewall DROP before test | Stop; do not stack another test on top of it |

## 3. Rules deliberately not tested in the primary run

- `100002` brute force — already validated in Basic P01; do not reach it by adding extra failures.
- `100004` password spraying — separate pattern and already validated in Basic P01.
- `100003` public-key failure — optional standalone observation only; it is not required for this incident reconstruction.
- P06 `100069` — synthetic validation exists, but live Wazuh correlation is still documented as pending.

## 4. Stop / abort conditions

Stop the test if:

- the observed Kali source IP is not the expected lab address;
- the destination is not `my-agent`;
- the Agent is not Active;
- the time baseline is not suitable for correlation;
- Zeek/Suricata are not producing current records and the missing sensor is required for the planned claim;
- the test account has unexpected privileges;
- password authentication is disabled and would require an unapproved SSH configuration change;
- `100002` fires unexpectedly;
- an unrelated host or trusted administrator source is blocked;
- the recovery path is not available.

Do not edit Wazuh rules or globally flush the firewall to recover.

## 5. Result format

For each test, record:

- Test ID and UTC start/end.
- Host and source/destination addresses.
- Exact action performed.
- Expected result.
- Actual result.
- PASS / FAIL / BLOCKED / NOT RUN.
- Evidence filenames and SHA-256.
- Any limitation or unexpected event.
