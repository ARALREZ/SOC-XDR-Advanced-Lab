# 00 — Advanced Lab Shared Infrastructure

Project 00 documents the **shared infrastructure foundation** used by every Advanced
scenario. It is a documentation and coordination layer over the canonical
[Wazuh-SOC-Lab](https://github.com/ARALREZ/Wazuh-SOC-Lab) foundation — it is **not**
a second Wazuh installation project.

> **Reconciliation scope and date:** documentation reconciled 2026-12-24 against the
> local Foundation working tree (`~/Projects/Wazuh-SOC-Lab`, branch `main`, HEAD
> `43e1fee`, including pre-existing uncommitted Project 06 updates). On 2026-12-25 a
> supplemental read-only verification run (`P00-AGENT001-20261225T130454Z`) confirmed
> Agent `001` already auto-recovered and connected, proved real endpoint-to-Manager
> event delivery, and performed additional read-only host/network/container/API
> checks. No host configuration change was made in that run. Evidence is under
> [evidence/runs/P00-AGENT001-20261225T130454Z](evidence/runs/P00-AGENT001-20261225T130454Z/);
> Project 00 remains **IN PROGRESS — NOT ACCEPTED**. Kali internal inventory
> (`UNVERIFIED`), packet-visibility proof, Advanced backup/recovery test and optional
> Tracecat/Wazuh integration remain incomplete/unrun.

## Canonical foundation

| Item | Reference |
|---|---|
| Source-of-truth repository | [ARALREZ/Wazuh-SOC-Lab](https://github.com/ARALREZ/Wazuh-SOC-Lab) |
| Local Foundation checkout | `~/Projects/Wazuh-SOC-Lab` |
| Canonical Wazuh platform docs | [Project 00 — Wazuh Installation and Agent Deployment](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/00-wazuh-installation-and-agent-deployment/README.md) |
| Canonical network sensor docs | [Project 06 — Network Security Monitoring](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/06-network-security-monitoring/README.md) |

The Foundation repository owns installation, enrollment, package pinning, platform
health, Wazuh rule IDs, Active Response acceptance and sensor deployment. Advanced
Project 00 references those records and must not contradict, duplicate or silently
recreate them.

## Documented topology

The table records the canonical references and the 2026-12-25 live verification
status. Addresses are lab references; status labels distinguish live-verified values
from Foundation-documented or unverified values.

| Host | Recorded address | Responsibility | Status |
|---|---|---|---|
| `my-server` | `192.168.122.178` | Wazuh Manager, Indexer, Dashboard and Filebeat (all-in-one); separately, optional independent Tracecat/Temporal Docker stack (`tracecat` Compose project). | Wazuh core `VERIFIED LIVE` 2026-12-25 (event delivery `VERIFIED OPERATIONAL`); optional stack `RUNNING — FUNCTIONALITY UNVERIFIED` (not a Wazuh dependency) |
| `my-agent` | `192.168.122.208` | Monitored Ubuntu endpoint, Wazuh Agent `001`; Foundation Project 06 places Suricata (live `8.0.9` active) and Zeek `9.0.2` (live crashed/`FAILED`, logs stale) on `enp1s0` | Agent/Suricata `VERIFIED LIVE` 2026-12-25; Zeek `FAILED` (Foundation P06-owned; not restarted) |
| `kali` | `192.168.122.112` | Authorized testing workstation / controlled test source | Reachability `VERIFIED LIVE` from Fedora (ping/TCP22); authenticated internal inventory `BLOCKED`/`UNVERIFIED` 2026-12-25 |
| Fedora workstation | `192.168.200.56` on `wlp194s0` (live-verified; prior Foundation record `172.16.62.231` is historical) | Operator workstation, Git and libvirt administration; `virbr0 192.168.122.1/24` | `VERIFIED LIVE` 2026-12-25 |
| VM gateway / selected trusted source | `192.168.122.1` | Libvirt default NAT network gateway/host address on Fedora `virbr0`; observed by guests; not a separate physical server | `VERIFIED LIVE` 2026-12-25 |

Do not confuse the Fedora workstation address (`172.16.62.231`) with the VM-side
gateway/trusted-source address (`192.168.122.1`). Do not treat `192.168.122.1` as a
separate physical server, and do not add a physical server or extra endpoint to the
shared inventory without verified evidence.

## Documented Wazuh platform baseline

| Component | Host | Documented version | Status |
|---|---|---|---|
| Wazuh Manager | `my-server` | `4.14.10-1` | `VERIFIED LIVE` 2026-12-25 (active/enabled, held) |
| Wazuh Indexer | `my-server` | `4.14.10-1` | `VERIFIED LIVE` 2026-12-25 (cluster green, 1 node, 146 active shards) |
| Wazuh Dashboard | `my-server` | `4.14.10-1` | `VERIFIED LIVE` 2026-12-25 (HTTPS 443 → 302; visual login not performed) |
| Wazuh Agent (`001`) | `my-agent` | `4.14.10-1` | `VERIFIED LIVE` 2026-12-25 (connected, PID 1276; auto-recovered before run) |
| Filebeat | `my-server` | `7.10.2-2` | `VERIFIED LIVE` 2026-12-25 (tests OK, registry fresh) |
| Optional Tracecat/Temporal Docker stack | `my-server` | Tracecat `1.3.0`, Temporal `1.27.1` | `RUNNING — FUNCTIONALITY UNVERIFIED` (optional; MCP `FAILED`; LiteLLM high CPU; not a Wazuh dependency) |

The old Advanced values Wazuh `4.9.2` and Suricata `7.0.3` are historical and are
not the current baseline. Do not reinstall or upgrade the platform to reconcile
documentation. See [version and change management](docs/version-and-change-management.md).

## Project 00 documents

| Document | Purpose |
|---|---|
| [STATUS.md](STATUS.md) | Current Advanced Project 00 status, labels and open gaps |
| [inventory/hosts.md](inventory/hosts.md) | Host inventory, recorded addresses and verification status |
| [architecture/topology.md](architecture/topology.md) | Logical topology, roles, trust boundaries and operator access |
| [architecture/network-architecture.md](architecture/network-architecture.md) | Interfaces, routing, VM networking, connectivity and capture visibility |
| [docs/wazuh-foundation-integration.md](docs/wazuh-foundation-integration.md) | How Advanced reuses the Wazuh foundation and existing telemetry |
| [docs/version-and-change-management.md](docs/version-and-change-management.md) | Version pinning, upgrade policy, change control and lifecycle |
| [docs/infrastructure-verification.md](docs/infrastructure-verification.md) | Read-only verification runbook and current verification status |
| [docs/operational-safety-and-recovery.md](docs/operational-safety-and-recovery.md) | Access, hardening, secrets, backup and recovery boundaries |
| [docs/00-ADVANCED-LAB-IMPLEMENTATION-PLAN.md](docs/00-ADVANCED-LAB-IMPLEMENTATION-PLAN.md) | Detailed implementation plan and acceptance criteria for the Advanced extension |
| [docs/checklist-status.md](docs/checklist-status.md) | Reconciled tool/component status matrix plus P00-01..18 and P00-AC-01..12 results |
| [docs/installation/README.md](docs/installation/README.md) | Pointer to canonical installation references |
| [docs/security-review-2026-12-25.md](docs/security-review-2026-12-25.md) | Security findings, including prior credential exposure, firewall/exposure and optional-stack risks |
| [docs/proposals/](docs/proposals/) | Separate approval-gated change proposals (credential rotation, MCP, Zeek, worker healthchecks, LiteLLM/Temporal investigation) |
| [evidence/runs/P00-AGENT001-20261225T130454Z/](evidence/runs/P00-AGENT001-20261225T130454Z/) | Sanitized live evidence, acceptance results, backups note and `SHA256SUMS` |

Existing physical-server onboarding material is retained under
[docs/physical-server/PHYSICAL-SERVER-ONBOARDING.md](docs/physical-server/PHYSICAL-SERVER-ONBOARDING.md)
as a preparation checklist; it is not evidence that the host is configured.

## Scope boundary

- **Foundation-owned:** Wazuh installation, Agent `001` enrollment, package holds and
  APT source policy, canonical rules/decoders, Active Response validation, Zeek and
  Suricata deployment on `my-agent`.
- **Advanced Project 00-owned:** verified shared inventory, topology/network baseline,
  telemetry reuse decisions, infrastructure health workflow, backup/recovery planning
  and Advanced acceptance evidence. Tracecat/Wazuh integration and SOAR workflows are
  optional future extensions, not mandatory dependencies of the Wazuh foundation.
- **Out of scope here:** scenario-specific detections and response (`01-ssh-incident-reconstruction/`
  and later scenarios), new Wazuh rules, Active Response configuration changes,
  package installation or upgrades, firewall changes, new VMs/networks/containers.

Planned tools such as Prometheus, Grafana, Velociraptor, YARA, TheHive, Shuffle or
additional sensors are **not mandatory infrastructure**. Tracecat and Temporal were
verified running with core health checks on `my-server` in the 2026-12-25 run, but
they are **not required for the Wazuh foundation to operate**, their Wazuh
integration and SOAR workflows remain `PLANNED`/`UNVERIFIED`, MCP is `FAILED`/stopped,
LiteLLM shows high CPU and five Tracecat worker containers lack healthchecks. Their
status is recorded in [STATUS.md](STATUS.md) and
[docs/checklist-status.md](docs/checklist-status.md).

Progress: P00 checklist strict PASS **13/18 = 72.2%** (weighted 83.3%); mandatory
plan acceptance criteria strict PASS **4/10 = 40.0%** (weighted 50.0%). Project 00 is
**not complete**.

## Safety summary

- Read-only discovery first; do not install, upgrade, restart or reconfigure shared
  services without an approved change and evidence of need. Agent `001` was already
  auto-recovered at boot before the 2026-12-25 run; no repair was re-applied.
- Do not disrupt the optional Tracecat/Temporal/PostgreSQL/Redis/MinIO/Caddy Docker
  containers or volumes observed on `my-server`; do not run broad Docker cleanup.
  Wazuh maintenance or recovery must not depend on Tracecat/Temporal being available.
- Keep the Wazuh API bound to loopback (`127.0.0.1:55000`); do not expose TCP/55000
  on a non-loopback interface. Use an SSH tunnel for direct API administration.
- Never commit credentials, API tokens, agent keys (`client.keys`), private keys or
  unredacted sensitive captures.
- Do not overwrite complete `ossec.conf` files with fragments; merge approved changes
  after backup and review.

## Related repository status — out of scope

The Advanced repository root `README.md` still contains stale statements (for example
mandatory Suricata for every scenario and Fedora at `192.168.122.1`). It is outside the
`00-lab-setup/` scope of this task and was **not modified**; see [STATUS.md](STATUS.md)
open gaps.
