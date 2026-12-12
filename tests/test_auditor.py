import unittest
from unittest.mock import patch

import app
from auditor import audit_problem


GOOD = dict(title="Array sum", statement="Given an array of n integers, find the sum of all elements.",
            input_format="The first line contains n. The second line contains n integers.",
            output_format="Print a single integer.", constraints="1 <= n <= 10^5",
            sample_input="4\n3 -1 5 2", sample_output="9", sample_explanation="The answer is 9.")


class AuditTests(unittest.TestCase):
    def setUp(self):
        self.client = app.app.test_client()
        mock = patch.object(app, "intelligence", return_value=None)
        self.extra = mock.start()
        self.addCleanup(mock.stop)

    def post(self, **changes):
        return self.client.post("/api/audit", json={**GOOD, **changes})

    def test_valid(self):
        response = self.post()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["overall_score"], 100)
        self.assertEqual(self.extra.call_args.args[0]["editorial"], "")

    def test_statement(self):
        for body in ({}, {"statement": "  "}):
            self.assertEqual(self.client.post("/api/audit", json=body).status_code, 400)

    def test_invalid(self):
        for body in ("[1]", "{", "null", '"text"', '{"statement":1}', '{"statement":"abc","title":[]}'):
            response = self.client.post("/api/audit", data=body, content_type="application/json")
            self.assertEqual(response.status_code, 400)
            self.assertIn("error", response.json)

    def test_constraints(self):
        self.assertEqual(self.post(constraints="").json["scores"]["constraints"], 0)
        self.assertIsNone(self.post(constraints="approximately 100 items").json["scores"]["constraints"])

    def test_ranges(self):
        for text in ("10 <= n <= 2", "4 < n < 5", "2 ≥ n ≥ 10"):
            self.assertIn("Integer range consistency", [i["title"] for i in self.post(constraints=text).json["issues"]])

    def test_missing_samples(self):
        self.assertEqual(self.post(sample_input="", sample_output="").json["scores"]["samples"], 0)

    def test_mismatch(self):
        issues = self.post(sample_output="5").json["issues"]
        self.assertEqual({i["title"] for i in issues}, {"Computed sample result", "Explanation agreement"})
        self.assertTrue(all(i["evidence"] and i["recommendation"] for i in issues))

    def test_maximum(self):
        result = audit_problem(dict(GOOD, statement="Find the maximum element in the array."))
        self.assertIn("Computed sample result", [i["title"] for i in result["issues"]])

    def test_unknown(self):
        checks = self.post(statement="Find the maximum sum of a contiguous subarray.").json["checks"]
        self.assertEqual(next(c["status"] for c in checks if c["name"] == "Computed sample result"), "unverified")

    def test_count(self):
        self.assertLess(self.post(sample_input="3\n1 2").json["scores"]["samples"], 100)

    def test_risk(self):
        self.assertLess(self.post(intended_algorithm="O(n^2)").json["scores"]["constraints"], 100)

    def test_separate_limits(self):
        result = self.post(constraints="n >= 8\nn < 8").json
        self.assertIn("Integer range consistency", [i["title"] for i in result["issues"]])

    def test_sample_size_limits(self):
        result = self.post(constraints="1 <= n < 4").json
        self.assertIn("Sample size within bounds", [i["title"] for i in result["issues"]])
        self.assertEqual(self.post(constraints="1 <= n <= 4").json["issues"], [])

    def test_line_layout(self):
        result = self.post(sample_input="4 3 -1 5 2").json
        self.assertIn("Possible array format mismatch", [i["title"] for i in result["issues"]])

    def test_large_integer_unverified(self):
        checks = self.post(sample_input="1\n" + "9" * 100).json["checks"]
        self.assertEqual(next(c["status"] for c in checks if c["name"] == "Computed sample result"), "unverified")

    def test_aggregation(self):
        self.extra.return_value = dict(scores=dict(editorial=0, edge_cases=None, test_coverage=24),
                                       difficulty=dict(label="Easy"), issues=[], checks=[])
        self.assertEqual(self.post().json["overall_score"], 65)

    def test_missing_module(self):
        with patch.object(app, "find_spec", return_value=None):
            self.extra.side_effect = ORIGINAL
            result = self.post().json
        self.assertIsNone(result["scores"]["editorial"])
        self.assertEqual(result["checks"][-1]["status"], "unverified")

    def test_module_error(self):
        self.extra.side_effect = RuntimeError("broken module")
        with self.assertLogs(app.app.logger, level="ERROR"):
            self.assertEqual(self.post().status_code, 500)

    def test_long_number(self):
        self.assertEqual(self.post(sample_input="9" * 6000).status_code, 200)


ORIGINAL = app.intelligence
