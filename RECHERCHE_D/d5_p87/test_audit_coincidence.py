# -*- coding: utf-8 -*-
import unittest
from audit_coincidence import auditer_coincidence, ErreurConfrontation


def rapport():
    return {
        "schema": "MEC-LLM-D5-P83-1", "empreinte_train": "a" * 64,
        "concepts": [{
            "identifiant": "CAND-1", "formes": ["chat", "chien"],
            "paires_evidence": [{
                "forme_a": "chat", "forme_b": "chien",
                "similarite_jaccard": 0.8,
            }],
        }],
    }


class TestAuditCoincidence(unittest.TestCase):
    def docs(self):
        return [
            {"document_id": "doc-A", "phrases": [
                "Le chat mange.", "Le chien mange.", "Le chat dort.", "Le chien dort."]},
            {"document_id": "doc-B", "phrases": [
                "Le chat court.", "Le chien court.", "Le chat saute.", "Le chien saute."]},
            {"document_id": "doc-C", "phrases": [
                "Un chat avance.", "Un chien avance.", "Un chat revient.", "Un chien revient."]},
        ]

    def test_replication_et_controle_deterministes(self):
        a = auditer_coincidence(rapport(), self.docs(), repetitions_permutation=39, graine=12)
        b = auditer_coincidence(rapport(), self.docs(), repetitions_permutation=39, graine=12)
        self.assertEqual(a, b)
        paire = a["concepts"][0]["paires"][0]
        self.assertEqual(paire["support_documents_independants"], 3)
        self.assertIsNotNone(paire["quantile_95_controle_permutation"])
        self.assertEqual(paire["similarite_train"], 0.8)
        self.assertIsNotNone(paire["fidelite_train_evaluation"])
        self.assertGreaterEqual(paire["fidelite_train_evaluation"], 0.0)
        self.assertLessEqual(paire["fidelite_train_evaluation"], 1.0)

    def test_refuse_un_seul_document(self):
        with self.assertRaises(ErreurConfrontation):
            auditer_coincidence(rapport(), [self.docs()[0]])

    def test_refuse_documents_dupliques(self):
        d = self.docs()
        d[1]["phrases"][0] = d[0]["phrases"][0]
        with self.assertRaises(ErreurConfrontation):
            auditer_coincidence(rapport(), d, repetitions_permutation=19)

    def test_support_documentaire_insuffisant(self):
        d = [
            {"document_id": "a", "phrases": ["Le chat mange."]},
            {"document_id": "b", "phrases": ["Le chien dort."]},
        ]
        r = auditer_coincidence(rapport(), d, repetitions_permutation=19)
        self.assertEqual(r["concepts"][0]["statut_audit"],
                         "REPLICATION_DOCUMENTAIRE_INSUFFISANTE")

    def test_ne_produit_pas_de_sens(self):
        r = auditer_coincidence(rapport(), self.docs(), repetitions_permutation=19)
        self.assertIsNone(r["concepts"][0]["interpretation_semantique"])

    def test_refuse_parametres(self):
        with self.assertRaises(ErreurConfrontation):
            auditer_coincidence(rapport(), self.docs(), repetitions_permutation=2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
