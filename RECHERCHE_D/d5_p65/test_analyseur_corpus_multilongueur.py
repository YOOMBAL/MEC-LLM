# -*- coding: utf-8 -*-
import unittest
from analyseur_corpus_multilongueur import analyser_corpus_multilongueur


class TestAnalyseurCorpusMultiLongueur(unittest.TestCase):
    def setUp(self):
        self.train = [
            "Le chat mange la souris.",
            "La fille lit un livre.",
            "Un chien poursuit le ballon.",
            "Une femme porte la valise.",
            "Le petit chat dort ici.",
            "La jeune fille lit bien.",
            "Un élève ouvre une fenêtre.",
        ]
        self.controles = [
            {"id": "longueur_cinq", "phrase": "Une élève ferme la porte."},
            {"id": "longueur_six", "phrase": "La jeune femme marche très vite."},
            {"id": "longueur_non_apprise", "phrase": "Le très jeune élève ouvre la grande fenêtre."},
        ]

    def test_partitionne_sans_melanger_les_longueurs(self):
        r = analyser_corpus_multilongueur(self.train, self.controles)
        longueurs = [g.longueur for g in r.groupes]
        self.assertEqual(longueurs, sorted(set(longueurs)))
        self.assertEqual(sum(g.nombre_train for g in r.groupes), len(self.train))

    def test_modele_induit_seulement_si_deux_phrases(self):
        r = analyser_corpus_multilongueur(
            ["Le chat dort.", "La fille lit.", "Un petit oiseau chante très fort."]
        )
        statuts = {g.longueur: g.statut for g in r.groupes}
        self.assertEqual(statuts[3], "MODELE_INDUIT")
        self.assertEqual(statuts[6], "DONNEES_INSUFFISANTES")

    def test_controle_sans_longueur_apprise_est_signale(self):
        r = analyser_corpus_multilongueur(self.train, self.controles)
        item = next(x for x in r.controles if x["id"] == "longueur_non_apprise")
        self.assertEqual(item["statut"], "LONGUEUR_NON_APPRISE")

    def test_controle_est_route_vers_son_modele_de_longueur(self):
        r = analyser_corpus_multilongueur(self.train, self.controles)
        item = next(x for x in r.controles if x["id"] == "longueur_cinq")
        self.assertEqual(item["longueur"], 5)
        self.assertNotEqual(item["statut"], "LONGUEUR_NON_APPRISE")

    def test_train_vide_refuse(self):
        with self.assertRaises(ValueError):
            analyser_corpus_multilongueur([])

    def test_id_controle_duplique_refuse(self):
        c = [{"id": "x", "phrase": "Le chat dort."},
             {"id": "x", "phrase": "La fille lit."}]
        with self.assertRaises(ValueError):
            analyser_corpus_multilongueur(self.train, c)

    def test_controle_mal_forme_refuse(self):
        with self.assertRaises(ValueError):
            analyser_corpus_multilongueur(self.train, [{"id": "x"}])

    def test_resultat_documente_la_limite_semantique(self):
        r = analyser_corpus_multilongueur(self.train)
        self.assertIn("aucune grammaticalité", r.vers_dict()["interpretation"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
