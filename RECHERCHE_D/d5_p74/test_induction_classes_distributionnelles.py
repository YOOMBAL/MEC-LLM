# -*- coding: utf-8 -*-
import unittest

from induction_classes_distributionnelles import (
    ErreurInductionClasses,
    induire_classes_distributionnelles,
)


class TestInductionClassesDistributionnelles(unittest.TestCase):
    def setUp(self):
        self.train = [
            "Le chat mange ici.",
            "Le chat dort dehors.",
            "Le chien mange dehors.",
            "Le chien dort ici.",
            "La femme marche rapidement.",
            "Un homme travaille lentement.",
        ]
        self.resultat = induire_classes_distributionnelles(self.train)

    def test_regroupe_deux_formes_dans_des_contextes_proches(self):
        groupes = [set(classe["formes"]) for classe in self.resultat.classes]
        self.assertTrue(any({"chat", "chien"} <= groupe for groupe in groupes))

    def test_paire_candidate_conserve_les_contextes_communs(self):
        paire = next(
            p for p in self.resultat.paires_candidates
            if (p["forme_a"], p["forme_b"]) == ("chat", "chien")
        )
        self.assertIn("GAUCHE:le", paire["contextes_communs"])
        self.assertIn("DROITE:mange", paire["contextes_communs"])
        self.assertIn("DROITE:dort", paire["contextes_communs"])

    def test_les_resultats_restent_des_hypotheses(self):
        representation = self.resultat.vers_dict()
        self.assertEqual(
            representation["statut"],
            "HYPOTHESES_DISTRIBUTIONNELLES_A_VALIDER",
        )
        self.assertIn("ne prouve", representation["limite"])

    def test_aucune_categorie_grammaticale_n_est_injectee(self):
        representation = self.resultat.vers_dict()
        self.assertNotIn("POS", representation)
        self.assertNotIn("categorie_grammaticale", representation)
        self.assertNotIn("etiquette", representation)

    def test_les_formes_debut_de_phrase_ne_sont_pas_fusionnees_sur_un_seul_contexte(self):
        phrases = [
            "Le chat mange ici.",
            "Un chien mange ici.",
            "Le chat dort dehors.",
            "Un chien dort dehors.",
        ]
        resultat = induire_classes_distributionnelles(phrases)
        paires = {
            (p["forme_a"], p["forme_b"])
            for p in resultat.paires_candidates
        }
        self.assertNotIn(("le", "un"), paires)

    def test_frequence_compte_les_phrases_distinctes(self):
        phrases = [
            "Le chat dort ici.",
            "Le chat dort ici.",
            "Le chien dort dehors.",
            "Le chat mange ici.",
        ]
        resultat = induire_classes_distributionnelles(phrases)
        self.assertEqual(resultat.nombre_phrases_train, 4)
        self.assertEqual(resultat.nombre_phrases_distinctes, 3)
        self.assertEqual(resultat.frequences_phrases["chat"], 2)

    def test_resultat_reproductible_et_independant_de_l_ordre(self):
        autre = induire_classes_distributionnelles(list(reversed(self.train)))
        self.assertEqual(self.resultat.classes, autre.classes)
        self.assertEqual(self.resultat.paires_candidates, autre.paires_candidates)
        self.assertEqual(self.resultat.empreinte_train, autre.empreinte_train)

    def test_phrase_dupliquee_ne_change_pas_les_hypotheses(self):
        autre = induire_classes_distributionnelles(self.train + [self.train[0]])
        self.assertEqual(self.resultat.classes, autre.classes)
        self.assertEqual(self.resultat.empreinte_train, autre.empreinte_train)

    def test_aucune_fusion_par_transitivite_simple(self):
        # A-B et B-C partagent chacun deux contextes, mais A-C n'en partage
        # aucun : le regroupement complet doit refuser la classe à trois.
        from induction_classes_distributionnelles import _regrouper_completement
        profils = {
            "a": {"GAUCHE:x", "DROITE:y"},
            "b": {"GAUCHE:x", "DROITE:y", "GAUCHE:z", "DROITE:w"},
            "c": {"GAUCHE:z", "DROITE:w"},
        }
        classes = _regrouper_completement(
            ["a", "b", "c"],
            profils,
            seuil_similarite=0.3,
            contextes_communs_minimaux=2,
            taille_classe_minimale=2,
        )
        formes = [set(classe["formes"]) for classe in classes]
        self.assertFalse(any(groupe == {"a", "b", "c"} for groupe in formes))
        self.assertTrue(all(len(groupe) == 2 for groupe in formes))

    def test_filtre_par_support_minimal(self):
        resultat = induire_classes_distributionnelles(
            self.train, support_forme_minimal=3
        )
        self.assertIn("femme", resultat.profils)
        self.assertIn("homme", resultat.profils)
        formes_proposees = {
            forme
            for classe in resultat.classes
            for forme in classe["formes"]
        }
        self.assertNotIn("femme", formes_proposees)
        self.assertNotIn("homme", formes_proposees)

    def test_seuil_invalide_refuse(self):
        with self.assertRaises(ErreurInductionClasses):
            induire_classes_distributionnelles(self.train, seuil_similarite=1.5)

    def test_contextes_communs_invalides_refuses(self):
        with self.assertRaises(ErreurInductionClasses):
            induire_classes_distributionnelles(
                self.train, contextes_communs_minimaux=0
            )

    def test_support_invalide_refuse(self):
        with self.assertRaises(ErreurInductionClasses):
            induire_classes_distributionnelles(self.train, support_forme_minimal=0)

    def test_phrases_insuffisantes_refusees(self):
        with self.assertRaises(ErreurInductionClasses):
            induire_classes_distributionnelles(["Le chat dort."])

    def test_phrase_vide_refusee(self):
        with self.assertRaises(ErreurInductionClasses):
            induire_classes_distributionnelles(["Le chat dort.", " "])

    def test_deux_phrases_identiques_ne_constituent_pas_deux_observations(self):
        with self.assertRaises(ErreurInductionClasses):
            induire_classes_distributionnelles(
                ["Le chat dort ici.", "Le chat dort ici."]
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
