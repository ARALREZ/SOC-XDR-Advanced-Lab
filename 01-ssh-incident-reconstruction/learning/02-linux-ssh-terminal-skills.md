# Learning 02 — Linux and SSH Terminal Skills

**Audience:** beginner to early-intermediate Linux / Blue Team learner  
**Related scenario:** ADV-01 — SSH Incident Reconstruction

This is a practice sheet. Learn what each command does and when to use it. Do not paste every command blindly into a production or shared system.

Commands are grouped by host. Commands marked **read-only** inspect state. Commands that create an account or capture traffic are clearly identified.

## 1. Fedora — repository and operator workstation

### Basic navigation

```bash
pwd
ls -lah
tree -a -I '.git'
cd ~/Projects/SOC-XDR-Advanced-Lab
```

You should know how to:

- identify your current directory;
- list hidden and normal files;
- read the repository tree;
- move to the repository root before using Git.

### Git safety checks — read-only

```bash
git status --short --branch
git remote -v
git diff --stat
git diff --check
git diff -- 00-lab-setup 01-ssh-incident-reconstruction
```

What they do:

| Command | Purpose |
|---|---|
| `git status --short --branch` | Shows branch and tracked/untracked changes |
| `git remote -v` | Shows repository remotes |
| `git diff --stat` | Summarizes unstaged changes |
| `git diff --check` | Finds whitespace errors |
| `git diff -- <path>` | Inspects changes in a selected path |

Do not use `git reset --hard`, broad `git clean`, or a global stash to make the working tree look clean. Do not stage or commit unrelated files.

### Hashing evidence

```bash
sha256sum path/to/evidence-file
sha256sum evidence/runs/TEST_ID/*
```

A SHA-256 hash helps detect whether a retained file changed after evidence collection. It does not prove that the original evidence is truthful; preserve source, timestamp and test ID as well.

## 2. Networking commands — Fedora and Kali

### Basic interface and route inspection

```bash
ip -br addr
ip route
ip route get 192.168.122.208
```

Understand:

- `ip -br addr`: short interface/address inventory;
- `ip route`: routing table;
- `ip route get <destination>`: route and source address the kernel would use.

On Kali, run:

```bash
ip -br addr
ip route get 192.168.122.208
```

The `src` value is the source address selected by Kali for that destination. Confirm the source IP later in the Agent logs; do not assume it from the local interface list alone.

### Basic reachability

```bash
ping -c 3 192.168.122.208
nc -vz -w 3 192.168.122.208 22
```

`ping` checks ICMP reachability. A failed ping does not necessarily mean SSH is unavailable.

`nc -vz` checks whether a TCP connection can be established to the selected port. It does not authenticate to SSH.

### Intermediate network inspection

```bash
ss -tn
ss -tn state established
ip neigh
```

- `ss -tn`: TCP sockets.
- `ss -tn state established`: established TCP sessions.
- `ip neigh`: neighbour/ARP cache.

Avoid assuming that the host you see in a route table is the same address the target will record after NAT or forwarding.

## 3. my-agent — SSH service and authentication logs

### Basic host and time checks — read-only

```bash
hostnamectl
date -u --iso-8601=seconds
timedatectl
timedatectl show -p NTPSynchronized -p Timezone -p NTP
```

You should be able to state the hostname, OS, current UTC time and whether time synchronization is enabled and synchronized.

### SSH service status — read-only

```bash
sudo systemctl is-active ssh
sudo systemctl status ssh --no-pager -l
sudo ss -lntp | grep ':22'
```

Ubuntu commonly exposes the service as `ssh`. If the service name differs, inspect available units rather than restarting anything.

### Read SSH authentication records from journald

```bash
sudo journalctl -t sshd --utc --since "30 minutes ago" --no-pager
sudo journalctl -u ssh --utc --since "30 minutes ago" --no-pager
```

Filter for relevant event text:

```bash
sudo journalctl -t sshd --utc --since "30 minutes ago" --no-pager \
  | grep -E 'Invalid user|Failed password|Failed publickey|Accepted password|Accepted publickey|session opened|session closed'
```

Use a narrow time range around the test ID. Keep the unfiltered source output separately when practical.

**Do not add `/var/log/auth.log` as another Wazuh input for this exercise.** Basic P01 already uses journald. A duplicate reader can create duplicate authentication events and distort correlation.

### Inspect effective SSH authentication policy — read-only

