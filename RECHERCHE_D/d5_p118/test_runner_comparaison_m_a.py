# -*- coding: utf-8 -*-
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "RECHERCHE_D" / "d5_p117"))

from runner_comparaison_m_a import ErreurP118, executer_comparaison_m_a


class TestsP118(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.cases = self.root / "cases.jsonl"
        self.refs = self.root / "references.jsonl"
        self.out = self.root / "resultats"
        self.cases.write_text(
            '{"case_id":"C1","input":"Mamadou dort.","partition":"DEV","category":"TRANSFERT_STRUCTUREL"}\n',
            encoding="utf-8",
        )
        self.refs.write_text(
            '{"case_id":"C1","expected":{"abstain":false,"dimensions":{"D1":{"evenements":[{"verbe":"dormir","agent":"Mamadou"}]}}}}\n',
            encoding="utf-8",
        )

    def tearDown(self):
        self.tmp.cleanup()

    def execute(self, **kwargs):
        args = {
            "cases_path": self.cases,
            "references_path": self.refs,
            "output_dir": self.out,
            "timeout_seconds": 90,
        }
        args.update(kwargs)
        return executer_comparaison_m_a(**args)

    def test_run_executes_both_real_adapters(self):
        result = self.execute()
        self.assertEqual(set(result["report"]["systems"]), {"M", "A"})
        self.assertTrue((self.out / "predictions_M.jsonl").is_file())
        self.assertTrue((self.out / "predictions_A.jsonl").is_file())
        self.assertTrue((self.out / "rapport_dimensionnel_M_A.json").is_file())

    def test_predictions_written_before_references(self):
        result = self.execute()
        order = result["manifest"]["execution_order"]
        self.assertLess(order.index("persistance_et_hashage_predictions_A"),
                        order.index("premiere_lecture_du_fichier_references"))
        self.assertTrue(result["manifest"]["claims"]["references_read_after_both_prediction_files_written"])

    def test_statistical_report_is_written(self):
        result = self.execute()
        path = self.out / "analyse_statistique_M_A.json"
        self.assertTrue(path.is_file())
        saved = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(saved["schema"], "MEC-LLM-D5-P119-v1")
        self.assertEqual(set(saved["systems"]), {"M", "A"})
        self.assertIn("strict_case_correctness", saved["paired_comparisons_M_vs_A"])
        self.assertEqual(result["statistical_report"], saved)

    def test_manifest_hashes_statistical_report(self):
        manifest = self.execute()["manifest"]
        actual = hashlib.sha256(
            (self.out / "analyse_statistique_M_A.json").read_bytes()
        ).hexdigest()
        self.assertEqual(
            manifest["outputs_sha256"]["analyse_statistique_M_A"], actual
        )

    def test_dimension_specific_p_values_are_corrected(self):
        report = self.execute()["statistical_report"]
        control = report["multiple_comparison_control"]
        self.assertEqual(control["method"], "HOLM_BONFERRONI")
        self.assertIn("alpha_reference", control)

    def test_document_bootstrap_report_is_written_and_non_estimable_without_provenance(self):
        result = self.execute()
        path = self.out / "bootstrap_documentaire_M_A.json"
        self.assertTrue(path.is_file())
        saved = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(saved["schema"], "MEC-LLM-D5-P120-v1")
        self.assertEqual(saved["status"], "NON_ESTIMABLE")
        self.assertEqual(saved["reason"], "DOCUMENT_ID_MANQUANT")
        self.assertEqual(result["cluster_report"], saved)

    def test_manifest_hashes_document_bootstrap_report(self):
        manifest = self.execute()["manifest"]
        actual = hashlib.sha256(
            (self.out / "bootstrap_documentaire_M_A.json").read_bytes()
        ).hexdigest()
        self.assertEqual(
            manifest["outputs_sha256"]["bootstrap_documentaire_M_A"], actual
        )

    def test_bootstrap_estimates_when_two_document_ids_are_supplied(self):
        self.cases.write_text(
            '{"case_id":"C1","input":"Mamadou dort.","partition":"DEV",'
            '"category":"TRANSFERT_STRUCTUREL","document_id":"DOC-001"}\n'
            '{"case_id":"C2","input":"Fatou mange.","partition":"DEV",'
            '"category":"TRANSFERT_STRUCTUREL","document_id":"DOC-002"}\n',
            encoding="utf-8",
        )
        self.refs.write_text(
            '{"case_id":"C1","expected":{"abstain":false,"dimensions":{"D1":{"evenements":[{"verbe":"dormir","agent":"Mamadou"}]}}}}\n'
            '{"case_id":"C2","expected":{"abstain":false,"dimensions":{"D1":{"evenements":[{"verbe":"manger","agent":"Fatou"}]}}}}\n',
            encoding="utf-8",
        )
        result = self.execute()
        self.assertEqual(result["cluster_report"]["status"], "ESTIMATED_CLUSTER_BOOTSTRAP")
        self.assertEqual(result["cluster_report"]["cluster_count"], 2)
        self.assertIn("strict_accuracy", result["cluster_report"])

    def test_provenance_status_not_provided_by_default(self):
        self.assertEqual(self.execute()["manifest"]["provenance_P121"]["status"], "NOT_PROVIDED")

    def test_provenance_registry_validates_cases(self):
        import sys
        sys.path.insert(0, str(ROOT / "RECHERCHE_D" / "d5_p121"))
        from test_verifier_provenance_campagne import fixture
        path = self.root / "registry.json"
        path.write_text(json.dumps(fixture()), encoding="utf-8")
        self.cases.write_text('{"case_id":"C1","input":"Mamadou dort.","partition":"DEV","category":"X","document_id":"c"}\n', encoding="utf-8")
        result = self.execute(provenance_registry_path=path)
        self.assertEqual(result["manifest"]["provenance_P121"]["status"], "VERIFIED")

    def test_provenance_rejects_train_document(self):
        import sys
        sys.path.insert(0, str(ROOT / "RECHERCHE_D" / "d5_p121"))
        from test_verifier_provenance_campagne import fixture
        path = self.root / "registry.json"
        path.write_text(json.dumps(fixture()), encoding="utf-8")
        self.cases.write_text('{"case_id":"C1","input":"Mamadou dort.","partition":"DEV","category":"X","document_id":"a"}\n', encoding="utf-8")
        with self.assertRaisesRegex(ErreurP118, "provenance_P121_refusee"):
            self.execute(provenance_registry_path=path)

    def test_document_id_is_metadata_not_predictor_input(self):
        self.cases.write_text(
            '{"case_id":"C1","input":"Mamadou dort.","partition":"DEV",'
            '"category":"TRANSFERT_STRUCTUREL","document_id":"DOC-001"}\n',
            encoding="utf-8",
        )
        result = self.execute()
        self.assertEqual(result["cluster_report"]["reason"], "MOINS_DE_DEUX_DOCUMENTS_INDEPENDANTS")
        for system in ("M", "A"):
            row = json.loads(
                (self.out / f"predictions_{system}.jsonl")
                .read_text(encoding="utf-8").splitlines()[0]
            )
            self.assertNotIn("document_id", row)

    def test_reference_path_not_sent_to_predictors(self):
        manifest = self.execute()["manifest"]
        self.assertFalse(manifest["isolation"]["references_path_passed_to_predictors"])

    def test_os_sandbox_request_fails_closed_when_backend_unavailable(self):
        from unittest.mock import patch
        from runner_comparaison_m_a import ErreurP122
        with patch("runner_comparaison_m_a.construire_commande_bwrap", side_effect=ErreurP122("BWRAP_ABSENT")):
            with self.assertRaisesRegex(ErreurP118, "sandbox_systeme_requis_indisponible"):
                self.execute(require_os_sandbox=True)

    def test_no_network_sandbox_claim(self):
        isolation = self.execute()["manifest"]["isolation"]
        self.assertFalse(isolation["network_disabled"])
        self.assertFalse(isolation["os_sandbox_proven"])

    def test_sha_hashes_match_files(self):
        manifest = self.execute()["manifest"]
        for system in ("M", "A"):
            actual = hashlib.sha256((self.out / f"predictions_{system}.jsonl").read_bytes()).hexdigest()
            self.assertEqual(actual, manifest["predictions_sha256"][system])
        actual_report = hashlib.sha256((self.out / "rapport_dimensionnel_M_A.json").read_bytes()).hexdigest()
        self.assertEqual(actual_report, manifest["outputs_sha256"]["rapport_dimensionnel_M_A"])

    def test_scoring_has_paired_m_a_comparison(self):
        report = self.execute()["report"]
        self.assertIn("A_vs_M", report["paired_comparisons"])
        self.assertTrue(report["paired_comparisons"]["A_vs_M"]["same_case_ids"])

    def test_predictions_include_expected_case_id(self):
        self.execute()
        for system in ("M", "A"):
            rows = [json.loads(line) for line in (self.out / f"predictions_{system}.jsonl").read_text(encoding="utf-8").splitlines()]
            self.assertEqual([row["case_id"] for row in rows], ["C1"])

    def test_categories_are_not_sent_to_adapters(self):
        result = self.execute()
        payload_hash = result["manifest"]["inputs_sha256"]["payload_transmis_aux_predictors"]
        self.assertEqual(len(payload_hash), 64)
        for system in ("M", "A"):
            row = json.loads((self.out / f"predictions_{system}.jsonl").read_text(encoding="utf-8").splitlines()[0])
            self.assertNotIn("category", row)

    def test_reference_mismatch_fails_after_predictions_saved(self):
        self.refs.write_text(
            '{"case_id":"OTHER","expected":{"abstain":true,"dimensions":{}}}\n',
            encoding="utf-8",
        )
        with self.assertRaises(ErreurP118):
            self.execute()
        self.assertTrue((self.out / "predictions_M.jsonl").is_file())
        self.assertTrue((self.out / "predictions_A.jsonl").is_file())

    def test_reference_label_leakage_in_cases_rejected(self):
        self.cases.write_text(
            '{"case_id":"C1","input":"Mamadou dort.","partition":"DEV","category":"X","label":"A"}\n',
            encoding="utf-8",
        )
        with self.assertRaises(ErreurP118):
            self.execute()

    def test_invalid_jsonl_rejected(self):
        self.cases.write_text("{bad json}\n", encoding="utf-8")
        with self.assertRaises(ErreurP118):
            self.execute()

    def test_duplicate_case_id_rejected(self):
        self.cases.write_text(
            '{"case_id":"C1","input":"Mamadou dort.","partition":"DEV","category":"X"}\n'
            '{"case_id":"C1","input":"Fatou court.","partition":"DEV","category":"X"}\n',
            encoding="utf-8",
        )
        with self.assertRaises(ErreurP118):
            self.execute()

    def test_partition_train_rejected(self):
        self.cases.write_text(
            '{"case_id":"C1","input":"Mamadou dort.","partition":"TRAIN","category":"X"}\n',
            encoding="utf-8",
        )
        with self.assertRaises(ErreurP118):
            self.execute()

    def test_same_cases_and_references_path_rejected(self):
        with self.assertRaises(ErreurP118):
            executer_comparaison_m_a(self.cases, self.cases, self.out)

    def test_timeout_out_of_range_rejected(self):
        with self.assertRaises(ErreurP118):
            self.execute(timeout_seconds=0)

    def test_output_folder_not_equal_input_file(self):
        with self.assertRaises(ErreurP118):
            executer_comparaison_m_a(self.cases, self.refs, self.cases)

if __name__ == "__main__":
    unittest.main()
