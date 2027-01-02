# -*- coding: utf-8 -*-
import copy
import unittest

from analyseur_statistique_m_a import (
    ErreurP119, intervalle_wilson, mcnemar_exact_bilateral,
    correction_holm, analyser_statistique_m_a,
)


def report_fixture():
    cases_m = {
        "c1": {"case_correct": True, "dimensions": {"D1": {"ok": True}, "D2": {"ok": True}}},
        "c2": {"case_correct": False, "dimensions": {"D1": {"ok": False}, "D2": {"ok": True}}},
        "c3": {"case_correct": False, "dimensions": {"D2": {"ok": False}}},
        "c4": {"case_correct": True, "dimensions": {}},
    }
    cases_a = {
        "c1": {"case_correct": False, "dimensions": {"D1": {"ok": False}, "D2": {"ok": True}}},
        "c2": {"case_correct": True, "dimensions": {"D1": {"ok": True}, "D2": {"ok": False}}},
        "c3": {"case_correct": False, "dimensions": {"D2": {"ok": True}}},
        "c4": {"case_correct": True, "dimensions": {}},
    }
    def system(cases, strict, fully, passed_d1, total_d1, passed_d2, total_d2):
        return {
            "metrics": {
                "total_cases": 4, "expected_rep_cases": 3,
                "strict_correct_cases": strict, "fully_correct_reps": fully,
                "predicted_rep_cases": 3,
            },
            "dimension_metrics": {
                "D1": {"passed": passed_d1, "total": total_d1, "accuracy": passed_d1/total_d1,
                       "denominator_note": "cas D1"},
                "D2": {"passed": passed_d2, "total": total_d2, "accuracy": passed_d2/total_d2,
                       "denominator_note": "cas D2"},
                "inventions": {"passed": fully, "total": 3, "accuracy": fully/3,
                               "denominator_note": "REP emits"},
            },
            "cases": cases,
        }
    return {
        "schema": "MEC-LLM-D5-P117-v1",
        "systems": {
            "M": system(cases_m, 2, 1, 1, 2, 2, 3),
            "A": system(cases_a, 2, 1, 1, 2, 2, 3),
        },
    }


class TestsP119(unittest.TestCase):
    def test_wilson_zero_total(self):
        r = intervalle_wilson(0, 0)
        self.assertEqual((r["lower"], r["upper"], r["n"]), (0.0, 0.0, 0))

    def test_wilson_all_successes(self):
        r = intervalle_wilson(10, 10)
        self.assertLess(r["lower"], 1.0)
        self.assertEqual(r["upper"], 1.0)

    def test_wilson_all_failures(self):
        r = intervalle_wilson(0, 10)
        self.assertEqual(r["lower"], 0.0)
        self.assertGreater(r["upper"], 0.0)

    def test_wilson_invalid_counts(self):
        with self.assertRaises(ErreurP119):
            intervalle_wilson(4, 3)

    def test_wilson_negative_counts(self):
        with self.assertRaises(ErreurP119):
            intervalle_wilson(-1, 3)

    def test_mcnemar_no_discordance(self):
        self.assertEqual(mcnemar_exact_bilateral(0, 0), 1.0)

    def test_mcnemar_one_direction(self):
        self.assertEqual(mcnemar_exact_bilateral(5, 0), 0.0625)

    def test_mcnemar_balanced(self):
        self.assertEqual(mcnemar_exact_bilateral(2, 2), 1.0)

    def test_holm_adjustment_known_values(self):
        result = correction_holm({"x": 0.01, "y": 0.04, "z": 0.03})
        self.assertAlmostEqual(result["x"], 0.03)
        self.assertAlmostEqual(result["y"], 0.06)
        self.assertAlmostEqual(result["z"], 0.06)

    def test_holm_empty_family(self):
        self.assertEqual(correction_holm({}), {})

    def test_holm_rejects_invalid_p_value(self):
        with self.assertRaises(ErreurP119):
            correction_holm({"bad": 1.2})

    def test_system_confidence_intervals(self):
        result = analyser_statistique_m_a(report_fixture())
        self.assertIn("strict_accuracy_all_cases", result["systems"]["M"]["wilson_95"])
        self.assertIn("D1", result["systems"]["A"]["dimensions"])

    def test_strict_paired_comparison_uses_same_cases(self):
        result = analyser_statistique_m_a(report_fixture())
        strict = result["paired_comparisons_M_vs_A"]["strict_case_correctness"]
        self.assertEqual(strict["n_common_cases"], 4)
        self.assertTrue(strict["M_only_correct"] == 1)
        self.assertTrue(strict["A_only_correct"] == 1)

    def test_dimension_pairwise_excludes_non_applicable_cases(self):
        result = analyser_statistique_m_a(report_fixture())
        d1 = result["paired_comparisons_M_vs_A"]["D1"]
        self.assertEqual(d1["n_common_cases"], 2)
        self.assertEqual(d1["M_only_correct"], 1)
        self.assertEqual(d1["A_only_correct"], 1)

    def test_dimension_comparison_keeps_d2_applicable_cases(self):
        result = analyser_statistique_m_a(report_fixture())
        d2 = result["paired_comparisons_M_vs_A"]["D2"]
        self.assertEqual(d2["n_common_cases"], 3)

    def test_holm_applied_to_all_available_tests(self):
        result = analyser_statistique_m_a(report_fixture())
        control = result["multiple_comparison_control"]
        self.assertEqual(control["family_size"], 3)
        self.assertEqual(set(control["adjusted_p_values"]), {"D1", "D2", "strict_case_correctness"})

    def test_requires_both_systems(self):
        report = report_fixture()
        report["systems"].pop("A")
        with self.assertRaises(ErreurP119):
            analyser_statistique_m_a(report)

    def test_requires_same_case_ids(self):
        report = report_fixture()
        report["systems"]["A"]["cases"].pop("c4")
        with self.assertRaises(ErreurP119):
            analyser_statistique_m_a(report)

    def test_requires_same_applicable_dimensions_per_case(self):
        report = report_fixture()
        report["systems"]["A"]["cases"]["c1"]["dimensions"].pop("D1")
        with self.assertRaises(ErreurP119):
            analyser_statistique_m_a(report)

    def test_rejects_invalid_dimension_result(self):
        report = report_fixture()
        report["systems"]["A"]["cases"]["c1"]["dimensions"]["D1"]["ok"] = "yes"
        with self.assertRaises(ErreurP119):
            analyser_statistique_m_a(report)

    def test_rejects_wrong_schema(self):
        report = report_fixture()
        report["schema"] = "other"
        with self.assertRaises(ErreurP119):
            analyser_statistique_m_a(report)

    def test_does_not_mutate_input(self):
        report = report_fixture()
        before = copy.deepcopy(report)
        analyser_statistique_m_a(report)
        self.assertEqual(report, before)


if __name__ == "__main__":
    unittest.main()
