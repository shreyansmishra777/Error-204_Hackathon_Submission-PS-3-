import unittest

from app import app
from intelligence import analyze_intelligence


class IntegrationTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()
        self.examples = self.client.get("/api/samples").get_json()

    def audit(self, data):
        response = self.client.post("/api/audit", json=data)
        self.assertEqual(response.status_code, 200)
        report = response.get_json()
        scores = [s for s in report["scores"].values() if s is not None]
        self.assertEqual(report["overall_score"], round(sum(scores) / len(scores)))
        return report

    def computed(self, report):
        return next(c["status"] for c in report["checks"] if c["name"] == "Computed sample result")

    def test_assets(self):
        for path in ("/", "/static/style.css", "/static/script.js"):
            with self.client.get(path) as response:
                self.assertEqual(response.status_code, 200)

    def test_demos(self):
        draft, fixed, relay = map(self.audit, self.examples)
        self.assertLess(draft["overall_score"], fixed["overall_score"])
        self.assertEqual(list(map(self.computed, (draft, fixed, relay))), ["fail", "pass", "pass"])
        for data, report in zip(self.examples, (draft, fixed, relay)):
            engine = analyze_intelligence(data)
            self.assertEqual(report["difficulty"], engine["difficulty"])
            for key, value in engine["scores"].items():
                self.assertEqual(report["scores"][key], value)

    def test_changed_samples(self):
        for index, raw, expected in [(1, "3\n1 1 1", "1 1"), (2, "3 2\n3 4 5", "7")]:
            data = dict(self.examples[index], sample_input=raw, sample_output=expected)
            self.assertEqual(self.computed(self.audit(data)), "pass")
            self.assertEqual(self.computed(self.audit(dict(data, sample_output="0"))), "fail")

    def test_minimal(self):
        report = self.audit({"statement": "Describe the colors of a painting."})
        self.assertEqual(report["scores"]["editorial"], 0)
        self.assertEqual(report["scores"]["constraints"], 0)
        self.assertIsNone(report["scores"]["edge_cases"])
        self.assertEqual(self.computed(report), "unverified")

    def test_invalid(self):
        for body in ("{", "{}", "[]"):
            self.assertEqual(self.client.post("/api/audit", data=body, content_type="application/json").status_code, 400)
        self.assertEqual(self.client.post("/api/audit", json={"statement": "A" * 32001}).status_code, 413)

    def test_conflict(self):
        report = self.audit(dict(self.examples[1], constraints="n >= 20, n <= 3"))
        self.assertIn("Integer range consistency", [issue["title"] for issue in report["issues"]])
