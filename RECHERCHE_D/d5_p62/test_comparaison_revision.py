# -*- coding: utf-8 -*-
"""Tests D5-P62 : séparation des partitions et comparaison de politiques."""
import sys
from pathlib import Path
import unittest

DOSSIER = Path(__file__).resolve().parent
P57 = DOSSIER.parent / "d5_p57"
P61 = DOSSIER.parent / "d5_p61"
for p in (P57, P61):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from comparaison_revision import ErreurComparaison, comparer_strategies


class TestComparaisonRevision(unittest.TestCase):
    def setUp(self):
        self.train = [
            {"features": {"couleur": "rouge", "forme": "cercle"}, "label": "A"},
            {"features": {"couleur": "rouge", "forme": "carre"}, "label": "A"},
            {"features": {"couleur": "bleu", "forme": "cercle"}, "label": "B"},
            {"features": {"couleur": "bleu", "forme": "carre"}, "label": "B"},
        ]
        self.revision = [
            {"features": {"couleur": "rouge", "forme": "triangle"}, "label": "B"},
        ]
        self.test = [
            {"features": {"couleur": "rouge", "forme": "cercle"}, "label": "A"},
            {"features": {"couleur": "bleu", "forme": "triangle"}, "label": "B"},
            {"features": {"couleur": "rouge", "forme": "pentagone"}, "label": "A"},
        ]

    def run_experiment(self, **kwargs):
        return comparer_strategies(self.train, self.revision, self.test, **kwargs)

    def test_trois_strategies_comparees_sur_meme_test(self):
        r = self.run_experiment(max_conditions=2)
        self.assertEqual(set(r["strategies"]), {
            "rejet_strict_et_abstention",
            "maintien_signale_non_recommande",
            "reinduction_train_plus_revision",
        })
        self.assertTrue(all(x["total"] == len(self.test) for x in r["strategies"].values()))

    def test_test_n_est_pas_utilise_pour_apprendre(self):
        r = self.run_experiment(max_conditions=2)
        self.assertFalse(r["test_utilise_pour_apprentissage"])
        self.assertEqual(r["tailles"]["test"], 3)

    def test_cout_penalise_plus_une_fausse_affirmation(self):
        r = self.run_experiment(max_conditions=2, cout_fausse_affirmation=9, cout_abstention=1)
        strict = r["strategies"]["rejet_strict_et_abstention"]
        self.assertEqual(strict["cout_total"],
                         strict["erreurs"] * 9 + strict["abstentions"])

    def test_reinduction_utilise_revision_separement(self):
        r = self.run_experiment(max_conditions=2)
        self.assertGreaterEqual(r["nombre_regles_revisees"], 1)
        self.assertEqual(r["tailles"]["revision"], 1)

    def test_partitions_vides_refusees(self):
        with self.assertRaises(ValueError):
            comparer_strategies([], self.revision, self.test)

    def test_cout_negatif_refuse(self):
        with self.assertRaises(ErreurComparaison):
            self.run_experiment(cout_abstention=-1)

    def test_predictions_detaillees(self):
        r = self.run_experiment(max_conditions=2)
        for stats in r["strategies"].values():
            self.assertEqual(len(stats["details"]), len(self.test))
            self.assertGreaterEqual(stats["cout_moyen"], 0)

    def test_meme_observation_interdite_dans_deux_partitions(self):
        partagee = {"features": {"x": "y"}, "label": "A"}
        with self.assertRaises(ErreurComparaison):
            comparer_strategies(
                [partagee],
                [{"features": {"x": "z"}, "label": "B"}],
                [partagee],
            )


if __name__ == "__main__":
    unittest.main()
