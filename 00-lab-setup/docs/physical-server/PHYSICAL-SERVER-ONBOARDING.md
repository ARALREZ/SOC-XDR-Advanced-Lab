# Physical Server Onboarding and Readiness

**Scope:** Shared lab infrastructure (Project 00)  
**Status (2026-12-26):** `DEFERRED / NOT VERIFIED` — onboarding preparation only,
**not** evidence that the host is configured. The operator instructed this
verification cycle to focus on the existing VMs and ignore the physical server. No
physical-server inventory was collected or inferred. See
[../../evidence/runs/P00-FINAL-20261226T093000Z/physical-server/not-verified.txt](../../evidence/runs/P00-FINAL-20261226T093000Z/physical-server/not-verified.txt).

**Closeout impact:** physical-server onboarding is a required gate for overall
Project 00 completion. Its deferral keeps overall Project 00 at **PARTIAL / NOT
COMPLETE** even though all mandatory virtual-lab acceptance criteria passed on
2026-12-26.

**Applies to:** The newly built physical server intended to act as an incident target

## 1. Purpose and placement

The physical server is a shared lab asset. Its identity, hardware, operating system,
network placement, management path, recovery method and Wazuh connectivity belong in
**Project 00 — Lab Setup** after they have been measured and verified.

The SSH incident workflow, test sequence, detection analysis and incident evidence
belong in **Project 01 — SSH Incident Reconstruction**. Note the current discrepancy:
`01-ssh-incident-reconstruction/README.md` still describes `my-agent`
(`192.168.122.208`) as the monitored endpoint/Active Response target, while this
document and the intended new architecture designate the physical server as the
primary SSH incident target. Project 01 was not modified; reconcile before starting
ADV-01. ADV-01 has not been started.

This document is an onboarding checklist. It does not install software, change a
firewall, enroll a Wazuh agent, enable SSH password authentication or modify routing.

## 2. Intended role

Proposed role, subject to readiness checks:

- **Physical server:** monitored Linux endpoint and primary target for controlled SSH
  incidents.
- **Existing Wazuh Manager:** central analysis and alerting on `my-server`
  `192.168.122.178`; verify it is live and reachable before use.
- **Kali VM:** controlled test source on `192.168.122.112`; verify live address before
  each test.
- **Fedora workstation:** operator workstation and management system, not
  automatically an attack target.
- **Existing VMs:** retain them for disposable, high-risk or snapshot-dependent
  testing.

Do not move the Wazuh Manager, Indexer, Dashboard or other existing lab services as
part of onboarding unless a separately reviewed migration plan exists. Optional
Tracecat/Temporal containers on `my-server` are independent and not mandatory Wazuh
dependencies.

## 3. Safety requirements

Before connecting the server to the lab:

1. Record the physical console or out-of-band recovery method. Do not rely solely on
   SSH for recovery.
2. Record the current administrator account and confirm the operator can log in
   locally.
3. Record the current network configuration and firewall state before changes.
4. Keep a second management path available during firewall or Active Response testing.
5. Do not expose SSH, Wazuh ports or dashboards to the public Internet.
6. Do not flush firewall rules, disable the firewall or replace the host's network
   configuration to make a test work.
7. Do not run broad brute-force scripts. Use the bounded manual sequence documented
   in Project 01.
8. Do not install Suricata, Zeek, Docker or other services merely because they appear
   in an older checklist. First establish a requirement and resource/network plan.
9. Do not install an additional Wazuh Manager on the physical server; reuse the
   existing Manager.
10. Do not run `docker system prune`, `docker volume prune` or similar broad cleanup
    commands on the existing Manager host.

## 4. Read-only host inventory

Run on the **physical server's local terminal or an existing administrative SSH
session** once authorized. Reads state only; no changes.

```bash
set -u
printf '\n========== HOST IDENTITY ==========\n'; hostnamectl
printf '\n========== OPERATING SYSTEM ==========\n'; cat /etc/os-release; uname -a
printf '\n========== CPU ==========\n'; lscpu
printf '\n========== MEMORY ==========\n'; free -h
printf '\n========== STORAGE ==========\n'; lsblk -e7 -o NAME,SIZE,TYPE,FSTYPE,MOUNTPOINTS,MODEL; df -hT
printf '\n========== NETWORK INTERFACES ==========\n'; ip -br link; ip -br addr
printf '\n========== ROUTING ==========\n'; ip route
printf '\n========== LISTENING SOCKETS ==========\n'; sudo ss -lntup
printf '\n========== SSH SERVICE ==========\n'; systemctl is-active ssh.service 2>/dev/null || true; systemctl is-active sshd.service 2>/dev/null || true
printf '\n========== FIREWALL STATUS (READ ONLY) ==========\n'; sudo ufw status verbose 2>/dev/null || true; sudo nft list ruleset 2>/dev/null || true; sudo iptables -S 2>/dev/null || true
printf '\n========== WAZUH AGENT STATUS ==========\n'; systemctl is-active wazuh-agent 2>/dev/null || true
```

Record unavailable commands; do not install packages during inventory. Never publish
passwords, private keys, tokens or other secrets. Redact MAC addresses, hardware
serials and UUIDs from retained copies.

## 5. Record the network facts

Complete this table from observed output. Do not infer values.

