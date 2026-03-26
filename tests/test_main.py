"""Tests for Attio CRM Support Operations Tool."""

import subprocess
import sys
from pathlib import Path

MAIN_SCRIPT = str(Path(__file__).parent.parent / "main.py")


def run_cli(*args):
    """Run the CLI and return (returncode, stdout, stderr)."""
    result = subprocess.run(
        [sys.executable, MAIN_SCRIPT, *args],
        capture_output=True, text=True, timeout=30
    )
    return result.returncode, result.stdout, result.stderr


def test_api_health():
    rc, out, _ = run_cli("api-health")
    assert rc == 0
    assert "API Health Check" in out
    assert "healthy" in out.lower() or "OK" in out


def test_integrations():
    rc, out, _ = run_cli("integrations")
    assert rc == 0
    assert "Integration Status Monitor" in out
    assert "Zapier" in out


def test_integrations_filter():
    rc, out, _ = run_cli("integrations", "--filter", "zapier")
    assert rc == 0
    assert "Zapier" in out


def test_cases():
    rc, out, _ = run_cli("cases")
    assert rc == 0
    assert "Customer Case Queue" in out
    assert "CS-001" in out


def test_cases_priority_filter():
    rc, out, _ = run_cli("cases", "--priority", "P1")
    assert rc == 0
    assert "P1" in out
    # P3 cases should not appear
    assert "P3" not in out


def test_webhooks():
    rc, out, _ = run_cli("webhooks")
    assert rc == 0
    assert "Webhook Diagnostics" in out
    assert "record.created" in out


def test_report():
    rc, out, _ = run_cli("report")
    assert rc == 0
    assert "DAILY SUPPORT SUMMARY REPORT" in out
    assert "CASES" in out
    assert "INTEGRATIONS" in out
    assert "API HEALTH" in out
    assert "WEBHOOKS" in out


def test_no_args_shows_help():
    rc, out, _ = run_cli()
    assert rc == 0
    assert "usage" in out.lower() or "Available commands" in out or "api-health" in out
