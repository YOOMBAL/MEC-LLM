# -*- coding: utf-8 -*-
import unittest

from transfert_classes_distributionnelles import (
    ErreurTransfertClasses,
    evaluer_transfert_classes,
)


class TestTransfertClassesDistributionnelles(unittest.TestCase):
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
        self.resultat = evaluer_transfert_classes(self.train, self.test)

    def test_chat_chien_appris_sur_train_est_retrouve_sur_test(self):
        paire = next(
            p for p in self.resultat.paires_train
            if (p["forme_a"], p["forme_b"]) == ("chat", "chien")
        )
        self.assertEqual(paire["statut_test"], "TRANSFERT_CONTEXTUEL_REPRODUIT")
        self.assertEqual(paire["similarite_test"], 1.0)

    def test_aucune_classe_n_est_induite_depuis_test(self):
        paires_apprises = {
            (p["forme_a"], p["forme_b"])
            for p in self.resultat.paires_train
        }
        self.assertTrue(paires_apprises)
        self.assertNotIn(("homme", "femme"), paires_apprises)

    def test_taux_de_transfert_mesure(self):
        self.assertEqual(self.resultat.nombre_paires_evaluables, len(self.resultat.paires_train))
        self.assertIsNotNone(self.resultat.taux_transfert)
        self.assertGreaterEqual(self.resultat.taux_transfert, 0.0)
        self.assertLessEqual(self.resultat.taux_transfert, 1.0)

    def test_transfert_superieur_au_controle_permute(self):
        # Sur cette fixture, les trois paires apprises sont reproduites
        # dans TEST ; aucune ne passe les seuils après permutation.
        self.assertEqual(self.resultat.nombre_paires_evaluables, 3)
        self.assertEqual(self.resultat.taux_transfert, 1.0)
        self.assertEqual(self.resultat.taux_transfert_controle, 0.0)
        self.assertGreater(
            self.resultat.taux_transfert,
            self.resultat.taux_transfert_controle,
        )

    def test_test_permute_ne_change_pas_le_modele_train(self):
        autre = evaluer_transfert_classes(
            self.train,
            self.test + ["Une table avance rapidement."],
        )
        self.assertEqual(
            self.resultat.classes_train_gelées,
            autre.classes_train_gelées,
        )
        self.assertEqual(self.resultat.empreinte_train, autre.empreinte_train)

    def test_les_formes_absentes_sont_signalees(self):
        resultat = evaluer_transfert_classes(
            self.train,
            [
                "Un chat mange dehors.",
                "Un chat dort ici.",
                "Une femme marche rapidement.",
                "Un homme travaille lentement.",
            ],
        )
        self.assertTrue(resultat.paires_non_couvertes_test)

    def test_refuse_fuite_phrase_identique(self):
        with self.assertRaises(ErreurTransfertClasses):
            evaluer_transfert_classes(
                ["Le chat mange ici.", "Le chien dort dehors."],
                ["Le chat mange ici.", "Un chien court dehors."],
            )

    def test_train_insuffisant_refuse(self):
        with self.assertRaises(ErreurTransfertClasses):
            evaluer_transfert_classes(["Le chat dort."], self.test)

    def test_test_insuffisant_refuse(self):
        with self.assertRaises(ErreurTransfertClasses):
            evaluer_transfert_classes(self.train, ["Le chat dort."])

    def test_phrases_identiques_seulement_dans_train_refusees(self):
        with self.assertRaises(ErreurTransfertClasses):
            evaluer_transfert_classes(
                ["Le chat dort ici.", "Le chat dort ici."],
                self.test,
            )

    def test_graine_vide_refusee(self):
        with self.assertRaises(ErreurTransfertClasses):
            evaluer_transfert_classes(self.train, self.test, graine_permutation=" ")

    def test_resultat_ne_revendiqe_pas_la_grammaire(self):
        representation = self.resultat.vers_dict()
        self.assertEqual(
            representation["statut"],
            "TRANSFERT_DE_CLASSES_GELEES_MESURE_SANS_ANNOTATION",
        )
        self.assertIn("ne valide pas", representation["limite"])

    def test_empreintes_distinctes(self):
        self.assertNotEqual(self.resultat.empreinte_train, self.resultat.empreinte_test)
        self.assertNotEqual(self.resultat.empreinte_test, self.resultat.empreinte_test_permute)

    def test_parametre_seuil_invalide_refuse(self):
        with self.assertRaises(ValueError):
            evaluer_transfert_classes(self.train, self.test, seuil_similarite=2.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
