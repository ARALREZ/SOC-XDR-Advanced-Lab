# Learning 04 — Linux Terminal Skills for SOC Lab Operations

**Level:** Beginner to intermediate  
**Primary system:** Physical Linux server used as the ADV-01 endpoint  
**Other terminals:** Kali VM, Wazuh Manager, Fedora workstation  
**Goal:** Learn a small set of commands well enough to inspect systems, investigate events, and preserve evidence safely

## 1. How to practice

Do not memorize hundreds of commands. Learn a small number of command patterns and understand:

- which host you are on;
- whether a command is read-only or changes the system;
- whether `sudo` is required;
- what a normal result looks like;
- how to preserve the output and interpret errors.

Start with read-only commands. Do not run configuration changes, package installation, firewall changes, or service restarts just to practice.

## 2. Beginner: navigation and files

| Command | What it does | Example |
|---|---|---|
| `pwd` | Shows current directory | `pwd` |
| `ls -lah` | Lists files, including hidden files and sizes | `ls -lah /var/log` |
| `cd` | Changes directory | `cd /var/log` |
| `tree` | Shows directory hierarchy (if installed) | `tree -L 2 /etc` |
| `cat` | Prints a small text file | `cat /etc/os-release` |
| `less` | Reads longer files interactively | `less /etc/ssh/sshd_config` |
| `head` | Shows the beginning of a file | `head -n 20 file.log` |
| `tail` | Shows the end of a file | `tail -n 50 file.log` |
| `tail -f` | Follows appended log lines | `sudo tail -f /var/log/example.log` |
| `stat` | Shows file metadata | `stat /etc/ssh/sshd_config` |
| `file` | Identifies file type | `file evidence.json` |

Useful navigation patterns:

```bash
pwd
ls -lah
cd /var/log
cd -
```

Use quotes for paths containing spaces:

```bash
cd "$HOME/Projects/Blue-Team-Toolkit/Password Strength Checker"
```

## 3. Beginner: search and count

| Command | Use | Example |
|---|---|---|
| `grep` | Search text | `grep -i 'failed' ssh.log` |
| `grep -n` | Include line numbers | `grep -n 'Accepted' ssh.log` |
| `grep -E` | Search with alternatives/patterns | `grep -E 'Failed|Accepted' ssh.log` |
| `find` | Find files by name/type | `find evidence -type f -name '*.json'` |
| `wc -l` | Count lines | `wc -l ssh.log` |
| `sort` | Sort lines | `sort sources.txt` |
| `uniq -c` | Count adjacent duplicate lines (usually sort first) | `sort sources.txt \| uniq -c` |

A common pipeline:

```bash
grep -i 'failed password' ssh.log | wc -l
```

Pipelines pass one command's output into another. Read the command from left to right and check what each stage changes.

## 4. Beginner: system and service inspection

| Command | Use | Example |
|---|---|---|
| `hostnamectl` | Host identity and OS information | `hostnamectl` |
| `uname -a` | Kernel and architecture | `uname -a` |
| `uptime` | Uptime and load averages | `uptime` |
| `free -h` | Memory usage | `free -h` |
| `df -hT` | Filesystem capacity and type | `df -hT` |
| `lsblk` | Block devices and mount points | `lsblk -f` |
| `systemctl status` | Service status and recent messages | `systemctl status ssh.service --no-pager` |
| `systemctl is-active` | Compact service state | `systemctl is-active wazuh-agent` |
| `ps` | Process listing | `ps aux` |
| `top` | Live process/resource view | `top` |

Do not use `systemctl restart`, `stop`, `disable`, or `mask` as an inspection command. Those change service state.

## 5. Beginner: journald and time

Display recent SSH logs:

```bash
sudo journalctl -u ssh.service -u sshd.service \
    --since '30 minutes ago' --utc --no-pager
```

Follow events live:

```bash
sudo journalctl -f -u ssh.service -u sshd.service
```

