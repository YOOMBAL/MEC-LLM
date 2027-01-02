# -*- coding: utf-8 -*-
import unittest
from comparer_hypotheses import comparer_hypotheses, ErreurComparaisonHypotheses


def rapport(effet, support=3, depasse=True, replication=True, cid="C", fidelite=0.8):
    return {
        "schema": "MEC-LLM-D5-P87-1",
        "empreinte_evaluation": "e" * 64,
        "concepts": [{
            "concept_id": cid,
            "statut_audit": "SIGNAL_SUPERIEUR_AU_CONTROLE_A_REEXAMINER",
            "paires": [{
                "forme_a": "chat", "forme_b": "chien",
                "support_documents_independants": support,
                "ecart_observe_moins_nul": effet,
                "fidelite_train_evaluation": fidelite,
                "depasse_controle_95": depasse,
                "replication_suffisante": replication,
            }],
        }],
    }


class TestComparerHypotheses(unittest.TestCase):
    def test_dominance_exploratoire(self):
        r = comparer_hypotheses([
            {"hypothese_id": "H-A", "rapport_p87": rapport(0.7, cid="A")},
            {"hypothese_id": "H-B", "rapport_p87": rapport(0.2, depasse=False, cid="B")},
        ])
        self.assertEqual(r["comparaisons"][0]["statut"], "DOMINATION_EXPLORATOIRE")
        self.assertEqual(r["comparaisons"][0]["hypothese_dominante_exploratoire"], "H-A")
        self.assertIsNone(r["decision_automatique"])

    def test_non_departage_si_compromis(self):
        r = comparer_hypotheses([
            {"hypothese_id": "H-A", "rapport_p87": rapport(0.8, support=2, cid="A", fidelite=0.9)},
            {"hypothese_id": "H-B", "rapport_p87": rapport(0.4, support=4, cid="B", fidelite=0.5)},
        ])
        self.assertEqual(r["comparaisons"][0]["statut"], "NON_DEPARTAGE")

    def test_support_insuffisant(self):
        r = comparer_hypotheses([
            {"hypothese_id": "H-A", "rapport_p87": rapport(0.8, support=1, replication=False)},
            {"hypothese_id": "H-B", "rapport_p87": rapport(0.4)},
        ])
        self.assertEqual(r["comparaisons"][0]["statut"], "COMPARAISON_INSUFFISANTE")

    def test_refuse_corpus_different(self):
        a, b = rapport(0.7), rapport(0.4)
        b["empreinte_evaluation"] = "f" * 64
        with self.assertRaises(ErreurComparaisonHypotheses):
            comparer_hypotheses([
                {"hypothese_id": "H-A", "rapport_p87": a},
                {"hypothese_id": "H-B", "rapport_p87": b},
            ])

    def test_refuse_paires_differentes(self):
        a, b = rapport(0.7), rapport(0.4)
        b["concepts"][0]["paires"][0]["forme_b"] = "loup"
        with self.assertRaises(ErreurComparaisonHypotheses):
            comparer_hypotheses([
                {"hypothese_id": "H-A", "rapport_p87": a},
                {"hypothese_id": "H-B", "rapport_p87": b},
            ])

    def test_refuse_identifiants_dupliques(self):
        with self.assertRaises(ErreurComparaisonHypotheses):
            comparer_hypotheses([
                {"hypothese_id": "H", "rapport_p87": rapport(0.7)},
                {"hypothese_id": "H", "rapport_p87": rapport(0.4)},
            ])

    def test_ne_valide_pas_semantique(self):
        r = comparer_hypotheses([
            {"hypothese_id": "H-A", "rapport_p87": rapport(0.7)},
            {"hypothese_id": "H-B", "rapport_p87": rapport(0.4)},
        ])
        self.assertIsNone(r["interpretation_semantique"])
        self.assertIsNone(r["decision_automatique"])

    def test_refuse_une_hypothese(self):
        with self.assertRaises(ErreurComparaisonHypotheses):
            comparer_hypotheses([{"hypothese_id": "H-A", "rapport_p87": rapport(0.7)}])


if __name__ == "__main__":
    unittest.main(verbosity=2)
