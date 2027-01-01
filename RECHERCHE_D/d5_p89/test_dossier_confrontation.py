# -*- coding: utf-8 -*-
import copy
import unittest

from dossier_confrontation import (
    construire_dossier_confrontation,
    verifier_dossier_confrontation,
    ErreurDossierConfrontation,
)


def p83(concept_id, score):
    return {
        "schema": "MEC-LLM-D5-P83-1",
        "empreinte_train": ("a" if concept_id == "A" else "b") * 64,
        "concepts": [{
            "identifiant": concept_id,
            "formes": ["chat", "chien"],
            "paires_evidence": [{
                "forme_a": "chat", "forme_b": "chien",
                "similarite_jaccard": score,
                "contextes_communs": ["GAUCHE:le"],
            }],
        }],
    }


def hypotheses():
    return [
        {"hypothese_id": "H-A", "rapport_p83": p83("A", 0.9)},
        {"hypothese_id": "H-B", "rapport_p83": p83("B", 0.1)},
    ]


def documents():
    return [
        {"document_id": "doc-1", "phrases": [
            "Le chat mange.", "Le chien mange.", "Le chat dort.", "Le chien dort."]},
        {"document_id": "doc-2", "phrases": [
            "Le chat court.", "Le chien court.", "Le chat saute.", "Le chien saute."]},
        {"document_id": "doc-3", "phrases": [
            "Un chat avance.", "Un chien avance.", "Un chat revient.", "Un chien revient."]},
    ]


class TestDossierConfrontation(unittest.TestCase):
    def test_construit_chaine_p83_p87_p88(self):
        r = construire_dossier_confrontation(
            hypotheses(), documents(), repetitions_permutation=39, graine=7
        )
        self.assertEqual(r["schema"], "MEC-LLM-D5-P89-1")
        self.assertEqual(len(r["rapports_hypotheses"]), 2)
        self.assertEqual(r["comparaison_p88"]["schema"], "MEC-LLM-D5-P88-1")
        self.assertEqual(r["comparaison_p88"]["comparaisons"][0]["statut"],
                         "DOMINATION_EXPLORATOIRE")
        self.assertEqual(r["comparaison_p88"]["comparaisons"][0]["hypothese_dominante_exploratoire"],
                         "H-A")
        self.assertTrue(verifier_dossier_confrontation(r))

    def test_determinisme(self):
        a = construire_dossier_confrontation(
            hypotheses(), documents(), repetitions_permutation=39, graine=7
        )
        b = construire_dossier_confrontation(
            hypotheses(), documents(), repetitions_permutation=39, graine=7
        )
        self.assertEqual(a, b)

    def test_aucun_texte_source_exporte(self):
        r = construire_dossier_confrontation(
            hypotheses(), documents(), repetitions_permutation=19
        )
        brut = str(r)
        self.assertNotIn("Le chat mange.", brut)
        self.assertFalse(r["corpus_evaluation"]["textes_sources_inclus"])

    def test_refuse_identifiants_hypothese_dupliques(self):
        h = hypotheses()
        h[1]["hypothese_id"] = h[0]["hypothese_id"]
        with self.assertRaises(ErreurDossierConfrontation):
            construire_dossier_confrontation(h, documents(), repetitions_permutation=19)

    def test_refuse_une_hypothese(self):
        with self.assertRaises(ErreurDossierConfrontation):
            construire_dossier_confrontation(
                hypotheses()[:1], documents(), repetitions_permutation=19
            )

    def test_detecte_modification_dossier(self):
        r = construire_dossier_confrontation(
            hypotheses(), documents(), repetitions_permutation=19
        )
        r = copy.deepcopy(r)
        r["corpus_evaluation"]["nombre_documents"] = 99
        with self.assertRaises(ErreurDossierConfrontation):
            verifier_dossier_confrontation(r)

    def test_aucune_decision_automatique(self):
        r = construire_dossier_confrontation(
            hypotheses(), documents(), repetitions_permutation=19
        )
        self.assertIsNone(r["decision_automatique"])
        self.assertIsNone(r["interpretation_semantique"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
