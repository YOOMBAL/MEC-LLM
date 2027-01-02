# -*- coding: utf-8 -*-
import copy
import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "V61_EXPERIMENTAL" / "modules"))
sys.path.insert(0, str(ROOT / "RECHERCHE_D" / "d5_p115"))
sys.path.insert(0, str(ROOT / "RECHERCHE_D" / "d5_p116"))

from adaptateur_mec_v61 import predire_cas as predire_m
from adaptateur_ablation_morphologie_v61 import predire_cas_ablation as predire_a
from evaluateur_dimensions_rep import ErreurP117, evaluer_systeme, evaluer_systemes


def fixture():
    case = {
        "case_id": "C1",
        "input": "Fatou a lavé les habits.",
        "partition": "DEV",
        "category": "TRANSFERT_LEXICAL",
    }
    # Référence rédigée indépendamment des sorties des systèmes.
    references = [{
        "case_id": "C1",
        "expected": {
            "abstain": False,
            "dimensions": {
                "D1": {"evenements": [{
                    "verbe": "laver", "agent": "Fatou", "patient": "habits"
                }]},
                "D4": {"evenements": [{
                    "verbe": "laver", "temps": "passe_compose", "etat": "termine"
                }]},
            },
        },
    }]
    prediction_m = [predire_m({"case_id": "C1", "input": case["input"]})]
    prediction_a = [predire_a({"case_id": "C1", "input": case["input"]})]
    return [case], references, prediction_m, prediction_a


