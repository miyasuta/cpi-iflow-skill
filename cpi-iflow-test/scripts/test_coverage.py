"""Tests for report_coverage.py. Run: python3 -m unittest discover -s cpi-iflow-test/scripts"""
import unittest

from report_coverage import compute, parse_report, render, summary_line

REPORT = """# Demo: test report

## Cases

| ID | Result | Evidence | Notes |
|---|---|---|---|
| E2E-1 | Pass | 200 | |
| E2E-2 | Fail | 503 | |
| E2E-3 | Not run | — | manual |

## Coverage: design rows

| Kind | Design row | Cases |
|---|---|---|
| Route | 4 → 7 (read) | E2E-1 |
| Route | 4 → 5 (write) | E2E-1, E2E-2 |
| Errors | 1 | E2E-2 |
| Errors | 4 | E2E-3 |
| Message log | SAP_Sender | — |

## Coverage: iFlow

| Kind | Item | In design | Cases |
|---|---|---|---|
| Step | 2 setLogIdentifiers | yes | E2E-1, E2E-2 |
| Step | 9 debugLog | no | — |
| Route | 4 read | yes | E2E-1 |
"""


class CoverageTest(unittest.TestCase):
    def test_should_count_design_rows_run_and_passed_per_kind(self):
        c = compute(parse_report(REPORT))
        self.assertEqual(c["design"]["Route"], (2, 2, 1))
        self.assertEqual(c["design"]["Errors"], (2, 1, 0))
        self.assertEqual(c["design"]["Message log"], (1, 0, 0))
        self.assertEqual(c["design"]["All"], (5, 3, 1))

    def test_should_count_iflow_items_observed_per_kind(self):
        c = compute(parse_report(REPORT))
        self.assertEqual(c["iflow"]["Step"], (2, 1))
        self.assertEqual(c["iflow"]["Route"], (1, 1))
        self.assertEqual(c["iflow"]["All"], (3, 2))
        self.assertEqual(c["iflow_not_run"], ["Step 9 debugLog"])
        self.assertEqual(c["iflow_not_in_design"], ["Step 9 debugLog"])

    def test_should_render_percentages(self):
        out = render(compute(parse_report(REPORT)))
        self.assertIn("| Design rows | Route | 2 | 2 (100%) | 1 (50%) |", out)
        self.assertIn("| iFlow | Step | 2 | 1 (50%) | |", out)

    def test_should_fail_on_unknown_case_id(self):
        bad = REPORT.replace("| Errors | 1 | E2E-2 |", "| Errors | 1 | E2E-9 |")
        with self.assertRaises(ValueError):
            compute(parse_report(bad))

    def test_should_report_missing_iflow_table_as_none(self):
        no_iflow = REPORT.split("## Coverage: iFlow")[0]
        c = compute(parse_report(no_iflow))
        self.assertIsNone(c["iflow"])
        self.assertIn("iFlow coverage: not computed", render(c))

    def test_should_treat_iflow_section_without_table_as_not_computed(self):
        text = REPORT.split("## Coverage: iFlow")[0] + "## Coverage: iFlow\n\nNot computed: log level INFO.\n"
        c = compute(parse_report(text))
        self.assertIsNone(c["iflow"])
        self.assertIn("iFlow coverage: not computed", render(c))

    def test_should_give_the_header_summary_line(self):
        c = compute(parse_report(REPORT))
        self.assertEqual(summary_line(c), "- Coverage: design rows 3/5 run, 1/5 passed; iFlow 2/3 run")

    def test_should_say_not_computed_in_the_summary_line_without_iflow_table(self):
        c = compute(parse_report(REPORT.split("## Coverage: iFlow")[0]))
        self.assertEqual(
            summary_line(c),
            "- Coverage: design rows 3/5 run, 1/5 passed; iFlow not computed (see '## Coverage: iFlow')",
        )


if __name__ == "__main__":
    unittest.main()
