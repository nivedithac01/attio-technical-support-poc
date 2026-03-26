# Attio CRM Support Operations Tool

A Python CLI tool for CRM technical support teams, demonstrating the operational workflows relevant to supporting a modern CRM platform like Attio.

## Features

- **API Health Checker** — Monitor endpoint status, latency, and availability across CRM API surfaces
- **Integration Status Monitor** — Track third-party integration health (Zapier, Intercom, Linear, Slack, etc.) with error diagnostics
- **Customer Case Queue** — SLA-tracked support case management with priority filtering and breach alerts
- **Webhook Diagnostics** — Inspect webhook delivery success rates, retry counts, and failure root causes
- **Daily Support Report** — Generate a consolidated summary of cases, integrations, API health, and action items

## Quick Start

```bash
# No external dependencies required for core functionality
python main.py api-health
python main.py integrations
python main.py cases
python main.py webhooks
python main.py report
```

## Usage Examples

```bash
# Filter integrations by name or type
python main.py integrations --filter zapier

# Show only P1 priority cases
python main.py cases --priority P1

# Show only open cases
python main.py cases --status open
```

## Running Tests

```bash
pip install -r requirements.txt
pytest -q
```

## Project Structure

```
attio-technical-support-poc/
├── main.py              # CLI entry point
├── data/
│   ├── cases.csv        # Customer support cases
│   ├── integrations.csv # Third-party integration statuses
│   ├── webhooks.csv     # Webhook configurations and health
│   └── api_endpoints.csv # API endpoint health data
├── tests/
│   └── test_main.py     # CLI integration tests
├── requirements.txt
├── .gitignore
└── README.md
```

## Built With

- Python 3 (standard library only — csv, argparse, datetime)
- pytest for testing
