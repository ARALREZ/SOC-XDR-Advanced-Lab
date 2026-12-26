# Operator Console Extracts — P00 Zeek Autostart

**Run:** `P00-ZEEK-AUTOSTART-20261226T182339Z`  
**Provenance:** Curated excerpts transcribed from the operator-provided terminal output in this conversation. These are not raw files exported from the hosts. Local time is CET (`UTC+01:00`).

## 1. Wazuh Agent restart on `my-agent`

Command executed: restart `wazuh-agent.service`, inspect systemd dependencies, service state, ZeekControl process, logcollector and Agent connection.

```text
========== 3. SYSTEMD DEPENDENCIES ==========
Wants=network-online.target zeek.service
After=basic.target network-online.target network.target systemd-journald.socket system.slice sysinit.target zeek.service
PartOf=wazuh-agent.service
Before=shutdown.target wazuh-agent.service

========== 4. SERVICE STATES ==========
Result=success
ExecMainStatus=0
ActiveState=active
SubState=exited
active

========== 5. ZEEKCONTROL ==========
Name         Type       Host          Status    Pid    Started
zeek         standalone localhost     running   12241  26 Dec 19:23:43

========== 6. REAL PROCESS ==========
PID    PPID USER  STAT CMD
12241  12235 root  Sl  /opt/zeek/bin/zeek -i enp1s0 ... zeekctl/standalone zeekc

========== 7. LOGCOLLECTOR ==========
PID    PPID USER  STAT CMD
12353  1    root  Sl  /var/ossec/bin/wazuh-logcollector

========== 8. WAIT FOR MANAGER CONNECTION ==========
AGENT_CONNECTION=connected
```

Relevant systemd journal sequence:

```text
2026-12-26T19:23:39+01:00 Stopping wazuh-agent.service
2026-12-26T19:23:40+01:00 Stopped wazuh-agent.service
2026-12-26T19:23:40+01:00 Stopping zeek.service
2026-12-26T19:23:42+01:00 stopping zeek ...
2026-12-26T19:23:42+01:00 Stopped zeek.service
2026-12-26T19:23:42+01:00 Starting zeek.service
2026-12-26T19:23:44+01:00 zeekctl: checking configurations ...
2026-12-26T19:23:44+01:00 zeekctl: installing ...
2026-12-26T19:23:44+01:00 zeekctl: starting zeek ...
2026-12-26T19:23:44+01:00 Finished zeek.service
2026-12-26T19:23:45+01:00 Starting wazuh-agent.service
2026-12-26T19:23:49+01:00 Started wazuh-agent.service
```

Agent state excerpt:

```text
status='connected'
msg_buffer='0'
```

The first immediate `logs/current` check returned `NO DATA YET` for `conn.log`, `dns.log` and `ssh.log` while Zeek was deploying. The later post-boot check confirmed the files existed; the early transient is retained for chronology.

## 2. Fedora guest reboot request

```text
========== VM STATE ==========
running

========== GRACEFUL VM REBOOT ==========
Domain 'ubuntu-desktop' is being rebooted

========== REBOOT REQUESTED ==========
```

## 3. Post-boot verification on `my-agent`

Reported guest boot time:

```text
2026-12-26 19:24:18
```

Service enablement and status:

```text
========== ZEEK ENABLEMENT ==========
enabled

========== ZEEK SYSTEMD ==========
Result=success
ExecMainStatus=0
ActiveState=active
SubState=exited

========== AGENT SYSTEMD ==========
active

========== ZEEKCONTROL ==========
Name         Type       Host          Status    Pid    Started
zeek         standalone localhost     running   1404   26 Dec 19:24:28
```

Actual process:

```text
PID    PPID USER  STAT CMD
1404   1398 root  Sl   /opt/zeek/bin/zeek -i enp1s0 ... zeekctl/standalone zeekc
```

Systemd critical chain:

```text
wazuh-agent.service +4.934s
└─zeek.service @4.226s +3.802s
  └─network-online.target @4.199s
```

Relevant boot journal:

```text
2026-12-26T19:24:27+01:00 Starting zeek.service
2026-12-26T19:24:30+01:00 Finished zeek.service
2026-12-26T19:24:31+01:00 Starting wazuh-agent.service
2026-12-26T19:24:35+01:00 Started wazuh-agent.service
```

Log files after boot:

```text
-rw-r--r-- 1 root zeek 9.3K Dec 26 19:27 /opt/zeek/logs/current/conn.log
-rw-r--r-- 1 root zeek  17K Dec 26 19:26 /opt/zeek/logs/current/dns.log
-rw-r--r-- 1 root zeek  507 Dec 26 19:24 /opt/zeek/logs/current/ssh.log
```

Wazuh Agent localfile paths shown in `/var/ossec/etc/ossec.conf`:

```text
/opt/zeek/logs/current/conn.log
/opt/zeek/logs/current/http.log
/opt/zeek/logs/current/dns.log
/opt/zeek/logs/current/ssh.log
/opt/zeek/logs/current/ssl.log
```

Agent connection state:

```text
status='connected'
msg_buffer='0'
```

## 4. Evidence interpretation

The systemd chain and journal establish start ordering; `zeekctl status` plus the real process PID establish that the sensor process was running; the three listed files establish post-boot log-file presence; Agent state establishes reconnection and an empty buffer. This evidence does not establish a new post-boot SSH event, a successful capture of the earlier test DNS query, or the root cause of the original Zeek crash.
