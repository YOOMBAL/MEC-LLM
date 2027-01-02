# -*- coding: utf-8 -*-
import unittest
from copy import deepcopy

from extracteur_surface_fr import (
    SCHEMA, ErreurP110, normaliser_texte, tokeniser_surface,
    extraire_caracteristiques, construire_cas, construire_lot,
    construire_exemples_train,
)


class TestP110(unittest.TestCase):
    def test_normalisation_unicode_nfc(self):
        self.assertEqual(normaliser_texte("e\u0301"), "é")

    def test_tokenisation_phrase_francaise(self):
        self.assertEqual(tokeniser_surface("L'homme apprend."), ["L'homme", "apprend", "."])

    def test_apostrophe_typographique_conservee(self):
        self.assertIn("l’homme", tokeniser_surface("l’homme arrive"))

    def test_ponctuation_separee(self):
        self.assertEqual(tokeniser_surface("Bonjour !"), ["Bonjour", "!"])

    def test_casse_normalisee_dans_lexical_key(self):
        self.assertEqual(extraire_caracteristiques("CHAT dort.")["lexical_key"], "chat dort .")

    def test_compte_mots_et_tokens(self):
        f = extraire_caracteristiques("Le chat dort.")
        self.assertEqual(f["word_count"], 3)
        self.assertEqual(f["token_count"], 4)

    def test_compte_ponctuation(self):
        self.assertEqual(extraire_caracteristiques("Oui !")["punctuation_count"], 1)

    def test_question_detectee_surface(self):
        self.assertTrue(extraire_caracteristiques("Qui vient ?")["has_question_mark"])

    def test_exclamation_detectee_surface(self):
        self.assertTrue(extraire_caracteristiques("Attention !")["has_exclamation_mark"])

    def test_apostrophe_detectee_surface(self):
        self.assertTrue(extraire_caracteristiques("L'élève lit.")["has_apostrophe"])

    def test_initiale_majuscule(self):
        self.assertTrue(extraire_caracteristiques("Bonjour.")["starts_with_uppercase"])

    def test_initiale_minuscule(self):
        self.assertFalse(extraire_caracteristiques("bonjour.")["starts_with_uppercase"])

    def test_first_last_word(self):
        f = extraire_caracteristiques("Les enfants jouent.")
        self.assertEqual((f["first_word"], f["last_word"]), ("les", "jouent"))

    def test_feature_schema_present(self):
        self.assertEqual(extraire_caracteristiques("Test.")["feature_schema"], SCHEMA)

    def test_features_scalaires_compatibles_p109(self):
        f = extraire_caracteristiques("Le chat.")
        self.assertTrue(all(v is None or type(v) in (str, int, float, bool) for v in f.values()))

    def test_texte_vide_refuse(self):
        with self.assertRaises(ErreurP110):
            extraire_caracteristiques("   ")

    def test_texte_non_string_refuse(self):
        with self.assertRaises(ErreurP110):
            extraire_caracteristiques(None)

    def test_case_p109_compatible(self):
        c = construire_cas("C1", "Le chat dort.")
        self.assertEqual(set(c), {"case_id", "input"})
        self.assertEqual(set(c["input"]), {"surface", "features"})

    def test_case_id_vide_refuse(self):
        with self.assertRaises(ErreurP110):
            construire_cas("", "Phrase.")

    def test_lot_valide(self):
        lot = construire_lot([{"case_id": "A", "surface": "Un test."}])
        self.assertEqual(len(lot), 1)

    def test_lot_refuse_label_injecte(self):
        with self.assertRaises(ErreurP110):
            construire_lot([{"case_id": "A", "surface": "Un test.", "label": "NOM"}])

    def test_lot_doublon_refuse(self):
        with self.assertRaises(ErreurP110):
            construire_lot([
                {"case_id": "A", "surface": "Un test."},
                {"case_id": "A", "surface": "Autre test."},
            ])

    def test_train_construit_depuis_cas(self):
        cas = construire_lot([{"case_id": "T1", "surface": "Le chat dort."}])
        exemples = construire_exemples_train(cas, {"T1": "PHRASE"})
        self.assertEqual(exemples[0]["label"], "PHRASE")
        self.assertIn("lexical_key", exemples[0]["features"])

    def test_train_refuse_etiquette_validation_absente_de_cas(self):
        cas = construire_lot([{"case_id": "T1", "surface": "Le chat dort."}])
        with self.assertRaises(ErreurP110):
            construire_exemples_train(cas, {"VAL1": "PHRASE"})

    def test_train_refuse_features_non_p110(self):
        cas = [{"case_id": "T1", "input": {"features": {"lexical_key": "x"}}}]
        with self.assertRaises(ErreurP110):
            construire_exemples_train(cas, {"T1": "PHRASE"})

    def test_train_entrees_non_modifiees(self):
        cas = construire_lot([{"case_id": "T1", "surface": "Le chat dort."}])
        avant = deepcopy(cas)
        construire_exemples_train(cas, {"T1": "PHRASE"})
        self.assertEqual(cas, avant)


if __name__ == "__main__":
    unittest.main()