Inspect a bounded interval:

```bash
sudo journalctl -u ssh.service -u sshd.service \
    --since '2026-12-24 18:00:00 UTC' \
    --until '2026-12-24 18:30:00 UTC' \
    --utc --no-pager
```

Check time synchronization:

```bash
date --iso-8601=seconds
date -u --iso-8601=seconds
timedatectl status
```

Use actual dates and UTC for incident evidence. Replace the example date with the test's real interval.

## 6. Intermediate: networking

| Command | What to inspect | Example |
|---|---|---|
| `ip -br addr` | Interface addresses | `ip -br addr` |
| `ip -br link` | Interface state | `ip -br link` |
| `ip route` | Routing table | `ip route` |
| `ip route get` | Route selected for a destination | `ip route get 192.168.122.178` |
| `ss -lntup` | Listening TCP/UDP sockets and processes | `sudo ss -lntup` |
| `ss -tnp` | TCP connections | `sudo ss -tnp` |
| `nc -vz` | TCP reachability check | `nc -vz -w 3 192.168.122.178 1514` |
| `ping` | Basic ICMP reachability (may be filtered) | `ping -c 3 <HOST_IP>` |
| `ssh -v` | SSH client connection diagnostics | `ssh -v user@host` |

A failed `ping` does not prove that a TCP service is unreachable. Use a port-specific test where appropriate and interpret it alongside routes and firewall policy.

## 7. Intermediate: JSON and structured logs

Use `jq` to inspect JSON without destroying the original file.

Examples:

```bash
# Pretty-print one JSON document
jq . event.json

# Show selected top-level fields
jq '{timestamp, rule, agent}' event.json

# Read newline-delimited JSON (JSONL)
jq -c '{timestamp, rule_id: .rule.id, agent: .agent.name}' alerts.json
```

Before writing a complex filter, inspect one real event:

```bash
head -n 1 alerts.json | jq 'keys'
head -n 1 alerts.json | jq .
```

Do not assume that every Wazuh decoder uses identical JSON paths. Verify field names from the actual event.

## 8. Intermediate: shell variables and safer scripts

Variables prevent repeating long paths and make commands easier to review:

```bash
LOG='/var/ossec/logs/alerts/alerts.json'
TEST_ID='ADV01-PHYSICAL-SSH-TEST'

printf 'Test: %s\n' "$TEST_ID"
sudo test -r "$LOG" && echo 'Alert file is readable'
```

Quote variables, especially paths:

```bash
cp -- "$SOURCE_FILE" "$DESTINATION_FILE"
```

For scripts that should stop on command errors and unset variables, a common starting point is:

```bash
set -Eeuo pipefail
```

Understand what each option does before using it. `-e` can stop a script on a non-zero status; commands intentionally allowed to fail need explicit handling such as `command || true` where appropriate.

Use a dry-run option when a tool provides one. Review destructive commands before pressing Enter.

## 9. Intermediate: evidence integrity

Create a directory for one run and preserve original command output:

```bash
RUN_ID='ADV01-PHYSICAL-SSH-YYYYMMDDTHHMMSSZ'
mkdir -p "$HOME/adv01-evidence/$RUN_ID"
```

Record command output with `tee` when appropriate:

```bash
sudo journalctl -u ssh.service -u sshd.service \
    --since '30 minutes ago' --utc --no-pager \
    | tee "$HOME/adv01-evidence/$RUN_ID/target-ssh-journal.txt"
```

Calculate and verify checksums:

```bash
cd "$HOME/adv01-evidence/$RUN_ID"
sha256sum ./*.txt ./*.json 2>/dev/null > SHA256SUMS.txt
sha256sum -c SHA256SUMS.txt
```

The example assumes evidence files with those extensions exist. Review the manifest and confirm that every intended file is included. Do not modify the original files after hashing; if an edited analysis copy is needed, keep it separate.

