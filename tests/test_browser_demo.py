"""Parity checks for the browser scoring port and generated demo."""
import json
import shutil
import subprocess
import unittest
from dataclasses import replace
from datetime import date
from pathlib import Path

from demo.build_demo import build, vocabulary
from topilma_matcher import Report, compare

ROOT = Path(__file__).resolve().parents[1]


def browser_input(report):
    return {
        "category": report.category,
        "description": report.description,
        "color": report.color,
        "locality": report.locality,
        "date": report.event_date.isoformat() if report.event_date else "",
    }


class DemoTests(unittest.TestCase):
    def test_built_demo_is_current(self):
        self.assertEqual((ROOT / "docs/index.html").read_text(encoding="utf-8"), build())

    @unittest.skipUnless(shutil.which("node"), "Node.js required for JS parity test")
    def test_browser_port_matches_python(self):
        lost = Report("L", "lost", "hamyon", "qora charm hamyon", "qora",
                      "Toshkent", date(2026, 1, 1))
        found = Report("F", "found", "кошелёк", "чёрный кожаный кошелёк",
                       "чёрный", "Ташкент", date(2026, 1, 3))
        pairs = [
            (lost, found),
            (lost, replace(found, category="phone")),
            (lost, replace(found, description="brown wallet", color="brown", locality="Samarkand",
                           event_date=date(2026, 1, 4))),
            (lost, replace(found, description="", color="", locality="", event_date=None)),
            (lost, replace(found, event_date=date(2025, 12, 30))),
            (lost, replace(found, event_date=date(2026, 2, 1))),
            (lost, replace(found, event_date=lost.event_date)),
            (Report("L", "lost", "kOʻZoYnAk", "ko'k", "ko‘k", "Fargʻona"),
             Report("F", "found", "кўзойнак", "кўк", "синий", "Фарғона")),
            (Report("L", "lost", "CUSTOM item", "large small metal"),
             Report("F", "found", "custom-item", "small metal plastic")),
            (Report("L", "lost", "wallet", "the and"),
             Report("F", "found", "hamyon", "и в")),
            (Report("L", "lost", "sumka"), Report("F", "found", "рюкзак")),
        ]
        node_script = """
const fs = require('node:fs');
const {createMatcher} = require('./demo/matcher.js');
const input = JSON.parse(fs.readFileSync(0, 'utf8'));
const matcher = createMatcher(input.vocabulary);
process.stdout.write(JSON.stringify(input.pairs.map(([a,b]) => matcher.compare(a,b))));
"""
        payload = {"vocabulary": vocabulary(),
                   "pairs": [[browser_input(a), browser_input(b)] for a, b in pairs]}
        result = subprocess.run(["node", "-e", node_script], cwd=ROOT, check=True,
                                input=json.dumps(payload, ensure_ascii=False), text=True,
                                encoding="utf-8", capture_output=True)
        actual = json.loads(result.stdout)
        self.assertEqual(len(actual), len(pairs))
        for item, (a, b) in zip(actual, pairs):
            with self.subTest(a=a, b=b):
                expected = compare(a, b)
                self.assertEqual(item["eligible"], expected.eligible)
                self.assertEqual(item["reason"], expected.reason)
                self.assertEqual(item["score"], expected.score)
                self.assertEqual(item["coverage"], expected.coverage)
                for js, py in zip(item["features"], expected.features):
                    self.assertEqual(js["name"], py.name)
                    self.assertEqual(js["weight"], py.weight)
                    self.assertEqual(js["similarity"], py.similarity)
                    self.assertAlmostEqual(js["points"], py.points)


if __name__ == "__main__":
    unittest.main()
