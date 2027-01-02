# -*- coding: utf-8 -*-
import unittest

from jackknife_classes_distributionnelles import (
    ErreurJackknifeClasses,
    evaluer_sensibilite_retrait_unitaire,
)


class TestJackknifeClassesDistributionnelles(unittest.TestCase):
    def setUp(self):
        self.train = [
            "Le chat mange ici.",
            "Le chat dort dehors.",
            "Le chat observe calmement.",
            "Le chien mange dehors.",
            "Le chien dort ici.",
            "Le chien observe patiemment.",
        ]
        self.resultat = evaluer_sensibilite_retrait_unitaire(self.train)

    def test_un_retrait_est_execute_par_phrase_distincte(self):
        self.assertEqual(
            len(self.resultat.resultats_retraits),
            len(self.train),
        )
        self.assertEqual(self.resultat.nombre_phrases_train_distinctes, 6)

    def test_paire_chat_chien_survit_a_tous_les_retraits(self):
        paire = next(
            item for item in self.resultat.retention_par_paire
            if (item["forme_a"], item["forme_b"]) == ("chat", "chien")
        )
        self.assertEqual(paire["taux_retention"], 1.0)
        self.assertEqual(
            paire["statut"],
            "ROBUSTE_AU_RETRAIT_UNITAIRE",
        )

    def test_chaque_retrait_conserve_une_empreinte_sans_texte_brut(self):
        empreintes = {
            item["empreinte_phrase_retiree_sha256"]
            for item in self.resultat.resultats_retraits
        }
        self.assertEqual(len(empreintes), len(self.train))
        representation = self.resultat.vers_dict()
        rapport = repr(representation)
        for phrase in self.train:
            self.assertNotIn(phrase, rapport)
        for retrait in representation["resultats_retraits"]:
            self.assertEqual(
                len(retrait["empreinte_phrase_retiree_sha256"]),
                64,
            )

    def test_jaccard_moyen_et_pire_sont_bornes(self):
        self.assertIsNotNone(self.resultat.jaccard_moyen_retraits)
        self.assertGreaterEqual(self.resultat.jaccard_moyen_retraits, 0.0)
        self.assertLessEqual(self.resultat.jaccard_moyen_retraits, 1.0)
        self.assertGreaterEqual(self.resultat.pire_jaccard_retrait, 0.0)
        self.assertLessEqual(self.resultat.pire_jaccard_retrait, 1.0)

    def test_retention_globale_est_bornee(self):
        self.assertIsNotNone(self.resultat.taux_retention_global)
        self.assertGreaterEqual(self.resultat.taux_retention_global, 0.0)
        self.assertLessEqual(self.resultat.taux_retention_global, 1.0)

    def test_reproductibilite(self):
        autre = evaluer_sensibilite_retrait_unitaire(self.train)
        self.assertEqual(self.resultat, autre)

    def test_invariance_a_l_ordre_entree(self):
        autre = evaluer_sensibilite_retrait_unitaire(list(reversed(self.train)))
        self.assertEqual(self.resultat.paires_completes, autre.paires_completes)
        self.assertEqual(
            self.resultat.retention_par_paire,
            autre.retention_par_paire,
        )
        self.assertEqual(
            self.resultat.empreinte_train_complet,
            autre.empreinte_train_complet,
        )

    def test_doublon_exact_ne_cree_pas_un_retrait_supplementaire(self):
        autre = evaluer_sensibilite_retrait_unitaire(
            self.train + [self.train[0]]
        )
        self.assertEqual(len(autre.resultats_retraits), len(self.train))
        self.assertEqual(autre.nombre_phrases_train_brutes, len(self.train) + 1)
        self.assertEqual(
            autre.nombre_phrases_train_distinctes,
            self.resultat.nombre_phrases_train_distinctes,
        )
        self.assertEqual(autre.paires_completes, self.resultat.paires_completes)

    def test_resultat_signale_la_limite_du_jackknife(self):
        representation = self.resultat.vers_dict()
        self.assertEqual(
            representation["statut"],
            "DIAGNOSTIC_DE_SENSIBILITE_INTERNE_PAR_RETRAIT_UNITAIRE",
        )
        self.assertIn("pas une généralisation indépendante", representation["limite"])

    def test_paires_perdues_et_nouvelles_sont_tracees(self):
        for retrait in self.resultat.resultats_retraits:
            self.assertIn("paires_perdues", retrait)
            self.assertIn("paires_nouvelles_apres_retrait", retrait)
            self.assertIn("jaccard_vs_modele_complet", retrait)

    def test_seuil_retention_invalide_refuse(self):
        with self.assertRaises(ErreurJackknifeClasses):
            evaluer_sensibilite_retrait_unitaire(
                self.train, seuil_retention_minimal=1.5
            )

    def test_train_insuffisant_refuse(self):
        with self.assertRaises(ErreurJackknifeClasses):
            evaluer_sensibilite_retrait_unitaire(self.train[:2])

    def test_train_dedupplique_insuffisant_refuse(self):
        with self.assertRaises(ErreurJackknifeClasses):
            evaluer_sensibilite_retrait_unitaire(
                [self.train[0], self.train[0], self.train[1]]
            )

    def test_phrase_vide_refusee(self):
        with self.assertRaises(ErreurJackknifeClasses):
            evaluer_sensibilite_retrait_unitaire(self.train + [" "])

    def test_seuil_paire_invalide_remonte_comme_erreur_du_module(self):
        with self.assertRaises(ErreurJackknifeClasses):
            evaluer_sensibilite_retrait_unitaire(
                self.train, seuil_similarite=1.5
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
