# -*- coding: utf-8 -*-
import unittest
from confrontation_concepts import ErreurConfrontation, confronter_concepts


def candidat():
    return {
        "schema": "MEC-LLM-D5-P83-1", "empreinte_train": "f" * 64,
        "concepts": [{
            "identifiant": "CAND-X", "formes": ["chat", "chien"],
            "paires_evidence": [{
                "forme_a": "chat", "forme_b": "chien",
                "similarite_jaccard": 0.8, "contextes_communs": ["GAUCHE:le"],
            }],
        }],
    }


class TestConfrontationConcepts(unittest.TestCase):
    def test_transfert_distributionnel_corrobore(self):
        phrases = ["Le chat mange.", "Le chien mange.", "Le chat dort.", "Le chien dort."]
        r = confronter_concepts(candidat(), phrases, support_minimal=2,
                                similarite_minimale=0.2, tolerance_baisse=0.8)
        self.assertEqual(r["concepts"][0]["statut_confrontation"],
                         "TRANSFERT_DISTRIBUTIONNEL_CORROBORE")

    def test_support_insuffisant(self):
        r = confronter_concepts(candidat(), ["Le chat mange.", "Le chien dort."])
        self.assertEqual(r["concepts"][0]["statut_confrontation"], "DONNEES_INSUFFISANTES")

    def test_detecte_divergence(self):
        phrases = ["Le chat mange.", "Le chat dort.", "Un chien aboie.", "Un chien court."]
        r = confronter_concepts(candidat(), phrases, support_minimal=2,
                                similarite_minimale=0.5, tolerance_baisse=0.1)
        self.assertEqual(r["concepts"][0]["statut_confrontation"],
                         "FRAGILITE_OU_DIVERGENCE_OBSERVEE")

    def test_refuse_doublons(self):
        with self.assertRaises(ErreurConfrontation):
            confronter_concepts(candidat(), ["Le chat mange.", "Le chat mange."])

    def test_refuse_rapport_inconnu(self):
        with self.assertRaises(ErreurConfrontation):
            confronter_concepts({"schema": "autre", "concepts": []},
                                ["Le chat mange.", "Le chien dort."])

    def test_ne_produit_pas_de_sens(self):
        r = confronter_concepts(candidat(), [
            "Le chat mange.", "Le chien mange.", "Le chat dort.", "Le chien dort."
        ], tolerance_baisse=0.8)
        self.assertIsNone(r["concepts"][0]["interpretation_semantique"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
