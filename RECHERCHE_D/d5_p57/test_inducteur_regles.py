# -*- coding: utf-8 -*-
"""Tests D5-P57 : induction générique sur données synthétiques."""
import unittest

from inducteur_regles import (
    ErreurInduction,
    appliquer_regles,
    evaluer_sur_dev,
    induire_regles,
)


class TestsInducteurRegles(unittest.TestCase):
    def setUp(self):
        self.train = [
            {"features": {"couleur": "rouge", "forme": "rond"}, "label": "A"},
            {"features": {"couleur": "rouge", "forme": "carre"}, "label": "A"},
            {"features": {"couleur": "bleu", "forme": "rond"}, "label": "B"},
            {"features": {"couleur": "bleu", "forme": "carre"}, "label": "B"},
        ]

    def test_induit_regle_transferee_a_forme_nouvelle(self):
        regles = induire_regles(self.train, support_minimal=2)
        resultat = appliquer_regles(
            regles, {"couleur": "rouge", "forme": "triangle"}
        )
        self.assertEqual(resultat["status"], "predicted")
        self.assertEqual(resultat["label"], "A")
        self.assertTrue(resultat["rule_ids"])

    def test_abstient_sur_valeur_non_observee(self):
        regles = induire_regles(self.train, support_minimal=2)
        resultat = appliquer_regles(
            regles, {"couleur": "jaune", "forme": "triangle"}
        )
        self.assertEqual(resultat["status"], "abstain")

    def test_dev_mesure_sans_modifier_les_regles(self):
        regles = induire_regles(self.train, support_minimal=2)
        avant = tuple(regles)
        dev = [
            {"features": {"couleur": "rouge", "forme": "triangle"}, "label": "A"},
            {"features": {"couleur": "jaune", "forme": "triangle"}, "label": "B"},
        ]
        rapport = evaluer_sur_dev(regles, dev)
        self.assertEqual(rapport["correct"], 1)
        self.assertEqual(rapport["abstentions"], 1)
        self.assertEqual(tuple(regles), avant)

    def test_conflit_declenche_abstention_de_decision(self):
        contradictoires = [
            {"features": {"x": "v"}, "label": "A"},
            {"features": {"x": "v"}, "label": "B"},
        ]
        regles = induire_regles(
            contradictoires, support_minimal=1, precision_minimale=0.0
        )
        resultat = appliquer_regles(regles, {"x": "v"})
        self.assertEqual(resultat["status"], "conflict")
        self.assertIsNone(resultat["label"])

    def test_support_minimal_empeche_regle_sur_un_seul_exemple(self):
        regles = induire_regles(self.train, support_minimal=2)
        self.assertTrue(all(r.support >= 2 for r in regles))

    def test_parametres_invalides_refuses(self):
        with self.assertRaises(ErreurInduction):
            induire_regles(self.train, max_conditions=0)
        with self.assertRaises(ErreurInduction):
            induire_regles(self.train, precision_minimale=1.5)

    def test_entree_vide_refusee(self):
        with self.assertRaises(ErreurInduction):
            induire_regles([])

    def test_plafond_combinatoire_refuse_avant_enumeration(self):
        exemples = [
            {"features": {"a": "1", "b": "1", "c": "1"}, "label": "A"},
            {"features": {"a": "2", "b": "2", "c": "2"}, "label": "B"},
        ]
        with self.assertRaisesRegex(ErreurInduction, "Espace de recherche trop grand"):
            induire_regles(exemples, max_conditions=3, max_candidats=5)

    def test_plafond_combinatoire_valide(self):
        with self.assertRaises(ErreurInduction):
            induire_regles(self.train, max_candidats=0)

    def test_valeurs_non_scalaires_refusees(self):
        donnees = [{"features": {"x": ["liste"]}, "label": "A"}]
        with self.assertRaisesRegex(ErreurInduction, "non scalaire"):
            induire_regles(donnees)


if __name__ == "__main__":
    unittest.main(verbosity=2)
