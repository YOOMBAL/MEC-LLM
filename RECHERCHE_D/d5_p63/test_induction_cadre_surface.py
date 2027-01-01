# -*- coding: utf-8 -*-
"""Tests D5-P63 : induction sans lexique ni labels et transfert lexical contrôlé."""
import unittest
from induction_cadre_surface import (
    ErreurInductionSurface, induire_cadre_surface, verifier_phrase,
)


class TestInductionCadreSurface(unittest.TestCase):
    def setUp(self):
        self.train = [
            "Le chat mange la souris.",
            "La fille lit un livre.",
            "Un chien poursuit le ballon.",
            "Une femme porte la valise.",
            "Le mécanicien répare une voiture.",
        ]
        self.cadre = induire_cadre_surface(self.train)

    def test_apprend_les_positions_de_formes_recurrentes(self):
        cadre = self.cadre
        self.assertEqual(cadre.longueur, 5)
        self.assertTrue(any(set(g) == {0, 3} for g in cadre.groupes_ancrage))
        vocab = cadre.vocabulaires_ancrage[
            next(i for i, g in enumerate(cadre.groupes_ancrage) if set(g) == {0, 3})
        ]
        self.assertTrue({"le", "la", "un", "une"}.issubset(set(vocab)))

    def test_transfert_vers_nouveaux_noms_et_verbe(self):
        r = verifier_phrase(self.cadre, "Un élève ouvre une fenêtre.")
        self.assertEqual(r["statut"], "COMPATIBLE_CADRE_SURFACE")
        self.assertEqual(r["positions_ouvertes"], [1, 2, 4])

    def test_ordre_des_ancrages_inverse_refuse(self):
        r = verifier_phrase(self.cadre, "Chat le mange souris la.")
        self.assertEqual(r["statut"], "NON_CONFORME")

    def test_longueur_inconnue_refusee(self):
        r = verifier_phrase(self.cadre, "Le jeune élève ouvre une fenêtre.")
        self.assertEqual(r["statut"], "NON_CONFORME")
        self.assertIn("longueur_differente_du_cadre", r["raisons"])

    def test_pas_de_labels_ni_de_lexique_en_entree(self):
        # Le contrat ne reçoit qu'une collection de phrases brutes.
        self.assertEqual(self.cadre.nombre_phrases_train, len(self.train))

    def test_empreinte_train_stable(self):
        autre = induire_cadre_surface(list(self.train))
        self.assertEqual(self.cadre.empreinte_train, autre.empreinte_train)

    def test_train_modifie_change_empreinte(self):
        autre = induire_cadre_surface(self.train + ["Le voisin ferme la porte."])
        self.assertNotEqual(self.cadre.empreinte_train, autre.empreinte_train)

    def test_longueurs_heterogenes_refusees(self):
        with self.assertRaises(ErreurInductionSurface):
            induire_cadre_surface(["Le chat dort.", "Le petit chat dort ici."])

    def test_corpus_trop_petit_refuse(self):
        with self.assertRaises(ErreurInductionSurface):
            induire_cadre_surface(["Le chat dort."])

    def test_aucune_fonction_semantique_n_est_affirmee(self):
        r = verifier_phrase(self.cadre, "La technicienne contrôle le moteur.")
        self.assertIn("Compatibilite de surface", r["avertissement"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
