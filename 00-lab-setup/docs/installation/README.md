# Installation and Upgrade References — Project 00

**Reconciled:** 2026-12-26

**Status:** pointer only — no Advanced installation instructions are maintained here.
The 2026-12-26 live verification run re-confirmed the pinned platform baseline
(Wazuh Manager/Indexer/Dashboard/Agent `4.14.10-1` and Filebeat `7.10.2-2`, all held;
see [../../evidence/runs/P00-FINAL-20261226T093000Z/](../../evidence/runs/P00-FINAL-20261226T093000Z/))
and confirmed optional Tracecat/Temporal containers are present/running on `my-server`
with core health passing (`RUNNING — FUNCTIONALITY UNVERIFIED`; MCP failed; not a
Wazuh dependency). No installation or upgrade is proposed here.

Project 00 does **not** maintain a duplicate Wazuh or sensor installation guide.
Installation, version pinning and upgrades belong to the canonical Foundation
repository:

- [Foundation Project 00 README](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/00-wazuh-installation-and-agent-deployment/README.md)
- [Server installation](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/00-wazuh-installation-and-agent-deployment/docs/02-server-installation.md)
- [Agent installation](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/00-wazuh-installation-and-agent-deployment/docs/03-agent-installation.md)
- [Agent enrollment and validation](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/00-wazuh-installation-and-agent-deployment/docs/04-agent-enrollment-and-validation.md)
- [Version pinning and upgrade policy](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/00-wazuh-installation-and-agent-deployment/docs/05-version-pinning-and-upgrade-policy.md)
- [Upgrade and rollback runbook](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/00-wazuh-installation-and-agent-deployment/docs/09-upgrade-and-rollback-runbook.md)
- [Foundation Project 06 network sensors](https://github.com/ARALREZ/Wazuh-SOC-Lab/blob/main/06-network-security-monitoring/README.md)

## Remarks on prior Advanced content

An earlier version of this directory listed `01-wazuh-manager.md`, `02-wazuh-agent.md`,
`03-suricata.md`, `04-yara.md`, `05-velociraptor.md` and `06-additional-tools.md`,
plus a "recommended installation order" saying Wazuh, Suricata and Auditd were already
done. Those files do not exist in this repository and the order/version statements were
stale (Wazuh `4.9.2`, Suricata `7.0.3` on `my-server`). The section was replaced by
this reference page to avoid duplicate or contradictory installation instructions.

## Rules for any future Advanced-specific tool

1. Confirm the tool is actually required by an accepted Advanced acceptance criterion;
   many listed tools (YARA, Velociraptor, additional sensors, Prometheus/Grafana) are
   optional/scenario-specific and must not be installed by default.
2. Check whether an existing Foundation component or host capability satisfies the need.
3. Identify the exact host, OS/version compatibility, resource impact and rollback.
4. Back up the exact configuration files with checksums; keep secrets out of Git.
5. Obtain explicit operator approval before installing or changing anything.
6. Prefer additive configuration fragments; never overwrite complete `ossec.conf`
   files or disrupt running containers. Optional Tracecat/Temporal presence on
   `my-server` was verified live 2026-12-25; they remain independent of the Wazuh
   foundation and are not installation prerequisites.
7. Record the actual result and sanitized evidence; do not claim installation from a
   plan or old checklist.
