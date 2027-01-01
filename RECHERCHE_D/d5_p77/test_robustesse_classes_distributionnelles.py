# -*- coding: utf-8 -*-
import unittest

from robustesse_classes_distributionnelles import (
    ErreurRobustesseClasses,
    evaluer_robustesse_classes,
)


class TestRobustesseClassesDistributionnelles(unittest.TestCase):
    def setUp(self):
        self.train = [
            "Le chat mange ici.",
            "Le chat dort dehors.",
            "Le chien mange dehors.",
            "Le chien dort ici.",
        ]
        self.jeux = {
            "variation_lexicale": [
                "Un chat observe calmement.",
                "Un chien observe attentivement.",
                "Un chat poursuit doucement.",
                "Un chien poursuit rapidement.",
            ],
            "phrases_longues": [
                "Un petit chat observe le grand jardin calme.",
                "Un jeune chien observe le champ paisible.",
                "Le vieux chat poursuit le ballon rouge.",
                "Le grand chien poursuit une balle jaune.",
                "Le chat dort tranquillement dans la maison.",
                "Le chien dort profondément dans le chenil.",
            ],
            "construction_variee": [
                "Pres du portail le chat observe calmement.",
                "Au fond du jardin le chien observe patiemment.",
                "Avant la nuit le chat poursuit doucement le ballon.",
                "Au lever du jour le chien poursuit prudemment la balle.",
                "Dans le jardin le chat dort paisiblement.",
                "Dans le chenil le chien dort profondement.",
            ],
        }
        self.resultat = evaluer_robustesse_classes(self.train, self.jeux)

    def test_trois_conditions_sont_evaluees_separement(self):
        self.assertEqual(self.resultat.nombre_conditions, 3)
        self.assertEqual(
            [c["condition"] for c in self.resultat.conditions],
            ["construction_variee", "phrases_longues", "variation_lexicale"],
        )

    def test_classe_chat_chien_transferee_dans_chaque_condition(self):
        for condition in self.resultat.conditions:
            paire = next(
                p for p in condition["paires"]
                if (p["forme_a"], p["forme_b"]) == ("chat", "chien")
            )
            self.assertEqual(
                paire["statut_test"],
                "TRANSFERT_CONTEXTUEL_REPRODUIT",
                msg=condition["condition"],
            )

    def test_les_longueurs_sont_mesurees(self):
        longue = next(
            c for c in self.resultat.conditions
            if c["condition"] == "phrases_longues"
        )
        self.assertGreater(longue["longueur_moyenne_tokens"], 4)
        self.assertGreater(longue["longueur_max_tokens"], longue["longueur_min_tokens"])

    def test_nouveaute_lexicale_est_mesuree(self):
        lexicale = next(
            c for c in self.resultat.conditions
            if c["condition"] == "variation_lexicale"
        )
        self.assertGreater(lexicale["vocabulaire_nouveau_vs_train"], 0)
        self.assertGreater(lexicale["proportion_vocabulaire_nouveau"], 0.0)

    def test_modele_train_reste_identique_dans_les_conditions(self):
        empreintes = {c["empreinte_train"] for c in self.resultat.conditions}
        self.assertEqual(len(empreintes), 1)
        self.assertEqual(self.resultat.empreinte_train, next(iter(empreintes)))

    def test_controle_permute_est_present_pour_chaque_condition(self):
        for condition in self.resultat.conditions:
            self.assertIsNotNone(condition["taux_transfert_controle"])
            self.assertNotEqual(
                condition["empreinte_test"],
                condition["empreinte_test_permute"],
            )

    def test_empreintes_test_distinctes(self):
        empreintes = {c["empreinte_test"] for c in self.resultat.conditions}
        self.assertEqual(len(empreintes), 3)

    def test_resultat_ne_revendiqe_pas_la_grammaire(self):
        representation = self.resultat.vers_dict()
        self.assertEqual(
            representation["statut"],
            "ROBUSTESSE_DE_TRANSFERT_SUR_CONDITIONS_SEPAREES",
        )
        self.assertIn("ne démontrent", representation["limite"])

    def test_refuse_fuite_entre_train_et_test(self):
        jeux = dict(self.jeux)
        jeux["condition_fuite"] = [
            "Le chat mange ici.",
            "Une phrase totalement nouvelle apparaît.",
        ]
        with self.assertRaises(ErreurRobustesseClasses):
            evaluer_robustesse_classes(self.train, jeux)

    def test_refuse_phrase_reutilisee_entre_conditions(self):
        jeux = dict(self.jeux)
        jeux["autre_condition"] = [
            "Un chat observe calmement.",
            "Un chien observe attentivement.",
        ]
        with self.assertRaises(ErreurRobustesseClasses):
            evaluer_robustesse_classes(self.train, jeux)

    def test_refuse_lot_insuffisant(self):
        jeux = dict(self.jeux)
        jeux["trop_court"] = ["Une seule phrase."]
        with self.assertRaises(ErreurRobustesseClasses):
            evaluer_robustesse_classes(self.train, jeux)

    def test_refuse_conditions_insuffisantes(self):
        with self.assertRaises(ErreurRobustesseClasses):
            evaluer_robustesse_classes(self.train, {"seule": self.jeux["variation_lexicale"]})

    def test_refuse_nom_condition_vide(self):
        with self.assertRaises(ErreurRobustesseClasses):
            evaluer_robustesse_classes(self.train, {" ": self.jeux["variation_lexicale"], "autre": self.jeux["phrases_longues"]})

    def test_refuse_graine_vide(self):
        with self.assertRaises(ErreurRobustesseClasses):
            evaluer_robustesse_classes(self.train, self.jeux, graine_permutation=" ")

    def test_reproductibilite(self):
        autre = evaluer_robustesse_classes(self.train, self.jeux)
        self.assertEqual(self.resultat, autre)


if __name__ == "__main__":
    unittest.main(verbosity=2)
