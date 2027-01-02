# -*- coding: utf-8 -*-
import copy
import unittest
from analyseur_bootstrap_documents import (
    ErreurP120, analyser_bootstrap_documents,
)

def p117_fixture():
    m = {
        "c1": {"case_correct": True, "dimensions": {"D1": {"ok": True}, "D2": {"ok": True}}},
        "c2": {"case_correct": False, "dimensions": {"D1": {"ok": False}, "D2": {"ok": True}}},
        "c3": {"case_correct": False, "dimensions": {"D2": {"ok": False}}},
        "c4": {"case_correct": True, "dimensions": {}},
    }
    a = {
        "c1": {"case_correct": False, "dimensions": {"D1": {"ok": False}, "D2": {"ok": True}}},
        "c2": {"case_correct": True, "dimensions": {"D1": {"ok": True}, "D2": {"ok": False}}},
        "c3": {"case_correct": False, "dimensions": {"D2": {"ok": True}}},
        "c4": {"case_correct": True, "dimensions": {}},
    }
    def system(cases):
        return {
            "metrics": {
                "total_cases": 4, "expected_rep_cases": 3,
                "strict_correct_cases": sum(x["case_correct"] for x in cases.values()),
                "fully_correct_reps": 1, "predicted_rep_cases": 3,
            },
            "dimension_metrics": {
                "D1": {"passed": 1, "total": 2, "accuracy": 0.5},
                "D2": {"passed": 2, "total": 3, "accuracy": 2/3},
            },
            "cases": cases,
        }
    return {"schema": "MEC-LLM-D5-P117-v1",
            "systems": {"M": system(m), "A": system(a)}}

DOCS = {"c1": "doc-A", "c2": "doc-A", "c3": "doc-B", "c4": "doc-B"}


