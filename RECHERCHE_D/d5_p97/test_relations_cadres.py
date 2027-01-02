# -*- coding: utf-8 -*-
import unittest

from relations_cadres import (
    ErreurP97, apprendre_cadres, proposer_relations, evaluer_transfert_cadres,
)


class TestRelationsCadres(unittest.TestCase):
    def setUp(self):
        self.train = [
            "Le chat mange vite.",
            "Le chien mange lentement.",
            "Le chat dort dehors.",
            "Le chien dort ici.",
            "Le chat court dehors.",
            "Le chien court ici.",
        ]
        self.modele = apprendre_cadres(self.train, rayon=1)

    def test_apprentissage_depuis_phrases_brutes(self):
        d = self.modele.vers_dict()
        self.assertEqual(d["qualification"], "INDUCTION_DE_CADRES_DEPUIS_TEXTE_BRUT")
        self.assertTrue(d["formes_par_cadre"])

    def test_relation_candidate_sur_plusieurs_cadres(self):
        relations = proposer_relations(self.modele, cadres_communs_minimaux=2)
        p = next(x for x in relations if (x["forme_a"], x["forme_b"]) == ("chat", "chien"))
        self.assertGreaterEqual(p["cadres_communs"], 2)
        self.assertEqual(p["statut"], "CANDIDAT_COOCCUPATION_DE_CADRE_NON_VALIDE")

    def test_transfert_mesure_sur_test_separe(self):
        rapport = evaluer_transfert_cadres(
            self.modele,
            ["Le chat saute doucement.", "Le chien saute rapidement.",
             "Le chat nage dehors.", "Le chien nage ici."],
            cadres_communs_minimaux=2,
        )
        self.assertTrue(rapport["test_non_integre_au_modele"])
        self.assertGreaterEqual(rapport["paires_candidates_evaluees"], 1)
        self.assertIn("taux_reobservation", rapport)

    def test_test_ne_modifie_pas_empreinte_train(self):
        avant = self.modele.empreinte_train
        evaluer_transfert_cadres(self.modele, ["Le chat saute.", "Le chien saute."])
        self.assertEqual(avant, self.modele.empreinte_train)

    def test_ordre_et_doublons_ne_changent_pas_modele(self):
        autre = apprendre_cadres(list(reversed(self.train)) + [self.train[0]], rayon=1)
        self.assertEqual(self.modele.empreinte_train, autre.empreinte_train)
        self.assertEqual(self.modele.formes_par_cadre, autre.formes_par_cadre)

    def test_texte_insuffisant_refuse(self):
        with self.assertRaises(ErreurP97):
            apprendre_cadres(["Le chat dort.", "   "])
        with self.assertRaises(ErreurP97):
            apprendre_cadres(["Le chat dort.", "Le chat dort."])
        with self.assertRaises(ErreurP97):
            apprendre_cadres(self.train, rayon=0)

    def test_seuil_invalide_refuse(self):
        with self.assertRaises(ErreurP97):
            proposer_relations(self.modele, cadres_communs_minimaux=0)
        with self.assertRaises(ErreurP97):
            evaluer_transfert_cadres(self.modele, ["Le chat dort."], cadres_communs_minimaux=0)


if __name__ == "__main__":
    unittest.main()
