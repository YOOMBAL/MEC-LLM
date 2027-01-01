# -*- coding: utf-8 -*-
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
for dossier in ("d5_p15", "d5_p22", "d5_p23", "d5_p26", "d5_p32"):
    chemin = str(ROOT / "RECHERCHE_D" / dossier)
    if chemin not in sys.path:
        sys.path.insert(0, chemin)

from parseur_francais_prudent_d5_p22 import (
    EntreeEntiteP22, EntreeVerbeP22, analyser_phrase_francaise,
)
from pont_p22_observation_p17_d5_p23 import (
    RequeteObservationP23, convertir_phrase_en_observation_p17,
)
from signature_canonique_p26 import comparer_resultats_parse


def entites():
    return {
        "capteur": EntreeEntiteP22(
            "CAPTEUR-01", "instrument", "masculin", "singulier"
        ),
        "capteurs": EntreeEntiteP22(
            "CAPTEURS-01", "instrument", "masculin", "pluriel"
        ),
        "pression": EntreeEntiteP22(
            "PRESSION-01", "grandeur", "feminin", "singulier"
        ),
        "pressions": EntreeEntiteP22(
            "PRESSIONS-01", "grandeur", "feminin", "pluriel"
        ),
    }


def verbes_actifs_imparfait():
    return (
        EntreeVerbeP22(
            ("mesure",), "mesurer", "MESURER",
            temps_grammatical="present",
        ),
        EntreeVerbeP22(
            ("mesurait", "mesuraient"), "mesurer", "MESURER",
            temps_grammatical="imparfait",
        ),
    )


def verbe_passif_imparfait():
    return (
        EntreeVerbeP22(
            ("mesurée",), "mesurer", "MESURER",
            "passif_patient_par_agent", "feminin", "singulier",
        ),
        EntreeVerbeP22(
            ("mesurées",), "mesurer", "MESURER",
            "passif_patient_par_agent", "feminin", "pluriel",
        ),
    )


class TestsD5P32(unittest.TestCase):
    def test_actif_imparfait_feminin_singulier(self):
        r = analyser_phrase_francaise(
            "Le capteur mesurait la pression.",
            entites(), verbes_actifs_imparfait(),
        )
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.voix, "active")
        self.assertEqual(r.proposition.temps_grammatical, "imparfait")

    def test_actif_imparfait_pluriel(self):
        r = analyser_phrase_francaise(
            "Les capteurs mesuraient les pressions.",
            entites(), verbes_actifs_imparfait(),
        )
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.temps_grammatical, "imparfait")

    def test_passif_imparfait_feminin_singulier_strict(self):
        r = analyser_phrase_francaise(
            "La pression était mesurée par le capteur.",
            entites(), verbe_passif_imparfait(),
            verifier_accord_passif=True,
        )
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.voix, "passive")
        self.assertEqual(r.proposition.temps_grammatical, "imparfait")
        self.assertIn(
            "accord_grammatical_patient_participe_auxiliaire_verifie",
            r.proposition.justification,
        )

    def test_passif_imparfait_feminin_pluriel_strict(self):
        r = analyser_phrase_francaise(
            "Les pressions étaient mesurées par les capteurs.",
            entites(), verbe_passif_imparfait(),
            verifier_accord_passif=True,
        )
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.arguments[1].identifiant, "PRESSIONS-01")

    def test_passif_imparfait_negatif(self):
        r = analyser_phrase_francaise(
            "La pression n'était pas mesurée par le capteur.",
            entites(), verbe_passif_imparfait(),
            verifier_accord_passif=True,
        )
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.polarite, "negative")
        self.assertEqual(r.proposition.temps_grammatical, "imparfait")

    def test_actif_et_passif_imparfait_ont_la_meme_signature(self):
        actif = analyser_phrase_francaise(
            "Le capteur mesurait la pression.",
            entites(), verbes_actifs_imparfait(),
        )
        passif = analyser_phrase_francaise(
            "La pression était mesurée par le capteur.",
            entites(), verbe_passif_imparfait(),
            verifier_accord_passif=True,
        )
        comparaison = comparer_resultats_parse(actif, passif)
        self.assertTrue(comparaison.meme_signature)
        self.assertEqual(comparaison.gauche.temps_grammatical, "imparfait")

    def test_present_et_imparfait_restent_distincts(self):
        present = analyser_phrase_francaise(
            "Le capteur mesure la pression.",
            entites(), verbes_actifs_imparfait(),
        )
        imparfait = analyser_phrase_francaise(
            "Le capteur mesurait la pression.",
            entites(), verbes_actifs_imparfait(),
        )
        comparaison = comparer_resultats_parse(present, imparfait)
        self.assertFalse(comparaison.meme_signature)
        self.assertEqual(comparaison.differences, ("temps_grammatical",))

    def test_passif_imparfait_nombre_auxiliaire_incompatible_refuse(self):
        r = analyser_phrase_francaise(
            "Les pressions était mesurées par les capteurs.",
            entites(), verbe_passif_imparfait(),
            verifier_accord_passif=True,
        )
        self.assertEqual(r.statut, "REFUS")
        self.assertIn(
            "accord_nombre_patient_auxiliaire_incompatible", r.raisons
        )

    def test_p23_conserve_temps_imparfait(self):
        r = convertir_phrase_en_observation_p17(
            "La pression était mesurée par le capteur.",
            RequeteObservationP23(
                "OBS-P32", "mesure", "DOC-P32", "doc:p32:1"
            ),
            entites(), verbe_passif_imparfait(),
            verifier_accord_passif=True,
        )
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertIn("temps_grammatical:imparfait", r.observation.contexte)

    def test_lexique_verbe_temps_invalide_refuse(self):
        with self.assertRaises(ValueError):
            EntreeVerbeP22(
                ("mesurait",), "mesurer", "MESURER",
                temps_grammatical="temps_inconnu",
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
