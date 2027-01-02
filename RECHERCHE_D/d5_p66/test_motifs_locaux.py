# -*- coding: utf-8 -*-
import unittest
from motifs_locaux import ErreurMotifs, induire_motifs_locaux, rechercher_motifs


class TestMotifsLocaux(unittest.TestCase):
    def setUp(self):
        self.train = [
            "Le chat mange la souris.",
            "Le chien mange la viande.",
            "La femme mange du pain.",
            "Le chat dort ici.",
            "Le chien dort dehors.",
        ]
        self.modele = induire_motifs_locaux(self.train)

    def test_decouvre_un_motif_lexical_recurrent(self):
        self.assertIn(("mange",), self.modele.motifs)
        i = self.modele.motifs.index(("mange",))
        self.assertEqual(self.modele.supports[i], 3)

    def test_transfert_du_motif_dans_un_contexte_nouveau(self):
        r = rechercher_motifs(self.modele, "Un élève mange une pomme.")
        self.assertEqual(r["statut"], "MOTIF(S)_OBSERVE(S)")
        self.assertEqual(r["motifs_presents"][0]["motif"], ["mange"])

    def test_phrase_sans_motif_est_signalee(self):
        r = rechercher_motifs(self.modele, "Cette voiture avance lentement.")
        self.assertEqual(r["statut"], "AUCUN_MOTIF_APPRIS_RETROUVE")

    def test_support_compte_les_phrases_et_non_les_repetitions_internes(self):
        m = induire_motifs_locaux([
            "Le chat mange mange vite.",
            "Le chien mange la viande.",
        ], longueur_minimale=1, longueur_maximale=1)
        i = m.motifs.index(("mange",))
        self.assertEqual(m.supports[i], 2)

    def test_empreinte_stable(self):
        autre = induire_motifs_locaux(list(self.train))
        self.assertEqual(self.modele.empreinte_train, autre.empreinte_train)

    def test_train_insuffisant_refuse(self):
        with self.assertRaises(ErreurMotifs):
            induire_motifs_locaux(["Le chat dort."])

    def test_parametres_invalides_refuses(self):
        with self.assertRaises(ErreurMotifs):
            induire_motifs_locaux(self.train, longueur_minimale=0)
        with self.assertRaises(ErreurMotifs):
            induire_motifs_locaux(self.train, longueur_minimale=3, longueur_maximale=2)

    def test_aucune_interpretation_grammaticale_affirmee(self):
        r = rechercher_motifs(self.modele, "Un élève mange une pomme.")
        self.assertIn("aucune catégorie grammaticale", r["avertissement"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
