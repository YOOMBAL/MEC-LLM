# -*- coding: utf-8 -*-
import tempfile
import unittest
from pathlib import Path

from pont_p83_p84 import ErreurPontConceptuel, enregistrer_rapport_p83
from journal_concepts import lire_journal, projeter_statuts


def rapport():
    return {
        "schema": "MEC-LLM-D5-P83-1",
        "empreinte_train": "a" * 64,
        "concepts": [{
            "identifiant": "CAND-001", "formes": ["chat", "chien"],
            "empreinte_evidence": "b" * 64,
        }],
    }


class TestPontP83P84(unittest.TestCase):
    def test_enregistre_proposition_non_validee(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "journal.jsonl"
            r = enregistrer_rapport_p83(rapport(), p, horodatage="2027-01-01T12:00:00Z")
            self.assertEqual(r["nombre_ajoutes"], 1)
            projection = projeter_statuts(lire_journal(p))
            self.assertEqual(projection["CAND-001"]["statut"], "CANDIDAT")

    def test_reexecution_idempotente(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "journal.jsonl"
            enregistrer_rapport_p83(rapport(), p, horodatage="2027-01-01T12:00:00Z")
            r = enregistrer_rapport_p83(rapport(), p, horodatage="2027-01-01T12:01:00Z")
            self.assertEqual(r["nombre_ajoutes"], 0)
            self.assertEqual(r["nombre_deja_presents"], 1)
            self.assertEqual(len(lire_journal(p)), 1)

    def test_refuse_schema_inconnu(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ErreurPontConceptuel):
                enregistrer_rapport_p83({"schema": "autre", "concepts": []},
                                         Path(d) / "j.jsonl",
                                         horodatage="2027-01-01T12:00:00Z")

    def test_refuse_concept_incomplet(self):
        with tempfile.TemporaryDirectory() as d:
            x = rapport()
            x["concepts"][0].pop("empreinte_evidence")
            with self.assertRaises(ErreurPontConceptuel):
                enregistrer_rapport_p83(x, Path(d) / "j.jsonl",
                                         horodatage="2027-01-01T12:00:00Z")


if __name__ == "__main__":
    unittest.main(verbosity=2)
