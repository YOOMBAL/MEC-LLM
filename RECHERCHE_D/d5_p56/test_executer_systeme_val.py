# -*- coding: utf-8 -*-
"""Tests synthétiques du lanceur D5-P56 ; aucun moteur réel ni banc VAL."""
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

from executer_systeme_val import ErreurExecutionVAL, executer_systeme


COMMIT = "d" * 40


def creer_paquet(parent: Path) -> Path:
    package = parent / "val_package"
    package.mkdir()
    cases = b'{"case_id":"C1","partition":"transfert_lexical","input":"phrase"}\n'
    refs = b'{"case_id":"C1","expected":{"prediction":"ok","abstain":false}}\n'
    attestation = b"synthetic attestation"
    files = {}
    for nom, fichier, contenu in (
        ("cases", "cases.jsonl", cases),
        ("references", "references.jsonl", refs),
        ("attestation", "custodian_attestation.txt", attestation),
    ):
        (package / fichier).write_bytes(contenu)
        files[nom] = {
            "path": fichier,
            "sha256": hashlib.sha256(contenu).hexdigest(),
            "byte_size": len(contenu),
        }
    manifeste = {
        "schema_version": "d5-p56-val-1",
        "study_id": "SYNTHETIC-RUNNER",
        "frozen_commit": COMMIT,
        "sealed_at_utc": "2027-01-01T00:00:00Z",
        "files": files,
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
    return package


class TestsExecuterSystemeVAL(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.parent = Path(self.tmp.name)
        self.package = creer_paquet(self.parent)
        self.output = self.parent / "predictions.jsonl"

    def tearDown(self):
        self.tmp.cleanup()

    def test_execution_reussie_sans_references_transmises(self):
        code = (
            "import sys,json; "
            "[(lambda x: print(json.dumps({"
            "'case_id':x['case_id'],"
            "'prediction':('expected' in x),"
            "'abstain':False,'rule_ids':['R1'],'evidence_ids':['E1']"
            "}))) (json.loads(l)) for l in sys.stdin]"
        )
        r = executer_systeme(
            self.package, COMMIT, "TEST-SYNTHETIQUE",
            [sys.executable, "-c", code], self.output
        )
        self.assertEqual(r["status"], "predictions_sealed")
        self.assertEqual(r["network_isolation"], "NOT_ENFORCED_BY_THIS_LAUNCHER")
        prediction = json.loads(self.output.read_text(encoding="utf-8"))
        self.assertFalse(prediction["prediction"])

    def test_sortie_manquante_refusee(self):
        with self.assertRaisesRegex(ErreurExecutionVAL, "manquantes"):
            executer_systeme(
                self.package, COMMIT, "EMPTY", [sys.executable, "-c", "pass"],
                self.output
            )

    def test_code_retour_non_nul_refuse(self):
        with self.assertRaisesRegex(ErreurExecutionVAL, "a échoué"):
            executer_systeme(
                self.package, COMMIT, "FAIL",
                [sys.executable, "-c", "raise SystemExit(7)"], self.output
            )

    def test_commande_texte_refusee(self):
        with self.assertRaisesRegex(ErreurExecutionVAL, "liste"):
            executer_systeme(
                self.package, COMMIT, "INVALID", "python -c pass", self.output
            )

    def test_timeout_refuse(self):
        code = "import time; time.sleep(2)"
        with self.assertRaisesRegex(ErreurExecutionVAL, "dépassé"):
            executer_systeme(
                self.package, COMMIT, "TIMEOUT",
                [sys.executable, "-c", code], self.output, timeout_seconds=1
            )


    def test_sortie_dans_paquet_val_refusee(self):
        with self.assertRaisesRegex(ErreurExecutionVAL, "hors du paquet"):
            executer_systeme(
                self.package, COMMIT, "INSIDE",
                [sys.executable, "-c", "pass"],
                self.package / "predictions.jsonl"
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
