# -*- coding: utf-8 -*-
"""Tests D5-P98 : composition, indépendance, holdout et non-transitivité."""
import unittest
from composition_relations import apprendre_relations, composer_hypotheses, evaluer_hypotheses, ErreurP98

class TestCompositionRelations(unittest.TestCase):
    def setUp(self):
        self.train = ["le chat mange", "le chien mange",
                      "un chien dort", "un loup dort"]
        self.modele = apprendre_relations(self.train)
        self.hypotheses = composer_hypotheses(self.modele)

    def _chat_loup(self):
        return [x for x in self.hypotheses
                if x["pivot"] == "chien"
                and {x["forme_a"], x["forme_c"]} == {"chat", "loup"}]

    def test_deux_relations_independantes_produisent_hypothese(self):
        h = self._chat_loup()
        self.assertTrue(h)
        self.assertTrue(h[0]["independance_temoin"])
        self.assertEqual(h[0]["statut"], "HYPOTHESE_COMPOSITION_NON_VALIDEE")

    def test_transfert_direct_dans_test_est_detecte(self):
        resultat = evaluer_hypotheses(
            self.modele, self._chat_loup(), ["le chat dort", "le loup dort"])
        self.assertGreaterEqual(resultat["predictions_corroborees"], 1)
        self.assertTrue(all(d["prediction_observee"] for d in resultat["details"]))
        self.assertTrue(resultat["test_non_integre_au_modele"])

    def test_non_transitivite_reste_un_contre_exemple(self):
        resultat = evaluer_hypotheses(
            self.modele, self._chat_loup(), ["la pluie tombe"])
        self.assertEqual(resultat["predictions_corroborees"], 0)
        self.assertEqual(resultat["details"][0]["statut"],
                         "PREDICTION_NON_CORROBOREE_DANS_TEST")

    def test_aretes_dont_les_temoins_se_chevauchent_sont_rejetees(self):
        modele = apprendre_relations([
            "le chat voit le chien", "le chien voit le chat",
            "le chien voit le loup", "le loup voit le chien"])
        for h in composer_hypotheses(modele):
            self.assertTrue(h["independance_temoin"])
            self.assertFalse(set(h["arete_ab"]["phrases"]) &
                             set(h["arete_bc"]["phrases"]))

    def test_test_ne_modifie_pas_le_modele(self):
        avant = repr(self.modele)
        evaluer_hypotheses(self.modele, self.hypotheses, ["le chat dort"])
        self.assertEqual(repr(self.modele), avant)

    def test_deduplication_et_ordre_stables(self):
        a = apprendre_relations(self.train)
        b = apprendre_relations(list(reversed(self.train + self.train)))
        self.assertEqual(a, b)
        self.assertEqual(composer_hypotheses(a), composer_hypotheses(b))

    def test_entrees_invalides_refusees(self):
        with self.assertRaises(ErreurP98):
            apprendre_relations([])
        with self.assertRaises(ErreurP98):
            apprendre_relations(self.train, rayon=0)
        with self.assertRaises(ErreurP98):
            evaluer_hypotheses(self.modele, [], [])

    def test_pas_de_chemin_sans_deux_aretes(self):
        modele = apprendre_relations(["le chat mange", "le chien mange"])
        self.assertEqual(composer_hypotheses(modele), [])

if __name__ == "__main__":
    unittest.main()
