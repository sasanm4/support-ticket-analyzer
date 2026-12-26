# Support Ticket Analyzer

Analyze a support-ticket CSV export and produce a written summary: volume by category/priority/status, open-ticket aging, keyword-based category suggestions, and average first-response time when timestamps are present.

## Input format

CSV with headers (case-insensitive): `id,subject,category,priority,status,created_at,first_response_at,closed_at`. Only `subject` is required; missing fields are reported, not guessed.

## Usage

```bash
python analyzer.py sample_tickets.csv
python analyzer.py tickets.csv --markdown report.md
```

`sample_tickets.csv` contains **synthetic sample data only** — no real customers or client work.

## Tests

```bash
python -m unittest discover -s tests
```

Part of the portfolio of [Sasan M](https://github.com/sasanm4) — Written Geek Help Delivered.
