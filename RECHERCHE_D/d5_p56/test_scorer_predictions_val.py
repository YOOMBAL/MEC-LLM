# -*- coding: utf-8 -*-
"""Tests unitaires du scoring D5-P56, sur cas synthétiques uniquement."""
import unittest

from scorer_predictions_val import ErreurScoringVAL, calculer_metriques


class TestsScoringPredictionsVAL(unittest.TestCase):
    def setUp(self):
        self.cases = [
            {"case_id": "C1", "partition": "transfert_lexical", "input": "A"},
            {"case_id": "C2", "partition": "transfert_lexical", "input": "B"},
            {"case_id": "C3", "partition": "ambigu_hors_domaine", "input": "C"},
            {"case_id": "C4", "partition": "ambigu_hors_domaine", "input": "D"},
        ]
        self.references = [
            {"case_id": "C1", "expected": {"prediction": "A", "abstain": False}},
            {"case_id": "C2", "expected": {"prediction": "B", "abstain": False}},
            {"case_id": "C3", "expected": {"prediction": None, "abstain": True}},
            {"case_id": "C4", "expected": {"prediction": None, "abstain": True}},
        ]
        self.predictions = [
            {"case_id": "C1", "prediction": "A", "abstain": False,
             "rule_ids": ["R1"], "evidence_ids": ["E1"]},
            {"case_id": "C2", "prediction": "C", "abstain": False,
             "rule_ids": ["R1"], "evidence_ids": []},
            {"case_id": "C3", "prediction": None, "abstain": True,
             "rule_ids": [], "evidence_ids": []},
            {"case_id": "C4", "prediction": "fabricated", "abstain": False,
             "rule_ids": [], "evidence_ids": []},
        ]

    def test_metriques_globales_exactes(self):
        r = calculer_metriques(self.cases, self.references, self.predictions)["global"]
        self.assertEqual(r["total"], 4)
        self.assertEqual(r["exact_matches"], 2)
        self.assertEqual(r["abstentions"], 1)
        self.assertEqual(r["false_assertions"], 1)
        self.assertAlmostEqual(r["exact_accuracy"], 0.5)
        self.assertAlmostEqual(r["coverage"], 0.75)
        self.assertAlmostEqual(r["selective_exact_accuracy"], 1 / 3)
        self.assertAlmostEqual(r["false_assertion_rate"], 0.5)
        self.assertAlmostEqual(r["traceability_rate"], 1 / 3)

    def test_metriques_par_partition(self):
        r = calculer_metriques(self.cases, self.references, self.predictions)
        self.assertEqual(r["transfert_lexical"]["total"], 2)
        self.assertEqual(r["transfert_lexical"]["exact_matches"], 1)
        self.assertEqual(r["ambigu_hors_domaine"]["false_assertions"], 1)

    def test_prediction_manquante_refusee(self):
        with self.assertRaisesRegex(ErreurScoringVAL, "manquantes"):
            calculer_metriques(self.cases, self.references, self.predictions[:-1])

    def test_abstention_non_booleenne_refusee(self):
        preds = [dict(x) for x in self.predictions]
        preds[0]["abstain"] = "false"
        with self.assertRaisesRegex(ErreurScoringVAL, "booléen"):
            calculer_metriques(self.cases, self.references, preds)

    def test_reference_incomplete_refusee(self):
        refs = [dict(x) for x in self.references]
        refs[0] = {"case_id": "C1", "expected": {"prediction": "A"}}
        with self.assertRaisesRegex(ErreurScoringVAL, "expected"):
            calculer_metriques(self.cases, refs, self.predictions)


if __name__ == "__main__":
    unittest.main(verbosity=2)
