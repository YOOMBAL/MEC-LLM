# -*- coding: utf-8 -*-
import unittest
from banc_robustesse import evaluer_robustesse


class TestBancRobustesse(unittest.TestCase):
    def setUp(self):
        self.train = [
            "Le chat mange la souris.",
            "La fille lit un livre.",
            "Un chien poursuit le ballon.",
            "Une femme porte la valise.",
            "Le mécanicien répare une voiture.",
        ]
        self.controles = [
            {"id": "transfert_lexical", "phrase": "Un élève ouvre une fenêtre.", "attendu": "compatible"},
            {"id": "ordre_inverse", "phrase": "Chat le mange souris la.", "attendu": "non_conforme"},
            {"id": "ancrage_absent", "phrase": "Très chat mange la souris.", "attendu": "non_conforme"},
            {"id": "nouvelle_longueur", "phrase": "Le jeune élève ouvre une fenêtre.", "attendu": "non_conforme"},
        ]

    def test_ordre_train_ne_change_pas_le_cadre(self):
        r = evaluer_robustesse(self.train, self.controles)
        self.assertTrue(r.stabilite_ordre)

    def test_ajout_d_un_doublon_ne_change_pas_les_ancrages(self):
        r = evaluer_robustesse(self.train, self.controles)
        self.assertTrue(r.stabilite_ajout_doublon)

    def test_controles_negatifs_et_faux_positifs_sont_comptes(self):
        r = evaluer_robustesse(self.train, self.controles)
        self.assertGreaterEqual(r.controles_negatifs_detectes, 1)
        self.assertGreaterEqual(r.faux_positifs_controles, 0)
        self.assertEqual(r.nombre_controles, 4)

    def test_details_conservent_attendu_et_observe(self):
        r = evaluer_robustesse(self.train, self.controles)
        self.assertEqual(r.details[0]["attendu_controle"], "compatible")
        self.assertIn("classe_observee", r.details[0])

    def test_ids_dupliques_refuses(self):
        controles = self.controles + [dict(self.controles[0])]
        with self.assertRaises(ValueError):
            evaluer_robustesse(self.train, controles)

    def test_attendus_inconnus_refuses(self):
        controles = [dict(self.controles[0], attendu="grammatical")]
        with self.assertRaises(ValueError):
            evaluer_robustesse(self.train, controles)

    def test_absence_de_controles_refusee(self):
        with self.assertRaises(ValueError):
            evaluer_robustesse(self.train, [])

    def test_train_insuffisant_refuse(self):
        with self.assertRaises(ValueError):
            evaluer_robustesse(["Le chat dort."], self.controles)


if __name__ == "__main__":
    unittest.main(verbosity=2)
