# -*- coding: utf-8 -*-
import unittest
from comparaison_methodes_surface import comparer_methodes_surface, _mesures


class TestComparaisonMethodesSurface(unittest.TestCase):
    def setUp(self):
        self.train = [
            "Le chat mange la souris.",
            "La fille lit un livre.",
            "Un chien poursuit le ballon.",
            "Une femme porte la valise.",
            "Le mécanicien répare une voiture.",
            "La voisine prépare un repas.",
        ]
        self.controles = [
            {"id": "nouveau_lexique", "phrase": "Le pilote conduit une moto.",
             "attendu": "signature_presente"},
            {"id": "autre_phrase", "phrase": "La vendeuse prépare un panier.",
             "attendu": "signature_presente"},
            {"id": "motif_absent", "phrase": "Soudain, plusieurs nuages disparaissent.",
             "attendu": "signature_absente"},
            {"id": "ordre_perturbe", "phrase": "Chat le souris la mange.",
             "attendu": "signature_absente"},
            {"id": "longueur_perturbee", "phrase": "Le jeune pilote conduit une moto rouge.",
             "attendu": "signature_absente"},
            {"id": "ancrage_perturbe", "phrase": "Très pilote conduit une moto.",
             "attendu": "signature_absente"},
        ]

    def test_compare_toutes_les_methodes_sur_les_memes_controles(self):
        r = comparer_methodes_surface(self.train, self.controles)
        self.assertEqual(set(r["resultats"]), {
            "cadre_P63", "motifs_P66",
            "baseline_majoritaire_oracle_diagnostic",
            "baseline_toujours_positive", "baseline_toujours_negative",
        })

    def test_tous_les_controles_sont_traces(self):
        r = comparer_methodes_surface(self.train, self.controles)
        self.assertEqual(len(r["details"]), len(self.controles))
        self.assertEqual(r["details"][0]["id"], "nouveau_lexique")

    def test_les_methodes_produisent_des_mesures_bornees(self):
        r = comparer_methodes_surface(self.train, self.controles)
        for m in r["resultats"].values():
            for cle in ("exactitude", "precision", "rappel", "f1"):
                self.assertGreaterEqual(m[cle], 0.0)
                self.assertLessEqual(m[cle], 1.0)

    def test_matrice_confusion_coherente(self):
        m = _mesures(
            ["signature_presente", "signature_absente"],
            ["signature_presente", "signature_presente"],
        )
        self.assertEqual(m["vrais_positifs"], 1)
        self.assertEqual(m["faux_positifs"], 1)
        self.assertEqual(m["exactitude"], 0.5)

    def test_train_vide_ou_trop_court_refuse(self):
        with self.assertRaises(ValueError):
            comparer_methodes_surface(["Le chat dort."], self.controles)

    def test_controles_absents_refuses(self):
        with self.assertRaises(ValueError):
            comparer_methodes_surface(self.train, [])

    def test_ids_dupliques_refuses(self):
        controles = self.controles + [dict(self.controles[0])]
        with self.assertRaises(ValueError):
            comparer_methodes_surface(self.train, controles)

    def test_etiquette_non_protocolaire_refusee(self):
        controles = [dict(self.controles[0], attendu="grammatical")]
        with self.assertRaises(ValueError):
            comparer_methodes_surface(self.train, controles)

    def test_limites_sont_explicites(self):
        r = comparer_methodes_surface(self.train, self.controles)
        self.assertTrue(any("grammaticalité" in x for x in r["limites"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
