# -*- coding: utf-8 -*-
"""Tests D5-P60 — séparation des partitions et transfert combinatoire contrôlé."""
import unittest

from comparateur_induction import ErreurComparaison, comparer_train_test


class TestsComparateurInduction(unittest.TestCase):
    def setUp(self):
        self.train = [
            {"features": {"couleur": "rouge", "forme": "cercle"}, "label": "A"},
            {"features": {"couleur": "rouge", "forme": "carre"}, "label": "A"},
            {"features": {"couleur": "bleu", "forme": "cercle"}, "label": "B"},
            {"features": {"couleur": "bleu", "forme": "carre"}, "label": "B"},
        ]
        self.test = [
            {"features": {"couleur": "rouge", "forme": "triangle"}, "label": "A"},
            {"features": {"couleur": "bleu", "forme": "triangle"}, "label": "B"},
        ]

    def test_induction_transfere_une_combinaison_de_forme_inedite(self):
        rapport = comparer_train_test(
            self.train, self.test, max_conditions=1,
            support_minimal=2, precision_minimale=1.0,
        )
        self.assertEqual(rapport["induction"]["mesures"]["exactitude_globale"], 1.0)
        self.assertEqual(rapport["induction"]["mesures"]["couverture"], 1.0)

    def test_comparaison_expose_la_baseline_majoritaire(self):
        rapport = comparer_train_test(
            self.train, self.test, max_conditions=1,
            support_minimal=2, precision_minimale=1.0,
        )
        self.assertEqual(rapport["baseline_majoritaire"]["classe"], "A")
        self.assertEqual(rapport["baseline_majoritaire"]["mesures"]["exactitude_globale"], 0.5)

    def test_controle_permute_est_execute_et_reproductible(self):
        a = comparer_train_test(self.train, self.test, seed_permutation=23,
                                max_conditions=1, precision_minimale=1.0)
        b = comparer_train_test(self.train, self.test, seed_permutation=23,
                                max_conditions=1, precision_minimale=1.0)
        self.assertEqual(a["controle_labels_permutes"], b["controle_labels_permutes"])

    def test_aucun_reapprentissage_sur_test_et_partitions_non_vides(self):
        with self.assertRaises(ErreurComparaison):
            comparer_train_test([], self.test)
        with self.assertRaises(ErreurComparaison):
            comparer_train_test(self.train, [])

    def test_format_observation_invalide_refuse(self):
        with self.assertRaises(ErreurComparaison):
            comparer_train_test([{"features": {}, "label": "A"}], self.test)


if __name__ == "__main__":
    unittest.main(verbosity=2)
