# -*- coding: utf-8 -*-
"""Tests D5-P59 — contrôles déterministes et métriques d'abstention."""
import unittest

from controles_experimentaux import (
    ErreurControle,
    baseline_majoritaire,
    mesurer_predictions,
    permuter_labels_controle,
)


class TestsControlesExperimentaux(unittest.TestCase):
    def test_baseline_majoritaire_et_egalite_deterministe(self):
        self.assertEqual(baseline_majoritaire(["B", "A", "B"]), "B")
        self.assertEqual(baseline_majoritaire(["B", "A"]), "A")

    def test_permutation_reproductible_et_frequences_conservees(self):
        labels = ["A", "A", "A", "B", "B", "C"]
        p1 = permuter_labels_controle(labels, seed=17)
        p2 = permuter_labels_controle(labels, seed=17)
        self.assertEqual(p1, p2)
        self.assertCountEqual(p1, labels)

    def test_mesure_separe_exactitude_couverture_et_abstention(self):
        rapport = mesurer_predictions(
            ["A", "B", "A", "B"],
            ["A", None, "B", None],
        )
        self.assertEqual(rapport["corrects"], 1)
        self.assertEqual(rapport["erreurs"], 1)
        self.assertEqual(rapport["abstentions"], 2)
        self.assertEqual(rapport["couverture"], 0.5)
        self.assertEqual(rapport["exactitude_globale"], 0.25)
        self.assertEqual(rapport["exactitude_selective"], 0.5)

    def test_tout_abstention_ne_cache_pas_une_exactitude(self):
        rapport = mesurer_predictions(["A", "B"], [None, None])
        self.assertEqual(rapport["exactitude_globale"], 0.0)
        self.assertIsNone(rapport["exactitude_selective"])
        self.assertEqual(rapport["couverture"], 0.0)

    def test_longueurs_incompatibles_refusees(self):
        with self.assertRaises(ErreurControle):
            mesurer_predictions(["A"], ["A", "B"])

    def test_labels_invalides_refuses(self):
        with self.assertRaises(ErreurControle):
            baseline_majoritaire([])
        with self.assertRaises(ErreurControle):
            permuter_labels_controle(["A", ""], seed=1)

    def test_seed_non_entier_refuse(self):
        with self.assertRaises(ErreurControle):
            permuter_labels_controle(["A", "B"], seed=True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
