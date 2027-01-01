# -*- coding: utf-8 -*-
import copy
import unittest

from audit_independance_documentaire import (
    auditer_independance_documentaire,
    verifier_audit_independance,
    ErreurIndependanceDocument,
)


def corpus():
    return [
        {"document_id": "A", "phrases": [
            "Le chat observe attentivement les oiseaux dans le jardin.",
            "Une personne prépare le repas avant de partir au travail.",
            "Les enfants jouent dehors pendant toute la matinée.",
        ], "source_url": "https://a.example/a", "createur": "Auteur A"},
        {"document_id": "B", "phrases": [
            "Le chat observe attentivement les oiseaux dans le jardin.",
            "Une personne prépare le repas avant de partir au travail.",
            "Les enfants jouent dehors pendant toute la matinée.",
        ], "source_url": "https://b.example/b", "createur": "Auteur B"},
        {"document_id": "C", "phrases": [
            "Les astronomes étudient les galaxies lointaines avec des instruments spécialisés.",
            "La pluie nourrit les terres agricoles après plusieurs semaines de sécheresse.",
            "Les musiciens répètent ensemble avant le concert organisé dans la grande salle.",
        ], "source_url": "https://c.example/c", "createur": "Auteur C"},
    ]


class TestAuditIndependanceDocumentaire(unittest.TestCase):
    def test_detecte_copie_exacte_malgre_sources_differentes(self):
        r = auditer_independance_documentaire(corpus(), minimum_tokens=10)
        ab = next(x for x in r["comparaisons"]
                  if (x["document_a"], x["document_b"]) == ("A", "B"))
        self.assertEqual(ab["niveau"], "DOUBLON_TEXTUEL_EXACT")
        self.assertEqual(ab["nombre_phrases_exactes_communes"], 3)

    def test_compare_toutes_les_paires(self):
        r = auditer_independance_documentaire(corpus(), minimum_tokens=10)
        self.assertEqual(len(r["comparaisons"]), 3)

    def test_aucun_texte_source_exporte(self):
        r = auditer_independance_documentaire(corpus(), minimum_tokens=10)
        self.assertNotIn("phrases", r)
        self.assertTrue(all(x["phrases_sources_exportees"] is False
                            for x in r["comparaisons"]))

    def test_determinisme(self):
        self.assertEqual(
            auditer_independance_documentaire(corpus(), minimum_tokens=10),
            auditer_independance_documentaire(corpus(), minimum_tokens=10),
        )

    def test_integrite_rapport(self):
        r = auditer_independance_documentaire(corpus(), minimum_tokens=10)
        self.assertTrue(verifier_audit_independance(r))
        r = copy.deepcopy(r)
        r["nombre_documents"] = 99
        with self.assertRaises(ErreurIndependanceDocument):
            verifier_audit_independance(r)

    def test_refuse_ids_dupliques(self):
        d = corpus()
        d[2]["document_id"] = "B"
        with self.assertRaises(ErreurIndependanceDocument):
            auditer_independance_documentaire(d)

    def test_refuse_document_court_plutot_que_certifier(self):
        d = [
            {"document_id": "A", "phrases": ["Salut."]},
            {"document_id": "B", "phrases": ["Bonjour."]},
        ]
        r = auditer_independance_documentaire(d, taille_ngramme=2, minimum_tokens=5)
        self.assertEqual(r["comparaisons"][0]["niveau"], "DONNEES_TEXTUELLES_TROP_COURTES")

    def test_refuse_rapport_incomplet(self):
        r = auditer_independance_documentaire(corpus(), minimum_tokens=10)
        r["comparaisons"].pop()
        with self.assertRaises(ErreurIndependanceDocument):
            verifier_audit_independance(r)

    def test_aucune_certification_automatique(self):
        r = auditer_independance_documentaire(corpus(), minimum_tokens=10)
        self.assertFalse(r["independance_editoriale_certifiee"])
        self.assertIsNone(r["decision_automatique_exclusion"])

    def test_aucun_ngramme_ne_traverse_une_frontiere_de_phrase(self):
        d = [
            {"document_id": "A", "phrases": [
                "alpha beta gamma delta epsilon",
                "zeta eta theta iota kappa",
            ]},
            {"document_id": "B", "phrases": [
                "omega beta gamma delta epsilon",
                "zeta eta theta iota lambda",
            ]},
        ]
        r = auditer_independance_documentaire(
            d, taille_ngramme=5, minimum_tokens=10,
            seuil_chevauchement_modere=0.2,
        )
        self.assertEqual(r["comparaisons"][0]["nombre_ngrams_communs"], 0)

    def test_normalisation_accents_et_casse(self):
        d = [
            {"document_id": "A", "phrases": ["ÉTUDE sérieuse des données scientifiques très utiles aujourd'hui."]},
            {"document_id": "B", "phrases": ["étude serieuse des donnees scientifiques tres utiles aujourd hui."]},
        ]
        r = auditer_independance_documentaire(d, taille_ngramme=3, minimum_tokens=5)
        self.assertEqual(r["comparaisons"][0]["niveau"], "DOUBLON_TEXTUEL_EXACT")


if __name__ == "__main__":
    unittest.main(verbosity=2)
