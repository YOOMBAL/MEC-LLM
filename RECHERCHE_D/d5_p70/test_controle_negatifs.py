# -*- coding: utf-8 -*-
import unittest

from controle_negatifs import ErreurControle, evaluer_controles_negatifs


class TestControlesNegatifs(unittest.TestCase):
    def setUp(self):
        self.train = [
            "Le chat mange ici.",
            "Le chat dort dehors.",
            "Le chien mange dehors.",
            "Le chien dort ici.",
            "La femme marche rapidement.",
            "L'homme travaille lentement.",
        ]
        self.test = [
            "Un chat mange dehors.",
            "Un chat dort ici.",
            "Un chien mange ici.",
            "Un chien dort dehors.",
            "Une femme marche rapidement.",
            "Un homme travaille lentement.",
        ]
        self.references = [
            {"forme_a": "chat", "forme_b": "chien", "attendu": True},
            {"forme_a": "femme", "forme_b": "homme", "attendu": False},
            {"forme_a": "chat", "forme_b": "rapidement", "attendu": False},
        ]

    def test_controle_positif_chat_chien(self):
        resultat = evaluer_controles_negatifs(self.train, self.test, self.references)
        paire = next(x for x in resultat["details"] if {x["forme_a"], x["forme_b"]} == {"chat", "chien"})
        self.assertTrue(paire["prediction_contextuelle"])

    def test_controle_negatif_femme_homme(self):
        resultat = evaluer_controles_negatifs(self.train, self.test, self.references)
        paire = next(x for x in resultat["details"] if {x["forme_a"], x["forme_b"]} == {"femme", "homme"})
        self.assertFalse(paire["prediction_contextuelle"])

    def test_comparaison_baseline_frequence(self):
        resultat = evaluer_controles_negatifs(self.train, self.test, self.references)
        self.assertLess(
            resultat["mesures_baseline_frequence"]["exactitude"],
            resultat["mesures_contextuelles"]["exactitude"],
        )

    def test_matrice_confusion_complete(self):
        resultat = evaluer_controles_negatifs(self.train, self.test, self.references)
        matrice = resultat["mesures_contextuelles"]["matrice_confusion"]
        self.assertEqual(sum(matrice.values()), len(self.references))

    def test_annotations_non_transmises_comme_resultat_semantique(self):
        resultat = evaluer_controles_negatifs(self.train, self.test, self.references)
        self.assertEqual(resultat["statut"], "CONTROLES_SYNTHETIQUES_ANNOTES_EXTERIEUREMENT")
        self.assertIn("artificielles", resultat["limite"])

    def test_paires_vides_refusees(self):
        with self.assertRaises(ErreurControle):
            evaluer_controles_negatifs(self.train, self.test, [])

    def test_paire_dupliquee_refusee(self):
        doublons = self.references + [dict(self.references[0])]
        with self.assertRaises(ErreurControle):
            evaluer_controles_negatifs(self.train, self.test, doublons)

    def test_seuil_invalide_refuse(self):
        with self.assertRaises(ErreurControle):
            evaluer_controles_negatifs(self.train, self.test, self.references, seuil_contextuel=1.1)

    def test_forme_absente_test_refusee(self):
        refs = [{"forme_a": "chat", "forme_b": "inconnu", "attendu": False}]
        with self.assertRaises(ErreurControle):
            evaluer_controles_negatifs(self.train, self.test, refs)

    def test_annotations_booleennes_strictes(self):
        refs = [{"forme_a": "chat", "forme_b": "chien", "attendu": 1}]
        with self.assertRaises(ErreurControle):
            evaluer_controles_negatifs(self.train, self.test, refs)


if __name__ == "__main__":
    unittest.main(verbosity=2)
