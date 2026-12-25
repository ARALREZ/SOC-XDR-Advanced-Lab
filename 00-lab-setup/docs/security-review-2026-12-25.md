# Security Review Findings — 2026-12-25 Run

**Run:** `P00-AGENT001-20261225T130454Z`  
**Scope:** Project 00 infrastructure checks and handling of previously exposed
credentials. No values of secrets are reproduced in this document.

## Findings

### S-01 — Previous credential exposure (open; rotation requires approval)

- **Finding:** A prior diagnostic output/transcript displayed a Wazuh API
  credential/key and the Agent `001` client key. In addition, a local credential
  helper invoked on the operator workstation during this run printed the shared lab
  SSH credential to the operator transcript (it was not written into the repository
  or evidence). All three credentials must be treated as exposed to the operator
  session/host storage and the transcript.
- **Current run controls:** No credential value was printed, copied into evidence,
  placed in command arguments, or written to Git. Wazuh API authentication for the
  read-only check read credentials from the root-only installer archive into process
  memory; the returned token was discarded and not logged. Raw `ossec.conf`,
  `client.keys`, `.env` values and container env secrets were not read into evidence.
- **Risk:** Anyone with access to the prior transcript/shell output could reuse the
  exposed API credential or impersonate Agent `001` toward the Manager if the lab
  network is reachable.
- **Status:** Open. **No rotation performed** (not authorized by this task).
- **Proposal:** [proposals/credential-rotation.md](proposals/credential-rotation.md).

### S-02 — Host firewalls inactive on both lab VMs

- `my-server`: `ufw status` inactive, `firewalld` inactive; nftables reports 136 lines
  from Docker/libvirt tables. Services listening on `0.0.0.0`: SSH 22, Wazuh
  Dashboard 443, Tracecat/Caddy 8080, Wazuh remoted 1514, authd 1515. Wazuh API
  55000 and Indexer 9200/9300 are loopback-only and unreachable from Fedora.
- `my-agent`: `ufw status` inactive, firewalld inactive, nft 0 lines; SSH 22 only
  among selected ports.
- **Risk:** No host firewall defense-in-depth; exposure relies on isolated libvirt NAT
  and service binding. Keep lab isolated; do not expose to public/untrusted networks.
  No firewall change was made (requires separate proposal/approval).

### S-03 — Tracecat UI/API over plain HTTP on lab port 8080

- Caddy publishes `0.0.0.0:8080->8080/tcp`; `/` and `/api/health` return HTTP 200,
  `/mcp` returns 502. Wazuh Dashboard uses HTTPS on 443.
- **Risk:** Credentials/session traffic to Tracecat on 8080 are unencrypted on the
  lab subnet. Acceptable only in the isolated lab; TLS/reverse-proxy review needed
  before any broader network exposure. No change made.

### S-04 — Optional component failure/load (MCP stopped, LiteLLM high CPU)

- MCP fails at startup with `Issuer URL must be HTTPS` because its public API URL is
  HTTP; it was kept stopped and not weakened. `/mcp` returns 502.
- LiteLLM container is running/healthy but consumed 51.34%, 100.84% and 99.85% CPU
  across three 2-second samples (~570–617 MiB RAM) on a 4-vCPU host.
- **Risk:** Resource starvation for other lab components if optional stack is kept;
  MCP function unavailable. No changes/restarts performed; proposals prepared.

### S-05 — Evidence/backup gap for stale PID file

- The stale `wazuh-agentd-1266.pid` was removed automatically by `wazuh-control` at
  boot before this run; no pre-deletion backup/SHA-256 exists. The evidence gap is
  documented rather than fabricated. Operational recovery succeeded; future stale-PID
  events should be backed up before deletion under approved procedure.

### S-06 — Fedora RTC configured for local time

- `timedatectl` warns the hardware clock reads local time (`Europe/Warsaw`), although
  the system clock is NTP-synchronized and UTC is correct now. Risk of timezone/DST
  confusion if NTP fails. Not changed in this run.

### S-07 — Untracked credential-adjacent local helper (operator workstation)

- Local shell helpers under `/tmp/opencode/` reference credential retrieval and must
  not be copied into the repository or evidence. They are outside Git scope and were
  not added to the repo. Do not commit them.

## Positive controls verified

- Wazuh API bound to `127.0.0.1:55000`; unauthenticated local request HTTP 401;
  remote TCP/55000 unreachable from Fedora.
- Agent/Manager event pipeline produces one alert and one Indexer hit, no duplicate.
- Sanitized evidence contains no secret values; `SHA256SUMS` verified.
- No host/firewall/Compose/credential changes made without authorization.
