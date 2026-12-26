"""Summarize a support-ticket CSV export. Standard library only."""
import argparse
import csv
from collections import Counter
from datetime import datetime

KEYWORDS = {
    "crypto": ["wallet", "crypto", "transaction", "exchange", "seed"],
    "account": ["login", "password", "account", "verification"],
    "billing": ["invoice", "payment", "refund", "billing"],
    "technical": ["error", "crash", "update", "windows", "phone", "app"],
    "data": ["excel", "csv", "spreadsheet", "duplicate"],
}
OPEN = {"open", "pending", "in progress", "new"}

def suggest_category(subject):
    text = (subject or "").lower()
    for category, words in KEYWORDS.items():
        if any(w in text for w in words):
            return category
    return "uncategorized"

def parse_dt(value):
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d"):
        try:
            return datetime.strptime((value or "").strip(), fmt)
        except ValueError:
            pass
    return None

def load(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    return [{(k or "").strip().lower(): (v or "").strip() for k, v in r.items()} for r in rows]

def analyze(rows, now=None):
    now = now or datetime.now()
    for r in rows:
        if not r.get("category"):
            r["category"] = suggest_category(r.get("subject", ""))
    responses = []
    aging = Counter()
    for r in rows:
        created, responded = parse_dt(r.get("created_at")), parse_dt(r.get("first_response_at"))
        if created and responded and responded >= created:
            responses.append((responded - created).total_seconds() / 3600)
        if created and r.get("status", "").lower() in OPEN:
            days = (now - created).days
            aging["0-1d" if days <= 1 else "2-7d" if days <= 7 else "8d+"] += 1
    return {
        "total": len(rows),
        "by_category": Counter(r.get("category") or "uncategorized" for r in rows),
        "by_priority": Counter(r.get("priority") or "unspecified" for r in rows),
        "by_status": Counter(r.get("status") or "unspecified" for r in rows),
        "open_aging": aging,
        "avg_first_response_hours": round(sum(responses) / len(responses), 2) if responses else None,
    }

def render(summary):
    lines = ["# Support ticket summary", "", f"Total tickets: {summary['total']}"]
    for key in ("by_category", "by_priority", "by_status", "open_aging"):
        lines += ["", f"## {key.replace('_', ' ').title()}"]
        lines += [f"- {k}: {v}" for k, v in summary[key].most_common()] or ["- (none)"]
    avg = summary["avg_first_response_hours"]
    lines += ["", f"Average first response (hours): {avg if avg is not None else 'not available'}"]
    return "\n".join(lines) + "\n"

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv_file")
    p.add_argument("--markdown")
    args = p.parse_args()
    report = render(analyze(load(args.csv_file)))
    print(report)
    if args.markdown:
        open(args.markdown, "w", encoding="utf-8").write(report)
