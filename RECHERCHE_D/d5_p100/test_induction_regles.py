# -*- coding: utf-8 -*-
import copy
import unittest

from induction_regles import ErreurP100, induire_regles, evaluer_regles


TRAIN = [
    "hier le chat mange vite",
    "demain le chien mange lentement",
    "hier un chat dort vite",
    "demain un chien dort lentement",
]
TEST = [
    "ce matin le chat mange lentement",
    "ce soir le chien mange vite",
    "ce matin un chat dort vite",
]


class TestP100(unittest.TestCase):
    def setUp(self):
        self.modele = induire_regles(TRAIN)

    def test_induit_regles_a_partir_de_plusieurs_formes(self):
        self.assertGreater(self.modele["nombre_regles_candidates"], 0)
        self.assertTrue(all(r["support"] >= 2 for r in self.modele["regles"]))

    def test_regles_contiennent_contre_exemples_et_temoins(self):
        for r in self.modele["regles"]:
            self.assertTrue(set(r["temoins_train"]).issubset(r["formes_antecedent"]))
            self.assertTrue(set(r["contre_exemples_train"]).issubset(r["formes_antecedent"]))

    def test_hypotheses_concurrentes_exposees(self):
        for r in self.modele["regles"]:
            self.assertIsInstance(r["hypotheses_concurrentes_meme_antecedent"], list)

    def test_test_separe_et_evaluation_produit(self):
        avant = copy.deepcopy(self.modele)
        resultat = evaluer_regles(self.modele, TEST)
        self.assertEqual(self.modele, avant)
        self.assertTrue(resultat["test_non_integre_au_modele"])
        self.assertTrue(resultat["modele_non_modifie"])

    def test_contre_exemples_test_exposes(self):
        resultat = evaluer_regles(self.modele, TEST)
        self.assertTrue(all("contre_exemples_test" in d for d in resultat["details"]))

    def test_empreinte_train_preservee(self):
        resultat = evaluer_regles(self.modele, TEST)
        self.assertEqual(resultat["empreinte_train"], self.modele["empreinte_train"])

    def test_rejette_parametres_invalides(self):
        with self.assertRaises(ErreurP100):
            induire_regles(TRAIN, rayon=0)
        with self.assertRaises(ErreurP100):
            induire_regles(TRAIN, support_minimal=1)
        with self.assertRaises(ErreurP100):
            induire_regles(TRAIN, confiance_minimale=2)

    def test_rejette_test_vide(self):
        with self.assertRaises(ErreurP100):
            evaluer_regles(self.modele, [])


if __name__ == "__main__":
    unittest.main()
