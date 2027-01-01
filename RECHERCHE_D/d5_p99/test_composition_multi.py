# -*- coding: utf-8 -*-
"""Tests synthétiques P99 : chemins longs, témoins disjoints et falsification."""
import unittest
from pathlib import Path
import sys
_P98 = Path(__file__).resolve().parent.parent / "d5_p98"
if str(_P98) not in sys.path:
    sys.path.insert(0, str(_P98))
from composition_relations import apprendre_relations
from composition_multi import composer_chemins, evaluer_chemins, ErreurP99


class TestCompositionMulti(unittest.TestCase):
    def setUp(self):
        self.train = [
            "le chat mange", "le chien mange",
            "un chien dort", "un loup dort",
            "la pluie tombe", "le loup tombe",
        ]
        self.modele = apprendre_relations(self.train)
        self.hypotheses = composer_chemins(self.modele, longueur_max=3)

    def test_chemin_multi_relation_propose_extremites_nouvelles(self):
        chemins = [
            h for h in self.hypotheses["hypotheses"]
            if h["forme_depart"] == "chat"
            and h["forme_arrivee"] == "pluie"
            and h["longueur"] == 3
        ]
        self.assertTrue(chemins)
        h = chemins[0]
        self.assertEqual(h["formes_intermediaires"], ["chien", "loup"])
        self.assertTrue(h["cadres_temoins_disjoints"])
        self.assertTrue(h["phrases_temoins_disjointes"])

    def test_extremites_directement_observees_dans_test(self):
        hs = {"schema": self.hypotheses["schema"],
              "empreinte_train": self.hypotheses["empreinte_train"],
              "hypotheses": [h for h in self.hypotheses["hypotheses"]
                             if h["forme_depart"] == "chat"
                             and h["forme_arrivee"] == "pluie"
                             and h["longueur"] == 3]}
        resultat = evaluer_chemins(
            self.modele, hs, ["le chat tombe", "la pluie tombe"])
        self.assertEqual(resultat["predictions_corroborees"], 1)
        self.assertTrue(resultat["test_non_integre_au_modele"])

    def test_absence_de_correspondance_est_conservee(self):
        hs = {"schema": self.hypotheses["schema"],
              "empreinte_train": self.hypotheses["empreinte_train"],
              "hypotheses": [h for h in self.hypotheses["hypotheses"]
                             if h["forme_depart"] == "chat"
                             and h["forme_arrivee"] == "pluie"
                             and h["longueur"] == 3]}
        resultat = evaluer_chemins(self.modele, hs, ["le soleil brille"])
        self.assertEqual(resultat["predictions_corroborees"], 0)
        self.assertEqual(resultat["details"][0]["statut"],
                         "PREDICTION_NON_CORROB OREE_DANS_TEST".replace(" ", ""))

    def test_chemin_dont_les_temoins_se_chevauchent_est_exclu(self):
        for h in self.hypotheses["hypotheses"]:
            cadres, phrases = set(), set()
            for e in h["aretes"]:
                self.assertFalse(cadres & set(e["cadres"]))
                self.assertFalse(phrases & set(e["phrases"]))
                cadres.update(e["cadres"])
                phrases.update(e["phrases"])

    def test_pas_de_chemin_si_les_extremites_sont_deja_directes(self):
        modele = apprendre_relations([
            "le chat mange", "le chien mange",
            "un chien dort", "un loup dort",
            "le chat voit le loup", "le loup voit le chat",
        ])
        resultat = composer_chemins(modele, longueur_max=3)
        # Les chemins chat -> ... -> loup ne sont pas proposés comme nouveauté.
        for h in resultat["hypotheses"]:
            self.assertNotEqual({h["forme_depart"], h["forme_arrivee"]},
                                {"chat", "loup"})

    def test_test_ne_modifie_pas_modele(self):
        avant = repr(self.modele)
        evaluer_chemins(self.modele, self.hypotheses, ["le chat tombe"])
        self.assertEqual(repr(self.modele), avant)

    def test_empreinte_train_doit_correspondre(self):
        mauvais = dict(self.hypotheses)
        mauvais["empreinte_train"] = "0" * 64
        with self.assertRaises(ErreurP99):
            evaluer_chemins(self.modele, mauvais, ["le chat tombe"])

    def test_parametres_invalides(self):
        with self.assertRaises(ErreurP99):
            composer_chemins(self.modele, longueur_max=1)
        with self.assertRaises(ErreurP99):
            evaluer_chemins(self.modele, {}, ["le chat tombe"])


if __name__ == "__main__":
    unittest.main()