```bash
sudo sshd -T | grep -Ei '^(passwordauthentication|pubkeyauthentication|usepam|permitrootlogin) '
```

This reports effective values. Do not change SSH configuration as part of the normal ADV-01 run.

### Test account existence — read-only

```bash
getent passwd adv01-ssh-test
id adv01-ssh-test
```

No output from `getent` means the account name was not found. Do not assume the account is absent until you have checked the exact name selected for the run.

If the test plan approves creating the dedicated account, use the operator's approved account-creation procedure. Set its password interactively with `passwd`; never put the password in a command, script, environment variable or evidence file.

## 4. my-agent — Zeek and Suricata

### Check the documented log paths

```bash
sudo ls -lh /var/log/suricata/eve.json
sudo ls -lh /opt/zeek/spool/zeek/conn.log
sudo ls -lh /opt/zeek/logs/current/conn.log
```

A path may be absent or a symlink. Record the real active path instead of assuming both files are separate logs.

```bash
readlink -f /opt/zeek/spool/zeek/conn.log
```

### Check process and log freshness

```bash
pgrep -af 'zeek|suricata'
sudo tail -n 5 /var/log/suricata/eve.json
sudo tail -n 5 /opt/zeek/spool/zeek/conn.log
```

P06 documented Zeek as a standalone `/opt/zeek` deployment and did not establish a systemd Zeek unit. Do not assume `systemctl status zeek` is authoritative.

### Read Suricata EVE JSON with jq

```bash
sudo jq -c 'select(.event_type == "ssh" or .event_type == "flow") |
  {timestamp, event_type, src_ip, src_port, dest_ip, dest_port, proto, community_id, alert}' \
  /var/log/suricata/eve.json | tail -n 30
```

Check the actual EVE record fields before relying on optional values such as `community_id`.

### Read Zeek connection records

```bash
sudo tail -n 30 /opt/zeek/spool/zeek/conn.log
```

If `zeek-cut` is available, use it to select useful columns:

```bash
command -v zeek-cut || ls -l /opt/zeek/bin/zeek-cut
sudo /opt/zeek/bin/zeek-cut ts id.orig_h id.orig_p id.resp_h id.resp_p proto service duration conn_state community_id \
  < /opt/zeek/spool/zeek/conn.log | tail -n 30
```

If the log contains TSV headers or the path is different, inspect the header and adjust the command. Do not assume the current Zeek path without verifying it.

## 5. my-agent — bounded packet capture

First verify the actual interface:

```bash
ip -br link
ip -br addr
```

Basic P06 documented `enp1s0`. Use it only if the live check confirms that it is still the sensor interface.

Check whether tcpdump exists:

```bash
command -v tcpdump
sudo tcpdump -D
```

### Short filtered capture — operational command

Run this only after the interface and test source have been confirmed. It writes a PCAP and therefore changes the filesystem by creating an evidence file.

```bash
sudo tcpdump -ni enp1s0 -s 0 \
  -w /tmp/ADV01-SSH-TEST.pcap \
  'host 192.168.122.112 and tcp port 22'
```

Start the capture immediately before the controlled test. Stop it with `Ctrl+C` immediately after the successful-login attempt and response observation.

Read the capture:

```bash
sudo tcpdump -nn -r /tmp/ADV01-SSH-TEST.pcap
```

Hash it:

```bash
sha256sum /tmp/ADV01-SSH-TEST.pcap
```

PCAP contains encrypted SSH application data. Do not claim that it exposes the password or username.

## 6. my-server — Wazuh Manager

### Check central services — read-only

```bash
sudo systemctl is-active wazuh-manager wazuh-indexer wazuh-dashboard filebeat
```

A multi-unit command can return a non-zero status if any service is inactive. Inspect each service individually if the aggregate result is not clear.

### Check Agent 001

```bash
sudo /var/ossec/bin/agent_control -i 001
```

Confirm that the expected Agent is `my-agent` and its status is `Active`.

### Watch recent alerts

```bash
sudo tail -F /var/ossec/logs/alerts/alerts.json
```

Stop following with `Ctrl+C`. Do not leave an unrestricted tail running while copying all output into the repository.

### Filter the two primary rules with jq

```bash
sudo jq -c '
  select(
    ((.rule.id | tostring) == "100001" or (.rule.id | tostring) == "100005")
    and .agent.id == "001"
  )
  | {
      timestamp,
      agent: .agent.name,
      agent_id: .agent.id,
      rule_id: .rule.id,
      description: .rule.description,
      srcip: .data.srcip,
      user: (.data.dstuser // .data.srcuser),
      location,
      full_log
    }
' /var/ossec/logs/alerts/alerts.json
```

