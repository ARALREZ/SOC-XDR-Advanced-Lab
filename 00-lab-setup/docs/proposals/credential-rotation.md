# Change Proposal — Credential Rotation (Wazuh API credential and Agent 001 client key)

**Status:** `BLOCKED` pending explicit operator approval — **not executed**  
**Raised:** 2026-12-25 (`P00-AGENT001-20261225T130454Z`)  
**Owner:** Foundation Project 00 (Wazuh platform credentials) / lab VM administrator / operator approval

## 1. Root cause

A previous diagnostic output accidentally displayed a Wazuh API credential/key and
the Agent `001` client key in operator shell/transcript output. During this run a
local credential helper invocation also printed the shared lab SSH credential to the
operator transcript. The secret values are considered exposed and must not be reused
indefinitely. Values are intentionally not reproduced here or anywhere in
evidence/docs.

Scope of rotation proposed here:
1. Wazuh API credential/key.
2. Agent `001` authentication key.
3. Shared lab SSH credential used for `my-server`/`my-agent` administrative access
   (coordinate replacement with the operator workstation credential mechanism).

## 2. Evidence

- Task security-incident record and [../security-review-2026-12-25.md](../security-review-2026-12-25.md) finding S-01.
- Current run evidence confirms no secret values were written: `metadata/run-metadata.md`,
  `validation/secret-scan.txt`.
- Live Wazuh API binding/security: `my-server/wazuh-api-auth.txt`, `my-server/exposure.txt`.
- Agent `001` identity/connectivity: `my-server/agent-control-after.txt`, `my-agent/agent-after.txt`.

## 3. Minimal proposed change

Execute in an approved maintenance window, with Foundation ownership and rollback:

1. Invalidate/rotate the exposed Wazuh API credential for the API user via supported
   Wazuh API/security administration, updating the root-only credential store
   (including `/home/aralrez/wazuh-install-files.tar`-managed records if retained).
2. Rotate Agent `001` authentication key using the documented Wazuh Agent
   removal/re-enrollment flow for ID `001` (or supported key-change procedure),
   replacing the Agent `001` entry on Manager and `/var/ossec/etc/client.keys` on
   `my-agent` without printing or committing contents.
3. Update any approved API consumers (for example SSH-tunnel documentation/scripts)
   through a secret store, not Git.
4. Rotate the shared lab SSH credential on `my-server`/`my-agent` per approved
   administrator procedure and update the operator's protected credential store /
   local access mechanism; never place the new value in Git, scripts, command
   arguments, transcripts or evidence.
5. Leave API bound to `127.0.0.1:55000`; do not expose it to make rotation easier.

## 4. Service impact

- Wazuh API calls using old credentials fail after rotation until updated;
  authenticated integrations must pause briefly.
- Agent `001` will disconnect during re-enrollment and reconnect after new key
  distribution; event collection gap for the maintenance window. Manager, Indexer,
  Dashboard and other Agents should remain running (no Manager restart planned unless
  Foundation procedure requires it).
- Optional Tracecat/Temporal stack unaffected.

## 5. Backup

- Before editing: root-only timestamped backups (outside Git/evidence) of the exact
  files to be changed on `my-server` and `my-agent` (credential/key stores and Agent
  registry metadata), metadata-preserving copy; capture owner/mode/timestamp and
  record their SHA-256 in a separate protected host log, not in public evidence.
- Do not copy secret backup contents into `00-lab-setup/evidence/`.

## 6. SHA-256

- No hashes exist yet because no credential files have been changed or backed up in
  this task. At execution time, record SHA-256 of each backup file and each changed
  file in the protected host record; do not fabricate hashes now.

## 7. Rollback

- Stop and restore the backed-up credential/key files exactly; reload/restart only
  the affected service(s) per approved procedure; confirm Agent `001` reconnects with
  restored key and API authentication works with restored credential.
- If Agent does not reconnect, preserve logs, restore Manager Agent entry/backups and
  revert; do not repeatedly re-enroll or improvise.

## 8. Validation plan

- Old API credential fails; new credential succeeds via `127.0.0.1:55000` with HTTP
  200 read-only call; no secret/token in output or evidence.
- Agent `001` returns `Active`/`connected`, PID running, keepalive fresh; stale PID
  absent; Manager `agent_control -i 001` shows Wazuh `4.14.10`.
- Generate one harmless non-existent-user SSH test event and verify exactly one
  Manager alert and one Indexer hit; no duplicate ingestion.
- Authenticated administrative SSH to `my-server`/`my-agent` still works with the
  rotated operator credential; old exposed lab SSH credential no longer authenticates.
- Confirm API/Indexer remain unreachable from Fedora on 55000/9200/9300; no raw keys
  leaked to Git/evidence/shell (check local shell history/transcript exposure
  separately).
