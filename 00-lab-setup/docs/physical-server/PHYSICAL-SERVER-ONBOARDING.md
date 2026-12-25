# Physical Server Onboarding and Readiness

**Scope:** Shared lab infrastructure (Project 00)  
**Status:** Preparation checklist — not evidence that the host is configured  
**Applies to:** The newly built physical server intended to act as an incident target

## 1. Purpose and placement

The physical server is a shared lab asset. Its identity, hardware, operating system, network placement, management path, recovery method, and Wazuh connectivity belong in **Project 00 — Lab Setup** after they have been measured and verified.

The SSH incident workflow, test sequence, detection analysis, and incident evidence belong in **Project 01 — SSH Incident Reconstruction**.

This document is an onboarding checklist. It does not install software, change a firewall, enroll a Wazuh agent, enable SSH password authentication, or modify routing.

## 2. Intended role

Proposed role, subject to readiness checks:

- **Physical server:** monitored Linux endpoint and primary target for controlled SSH incidents.
- **Existing Wazuh Manager:** central analysis and alerting. The documented lab address is `192.168.122.178`; verify that it is still current and reachable before using it.
- **Kali VM:** controlled test source. Its documented address is `192.168.122.112`; verify the live address before each test.
- **Fedora workstation:** operator workstation and management system, not automatically an attack target.
- **Existing VMs:** retain them for disposable, high-risk, or snapshot-dependent testing.

Do not move the Wazuh Manager, Indexer, Dashboard or other existing lab services as part of this onboarding unless a separately reviewed migration plan exists. Optional Tracecat/Temporal containers observed on `my-server` on 2026-12-25 are independent and must not be treated as mandatory Wazuh dependencies.

## 3. Safety requirements

Before connecting the server to the lab:

1. Record the physical console or out-of-band recovery method. Do not rely solely on SSH for recovery.
2. Record the current administrator account and confirm that the operator can log in locally.
3. Record the current network configuration and firewall state before making changes.
4. Keep a second management path available during firewall or Active Response testing.
5. Do not expose SSH, Wazuh ports, or dashboards to the public Internet.
6. Do not flush firewall rules, disable the firewall, or replace the host's network configuration to make a test work.
7. Do not run broad brute-force scripts. Use the bounded manual sequence documented in Project 01.
8. Do not install Suricata, Zeek, Docker, or other services merely because they appear in an older checklist. First establish a requirement and a host resource/network plan.
9. Do not install an additional Wazuh Manager on the physical server. The intended design reuses the existing Manager.
10. Do not run `docker system prune`, `docker volume prune`, or similar broad cleanup commands on the existing Manager host.

## 4. Read-only host inventory

Run this section on the **physical server's local terminal or an existing administrative SSH session**. It is intended for Linux. It reads state and does not alter configuration.

```bash
set -u

printf '\n========== HOST IDENTITY ==========\n'
hostnamectl

printf '\n========== OPERATING SYSTEM ==========\n'
cat /etc/os-release
uname -a

printf '\n========== CPU ==========\n'
lscpu

printf '\n========== MEMORY ==========\n'
free -h

printf '\n========== STORAGE ==========\n'
lsblk -e7 -o NAME,SIZE,TYPE,FSTYPE,MOUNTPOINTS,MODEL

df -hT

printf '\n========== NETWORK INTERFACES ==========\n'
ip -br link
ip -br addr

printf '\n========== ROUTING ==========\n'
ip route

printf '\n========== LISTENING SOCKETS ==========\n'
sudo ss -lntup

printf '\n========== SSH SERVICE ==========\n'
systemctl is-active ssh.service 2>/dev/null || true
systemctl is-active sshd.service 2>/dev/null || true

printf '\n========== FIREWALL STATUS (READ ONLY) ==========\n'
sudo ufw status verbose 2>/dev/null || true
sudo nft list ruleset 2>/dev/null || true
sudo iptables -S 2>/dev/null || true

printf '\n========== WAZUH AGENT STATUS ==========\n'
systemctl is-active wazuh-agent 2>/dev/null || true
```

If a command is unavailable, record that fact. Do not install packages during the inventory step. Do not publish passwords, private keys, tokens, or other secrets in the evidence.

## 5. Record the network facts

Complete this table from observed output. Do not infer values from the VM network or from an old screenshot.

| Field | Verified value |
|---|---|
| Physical hostname | `TBD` |
| Manufacturer / model | `TBD` |
| Operating system and version | `TBD` |
| CPU / RAM / storage | `TBD` |
| Primary interface name | `TBD` |
| Physical server IP / prefix | `TBD` |
| Default gateway | `TBD` |
| DNS resolver(s) | `TBD` |
| Management access path | `TBD` |
| Local-console / recovery path | `TBD` |
| Host firewall backend and current policy | `TBD` |
| SSH service name and state | `TBD` |
| Wazuh Agent version and state | `TBD` |
| Date and time of inventory | `TBD` |

