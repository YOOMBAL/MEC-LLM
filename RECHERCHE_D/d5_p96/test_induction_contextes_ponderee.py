# -*- coding: utf-8 -*-
import unittest

from induction_contextes_ponderee import (
    ErreurP96, apprendre_contextes, proposer_paires,
)


class TestInductionContextesPonderee(unittest.TestCase):
    def setUp(self):
        self.train = [
            "Le chat mange une souris.",
            "Le chien mange une viande.",
            "Le chat dort dehors.",
            "Le chien dort ici.",
            "Un oiseau mange des graines.",
            "Un cheval dort dehors.",
        ]
        self.modele = apprendre_contextes(self.train, rayon=2, support_minimal=2)

    def test_profils_appris_depuis_texte_brut(self):
        self.assertIn("chat", self.modele.profils)
        self.assertIn("chien", self.modele.profils)
        self.assertTrue(any(c.startswith("G1:") for c in self.modele.profils["chat"]))
        self.assertTrue(any(c.startswith("D2:") for c in self.modele.profils["chat"]))

    def test_candidats_contextuels_tracables(self):
        resultats = proposer_paires(self.modele, seuil_cosinus=0.25)
        paire = next(x for x in resultats
                     if (x["forme_a"], x["forme_b"]) == ("chat", "chien"))
        self.assertGreater(paire["similarite_cosinus_ponderee"], 0)
        self.assertGreaterEqual(paire["nombre_contextes_communs"], 2)
        self.assertEqual(paire["statut"], "CANDIDAT_SIMILARITE_CONTEXTUELLE_NON_VALIDE")

    def test_pas_de_categorie_grammaticale_dans_le_contrat(self):
        d = self.modele.vers_dict()
        self.assertEqual(d["statut"], "CANDIDATS_DISTRIBUTIONNELS_NON_VALIDES")
        self.assertNotIn("POS", d)
        self.assertNotIn("categorie_grammaticale", d)

    def test_doublon_exact_ne_change_pas_le_modele(self):
        autre = apprendre_contextes(self.train + [self.train[0]], rayon=2)
        self.assertEqual(self.modele.empreinte_train, autre.empreinte_train)
        self.assertEqual(self.modele.profils, autre.profils)

    def test_ordre_des_phrases_ne_change_pas_le_modele(self):
        autre = apprendre_contextes(list(reversed(self.train)), rayon=2)
        self.assertEqual(self.modele.empreinte_train, autre.empreinte_train)
        self.assertEqual(self.modele.profils, autre.profils)

    def test_train_modifie_change_empreinte(self):
        autre = apprendre_contextes(self.train + ["La voisine chante doucement."], rayon=2)
        self.assertNotEqual(self.modele.empreinte_train, autre.empreinte_train)

    def test_support_insuffisant_exclut_une_forme_rare(self):
        self.assertNotIn("oiseau", self.modele.profils)
        self.assertNotIn("cheval", self.modele.profils)

    def test_parametres_invalides_refuses(self):
        with self.assertRaises(ErreurP96):
            apprendre_contextes(self.train, rayon=0)
        with self.assertRaises(ErreurP96):
            apprendre_contextes(self.train, support_minimal=1)
        with self.assertRaises(ErreurP96):
            proposer_paires(self.modele, seuil_cosinus=float("nan"))

    def test_texte_vide_et_corpus_duplique_refuses(self):
        with self.assertRaises(ErreurP96):
            apprendre_contextes(["Le chat dort.", "   "])
        with self.assertRaises(ErreurP96):
            apprendre_contextes(["Le chat dort.", "Le chat dort."])


if __name__ == "__main__":
    unittest.main()
