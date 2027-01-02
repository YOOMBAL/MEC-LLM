# -*- coding: utf-8 -*-
import copy
import unittest

from sensibilite_documents import (
    analyser_sensibilite_documents,
    verifier_sensibilite_documents,
    ErreurSensibiliteDocuments,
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


class TestSensibiliteDocuments(unittest.TestCase):
    def test_un_pli_par_document_et_dossier_verifiable(self):
        r = analyser_sensibilite_documents(
            hypotheses(), documents(), repetitions_permutation=39, graine=7
        )
        self.assertEqual(r["schema"], "MEC-LLM-D5-P90-1")
        self.assertEqual(len(r["plis"]), 3)
        self.assertEqual(
            {p["document_retire"] for p in r["plis"]},
            {"doc-1", "doc-2", "doc-3"},
        )
        self.assertTrue(verifier_sensibilite_documents(r))

    def test_determinisme(self):
        a = analyser_sensibilite_documents(
            hypotheses(), documents(), repetitions_permutation=39, graine=7
        )
        b = analyser_sensibilite_documents(
            hypotheses(), documents(), repetitions_permutation=39, graine=7
        )
        self.assertEqual(a, b)

    def test_retrait_et_non_reinduction_train(self):
        r = analyser_sensibilite_documents(
            hypotheses(), documents(), repetitions_permutation=19
        )
        self.assertFalse(r["configuration"]["reinduction_train"])
        self.assertTrue(all(p["nombre_documents_restants"] == 2 for p in r["plis"]))

    def test_refuse_moins_de_trois_documents(self):
        with self.assertRaises(ErreurSensibiliteDocuments):
            analyser_sensibilite_documents(
                hypotheses(), documents()[:2], repetitions_permutation=19
            )

    def test_refuse_identifiants_dupliques(self):
        d = documents()
        d[2]["document_id"] = d[1]["document_id"]
        with self.assertRaises(ErreurSensibiliteDocuments):
            analyser_sensibilite_documents(hypotheses(), d, repetitions_permutation=19)

    def test_refuse_identifiant_absent(self):
        d = documents()
        del d[0]["document_id"]
        with self.assertRaises(ErreurSensibiliteDocuments):
            analyser_sensibilite_documents(hypotheses(), d, repetitions_permutation=19)

    def test_detecte_modification_rapport(self):
        r = analyser_sensibilite_documents(
            hypotheses(), documents(), repetitions_permutation=19
        )
        r = copy.deepcopy(r)
        r["nombre_documents_initial"] = 100
        with self.assertRaises(ErreurSensibiliteDocuments):
            verifier_sensibilite_documents(r)

    def test_refuse_rapport_non_couvert(self):
        r = analyser_sensibilite_documents(
            hypotheses(), documents(), repetitions_permutation=19
        )
        r["plis"].pop()
        # L'empreinte est aussi invalide : le vérificateur doit refuser le dossier.
        with self.assertRaises(ErreurSensibiliteDocuments):
            verifier_sensibilite_documents(r)

    def test_aucune_decision_automatique(self):
        r = analyser_sensibilite_documents(
            hypotheses(), documents(), repetitions_permutation=19
        )
        self.assertIsNone(r["decision_automatique"])
        self.assertIsNone(r["interpretation_semantique"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
