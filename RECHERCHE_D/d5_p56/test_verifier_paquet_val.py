# -*- coding: utf-8 -*-
"""Tests synthétiques internes du vérificateur D5-P56 (aucune donnée VAL réelle)."""
from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from verifier_paquet_val import ErreurPaquetVAL, SCHEMA_VERSION, verifier_paquet


COMMIT = "a" * 40


def ecrire(path: Path, contenu: bytes) -> dict:
    path.write_bytes(contenu)
    return {
        "path": path.name,
        "sha256": hashlib.sha256(contenu).hexdigest(),
        "byte_size": len(contenu),
    }


class TestsVerificateurPaquetVAL(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        cases = (
            b'{"case_id":"C1","partition":"transfert_lexical","input":"phrase A"}\n'
            b'{"case_id":"C2","partition":"contre_exemples","input":"phrase B"}\n'
        )
        refs = (
            b'{"case_id":"C1","expected":{"role":"agent"}}\n'
            b'{"case_id":"C2","expected":{"role":"patient"}}\n'
        )
        att = "Attestation synthétique de test, sans valeur scientifique.".encode()
        files = {
            "cases": ecrire(self.root / "cases.jsonl", cases),
            "references": ecrire(self.root / "references.jsonl", refs),
            "attestation": ecrire(self.root / "custodian_attestation.txt", att),
        }
        self.manifest = {
            "schema_version": SCHEMA_VERSION,
            "study_id": "SYNTHETIC-UNIT-TEST",
            "frozen_commit": COMMIT,
            "sealed_at_utc": "2027-01-01T00:00:00Z",
            "files": files,
            "case_count": 2,
            "partition_counts": {
                "transfert_lexical": 1,
                "transfert_structurel": 0,
                "contre_exemples": 1,
                "ambigu_hors_domaine": 0,
            },
        }
        self._ecrire_manifeste()

    def tearDown(self):
        self.tmp.cleanup()

    def _ecrire_manifeste(self):
        (self.root / "manifest.json").write_text(
            json.dumps(self.manifest, ensure_ascii=False), encoding="utf-8"
        )

    def test_paquet_valide(self):
        r = verifier_paquet(self.root, COMMIT)
        self.assertEqual(r["status"], "integrity_ok")
        self.assertEqual(r["case_count"], 2)

    def test_octet_modifie_refuse(self):
        with (self.root / "cases.jsonl").open("ab") as f:
            f.write(b" ")
        with self.assertRaisesRegex(ErreurPaquetVAL, "Intégrité incorrecte"):
            verifier_paquet(self.root, COMMIT)

    def test_commit_different_refuse(self):
        with self.assertRaisesRegex(ErreurPaquetVAL, "commit"):
            verifier_paquet(self.root, "b" * 40)

    def test_identifiant_duplique_refuse(self):
        contenu = (
            b'{"case_id":"C1","partition":"transfert_lexical","input":"A"}\n'
            b'{"case_id":"C1","partition":"contre_exemples","input":"B"}\n'
        )
        declaration = self.manifest["files"]["cases"]
        declaration["sha256"] = hashlib.sha256(contenu).hexdigest()
        declaration["byte_size"] = len(contenu)
        (self.root / "cases.jsonl").write_bytes(contenu)
        self._ecrire_manifeste()
        with self.assertRaisesRegex(ErreurPaquetVAL, "dupliqué"):
            verifier_paquet(self.root, COMMIT)

    def test_chemin_parent_refuse(self):
        self.manifest["files"]["cases"]["path"] = "../cases.jsonl"
        self._ecrire_manifeste()
        with self.assertRaisesRegex(ErreurPaquetVAL, "dangereux"):
            verifier_paquet(self.root, COMMIT)

    def test_fichier_non_declare_refuse_en_mode_strict(self):
        (self.root / "surplus.txt").write_text("extra", encoding="utf-8")
        with self.assertRaisesRegex(ErreurPaquetVAL, "non déclarés"):
            verifier_paquet(self.root, COMMIT, strict=True)

    def test_fichier_surplus_accepte_si_mode_non_strict(self):
        (self.root / "surplus.txt").write_text("extra", encoding="utf-8")
        r = verifier_paquet(self.root, COMMIT, strict=False)
        self.assertEqual(r["status"], "integrity_ok")

    def test_partition_inconnue_refuse(self):
        contenu = b'{"case_id":"C1","partition":"inventee","input":"A"}\n'
        declaration = self.manifest["files"]["cases"]
        declaration["sha256"] = hashlib.sha256(contenu).hexdigest()
        declaration["byte_size"] = len(contenu)
        (self.root / "cases.jsonl").write_bytes(contenu)
        refs = b'{"case_id":"C1","expected":{"role":"agent"}}\n'
        ref_decl = self.manifest["files"]["references"]
        ref_decl["sha256"] = hashlib.sha256(refs).hexdigest()
        ref_decl["byte_size"] = len(refs)
        (self.root / "references.jsonl").write_bytes(refs)
        self.manifest["case_count"] = 1
        self._ecrire_manifeste()
        with self.assertRaisesRegex(ErreurPaquetVAL, "Partition inconnue"):
            verifier_paquet(self.root, COMMIT)


    def test_partition_de_type_invalide_refuse_sans_exception_python(self):
        contenu = b'{"case_id":"C1","partition":["transfert_lexical"],"input":"A"}\\n'
        declaration = self.manifest["files"]["cases"]
        declaration["sha256"] = hashlib.sha256(contenu).hexdigest()
        declaration["byte_size"] = len(contenu)
        (self.root / "cases.jsonl").write_bytes(contenu)
        refs = b'{"case_id":"C1","expected":{"role":"agent"}}\\n'
        ref_decl = self.manifest["files"]["references"]
        ref_decl["sha256"] = hashlib.sha256(refs).hexdigest()
        ref_decl["byte_size"] = len(refs)
        (self.root / "references.jsonl").write_bytes(refs)
        self.manifest["case_count"] = 1
        self._ecrire_manifeste()
        with self.assertRaisesRegex(ErreurPaquetVAL, "Partition inconnue"):
            verifier_paquet(self.root, COMMIT)

    def test_reference_sans_expected_refuse(self):
        refs = b'{"case_id":"C1"}\\n{"case_id":"C2","expected":{"role":"patient"}}\\n'
        declaration = self.manifest["files"]["references"]
        declaration["sha256"] = hashlib.sha256(refs).hexdigest()
        declaration["byte_size"] = len(refs)
        (self.root / "references.jsonl").write_bytes(refs)
        self._ecrire_manifeste()
        with self.assertRaisesRegex(ErreurPaquetVAL, "expected"):
            verifier_paquet(self.root, COMMIT)


if __name__ == "__main__":
    unittest.main(verbosity=2)
