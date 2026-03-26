#!/usr/bin/env python3
"""Attio CRM Support Operations Tool

A CLI tool for CRM technical support teams — API health checking,
integration status monitoring, customer case queue with SLA tracking,
webhook diagnostics, and daily support summary reports.
"""

import argparse
import csv
import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"
CASES_FILE = DATA_DIR / "cases.csv"
INTEGRATIONS_FILE = DATA_DIR / "integrations.csv"
WEBHOOKS_FILE = DATA_DIR / "webhooks.csv"
API_ENDPOINTS_FILE = DATA_DIR / "api_endpoints.csv"


def load_csv(filepath):
    """Load a CSV file and return list of dicts."""
    if not filepath.exists():
        print(f"Error: data file not found: {filepath}")
        sys.exit(1)
    with open(filepath, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def cmd_api_health(args):
    """Check API endpoint health status."""
    endpoints = load_csv(API_ENDPOINTS_FILE)
    print("\n=== API Health Check ===\n")
    healthy = 0
    degraded = 0
    down = 0
    for ep in endpoints:
        status = ep["status"]
        latency = ep["latency_ms"]
        symbol = "OK" if status == "healthy" else ("WARN" if status == "degraded" else "DOWN")
        print(f"  [{symbol:>4}]  {ep['endpoint']:<35}  {latency:>5}ms  ({ep['method']})")
        if status == "healthy":
            healthy += 1
        elif status == "degraded":
            degraded += 1
        else:
            down += 1
    print(f"\n  Summary: {healthy} healthy, {degraded} degraded, {down} down  ({len(endpoints)} total)")
    if down > 0:
        print("  ACTION REQUIRED: Down endpoints need immediate investigation.")
    elif degraded > 0:
        print("  NOTE: Degraded endpoints should be monitored for further issues.")
    else:
        print("  All endpoints operational.")
    print()


def cmd_integrations(args):
    """Show integration status monitor."""
    integrations = load_csv(INTEGRATIONS_FILE)
    print("\n=== Integration Status Monitor ===\n")

    if args.filter:
        integrations = [i for i in integrations if args.filter.lower() in i["name"].lower()
                        or args.filter.lower() in i["type"].lower()]

    active = sum(1 for i in integrations if i["status"] == "active")
    erroring = sum(1 for i in integrations if i["status"] == "error")
    paused = sum(1 for i in integrations if i["status"] == "paused")

    for integ in integrations:
        status = integ["status"]
        symbol = "LIVE" if status == "active" else ("ERR" if status == "error" else "PAUSE")
        last_sync = integ["last_sync"]
        print(f"  [{symbol:>5}]  {integ['name']:<25}  Type: {integ['type']:<12}  Last sync: {last_sync}")
        if status == "error":
            print(f"           Error: {integ['error_message']}")

    print(f"\n  Summary: {active} active, {erroring} erroring, {paused} paused  ({len(integrations)} total)")
    if erroring > 0:
        print(f"  ACTION REQUIRED: {erroring} integration(s) in error state need attention.")
    print()


def cmd_cases(args):
    """Display customer case queue with SLA tracking."""
    cases = load_csv(CASES_FILE)
    print("\n=== Customer Case Queue ===\n")

    if args.priority:
        cases = [c for c in cases if c["priority"] == args.priority]
    if args.status:
        cases = [c for c in cases if c["status"] == args.status]

    # Sort by priority weight then age
    priority_weight = {"P1": 0, "P2": 1, "P3": 2, "P4": 3}
    cases.sort(key=lambda c: (priority_weight.get(c["priority"], 9), c["created_at"]))

    open_count = sum(1 for c in cases if c["status"] in ("open", "in_progress"))
    breached = 0

    for case in cases:
        sla_hours = int(case["sla_hours"])
        created = datetime.strptime(case["created_at"], "%Y-%m-%d %H:%M")
        deadline = created + timedelta(hours=sla_hours)
        now = datetime.now()
        remaining = deadline - now
        sla_tag = "BREACH" if remaining.total_seconds() < 0 else f"{max(0, int(remaining.total_seconds()//3600))}h left"
        if remaining.total_seconds() < 0 and case["status"] in ("open", "in_progress"):
            breached += 1

        print(f"  [{case['priority']}]  {case['case_id']:<10}  {case['status']:<12}  "
              f"{case['subject']:<40}  SLA: {sla_tag}")
        print(f"         Channel: {case['channel']:<8}  Customer: {case['customer']}")

    print(f"\n  Open/In-progress: {open_count}  |  SLA breached: {breached}  |  Total shown: {len(cases)}")
    if breached > 0:
        print(f"  ALERT: {breached} case(s) have breached SLA targets.")
    print()


def cmd_webhooks(args):
    """Run webhook diagnostics."""
    webhooks = load_csv(WEBHOOKS_FILE)
    print("\n=== Webhook Diagnostics ===\n")

    for wh in webhooks:
        status = wh["status"]
        symbol = "OK" if status == "active" else ("FAIL" if status == "failing" else "OFF")
        success_rate = wh["success_rate"]
        print(f"  [{symbol:>4}]  {wh['event_type']:<30}  Target: {wh['target_url']:<35}")
        print(f"          Success rate: {success_rate}%  |  Last triggered: {wh['last_triggered']}  |  Retries: {wh['retry_count']}")
        if status == "failing":
            print(f"          Error: {wh['last_error']}")

    failing = sum(1 for wh in webhooks if wh["status"] == "failing")
    disabled = sum(1 for wh in webhooks if wh["status"] == "disabled")
    print(f"\n  Summary: {len(webhooks) - failing - disabled} active, {failing} failing, {disabled} disabled")
    if failing > 0:
        print(f"  ACTION REQUIRED: {failing} webhook(s) failing and need investigation.")
    print()


def cmd_report(args):
    """Generate daily support summary report."""
    cases = load_csv(CASES_FILE)
    integrations = load_csv(INTEGRATIONS_FILE)
    webhooks = load_csv(WEBHOOKS_FILE)
    endpoints = load_csv(API_ENDPOINTS_FILE)

    print("\n" + "=" * 60)
    print("  DAILY SUPPORT SUMMARY REPORT")
    print(f"  Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print("=" * 60)

    # Cases summary
    open_cases = [c for c in cases if c["status"] in ("open", "in_progress")]
    p1_open = sum(1 for c in open_cases if c["priority"] == "P1")
    p2_open = sum(1 for c in open_cases if c["priority"] == "P2")
    resolved_today = [c for c in cases if c["status"] == "resolved"]

    print(f"\n  CASES")
    print(f"    Open/In-progress: {len(open_cases)}  (P1: {p1_open}, P2: {p2_open})")
    print(f"    Resolved: {len(resolved_today)}")
    print(f"    Total: {len(cases)}")

    # Channel breakdown
    channels = {}
    for c in cases:
        ch = c["channel"]
        channels[ch] = channels.get(ch, 0) + 1
    print(f"    Channels: {', '.join(f'{k}: {v}' for k, v in sorted(channels.items()))}")

    # Integrations summary
    int_errors = sum(1 for i in integrations if i["status"] == "error")
    print(f"\n  INTEGRATIONS")
    print(f"    Total: {len(integrations)}  |  Erroring: {int_errors}")
    if int_errors > 0:
        for i in integrations:
            if i["status"] == "error":
                print(f"    - {i['name']}: {i['error_message']}")

    # API health
    api_down = sum(1 for e in endpoints if e["status"] == "down")
    api_degraded = sum(1 for e in endpoints if e["status"] == "degraded")
    print(f"\n  API HEALTH")
    print(f"    Endpoints: {len(endpoints)}  |  Down: {api_down}  |  Degraded: {api_degraded}")

    # Webhooks
    wh_failing = sum(1 for w in webhooks if w["status"] == "failing")
    print(f"\n  WEBHOOKS")
    print(f"    Total: {len(webhooks)}  |  Failing: {wh_failing}")

    # Action items
    print(f"\n  ACTION ITEMS")
    actions = []
    if p1_open > 0:
        actions.append(f"  - {p1_open} P1 case(s) require immediate attention")
    if int_errors > 0:
        actions.append(f"  - {int_errors} integration(s) in error state")
    if api_down > 0:
        actions.append(f"  - {api_down} API endpoint(s) down")
    if wh_failing > 0:
        actions.append(f"  - {wh_failing} webhook(s) failing")
    if actions:
        for a in actions:
            print(a)
    else:
        print("    No critical action items.")

    print("\n" + "=" * 60 + "\n")


def main():
    parser = argparse.ArgumentParser(
        description="Attio CRM Support Operations Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py api-health              Check API endpoint status
  python main.py integrations            Show all integration statuses
  python main.py integrations --filter zapier   Filter integrations
  python main.py cases                   Show case queue
  python main.py cases --priority P1     Show P1 cases only
  python main.py cases --status open     Show open cases only
  python main.py webhooks                Run webhook diagnostics
  python main.py report                  Generate daily summary report
        """
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    subparsers.add_parser("api-health", help="Check API endpoint health status")

    int_parser = subparsers.add_parser("integrations", help="Show integration status monitor")
    int_parser.add_argument("--filter", type=str, default=None, help="Filter by name or type")

    case_parser = subparsers.add_parser("cases", help="Display customer case queue")
    case_parser.add_argument("--priority", type=str, choices=["P1", "P2", "P3", "P4"], help="Filter by priority")
    case_parser.add_argument("--status", type=str, choices=["open", "in_progress", "resolved", "closed"], help="Filter by status")

    subparsers.add_parser("webhooks", help="Run webhook diagnostics")
    subparsers.add_parser("report", help="Generate daily support summary report")

    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        sys.exit(0)

    commands = {
        "api-health": cmd_api_health,
        "integrations": cmd_integrations,
        "cases": cmd_cases,
        "webhooks": cmd_webhooks,
        "report": cmd_report,
    }
    commands[args.command](args)


if __name__ == "__main__":
    main()
