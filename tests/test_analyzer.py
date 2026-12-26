"""Synthetic sample tests."""
import sys
import unittest
from datetime import datetime
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from analyzer import suggest_category, analyze

class TestAnalyzer(unittest.TestCase):
    def test_suggest(self):
        self.assertEqual(suggest_category("Wallet transaction missing"), "crypto")
        self.assertEqual(suggest_category("Excel duplicate rows"), "data")
    def test_analyze(self):
        rows = [{"subject": "Sample wallet issue", "category": "", "priority": "high",
                 "status": "open", "created_at": "2026-12-20 09:00",
                 "first_response_at": "2026-12-20 11:00"}]
        s = analyze(rows, now=datetime(2026, 12, 26))
        self.assertEqual(s["total"], 1)
        self.assertEqual(s["by_category"]["crypto"], 1)
        self.assertEqual(s["avg_first_response_hours"], 2.0)

if __name__ == "__main__":
    unittest.main()