## 10. Intermediate: firewall inspection only

First identify the firewall backend and active policy:

```bash
sudo nft list ruleset
sudo iptables -S
sudo ufw status verbose
```

These are inspection commands. Their output may differ depending on the distribution and firewall implementation. Do not assume that `iptables` output fully represents an nftables ruleset or vice versa.

Do not practice with:

- `iptables -F`;
- `nft flush ruleset`;
- disabling the firewall;
- replacing the default policy;
- deleting a Wazuh Active Response rule manually during a normal validation.

Use a disposable VM for learning firewall changes. On a remotely managed physical host, an incorrect firewall change can remove your management access.

## 11. Commands grouped by terminal

### Physical server — target

```bash
hostnamectl
ip -br addr
ip route
systemctl is-active ssh.service 2>/dev/null || true
systemctl is-active sshd.service 2>/dev/null || true
systemctl is-active wazuh-agent 2>/dev/null || true
sudo journalctl -u ssh.service -u sshd.service --since '30 minutes ago' --utc --no-pager
sudo ss -lntup
```

### Kali VM — controlled test source

```bash
hostnamectl
ip -br addr
ip route
nc -vz -w 3 <PHYSICAL_SERVER_IP> 22
ssh -v <TEST_USER>@<PHYSICAL_SERVER_IP>
```

Use the bounded manual sequence in the ADV-01 workflow. Do not automate repeated login attempts.

### Wazuh Manager — central analysis

```bash
hostnamectl
systemctl is-active wazuh-manager
sudo tail -n 50 /var/ossec/logs/ossec.log
sudo tail -n 20 /var/ossec/logs/alerts/alerts.json
```

The exact file locations and service name must be verified on the live Manager. Do not restart the Manager merely to inspect it.

### Fedora workstation — Git and documentation

```bash
cd ~/Projects/SOC-XDR-Advanced-Lab
git status -sb
git log -5 --oneline --decorate
git diff --check
```

When working on the default `main` branch after it has been synchronized:

```bash
git add <specific-files>
git diff --cached --check
git diff --cached --stat
git commit -m "docs(adv01): describe physical SSH incident workflow"
git push origin main
```

Stage specific files. Do not use `git add .` when unrelated or independent work may exist in the repository.

## 12. Memorize versus understand

### Memorize

- `pwd`, `ls -lah`, `cd`;
- `grep`, `less`, `tail -f`, `find`;
- `systemctl status`, `systemctl is-active`;
- `journalctl --since ... --utc`;
- `ip -br addr`, `ip route`, `ss -lntup`;
- `jq`, `sha256sum`, `git status`, `git diff --check`.

### Understand, do not blindly memorize

- firewall rules and chain semantics;
- routing, NAT, bridges, and packet visibility;
- Wazuh decoder/rule matching and field names;
- Active Response add/delete lifecycle;
- shell error handling and pipelines;
- systemd unit differences between distributions;
- how timestamps, host identity, and source IPs affect correlation.

## 13. Practice plan

| Stage | Task | Proof of skill |
|---|---|---|
| Beginner 1 | Identify host, OS, IP, and current time | Save a short inventory file |
| Beginner 2 | Inspect SSH service and journal | Find one failed and one accepted event |
| Beginner 3 | Search and count relevant log lines | Explain each pipeline stage |
| Intermediate 1 | Test route and TCP/22 reachability | Explain the difference between route and service availability |
| Intermediate 2 | Inspect one Wazuh alert with `jq` | Identify agent, rule, timestamp, and source fields |
| Intermediate 3 | Correlate target journal and Manager alert | Produce a UTC timeline |
| Intermediate 4 | Verify evidence checksums | `sha256sum -c` passes |
| Intermediate 5 | Review Active Response evidence | Prove add, DROP, delete, removal, and recovery separately |

Do not advance to Active Response practice until the detection-only workflow and independent recovery method are proven.
