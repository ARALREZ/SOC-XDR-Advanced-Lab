#!/usr/bin/env python3
"""Project 00 minimal network-health collector (schema v1.0).

Emits one JSON object per line for a single explicitly requested destination.
No scanning, no persistent daemon and no secrets.
"""
import argparse
import datetime
import json
import re
import socket
import subprocess
import sys
import time


def utc_now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def run(cmd, timeout=5):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return p.returncode, p.stdout.strip()
    except Exception as exc:  # noqa: BLE001 - collector reports failure as data
        return 127, f"{type(exc).__name__}: {exc}"


def main():
    ap = argparse.ArgumentParser(description="Emit one Project 00 network-health JSONL event")
    ap.add_argument("--test-id", required=True)
    ap.add_argument("--destination", required=True)
    ap.add_argument("--dns-name", default="")
    ap.add_argument("--output", required=True)
    args = ap.parse_args()

    if not re.match(r"^P00-NH-[A-Za-z0-9-]+$", args.test_id):
        print("test-id must match ^P00-NH-[A-Za-z0-9-]+$", file=sys.stderr)
        return 2

    t0 = time.monotonic()
    source_host = socket.gethostname()

    rc_route, out_route = run(["ip", "route", "get", args.destination])
    route_line = out_route.splitlines()[0] if out_route else ""
    if rc_route != 0:
        route_line = f"route_lookup_failed: {out_route[:160]}"

    dns_name = args.dns_name or args.destination
    addresses = []
    try:
        infos = socket.getaddrinfo(dns_name, None)
        addresses = sorted({i[4][0] for i in infos})
        dns_resolved = bool(addresses)
    except OSError:
        dns_resolved = False

    rc_ping, out_ping = run(["ping", "-n", "-c", "1", "-W", "1", args.destination])
    received = 0
    loss = 100.0
    rtt_ms = None
    m = re.search(r"(\d+) received", out_ping)
    if m:
        received = int(m.group(1))
    m = re.search(r"(\d+(?:\.\d+)?)% packet loss", out_ping)
    if m:
        loss = float(m.group(1))
    m = re.search(r"rtt min/avg/max/mdev = [\d.]+/([\d.]+)/", out_ping)
    if m:
        rtt_ms = float(m.group(1))

    reachable = received > 0 and loss < 100.0
    exit_status = 0 if reachable else 1
    duration_ms = round((time.monotonic() - t0) * 1000, 2)

    event = {
        "schema_version": "1.0",
        "event_type": "network_health",
        "project": "soc-xdr-advanced-lab",
        "test_id": args.test_id,
        "timestamp_utc": utc_now(),
        "source_host": source_host,
        "destination": args.destination,
        "destination_hostname": dns_name,
        "tool": "ping+iproute2",
        "duration_ms": duration_ms,
        "route": route_line,
        "dns": {
            "name": dns_name,
            "resolved": dns_resolved,
            "addresses": addresses,
        },
        "ping": {
            "packets_sent": 1,
            "packets_received": received,
            "loss_percent": loss,
            "rtt_ms": rtt_ms,
        },
        "reachable": reachable,
        "exit_status": exit_status,
    }

    line = json.dumps(event, separators=(",", ":"), sort_keys=True)
    with open(args.output, "a", encoding="utf-8") as fh:
        fh.write(line + "\n")
    print(line)
    return exit_status


if __name__ == "__main__":
    raise SystemExit(main())
