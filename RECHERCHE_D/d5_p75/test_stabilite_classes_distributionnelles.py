# -*- coding: utf-8 -*-
import unittest

from stabilite_classes_distributionnelles import (
    ErreurStabiliteClasses,
    _permuter_ordre,
    evaluer_stabilite_classes,
)
from induction_cadre_surface import tokeniser_phrase


class TestStabiliteClassesDistributionnelles(unittest.TestCase):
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
        self.resultat = evaluer_stabilite_classes(self.train, self.test)

    def test_paire_chat_chien_reapparait_sur_test(self):
        self.assertIn(("chat", "chien"), self.resultat.paires_train)
        self.assertIn(("chat", "chien"), self.resultat.paires_test)
        self.assertIn(("chat", "chien"), self.resultat.paires_stables)

    def test_stabilite_reelle_est_mesurable(self):
        self.assertIsNotNone(self.resultat.jaccard_stabilite)
        self.assertGreaterEqual(self.resultat.jaccard_stabilite, 0.0)
        self.assertLessEqual(self.resultat.jaccard_stabilite, 1.0)

    def test_controle_permute_est_calculable(self):
        self.assertIsNotNone(self.resultat.jaccard_controle_permute)
        self.assertGreaterEqual(self.resultat.jaccard_controle_permute, 0.0)
        self.assertLessEqual(self.resultat.jaccard_controle_permute, 1.0)

    def test_structure_observee_plus_stable_que_controle_factice(self):
        # Sur cette fixture, les trois paires de classes sont identiques
        # entre TRAIN et TEST ; le contrôle permuté n'en reproduit aucune.
        self.assertEqual(self.resultat.jaccard_stabilite, 1.0)
        self.assertEqual(self.resultat.jaccard_controle_permute, 0.0)
        self.assertGreater(
            self.resultat.jaccard_stabilite,
            self.resultat.jaccard_controle_permute,
        )

    def test_resultat_ne_revendiqe_pas_la_grammaire(self):
        representation = self.resultat.vers_dict()
        self.assertEqual(
            representation["statut"],
            "MESURE_DE_STABILITE_DISTRIBUTIONNELLE_SANS_VERITE_GRAMMATICALE",
        )
        self.assertIn("ne prouve", representation["limite"])

    def test_permutation_conserve_les_sacs_de_mots_et_longueurs(self):
        permutees = _permuter_ordre(self.train, "graine-fixe")
        sacs_originaux = sorted(
            tuple(sorted(tokeniser_phrase(phrase))) for phrase in self.train
        )
        sacs_permutes = sorted(
            tuple(sorted(tokeniser_phrase(phrase))) for phrase in permutees
        )
        self.assertEqual(sacs_originaux, sacs_permutes)
        self.assertEqual(
            sorted(len(tokeniser_phrase(phrase)) for phrase in self.train),
            sorted(len(tokeniser_phrase(phrase)) for phrase in permutees),
        )

    def test_permutation_reproductible(self):
        a = _permuter_ordre(self.train, "graine-fixe")
        b = _permuter_ordre(self.train, "graine-fixe")
        self.assertEqual(a, b)

    def test_graine_differente_peut_modifier_permutation(self):
        a = _permuter_ordre(self.train, "graine-a")
        b = _permuter_ordre(self.train, "graine-b")
        self.assertNotEqual(a, b)

    def test_fuite_phrase_identique_refusee(self):
        with self.assertRaises(ErreurStabiliteClasses):
            evaluer_stabilite_classes(
                ["Le chat mange ici.", "Le chien dort dehors."],
                ["Le chat mange ici.", "Un chien court dehors."],
            )

    def test_train_insuffisant_refuse(self):
        with self.assertRaises(ErreurStabiliteClasses):
            evaluer_stabilite_classes(["Le chat dort."], self.test)

    def test_test_insuffisant_refuse(self):
        with self.assertRaises(ErreurStabiliteClasses):
            evaluer_stabilite_classes(self.train, ["Le chat dort."])

    def test_phrases_identiques_seulement_dans_train_refusees(self):
        with self.assertRaises(ErreurStabiliteClasses):
            evaluer_stabilite_classes(
                ["Le chat dort ici.", "Le chat dort ici."],
                self.test,
            )

    def test_graine_vide_refusee(self):
        with self.assertRaises(ErreurStabiliteClasses):
            evaluer_stabilite_classes(self.train, self.test, graine_permutation=" ")

    def test_aucune_candidature_est_marquee_non_mesurable(self):
        resultat = evaluer_stabilite_classes(
            ["Le chat dort.", "Un chien marche."],
            ["Une fille chante.", "Un homme arrive."],
        )
        self.assertEqual(resultat.paires_train, ())
        self.assertIsNone(resultat.jaccard_stabilite)

    def test_empreintes_separent_corpus_et_controles(self):
        self.assertNotEqual(self.resultat.empreinte_train, self.resultat.empreinte_test)
        self.assertNotEqual(
            self.resultat.empreinte_train,
            self.resultat.empreinte_controle_train,
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