The field layout can vary by event. If a selected field is null, inspect one complete sanitized alert before changing the jq expression.

### Inspect Active Response records

```bash
sudo grep -E '100005|firewall-drop|192\\.168\\.122\\.112' \
  /var/ossec/logs/active-responses.log
```

Confirm the actual log path on the live Manager/Agent before using this command. Preserve the complete relevant record and its timestamp.

## 7. Kali — controlled SSH test

Before the authentication sequence, confirm the route and TCP/22 baseline:

```bash
ip -br addr
ip route get 192.168.122.208
nc -vz -w 3 192.168.122.208 22
```

Use the dedicated test username selected and created for the run.

For each authentication attempt, make one new SSH connection and allow only one password prompt:

```bash
ssh \
  -o PreferredAuthentications=password \
  -o PubkeyAuthentication=no \
  -o NumberOfPasswordPrompts=1 \
  -o ConnectTimeout=5 \
  adv01-ssh-test@192.168.122.208
```

For the primary test:

1. Run the command once and enter one intentionally incorrect password.
2. Repeat as a separate connection until there are exactly three failed attempts.
3. Make one successful connection with the test account's valid password.
4. Run only harmless read-only commands.

A successful one-shot remote command can be used after the test account is ready:

```bash
ssh \
  -o PreferredAuthentications=password \
  -o PubkeyAuthentication=no \
  -o NumberOfPasswordPrompts=1 \
  -o ConnectTimeout=5 \
  adv01-ssh-test@192.168.122.208 \
  'id; hostname; date -u --iso-8601=seconds'
```

Do not use `sshpass`, put a password into command arguments, or enable shell tracing around credentials.

Do not run the existing bulk brute-force script or Hydra for the primary ADV-01 sequence. The purpose is to reproduce the known three-failures-then-success path, not to trigger multiple response rules.

## 8. Verify block and recovery from Kali

After the `100005` Active Response `add` is confirmed, do not repeatedly retry SSH. Make one controlled new TCP/22 check and record the result:

```bash
nc -vz -w 3 192.168.122.208 22
```

The new connection should fail while the source IP is blocked. A timeout is possible with a DROP rule.

Do not manually remove the firewall rule. Wait for the configured 600-second timeout and the automatic `delete`.

After the Manager/Agent evidence shows `delete`, test again:

```bash
nc -vz -w 3 192.168.122.208 22
```

Then perform one new SSH login with the test account. Record the result.

## 9. Intermediate analysis skills

You should be able to:

- filter a JSONL file with `jq`;
- filter a journal time window with `journalctl --since` and `--until`;
- distinguish one TCP flow from several log messages;
- inspect the route and selected source IP with `ip route get`;
- read Zeek connection metadata;
- filter Suricata EVE by `event_type`;
- capture and inspect a bounded PCAP;
- compute and verify SHA-256 hashes;
- compare UTC timestamps from several systems;
- inspect an Active Response lifecycle without changing it;
- use `git diff` to review only your project changes.

## 10. Commands that are intentionally not part of this exercise

Do not run these as part of ADV-01:

- `hydra` or another bulk password-guessing tool;
- direct/manual calls to the `firewall-drop` script;
- `iptables -F`, `nft flush ruleset` or global firewall resets;
- broad Wazuh restarts to “see whether it fixes the issue”;
- edits to shared SSH authentication settings without backup and approval;
- `docker system prune`, `docker volume prune` or container/network deletion;
- `git reset --hard`, broad `git clean` or indiscriminate stash operations.

## 11. Learning checklist

- [ ] I can move around the repository and inspect its Git state.
- [ ] I can read interface addresses and routes.
- [ ] I can identify the source IP selected for Kali-to-Agent traffic.
- [ ] I can inspect system time and NTP synchronization.
- [ ] I can query SSH authentication events in journald.
- [ ] I can inspect the effective SSH authentication settings without changing them.
- [ ] I can read Zeek and Suricata logs.
- [ ] I can create a short, filtered PCAP and hash it.
- [ ] I can find rules `100001` and `100005` in `alerts.json`.
- [ ] I can inspect Active Response and firewall state without modifying it.
- [ ] I can verify the connection is blocked and later restored.
- [ ] I can review a scoped Git diff.
