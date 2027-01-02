# -*- coding: utf-8 -*-
"""Tests D5-P58 : abstraction de types et transfert lexical synthétique."""
import unittest

from adapter_p22_p57 import (
    ErreurAdaptateurP58,
    construire_lot_p58,
    extraire_caracteristiques_p58,
    induire_depuis_annotations_p58,
)
from parseur_francais_prudent_d5_p22 import EntreeEntiteP22, EntreeVerbeP22
from inducteur_regles import appliquer_regles


def lexiques():
    entites = {
        "capteur": EntreeEntiteP22("capteur-id", "instrument"),
        "détecteur": EntreeEntiteP22("detecteur-id", "instrument"),
        "sonde": EntreeEntiteP22("sonde-id", "instrument"),
        "pression": EntreeEntiteP22("pression-id", "grandeur"),
        "tension": EntreeEntiteP22("tension-id", "grandeur"),
        "température": EntreeEntiteP22("temperature-id", "grandeur"),
        "pompe": EntreeEntiteP22("pompe-id", "installation"),
        "réservoir": EntreeEntiteP22("reservoir-id", "installation"),
        "cuve": EntreeEntiteP22("cuve-id", "installation"),
        "eau": EntreeEntiteP22("eau-id", "fluide"),
        "huile": EntreeEntiteP22("huile-id", "fluide"),
        "liquide": EntreeEntiteP22("liquide-id", "fluide"),
    }
    verbes = (
        EntreeVerbeP22(("mesure",), "mesurer", "MESURER"),
        EntreeVerbeP22(("contient",), "contenir", "CONTENIR"),
    )
    return entites, verbes


class TestsD5P58(unittest.TestCase):
    def setUp(self):
        self.entites, self.verbes = lexiques()
        self.train = [
            {"id": "t1", "texte": "Le capteur mesure la pression.", "label": "MESURE"},
            {"id": "t2", "texte": "Le détecteur mesure la tension.", "label": "MESURE"},
            {"id": "t3", "texte": "La pompe contient l'eau.", "label": "CONTENANCE"},
            {"id": "t4", "texte": "Le réservoir contient l'huile.", "label": "CONTENANCE"},
        ]

    def test_extraction_exclut_lexique_et_label(self):
        features, trace = extraire_caracteristiques_p58(
            "Le capteur mesure la pression.", self.entites, self.verbes
        )
        self.assertEqual(features["type_agent"], "instrument")
        self.assertEqual(features["type_patient"], "grandeur")
        self.assertNotIn("predicat", features)
        self.assertNotIn("lemme", features)
        self.assertNotIn("capteur-id", repr(features))
        self.assertEqual(len(trace.sha256_texte), 64)

    def test_label_externe_non_injecte_dans_features(self):
        exemples, traces = construire_lot_p58(
            self.train, self.entites, self.verbes
        )
        self.assertEqual(exemples[0]["label"], "MESURE")
        self.assertNotIn("label", exemples[0]["features"])
        self.assertEqual([t.identifiant for t in traces], ["t1", "t2", "t3", "t4"])

    def test_transfert_vers_entites_lexicalement_nouvelles(self):
        regles, exemples, _ = induire_depuis_annotations_p58(
            self.train, self.entites, self.verbes, support_minimal=2
        )
        features, _ = extraire_caracteristiques_p58(
            "La sonde mesure la température.", self.entites, self.verbes
        )
        resultat = appliquer_regles(regles, features)
        self.assertEqual(resultat["status"], "predicted")
        self.assertEqual(resultat["label"], "MESURE")

    def test_transfert_autre_type_et_classe(self):
        regles, _, _ = induire_depuis_annotations_p58(
            self.train, self.entites, self.verbes, support_minimal=2
        )
        features, _ = extraire_caracteristiques_p58(
            "La cuve contient le liquide.", self.entites, self.verbes
        )
        resultat = appliquer_regles(regles, features)
        self.assertEqual(resultat["status"], "predicted")
        self.assertEqual(resultat["label"], "CONTENANCE")

    def test_phrase_non_reconnue_refusee_sans_inventer(self):
        with self.assertRaisesRegex(ErreurAdaptateurP58, "phrase_non_candidate_P22"):
            extraire_caracteristiques_p58(
                "Le capteur évalue la pression.", self.entites, self.verbes
            )

    def test_identifiant_annotation_duplique_refuse(self):
        doublon = self.train[:2] + [dict(self.train[1])]
        with self.assertRaisesRegex(ErreurAdaptateurP58, "duplique"):
            construire_lot_p58(doublon, self.entites, self.verbes)

    def test_lot_mal_forme_refuse(self):
        with self.assertRaises(ErreurAdaptateurP58):
            construire_lot_p58([{"texte": "phrase", "label": "X"}],
                               self.entites, self.verbes)


if __name__ == "__main__":
    unittest.main(verbosity=2)