Do not put public IPs, serial numbers, MAC addresses, or other identifying hardware details into a public report unless they are necessary. Keep sensitive operational inventory private where appropriate.

## 6. Network readiness for Wazuh

The current documented Manager endpoint is `192.168.122.178`. It may be a VM-side address that is not directly reachable from the physical server's network. First inspect the route on the physical server:

```bash
ip route get 192.168.122.178
```

Only after confirming the destination is the intended Manager, test the required TCP paths from the physical server:

```bash
nc -vz -w 3 192.168.122.178 1514
nc -vz -w 3 192.168.122.178 1515
```

Interpretation:

- TCP/1514 is used for Wazuh Agent communication.
- TCP/1515 is commonly used for agent enrollment. It is not necessarily needed for every later reconnect.
- A failed test is a connectivity finding, not permission to open a firewall or expose a service.
- If the Manager is behind libvirt/NAT or on a different subnet, document the routing boundary and choose a deliberate private management path. Do not add a route or change bridge/NAT settings until the current topology is understood.

If `nc` is not installed, record that fact; do not install it as part of the read-only inventory.

## 7. Wazuh onboarding decision gate

Do not enroll the physical server until all of these are true:

- [ ] The OS and supported architecture are known.
- [ ] The host has a stable hostname and a documented management IP or reservation.
- [ ] The host can reach the intended Manager on the required port(s).
- [ ] The Manager can return traffic to the physical server.
- [ ] The operator has console or out-of-band recovery.
- [ ] The current firewall policy is recorded and understood.
- [ ] The Wazuh Manager version and agent package compatibility are checked.
- [ ] The agent identity/name is agreed and will not collide with an existing agent.
- [ ] A backup/recovery plan exists for any configuration file that will be changed.

The existing lab documents Wazuh `4.14.10-1` on the Manager and current monitored endpoint. Verify the live Manager version before selecting an agent package. Do not assume the previous inventory is still accurate.

### Agent configuration principles

- Reuse the existing Wazuh Manager; do not create a second Manager.
- Enroll the physical host as a distinct agent with a unique, descriptive name.
- Do not add `/var/log/auth.log` blindly. The current lab has used journald for SSH events and intentionally avoided duplicate SSH ingestion.
- First confirm that the installed SSH service writes authentication events to journald and that the Wazuh agent can collect the intended source.
- Do not deploy new rules or Active Response mappings as part of basic agent enrollment.

## 8. Active Response safety gate

The current Basic Lab Project 01 documents `firewall-drop` for selected rules, including rule `100005`, with a 600-second timeout and local execution. This does **not** prove that the new physical server is already covered by the same effective configuration.

Before any Active Response test on the physical server, verify on the Manager:

- the exact `<active-response>` block and its command;
- the rule IDs to which the response is attached;
- `location` and timeout;
- the command/script version and required firewall backend;
- whether the response is distributed to the new agent;
- how `add` and `delete` are logged.

On the physical server, verify the actual firewall backend and current ruleset. Confirm console recovery and an independent management route. A test must prove the whole lifecycle: alert, Active Response `add`, real DROP, a new connection blocked, automatic `delete`, removal of the temporary block, and a fresh connection restored.

Do not manually remove or alter the Active Response rule during the test unless executing a documented emergency rollback. Do not claim that an already-established SSH session is terminated merely because new connections are blocked.

## 9. Sensor placement

The existing Basic Lab Project 06 documents Suricata and Zeek on the existing monitored endpoint. Do not assume that those sensors can see traffic to or from the new physical server.

For the first ADV-01 iteration, the minimum telemetry is:

- SSH authentication events on the physical server;
- Wazuh Agent delivery;
- Wazuh alerts on the existing Manager;
- network connection evidence from the Kali source and physical target.

Add endpoint packet capture or a network sensor only when the interface and capture point are verified. Traffic between two other devices may not be visible on a normal switched network without an appropriate mirror/tap or a sensor on an endpoint. Do not enable promiscuous mode or change switch configuration without a specific design.

## 10. Evidence and documentation rules

Store verified inventory facts in Project 00. Store scenario-specific evidence in Project 01.

For each evidence item record:

- timestamp and timezone (prefer UTC for cross-host correlation);
- host and interface;
- command or collection method;
- relevant source/destination IP and port;
- result and interpretation;
- SHA-256 hash for exported evidence files.

Redact secrets. Preserve original evidence; work on copies for filtering or analysis.

## 11. Completion criteria for Project 00 onboarding

The physical server is **onboarded** only when:

- [ ] hardware and OS inventory is captured;
- [ ] network and management paths are documented;
- [ ] console/out-of-band recovery is confirmed;
- [ ] Wazuh Manager connectivity is verified;
- [ ] Wazuh Agent is enrolled with a unique identity;
- [ ] SSH telemetry reaches the Manager without duplicate ingestion;
- [ ] no unrelated services or existing lab workloads were disrupted;
- [ ] this inventory is updated with actual values and evidence references.

Until then, use the status **PLANNED / READINESS NOT VERIFIED**, not COMPLETE.
