# -*- coding: utf-8 -*-
import unittest

from stabilite_distributionnelle import ErreurStabilite, evaluer_stabilite


class TestStabiliteDistributionnelle(unittest.TestCase):
    def setUp(self):
        self.train = [
            "Le chat mange ici.",
            "Le chat dort dehors.",
            "Le chien mange dehors.",
            "Le chien dort ici.",
        ]
        self.test = [
            "Un chat mange dehors.",
            "Un chat dort ici.",
            "Un chien mange ici.",
            "Un chien dort dehors.",
        ]

    def test_partitions_distinctes_et_tracables(self):
        resultat = evaluer_stabilite(self.train, self.test)
        self.assertNotEqual(resultat.empreinte_train, resultat.empreinte_test)
        self.assertEqual(resultat.nombre_phrases_train, 4)
        self.assertEqual(resultat.nombre_phrases_test, 4)

    def test_relation_chat_chien_stable_sur_phrases_inedites(self):
        resultat = evaluer_stabilite(self.train, self.test)
        paire = next(
            p for p in resultat.paires
            if (p["forme_a"], p["forme_b"]) == ("chat", "chien")
        )
        self.assertEqual(paire["similarite_train"], 1.0)
        self.assertEqual(paire["similarite_test"], 1.0)
        self.assertEqual(paire["statut"], "SIMILARITE_STABLE")

    def test_ecart_moyen_borne(self):
        resultat = evaluer_stabilite(self.train, self.test)
        self.assertIsNotNone(resultat.ecart_moyen_similarite)
        self.assertGreaterEqual(resultat.ecart_moyen_similarite, 0.0)
        self.assertLessEqual(resultat.ecart_moyen_similarite, 1.0)

    def test_rayon_de_contexte_modifiable(self):
        court = evaluer_stabilite(self.train, self.test, rayon=1)
        large = evaluer_stabilite(self.train, self.test, rayon=2)
        self.assertEqual(court.rayon, 1)
        self.assertEqual(large.rayon, 2)

    def test_fuite_phrase_identique_refusee(self):
        with self.assertRaises(ErreurStabilite):
            evaluer_stabilite(
                ["Le chat mange ici.", "Le chien dort dehors."],
                ["Le chat mange ici.", "Un chien court dehors."],
            )

    def test_train_insuffisant_refuse(self):
        with self.assertRaises(ErreurStabilite):
            evaluer_stabilite(["Le chat dort."], self.test)

    def test_test_insuffisant_refuse(self):
        with self.assertRaises(ErreurStabilite):
            evaluer_stabilite(self.train, ["Le chat dort."])

    def test_rayon_invalide_refuse(self):
        with self.assertRaises(ErreurStabilite):
            evaluer_stabilite(self.train, self.test, rayon=0)

    def test_support_invalide_refuse(self):
        with self.assertRaises(ErreurStabilite):
            evaluer_stabilite(self.train, self.test, support_contextuel_minimal=0)

    def test_resultat_ne_revendiqe_pas_la_semantique(self):
        resultat = evaluer_stabilite(self.train, self.test).vers_dict()
        self.assertEqual(
            resultat["statut"],
            "MESURE_DESCRIPTIVE_SANS_VALIDATION_SEMANTIQUE",
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
