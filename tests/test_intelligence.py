import itertools
import json
from pathlib import Path
import unittest

from intelligence import analyze_intelligence


SAMPLES = Path(__file__).resolve().parents[1] / "sample_problems.json"
INPUT_FIELDS = {
    "title", "statement", "input_format", "output_format", "constraints", "sample_input",
    "sample_output", "sample_explanation", "intended_algorithm", "reference_solution", "editorial",
    "test_coverage",
}


def array_problem(**overrides):
    return {
        "statement": "Find the largest sum of a contiguous part of the array.",
        "input_format": "Read n, then n integers a_i.",
        "output_format": "Print the largest sum.",
        "constraints": "1 <= n <= 100000\n-10^9 <= a_i <= 10^9",
        **overrides,
    }


def checks_by_name(report):
    return {check["name"]: check["status"] for check in report["checks"]}


class IntelligenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.samples = json.loads(SAMPLES.read_text(encoding="utf-8"))

    def test_missing_editorial_has_zero_structural_score(self):
        report = analyze_intelligence(array_problem(editorial=" \n"))
        self.assertEqual(report["scores"]["editorial"], 0)
        self.assertEqual(checks_by_name(report)["Editorial presence"], "fail")
        self.assertTrue(any(issue["title"] == "Missing editorial" for issue in report["issues"]))

    def test_missing_complexity_and_proof_are_reported(self):
        report = analyze_intelligence(array_problem(
            editorial="Scan the array from left to right and update the best sum at each index."
        ))
        checks = checks_by_name(report)
        self.assertEqual(checks["Solution explanation"], "pass")
        for missing in ("Time complexity", "Space complexity", "Correctness justification"):
            with self.subTest(missing=missing):
                self.assertEqual(checks[missing], "fail")
        self.assertEqual(checks["Mathematical proof verification"], "unverified")

    def test_listing_candidate_states_does_not_count_as_a_correctness_argument(self):
        report = analyze_intelligence(array_problem(
            editorial="Use dynamic programming to get the answer for all possible states."
        ))
        self.assertEqual(checks_by_name(report)["Correctness justification"], "fail")

    def test_inline_complexity_bounds_without_explanation(self):
        for editorial in ("Time complexity: O(n) and space complexity: O(1).",
                          "It takes O(n) time and O(1) space."):
            with self.subTest(editorial=editorial):
                checks = checks_by_name(analyze_intelligence(array_problem(editorial=editorial)))
                self.assertEqual(checks["Time complexity"], "pass")
                self.assertEqual(checks["Space complexity"], "pass")
                self.assertEqual(checks["Complexity explanation"], "fail")

    def test_algorithm_mismatch_is_a_review_item(self):
        report = analyze_intelligence(array_problem(
            intended_algorithm="Binary search",
            editorial="Use dynamic programming to compute the best sum ending at each array position."
        ))
        self.assertEqual(checks_by_name(report)["Algorithm alignment"], "unverified")
        self.assertTrue(any(issue["title"] == "Possible algorithm mismatch" for issue in report["issues"]))
        self.assertEqual(report["difficulty"]["confidence"], "low")
        self.assertFalse(any("Combining" in reason for reason in report["difficulty"]["reasoning"]))

    def test_assumptions_checked_against_numeric_guarantees(self):
        editorial = "Assume that the array contains nonnegative values."
        signed = analyze_intelligence(array_problem(editorial=editorial))
        nonnegative = analyze_intelligence(array_problem(constraints="1 <= n <= 200\n0 <= a_i <= 100", editorial=editorial))
        self.assertEqual(checks_by_name(signed)["Editorial assumptions"], "unverified")
        self.assertTrue(any(issue["title"] == "Possible unexplained assumption" for issue in signed["issues"]))
        self.assertEqual(checks_by_name(nonnegative)["Editorial assumptions"], "pass")

    def test_signed_boundaries_duplicates_order_and_overflow(self):
        report = analyze_intelligence(array_problem(constraints="1 ≤ n ≤ 10⁵\n−10⁹ ≤ a[i] ≤ 10⁹."))
        checks = checks_by_name(report)
        names = ("Minimum input size", "Maximum input size", "Duplicate values", "Negative values",
                 "Zero values", "Sorted input", "Reverse-sorted input", "Integer overflow")
        for name in names:
            with self.subTest(case=name):
                self.assertIn(f"Edge case: {name}", checks)
        self.assertIn("n = 100,000", next(check["detail"] for check in report["checks"]
                                         if check["name"] == "Edge case: Maximum input size"))

    def test_negative_and_zero_cases_respect_bounds(self):
        for declaration, negative, zero in (
            ("1 <= a_i <= 90", False, False), ("a_i ∈ [0, 90]", False, True),
            ("-90 <= a_i < 0", True, False), ("Array values are positive.", False, False),
            ("1 <= a_i <= 90. All values are nonnegative.", False, False),
        ):
            with self.subTest(declaration=declaration):
                checks = checks_by_name(analyze_intelligence(array_problem(constraints=declaration)))
                self.assertEqual("Edge case: Negative values" in checks, negative)
                self.assertEqual("Edge case: Zero values" in checks, zero)

    def test_bounds_can_be_read_from_the_statement(self):
        report = analyze_intelligence(array_problem(
            statement="Sum the array, where 1 <= n <= 200000 and 1 <= a_i <= 10^9.",
            constraints="", intended_algorithm="Scan the array."
        ))
        self.assertIn("Edge case: Integer overflow", checks_by_name(report))
        self.assertTrue(any("200,000" in reason for reason in report["difficulty"]["reasoning"]))
        self.assertFalse(any(issue["title"] == "Array size limit is unclear" for issue in report["issues"]))

    def test_example_size_is_not_used_as_a_declared_bound(self):
        report = analyze_intelligence(array_problem(
            statement="Sum the array. For example, consider n = 2.", constraints=""
        ))
        self.assertTrue(any(issue["title"] == "Array size limit is unclear" for issue in report["issues"]))

    def test_duplicate_cases_excluded_for_distinct_values(self):
        report = analyze_intelligence(array_problem(constraints="n <= 20. All elements are distinct."))
        self.assertNotIn("Edge case: Duplicate values", checks_by_name(report))

    def test_ordering_cases_are_redundant_when_all_elements_have_a_fixed_value(self):
        report = analyze_intelligence(array_problem(constraints="2 <= n <= 100 and a_i = 1"))
        checks = checks_by_name(report)
        self.assertNotIn("Edge case: Sorted input", checks)
        self.assertNotIn("Edge case: Reverse-sorted input", checks)
        self.assertIn("Edge case: Duplicate values", checks)

    def test_disconnected_graph_only_when_connectivity_is_optional(self):
        problem = {"statement": "Count components in an undirected graph with n vertices."}
        optional = analyze_intelligence(problem)
        expressly_optional = analyze_intelligence(dict(problem, constraints="The graph is not guaranteed to be connected."))
        required = analyze_intelligence(dict(problem, constraints="The graph is guaranteed to be connected."))
        self.assertIn("Edge case: Disconnected graph", checks_by_name(optional))
        self.assertIn("Edge case: Disconnected graph", checks_by_name(expressly_optional))
        self.assertNotIn("Edge case: Disconnected graph", checks_by_name(required))

    def test_difficulty_describes_evidence_and_combined_techniques(self):
        easy, hard = (analyze_intelligence(problem)["difficulty"] for problem in self.samples[1:])
        self.assertLess(easy["rating_min"], hard["rating_min"])
        self.assertLess(easy["rating_max"], hard["rating_max"])
        explanations = " ".join(hard["reasoning"]).lower()
        for feature in ("greedy", "binary search", "combining", "monoton", "200,000", "unofficial"):
            with self.subTest(feature=feature):
                self.assertIn(feature, explanations)

    def test_keywords_in_story_and_rejected_methods_do_not_set_rating(self):
        report = analyze_intelligence({
            "statement": "You discover a graph and a segment tree painted on a wall.",
            "constraints": "1 <= n <= 10^6",
            "editorial": "Do not use dynamic programming to process the graph."
        })
        self.assertEqual(report["difficulty"]["label"], "Unknown")

    def test_direct_arithmetic_is_inferred_from_the_requested_output(self):
        report = analyze_intelligence({"statement": "Print the sum of two integers."})
        self.assertEqual(report["difficulty"]["label"], "Easy")
        self.assertEqual(report["difficulty"]["confidence"], "low")

    def test_insufficient_context_returns_low_confidence_and_nulls(self):
        report = analyze_intelligence({"statement": "Decide if Mia is ready."})
        difficulty = report["difficulty"]
        self.assertEqual(difficulty["label"], "Unknown")
        self.assertEqual(difficulty["confidence"], "low")
        self.assertIsNone(difficulty["rating_min"])
        self.assertIsNone(difficulty["rating_max"])
        self.assertIsNone(report["scores"]["edge_cases"])
        self.assertIsNone(report["scores"]["test_coverage"])
        self.assertTrue(all(score is None for score in analyze_intelligence({})["scores"].values()))

    def test_coverage_distinguishes_reported_omitted_and_undocumented_cases(self):
        report = analyze_intelligence(array_problem(test_coverage=(
            "Includes duplicate values. No maximum input size cases. Stress testing is not covered."
        )))
        checks = checks_by_name(report)
        self.assertEqual(checks["Coverage: Duplicate values"], "pass")
        self.assertEqual(checks["Coverage: Maximum input size"], "fail")
        self.assertEqual(checks["Coverage: Performance stress"], "fail")
        self.assertEqual(checks["Coverage: Minimum input size"], "unverified")
        self.assertEqual(checks["Test suite verification"], "unverified")
        self.assertEqual(report["scores"]["test_coverage"], 11)

    def test_conflicting_coverage_notes_remain_unverified(self):
        report = analyze_intelligence(array_problem(test_coverage="Tests duplicate values. No duplicate cases are covered."))
        self.assertEqual(checks_by_name(report)["Coverage: Duplicate values"], "unverified")

    def test_coverage_distinguishes_future_and_excluded_cases(self):
        report = analyze_intelligence(array_problem(
            test_coverage="Tests sorted input but not duplicate values. Stress tests are planned."
        ))
        checks = checks_by_name(report)
        self.assertEqual(checks["Coverage: Sorted input"], "pass")
        self.assertEqual(checks["Coverage: Duplicate values"], "fail")
        self.assertEqual(checks["Coverage: Performance stress"], "fail")

    def test_coverage_uses_local_negation_and_ignores_input_rules(self):
        report = analyze_intelligence(array_problem(
            test_coverage="No sorted input, includes duplicate values. Zero values are allowed."
        ))
        checks = checks_by_name(report)
        self.assertEqual(checks["Coverage: Sorted input"], "fail")
        self.assertEqual(checks["Coverage: Duplicate values"], "pass")
        self.assertEqual(checks["Coverage: Zero values"], "unverified")

    def test_small_bounds_flag_an_alternative_for_review(self):
        report = analyze_intelligence(array_problem(constraints="1 <= n <= 40", intended_algorithm="Use prefix sums."))
        self.assertTrue(any("slower alternative" in issue["title"] for issue in report["issues"]))
        self.assertEqual(checks_by_name(report)["Unintended solution risks"], "unverified")

    def test_exact_schema_and_json_round_trip(self):
        self.assertEqual(len(self.samples), 3)
        for problem in [*self.samples, array_problem(), {}]:
            with self.subTest(title=problem.get("title", "partial input")):
                if "title" in problem:
                    self.assertEqual(set(problem), INPUT_FIELDS)
                    self.assertTrue(all(isinstance(value, str) for value in problem.values()))
                report = analyze_intelligence(problem)
                self.assertEqual(set(report), {"scores", "difficulty", "issues", "checks"})
                self.assertEqual(report, json.loads(json.dumps(report)))
                self.assertEqual(set(report["scores"]), {"editorial", "edge_cases", "test_coverage"})
                for score in report["scores"].values():
                    if score is not None:
                        self.assertIsInstance(score, int)
                        self.assertIn(score, range(101))
                difficulty = report["difficulty"]
                self.assertEqual(set(difficulty), {"label", "rating_min", "rating_max", "reasoning", "confidence"})
                self.assertIsInstance(difficulty["label"], str)
                self.assertIsInstance(difficulty["reasoning"], list)
                self.assertTrue(all(isinstance(reason, str) for reason in difficulty["reasoning"]))
                self.assertIn(difficulty["confidence"], {"low", "medium", "high"})
                if difficulty["label"] != "Unknown":
                    self.assertIsInstance(difficulty["rating_min"], int)
                    self.assertIsInstance(difficulty["rating_max"], int)
                    self.assertLessEqual(difficulty["rating_min"], difficulty["rating_max"])
                for issue in report["issues"]:
                    self.assertEqual(set(issue), {"severity", "category", "title", "evidence", "recommendation"})
                    self.assertIn(issue["severity"], {"high", "medium", "low"})
                    self.assertTrue(all(isinstance(value, str) for value in issue.values()))
                for check in report["checks"]:
                    self.assertEqual(set(check), {"name", "status", "detail"})
                    self.assertIn(check["status"], {"pass", "fail", "unverified"})
                    self.assertTrue(all(isinstance(value, str) for value in check.values()))

    def test_demo_samples_by_enumerating_cuts(self):
        draft, corrected, challenge = self.samples
        self.assertEqual(draft["sample_input"], corrected["sample_input"])
        n, *values = map(int, corrected["sample_input"].split())
        self.assertEqual(n, len(values))
        self.assertTrue(2 <= n <= 200000 and all(-10**9 <= value <= 10**9 for value in values))
        best = min((abs(sum(values[:cut]) - sum(values[cut:])), cut) for cut in range(1, n))
        corrected_cut, corrected_difference = map(int, corrected["sample_output"].split())
        self.assertEqual((corrected_difference, corrected_cut), best)
        draft_cut, draft_difference = map(int, draft["sample_output"].split())
        self.assertNotEqual(draft_difference, abs(sum(values[:draft_cut]) - sum(values[draft_cut:])))

        n, k, *values = map(int, challenge["sample_input"].split())
        self.assertEqual(n, len(values))
        self.assertTrue(1 <= k <= n <= 200000 and all(0 <= value <= 10**9 for value in values))
        best = min(max(sum(values[start:end]) for start, end in itertools.pairwise((0, *cuts, n)))
                   for cut_count in range(k) for cuts in itertools.combinations(range(1, n), cut_count))
        self.assertEqual(int(challenge["sample_output"]), best)

    def test_reference_code_has_no_effect(self):
        problem = array_problem()
        self.assertEqual(analyze_intelligence(problem), analyze_intelligence(dict(
            problem, reference_solution="raise RuntimeError('This submitted text must never be run')"
        )))


if __name__ == "__main__":
    unittest.main()