class TestsP120(unittest.TestCase):
    def test_cluster_bootstrap_estimable(self):
        result = analyser_bootstrap_documents(p117_fixture(), DOCS, n_bootstrap=200, seed=17)
        self.assertEqual(result["status"], "ESTIMATED_CLUSTER_BOOTSTRAP")
        self.assertEqual(result["cluster_count"], 2)
        self.assertEqual(result["case_count"], 4)

    def test_resampling_unit_is_document(self):
        result = analyser_bootstrap_documents(p117_fixture(), DOCS, n_bootstrap=200, seed=17)
        self.assertEqual(result["methodology"]["unit_of_resampling"], "DOCUMENT")
        self.assertEqual(result["cluster_sizes"], {"doc-A": 2, "doc-B": 2})

    def test_wilson_like_cluster_ci_bounds_in_unit_interval(self):
        result = analyser_bootstrap_documents(p117_fixture(), DOCS, n_bootstrap=200, seed=17)
        ci = result["strict_accuracy"]["M"]["bootstrap_95"]
        self.assertGreaterEqual(ci["lower"], 0)
        self.assertLessEqual(ci["upper"], 1)
        self.assertGreaterEqual(ci["valid_replicates"], 100)

    def test_cluster_difference_bounds(self):
        result = analyser_bootstrap_documents(p117_fixture(), DOCS, n_bootstrap=200, seed=17)
        ci = result["strict_accuracy"]["M_minus_A"]["bootstrap_95"]
        self.assertGreaterEqual(ci["lower"], -1)
        self.assertLessEqual(ci["upper"], 1)

    def test_dimension_bootstrap_only_uses_applicable_cases(self):
        result = analyser_bootstrap_documents(p117_fixture(), DOCS, n_bootstrap=200, seed=17)
        self.assertEqual(result["by_dimension"]["D1"]["M"]["applicable_cases"], 2)
        self.assertEqual(result["by_dimension"]["D2"]["M"]["applicable_cases"], 3)

    def test_deterministic_for_same_seed(self):
        first = analyser_bootstrap_documents(p117_fixture(), DOCS, n_bootstrap=200, seed=123)
        second = analyser_bootstrap_documents(p117_fixture(), DOCS, n_bootstrap=200, seed=123)
        self.assertEqual(first, second)

    def test_different_seed_changes_draws_when_sample_large(self):
        first = analyser_bootstrap_documents(p117_fixture(), DOCS, n_bootstrap=200, seed=1)
        second = analyser_bootstrap_documents(p117_fixture(), DOCS, n_bootstrap=200, seed=99)
        self.assertNotEqual(
            first["strict_accuracy"]["M"]["bootstrap_95"],
            second["strict_accuracy"]["M"]["bootstrap_95"],
        )

    def test_missing_document_mapping_non_estimable(self):
        result = analyser_bootstrap_documents(p117_fixture(), None)
        self.assertEqual(result["status"], "NON_ESTIMABLE")
        self.assertEqual(result["reason"], "DOCUMENT_ID_MANQUANT")

    def test_incomplete_document_mapping_non_estimable(self):
        result = analyser_bootstrap_documents(p117_fixture(), {"c1": "doc-A"})
        self.assertEqual(result["status"], "NON_ESTIMABLE")
        self.assertEqual(result["reason"], "DOCUMENT_ID_INCOMPLET_OU_SUPPLEMENTAIRE")

    def test_single_document_non_estimable(self):
        mapping = {cid: "only-doc" for cid in DOCS}
        result = analyser_bootstrap_documents(p117_fixture(), mapping)
        self.assertEqual(result["status"], "NON_ESTIMABLE")
        self.assertEqual(result["reason"], "MOINS_DE_DEUX_DOCUMENTS_INDEPENDANTS")

    def test_blank_document_id_rejected(self):
        mapping = dict(DOCS)
        mapping["c1"] = " "
        with self.assertRaises(ErreurP120):
            analyser_bootstrap_documents(p117_fixture(), mapping)

    def test_report_schema_rejected(self):
        report = p117_fixture()
        report["schema"] = "other"
        with self.assertRaises(ErreurP120):
            analyser_bootstrap_documents(report, DOCS)

    def test_missing_system_rejected(self):
        report = p117_fixture()
        report["systems"].pop("A")
        with self.assertRaises(ErreurP120):
            analyser_bootstrap_documents(report, DOCS)

    def test_different_case_ids_rejected(self):
        report = p117_fixture()
        report["systems"]["A"]["cases"].pop("c4")
        with self.assertRaises(ErreurP120):
            analyser_bootstrap_documents(report, DOCS)

    def test_mismatched_dimension_applicability_rejected(self):
        report = p117_fixture()
        report["systems"]["A"]["cases"]["c1"]["dimensions"].pop("D1")
        with self.assertRaises(ErreurP120):
            analyser_bootstrap_documents(report, DOCS)

    def test_invalid_case_correct_rejected(self):
        report = p117_fixture()
        report["systems"]["A"]["cases"]["c1"]["case_correct"] = "yes"
        with self.assertRaises(ErreurP120):
            analyser_bootstrap_documents(report, DOCS)

    def test_invalid_n_bootstrap_low_rejected(self):
        with self.assertRaises(ErreurP120):
            analyser_bootstrap_documents(p117_fixture(), DOCS, n_bootstrap=99)

    def test_invalid_n_bootstrap_high_rejected(self):
        with self.assertRaises(ErreurP120):
            analyser_bootstrap_documents(p117_fixture(), DOCS, n_bootstrap=20001)

    def test_invalid_seed_type_rejected(self):
        with self.assertRaises(ErreurP120):
            analyser_bootstrap_documents(p117_fixture(), DOCS, seed=True)

    def test_input_report_not_mutated(self):
        report = p117_fixture()
        before = copy.deepcopy(report)
        analyser_bootstrap_documents(report, DOCS, n_bootstrap=200, seed=17)
        self.assertEqual(report, before)


if __name__ == "__main__":
    unittest.main()
