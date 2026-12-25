# Run Metadata — P00-AGENT001-20261225T130454Z

**Run ID:** `P00-AGENT001-20261225T130454Z`  
**Run window:** 2026-12-25T13:04:54Z through approximately 2026-12-25T13:25Z (UTC)  
**Operator host:** Fedora workstation (`fedora`), isolated lab management host  
**Repositories inspected:** `~/Projects/SOC-XDR-Advanced-Lab` (Advanced) and `~/Projects/Wazuh-SOC-Lab` (Foundation, strictly read-only)

## Repository baseline at run start

- Advanced repository branch `main`, HEAD `f9fed0a731c3f9937b9fe5a2057b7763db9985cd`.
  Pre-existing modifications/untracked files were preserved; no stage, commit, push,
  branch switch, stash, reset or clean was performed.
- Foundation repository branch `main`, HEAD `43e1fee43d5494fb1adc4d87a4643b7d68bb704a`.
  Considered read-only for this run; no write, stage, commit or branch operation was
  performed against it.
- Permitted documentation/evidence scope: `00-lab-setup/` only.
- Pre-existing changes outside `00-lab-setup/` (notably under
  `01-ssh-incident-reconstruction/` and the Foundation
  `06-network-security-monitoring/` working tree) were left untouched.

## Authorization and actual host changes

This run was authorized to perform only the minimal Wazuh Agent `001` stale-PID
recovery and otherwise run read-only verification. On pre-change verification,
Agent `001` was **already recovered**: `wazuh-agentd` was running as PID `1276`,
stale PID file `wazuh-agentd-1266.pid` was absent, PID `1266` was no longer running,
and the Agent was connected to `192.168.122.178:1514/TCP`.

Per the task instruction to reassess when current state differs, the repair steps
(backup, deletion, restart) were **not** re-applied. No host configuration, service,
container, firewall, Caddy, Wazuh rule, API binding, database, credential or package
was changed by this run. All operational checks were read-only.

A single harmless failed SSH login for non-existent user
`p00-001-evt-20261225T130637Z` was sent from Fedora (`192.168.122.1`) to
`my-agent:22` to exercise the already-configured journald collection path. No new
logging input, rule, Active Response or configuration was added.

## Access and secret handling

- VM access used the existing lab administrator credential supplied through an
  environment variable (`sshpass -e`) and remote `sudo -S`; the credential was not
  printed, stored in command arguments, or written into evidence.
- For the authenticated Wazuh API check, the credential was read from the root-only
  installer archive `/home/aralrez/wazuh-install-files.tar` into process memory; the
  returned bearer token was scrubbed and neither secret nor token was written to
  evidence. Only sanitized HTTP status and selected response fields were saved.
- Raw `/var/ossec/etc/ossec.conf`, `/var/ossec/etc/client.keys`, `.env` values,
  container environment variables, private keys and credential archives were not
  printed or copied into evidence.
- Evidence files were sanitized for credential patterns; MAC addresses in the Fedora
  domain-interface capture were omitted from the evidence copy.

## Evidence structure and limitations

- Evidence directory: `00-lab-setup/evidence/runs/P00-AGENT001-20261225T130454Z/`.
- Historical evidence under `evidence/P00-20261225T114436Z/` was left unchanged and is
  referenced only as prior-run context.
- No pre-deletion backup or SHA-256 of the auto-removed stale PID file exists because
  `wazuh-control` removed the file during the VM boot before this session began; this
  gap is documented rather than fabricated.
- Kali `192.168.122.112` was reachable (ping and TCP/22) from Fedora, but the read-only
  SSH inventory attempt was denied; its internal OS/interface/route/time state remains
  `UNVERIFIED`.
- No bounded packet capture was taken; packet-visibility acceptance remains `NOT RUN`.
- Integrity manifest: `SHA256SUMS` at the evidence root; verification performed with
  `sha256sum -c SHA256SUMS`.

## Key result summary

- Agent `001`/`my-agent` is connected and Active (PIDs/services verified live).
- Real endpoint-to-Manager event delivery passed: one endpoint journald event, one
  Manager alert in `alerts.json` (rule `5710`, alert ID `1798203999.1780893`) and one
  matching Indexer hit (no duplicate).
- Wazuh Manager/Indexer/Dashboard/Filebeat/API, feed output and package pin state are
  verified live; API remains bound to `127.0.0.1:55000`.
- Optional Tracecat/Temporal stack is running with core health passing; LiteLLM CPU
  is persistently high; MCP is stopped/failed (`Issuer URL must be HTTPS`); five
  Tracecat worker/executor containers have no healthcheck.
- Zeek `9.0.2` on `my-agent` remains crashed with stale logs (Foundation P06-owned;
  not restarted).
- Host firewalls are inactive on `my-server` (UFW/firewalld inactive, Docker nft
  rules present); `my-agent` reports UFW inactive and 0 nft lines. Exposure is bounded
  to the isolated lab network but should be reviewed before any broader use.
- Previous credential exposure (Wazuh API key and Agent `001` client key in prior
  diagnostic output) is recorded as a security finding; a separate rotation proposal
  is prepared without rotating credentials.
- Project 00 remains **IN PROGRESS — NOT ACCEPTED**; acceptance criteria with
  unresolved items are listed in `validation/acceptance-results.md`.