class TestsP117(unittest.TestCase):
    def setUp(self):
        self.cases, self.refs, self.m, self.a = fixture()

    def test_moteur_m_score_rep_sur_d1_d4(self):
        report = evaluer_systeme(self.cases, self.refs, self.m, "M")
        self.assertEqual(report["metrics"]["total_cases"], 1)
        self.assertIn("D1", report["dimension_metrics"])
        self.assertIn("D4", report["dimension_metrics"])
        self.assertTrue(report["cases"]["C1"]["structure_valid"])

    def test_moteur_a_score_sur_meme_reference(self):
        report = evaluer_systeme(self.cases, self.refs, self.a, "A")
        self.assertEqual(report["metrics"]["total_cases"], 1)
        self.assertIn("D1", report["dimension_metrics"])

    def test_comparaison_m_a_appariee(self):
        report = evaluer_systemes(
            self.cases, self.refs, {"M": self.m, "A": self.a}
        )
        self.assertIn("A_vs_M", report["paired_comparisons"])
        self.assertTrue(report["paired_comparisons"]["M_vs_A"]["same_case_ids"])

    def test_dimensions_absentes_pas_dans_denominateur(self):
        refs = copy.deepcopy(self.refs)
        refs[0]["expected"]["dimensions"] = {"D1": self.refs[0]["expected"]["dimensions"]["D1"]}
        report = evaluer_systeme(self.cases, refs, self.m, "M")
        self.assertNotIn("D4", report["dimension_metrics"])

    def test_mauvais_evenement_est_echec_d1(self):
        refs = copy.deepcopy(self.refs)
        refs[0]["expected"]["dimensions"]["D1"]["evenements"][0]["verbe"] = "manger"
        report = evaluer_systeme(self.cases, refs, self.m, "M")
        self.assertFalse(report["cases"]["C1"]["dimensions"]["D1"]["ok"])
        self.assertEqual(report["metrics"]["fully_correct_reps"], 0)

    def test_temps_est_note_separement_d4(self):
        refs = copy.deepcopy(self.refs)
        refs[0]["expected"]["dimensions"]["D4"]["evenements"][0]["temps"] = "present"
        report = evaluer_systeme(self.cases, refs, self.m, "M")
        self.assertFalse(report["cases"]["C1"]["dimensions"]["D4"]["ok"])

    def test_structure_rep_invalide_est_refusee(self):
        pred = copy.deepcopy(self.m)
        pred[0]["prediction"] = {"entites": [], "evenements": []}
        report = evaluer_systeme(self.cases, self.refs, pred, "M")
        self.assertFalse(report["cases"]["C1"]["structure_valid"])
        self.assertEqual(report["metrics"]["structure_valid_reps"], 0)

    def test_false_abstention_counted_separately(self):
        pred = [{"case_id": "C1", "prediction": None, "abstain": True,
                 "rule_ids": [], "evidence_ids": []}]
        report = evaluer_systeme(self.cases, self.refs, pred, "M")
        self.assertEqual(report["metrics"]["false_abstentions"], 1)
        self.assertEqual(report["metrics"]["fully_correct_reps"], 0)

    def test_correct_abstention(self):
        refs = [{"case_id": "C1", "expected": {"abstain": True, "dimensions": {}}}]
        pred = [{"case_id": "C1", "prediction": None, "abstain": True,
                 "rule_ids": [], "evidence_ids": []}]
        report = evaluer_systeme(self.cases, refs, pred, "M")
        self.assertEqual(report["metrics"]["correct_abstentions"], 1)
        self.assertEqual(report["metrics"]["strict_correct_cases"], 1)

    def test_false_assertion_on_expected_abstention(self):
        refs = [{"case_id": "C1", "expected": {"abstain": True, "dimensions": {}}}]
        pred = self.m
        report = evaluer_systeme(self.cases, refs, pred, "M")
        self.assertEqual(report["metrics"]["false_assertions"], 1)

    def test_invention_metric_present(self):
        report = evaluer_systeme(self.cases, self.refs, self.m, "M")
        self.assertIn("inventions", report["dimension_metrics"])
        self.assertEqual(report["dimension_metrics"]["inventions"]["total"], 1)

    def test_unknown_metric_present(self):
        report = evaluer_systeme(self.cases, self.refs, self.m, "M")
        self.assertIn("unknowns", report["dimension_metrics"])

    def test_reference_id_mismatch(self):
        refs = [{"case_id": "OTHER", "expected": {"abstain": True, "dimensions": {}}}]
        with self.assertRaises(ErreurP117):
            evaluer_systeme(self.cases, refs, self.m, "M")

    def test_prediction_id_mismatch(self):
        pred = copy.deepcopy(self.m)
        pred[0]["case_id"] = "OTHER"
        with self.assertRaises(ErreurP117):
            evaluer_systeme(self.cases, self.refs, pred, "M")

    def test_duplicate_cases_rejected(self):
        with self.assertRaises(ErreurP117):
            evaluer_systeme(self.cases + self.cases, self.refs, self.m, "M")

    def test_duplicate_predictions_rejected(self):
        with self.assertRaises(ErreurP117):
            evaluer_systeme(self.cases, self.refs, self.m + self.m, "M")

    def test_reference_schema_extra_key_rejected(self):
        refs = copy.deepcopy(self.refs)
        refs[0]["expected"]["gold"] = "private"
        with self.assertRaises(ErreurP117):
            evaluer_systeme(self.cases, refs, self.m, "M")

    def test_case_reference_leakage_rejected(self):
        cases = copy.deepcopy(self.cases)
        cases[0]["expected"] = {"abstain": False}
        with self.assertRaises(ErreurP117):
            evaluer_systeme(cases, self.refs, self.m, "M")

    def test_prediction_extra_key_rejected(self):
        pred = copy.deepcopy(self.m)
        pred[0]["reference"] = "A"
        with self.assertRaises(ErreurP117):
            evaluer_systeme(self.cases, self.refs, pred, "M")

    def test_unknown_dimension_rejected(self):
        refs = copy.deepcopy(self.refs)
        refs[0]["expected"]["dimensions"]["D9"] = {"something": []}
        with self.assertRaises(ErreurP117):
            evaluer_systeme(self.cases, refs, self.m, "M")

    def test_dimension_field_type_rejected(self):
        refs = copy.deepcopy(self.refs)
        refs[0]["expected"]["dimensions"]["D1"]["evenements"] = {}
        with self.assertRaises(ErreurP117):
            evaluer_systeme(self.cases, refs, self.m, "M")

    def test_partition_train_rejected(self):
        cases = copy.deepcopy(self.cases)
        cases[0]["partition"] = "TRAIN"
        with self.assertRaises(ErreurP117):
            evaluer_systeme(cases, self.refs, self.m, "M")

    def test_multi_rep_prediction_rejected(self):
        pred = copy.deepcopy(self.m)
        pred[0]["prediction"] = [pred[0]["prediction"]]
        with self.assertRaises(ErreurP117):
            evaluer_systeme(self.cases, self.refs, pred, "M")

    def test_systemes_identiques_et_meme_reference(self):
        reports = evaluer_systemes(
            self.cases, self.refs, {"M": self.m, "M-copy": copy.deepcopy(self.m)}
        )
        paired = reports["paired_comparisons"]["M_vs_M-copy"]
        self.assertEqual(paired["discordant_cases"], 0)
        self.assertEqual(paired["difference_strict_accuracy_left_minus_right"], 0.0)

    def test_must_have_two_systems(self):
        with self.assertRaises(ErreurP117):
            evaluer_systemes(self.cases, self.refs, {"M": self.m})

if __name__ == "__main__":
    unittest.main()