| Field | Verified value |
|---|---|
| Physical hostname | `TBD — NOT COLLECTED (deferred 2026-12-26)` |
| Manufacturer / model | `TBD — NOT COLLECTED` |
| Operating system and version | `TBD — NOT COLLECTED` |
| CPU / RAM / storage | `TBD — NOT COLLECTED` |
| Primary interface name | `TBD — NOT COLLECTED` |
| Physical server IP / prefix | `TBD — NOT COLLECTED` |
| Default gateway | `TBD — NOT COLLECTED` |
| DNS resolver(s) | `TBD — NOT COLLECTED` |
| Management access path | `TBD — NOT COLLECTED` |
| Local-console / recovery path | `TBD — NOT COLLECTED` |
| Host firewall backend and current policy | `TBD — NOT COLLECTED` |
| SSH service name and state | `TBD — NOT COLLECTED` |
| Wazuh Agent version and state | `TBD — NOT COLLECTED` |
| Date and time of inventory | `NOT COLLECTED` |

Do not put public IPs, serial numbers, MAC addresses or identifying hardware details
into a public report unless necessary.

## 6. Network readiness for Wazuh

The current documented Manager endpoint is `192.168.122.178` (verified live
2026-12-26 as `my-server` with Wazuh Manager `4.14.10-1`). It may be a VM-side libvirt
address not directly reachable from the physical server's network. First inspect the
route on the physical server:

```bash
ip route get 192.168.122.178
```

Only after confirming the destination is the intended Manager, test:

```bash
nc -vz -w 3 192.168.122.178 1514
nc -vz -w 3 192.168.122.178 1515
```

- TCP/1514 is Wazuh Agent communication; TCP/1515 is agent enrollment.
- A failed test is a connectivity finding, not permission to open a firewall or
  expose a service.
- If the Manager is behind libvirt/NAT or another subnet, document the routing
  boundary and choose a deliberate private management path. Do not add a route or
  change bridge/NAT settings until the current topology is understood.

## 7. Wazuh onboarding decision gate

Do not enroll the physical server until all are true:

- [ ] OS and supported architecture known.
- [ ] Stable hostname and documented management IP/reservation.
- [ ] Host can reach intended Manager on required port(s).
- [ ] Manager can return traffic to the host.
- [ ] Operator has console or out-of-band recovery.
- [ ] Current firewall policy recorded and understood.
- [ ] Manager version and agent package compatibility checked.
- [ ] Agent identity/name agreed and non-colliding.
- [ ] Backup/recovery plan exists for any changed configuration file.

Live baseline 2026-12-26: Wazuh `4.14.10-1` on Manager and Agent `001`; verify again
before selecting a package. Agent configuration principles: reuse existing Manager;
distinct descriptive agent name; do not blindly add `/var/log/auth.log` (use journald
after confirming SSH auth events are present); do not deploy new rules or Active
Response mappings as part of basic enrollment.

## 8. Active Response safety gate

The Manager has `firewall-drop` attached to rules `100002,100004`, `100005`, and
`100026,100027` (`location=local`, timeout `600`, enabled) and `100068` (disabled,
timeout `45`). Rule `100005` has no `agent_id` restriction. `firewall-drop` is an ELF
binary using `iptables`. Live `my-agent` has `iptables v1.8.10 (nf_tables)`, nft
`1.0.9`, default ACCEPT, 0 nft rules. Review evidence:
[../../evidence/runs/P00-FINAL-20261226T093000Z/validation/active-response-review.txt](../../evidence/runs/P00-FINAL-20261226T093000Z/validation/active-response-review.txt).

This does **not** prove the new physical server is covered. Before any test on the
physical server/agent, verify:

- exact `<active-response>` block and command;
- rule IDs attached;
- `location` and timeout;
- command/script version and firewall backend;
- whether the response is distributed to the new agent;
- how `add` and `delete` are logged;
- actual firewall backend/ruleset, console recovery and independent management path.

A test must prove the whole lifecycle: alert, Active Response `add`, real DROP, new
connection blocked, automatic `delete`, removal of temporary block, fresh connection
restored. Do not manually alter the Active Response rule during testing unless using
a documented emergency rollback. Blocking new connections does not terminate an
existing SSH session. **Active Response was not executed during Project 00.**

## 9. Sensor placement

Existing Suricata `8.0.9` on `my-agent` `enp1s0` is live and Zeek is crashed/stale
(Foundation P06-owned). Do not assume those sensors see physical-server traffic. For
the first ADV-01 iteration the minimum telemetry is: SSH auth events on the physical
server, Wazuh Agent delivery, Manager alerts and network connection evidence from
Kali source and physical target. Add endpoint capture or a network sensor only after
the interface/capture point is verified; do not assume a switched network mirrors
traffic without a tap/mirror or endpoint sensor.

## 10. Evidence and documentation rules

Store verified inventory facts in Project 00; scenario evidence in Project 01. Record
timestamp/timezone (UTC for correlation), host/interface, command/method,
source/destination IP and port, result/interpretation and SHA-256 hash. Redact secrets
and sensitive identifiers; preserve originals privately and work on sanitized copies.

## 11. Completion criteria for Project 00 onboarding

The physical server is **onboarded** only when:

- [ ] hardware and OS inventory captured;
- [ ] network and management paths documented;
- [ ] console/out-of-band recovery confirmed;
- [ ] Wazuh Manager connectivity verified;
- [ ] Wazuh Agent enrolled with a unique identity;
- [ ] SSH telemetry reaches Manager without duplicate ingestion;
- [ ] no unrelated services or existing workloads disrupted;
- [ ] this inventory updated with actual values and evidence references.

**Current status (2026-12-26): `DEFERRED / NOT VERIFIED`** (not COMPLETE; all boxes
unchecked). Until the host is onboarded with actual live evidence, overall Project 00
remains PARTIAL / NOT COMPLETE.
