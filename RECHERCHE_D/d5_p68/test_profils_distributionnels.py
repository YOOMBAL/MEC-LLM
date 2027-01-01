# -*- coding: utf-8 -*-
import unittest
from profils_distributionnels import (
    ErreurDistributionnelle, apprendre_profils, proposer_similaires,
    similarite_jaccard,
)


class TestProfilsDistributionnels(unittest.TestCase):
    def setUp(self):
        self.train = [
            "Le chat mange la souris.",
            "Le chien mange la viande.",
            "Le chat dort ici.",
            "Le chien dort dehors.",
            "Un oiseau mange des graines.",
        ]
        self.modele = apprendre_profils(self.train)

    def test_formes_aux_contextes_proches_sont_candidates(self):
        resultats = proposer_similaires(self.modele, seuil=0.5)
        paires = {(x["forme_a"], x["forme_b"]) for x in resultats}
        self.assertIn(("chat", "chien"), paires)

    def test_contextes_sont_tracables(self):
        resultats = proposer_similaires(self.modele, seuil=0.5)
        paire = next(x for x in resultats if (x["forme_a"], x["forme_b"]) == ("chat", "chien"))
        self.assertIn("GAUCHE:le", paire["contextes_communs"])
        self.assertIn("DROITE:mange", paire["contextes_communs"])

    def test_jaccard_exact(self):
        self.assertEqual(similarite_jaccard({"a", "b"}, {"b", "c"}), 1 / 3)

    def test_seuil_filtre_les_paires(self):
        bas = proposer_similaires(self.modele, seuil=0.4)
        haut = proposer_similaires(self.modele, seuil=0.95)
        self.assertGreaterEqual(len(bas), len(haut))

    def test_profils_reproductibles(self):
        autre = apprendre_profils(list(self.train))
        self.assertEqual(self.modele.profils, autre.profils)
        self.assertEqual(self.modele.empreinte_train, autre.empreinte_train)

    def test_train_insuffisant_refuse(self):
        with self.assertRaises(ErreurDistributionnelle):
            apprendre_profils(["Le chat dort."])

    def test_seuil_invalide_refuse(self):
        with self.assertRaises(ErreurDistributionnelle):
            proposer_similaires(self.modele, seuil=1.5)

    def test_support_invalide_refuse(self):
        with self.assertRaises(ErreurDistributionnelle):
            proposer_similaires(self.modele, support_contextuel_minimal=0)

    def test_resultats_ne_sont_pas_des_categories(self):
        resultats = proposer_similaires(self.modele)
        if resultats:
            self.assertEqual(resultats[0]["statut"], "CANDIDAT_SIMILARITE_CONTEXTUELLE")


if __name__ == "__main__":
    unittest.main(verbosity=2)
