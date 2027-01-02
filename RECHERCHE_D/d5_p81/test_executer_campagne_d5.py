# -*- coding: utf-8 -*-
import json
import tempfile
import unittest
from pathlib import Path

from executer_campagne_d5 import (
    ErreurCampagneD5,
    ecrire_rapport_campagne,
    executer_campagne_d5,
    verifier_rapport_campagne,
)


def documents_fixture():
    return [
        {
            "document_id": "doc-01",
            "titre": "Fixture un",
            "createur": "Équipe MEC",
            "source_url": "https://example.org/doc-01",
            "licence": "CC0-1.0 (fixture synthétique)",
            "attribution": "Fixture artificiel",
            "droits_verifies": True,
            "texte": "Le chat mange ici. Le chat dort dehors.",
        },
        {
            "document_id": "doc-02",
            "titre": "Fixture deux",
            "createur": "Équipe MEC",
            "source_url": "https://example.org/doc-02",
            "licence": "CC0-1.0 (fixture synthétique)",
            "attribution": "Fixture artificiel",
            "droits_verifies": True,
            "texte": "Le chien mange dehors. Le chien dort ici.",
        },
        {
            "document_id": "doc-03",
            "titre": "Fixture trois",
            "createur": "Équipe MEC",
            "source_url": "https://example.org/doc-03",
            "licence": "CC0-1.0 (fixture synthétique)",
            "attribution": "Fixture artificiel",
            "droits_verifies": True,
            "texte": "Un chat observe calmement. Un chien observe attentivement.",
        },
        {
            "document_id": "doc-04",
            "titre": "Fixture quatre",
            "createur": "Équipe MEC",
            "source_url": "https://example.org/doc-04",
            "licence": "CC0-1.0 (fixture synthétique)",
            "attribution": "Fixture artificiel",
            "droits_verifies": True,
            "texte": "La femme marche rapidement. Un homme travaille lentement.",
        },
    ]


class TestCampagneD5(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.manifeste = Path(self.temp.name) / "manifeste.jsonl"
        with self.manifeste.open("w", encoding="utf-8") as fichier:
            for document in documents_fixture():
                fichier.write(json.dumps(document, ensure_ascii=False) + "\n")

    def test_execute_campagne_complete_et_rapport_verifiable(self):
        rapport = executer_campagne_d5(
            self.manifeste,
            graine_partition="fixture-graine",
        )
        self.assertTrue(verifier_rapport_campagne(rapport))
        self.assertEqual(rapport["schema"], "MEC-LLM-D5-P81-1")
        self.assertEqual(rapport["source"]["nombre_documents"], 4)
        self.assertEqual(rapport["source"]["nombre_documents_train"], 2)
        self.assertEqual(rapport["source"]["nombre_documents_test"], 2)
        for cle in (
            "P73_provenance",
            "P74_induction_train",
            "P75_stabilite",
            "P76_transfert_gel",
            "P78_heterogeneite",
            "P79_sensibilite_retrait",
        ):
            self.assertIn(cle, rapport["resultats"])

    def test_rapport_reproductible_a_graine_identique(self):
        a = executer_campagne_d5(self.manifeste, graine_partition="fixe")
        b = executer_campagne_d5(self.manifeste, graine_partition="fixe")
        self.assertEqual(a["empreinte_rapport_sha256"], b["empreinte_rapport_sha256"])

    def test_graine_differente_change_les_metadonnees_de_partition(self):
        a = executer_campagne_d5(self.manifeste, graine_partition="alpha")
        b = executer_campagne_d5(self.manifeste, graine_partition="beta")
        self.assertEqual(a["source"]["empreinte_manifeste_sha256"], b["source"]["empreinte_manifeste_sha256"])
        self.assertNotEqual(a["configuration"]["graine_partition"], b["configuration"]["graine_partition"])

    def test_rapport_ne_contient_pas_les_phrases_completes(self):
        rapport = executer_campagne_d5(self.manifeste, graine_partition="confidentialite")
        brut = repr(rapport)
        for document in documents_fixture():
            for phrase in document["texte"].split(". "):
                if phrase.strip():
                    self.assertNotIn(phrase.strip(), brut)

    def test_empreinte_detecte_une_modification(self):
        rapport = executer_campagne_d5(self.manifeste, graine_partition="empreinte")
        rapport["limites"] = ["texte modifié"]
        with self.assertRaises(ErreurCampagneD5):
            verifier_rapport_campagne(rapport)

    def test_ecriture_refuse_ecrasement_par_defaut(self):
        rapport = executer_campagne_d5(self.manifeste, graine_partition="ecriture")
        chemin = Path(self.temp.name) / "rapport.json"
        ecrire_rapport_campagne(rapport, chemin)
        with self.assertRaises(FileExistsError):
            ecrire_rapport_campagne(rapport, chemin)
        ecrire_rapport_campagne(rapport, chemin, autoriser_remplacement=True)
        self.assertTrue(chemin.is_file())

    def test_graine_vide_refusee(self):
        with self.assertRaises(ErreurCampagneD5):
            executer_campagne_d5(self.manifeste, graine_partition=" ")

    def test_graine_annotation_vide_refusee(self):
        with self.assertRaises(ErreurCampagneD5):
            executer_campagne_d5(
                self.manifeste,
                graine_partition="valid",
                graine_annotation=" ",
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
