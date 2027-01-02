# -*- coding: utf-8 -*-
"""Tests unitaires du scoring D5-P56, sur cas synthétiques uniquement."""
import unittest
import hashlib
import json
import tempfile
from pathlib import Path

from scorer_predictions_val import ErreurScoringVAL, calculer_metriques, evaluer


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


    def test_evaluation_complete_sur_paquet_synthetique(self):
        commit = "c" * 40
        with tempfile.TemporaryDirectory() as dossier:
            parent = Path(dossier)
            package = parent / "val_package"
            package.mkdir()
            cases = b'{"case_id":"C1","partition":"transfert_lexical","input":"phrase"}\n'
            refs = b'{"case_id":"C1","expected":{"prediction":"ok","abstain":false}}\n'
            attestation = "Attestation synthétique.".encode("utf-8")
            declarations = {}
            for nom, fichier, contenu in (
                ("cases", "cases.jsonl", cases),
                ("references", "references.jsonl", refs),
                ("attestation", "custodian_attestation.txt", attestation),
            ):
                (package / fichier).write_bytes(contenu)
                declarations[nom] = {
                    "path": fichier,
                    "sha256": hashlib.sha256(contenu).hexdigest(),
                    "byte_size": len(contenu),
                }
            manifeste = {
                "schema_version": "d5-p56-val-1",
                "study_id": "SYNTHETIC-E2E",
                "frozen_commit": commit,
                "sealed_at_utc": "2027-01-01T00:00:00Z",
                "files": declarations,
                "case_count": 1,
                "partition_counts": {
                    "transfert_lexical": 1,
                    "transfert_structurel": 0,
                    "contre_exemples": 0,
                    "ambigu_hors_domaine": 0,
                },
            }
            (package / "manifest.json").write_text(
                json.dumps(manifeste), encoding="utf-8"
            )
            predictions = parent / "predictions.jsonl"
            predictions.write_text(
                '{"case_id":"C1","prediction":"ok","abstain":false,'
                '"rule_ids":["R1"],"evidence_ids":["E1"]}\n',
                encoding="utf-8",
            )
            rapport = evaluer(package, commit, predictions, "MEC-LLM-SYNTHETIC")
            self.assertEqual(rapport["package_integrity"], "verified")
            self.assertEqual(rapport["case_count"], 1)
            self.assertEqual(rapport["metrics"]["global"]["exact_accuracy"], 1.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
