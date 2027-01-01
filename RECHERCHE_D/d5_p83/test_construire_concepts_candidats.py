# -*- coding: utf-8 -*-
import unittest

from construire_concepts_candidats import (
    ErreurConstructionConcepts,
    construire_concepts_candidats,
)


def source():
    return {
        "empreinte_train": "a" * 64,
        "profils": {"chat": ["GAUCHE:le"], "chien": ["GAUCHE:le"], "court": ["DROITE:ici"]},
        "classes": [{
            "formes": ["chat", "chien"],
            "similarite_minimale_interne": 0.5,
            "paires_internes": [{
                "forme_a": "chat", "forme_b": "chien",
                "similarite_jaccard": 0.5,
                "contextes_communs": ["GAUCHE:le"],
            }],
        }],
    }


class TestConstructionConcepts(unittest.TestCase):
    def test_construit_concept_non_interprete(self):
        r = construire_concepts_candidats(source()).vers_dict()
        self.assertEqual(r["nombre_concepts_candidats"], 1)
        c = r["concepts"][0]
        self.assertEqual(c["formes"], ["chat", "chien"])
        self.assertIsNone(c["interpretation"])
        self.assertEqual(c["statut"], "CONCEPT_CANDIDAT_NON_INTERPRETE")

    def test_identifiant_deterministe(self):
        a = construire_concepts_candidats(source()).vers_dict()
        b = construire_concepts_candidats(source()).vers_dict()
        self.assertEqual(a["concepts"][0]["identifiant"], b["concepts"][0]["identifiant"])

    def test_signale_formes_non_regroupees(self):
        r = construire_concepts_candidats(source()).vers_dict()
        self.assertEqual(r["formes_non_regroupees"], ["court"])

    def test_refuse_preuve_interne_manquante(self):
        x = source()
        x["classes"][0]["paires_internes"] = []
        with self.assertRaises(ErreurConstructionConcepts):
            construire_concepts_candidats(x)

    def test_refuse_forme_absente_des_profils(self):
        x = source()
        x["profils"].pop("chien")
        with self.assertRaises(ErreurConstructionConcepts):
            construire_concepts_candidats(x)

    def test_refuse_forme_repetee_entre_classes(self):
        x = source()
        x["classes"].append({
            "formes": ["chat", "court"],
            "similarite_minimale_interne": 0.2,
            "paires_internes": [{
                "forme_a": "chat", "forme_b": "court",
                "similarite_jaccard": 0.2, "contextes_communs": ["GAUCHE:le"],
            }],
        })
        with self.assertRaises(ErreurConstructionConcepts):
            construire_concepts_candidats(x)

    def test_refuse_score_invalide(self):
        x = source()
        x["classes"][0]["similarite_minimale_interne"] = 1.5
        with self.assertRaises(ErreurConstructionConcepts):
            construire_concepts_candidats(x)

    def test_accepte_objet_avec_vers_dict(self):
        class Wrapper:
            def vers_dict(self):
                return source()
        self.assertEqual(len(construire_concepts_candidats(Wrapper()).concepts), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
