# -*- coding: utf-8 -*-
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
for dossier in ("d5_p15", "d5_p22", "d5_p23", "d5_p25", "d5_p27"):
    path = str(ROOT / dossier)
    if path not in sys.path:
        sys.path.insert(0, path)

from parseur_francais_prudent_d5_p22 import (
    EntreeEntiteP22, EntreeVerbeP22, analyser_phrase_francaise,
    normaliser_forme_verbale,
)
from pont_p22_observation_p17_d5_p23 import (
    RequeteObservationP23, convertir_phrase_en_observation_p17,
)


def entites_completes():
    return {
        "pression": EntreeEntiteP22(
            "pression-01", "grandeur", genre="feminin", nombre="singulier"
        ),
        "pressions": EntreeEntiteP22(
            "pressions-01", "grandeur", genre="feminin", nombre="pluriel"
        ),
        "niveau": EntreeEntiteP22(
            "niveau-01", "grandeur", genre="masculin", nombre="singulier"
        ),
        "capteur": EntreeEntiteP22(
            "capteur-01", "instrument", genre="masculin", nombre="singulier"
        ),
        "capteurs": EntreeEntiteP22(
            "capteurs-01", "instrument", genre="masculin", nombre="pluriel"
        ),
    }


def verbes_accordes():
    return (
        EntreeVerbeP22(("mesure",), "mesurer", "MESURER"),
        EntreeVerbeP22(
            ("mesurée",), "mesurer", "MESURER",
            "passif_patient_par_agent", "feminin", "singulier",
        ),
        EntreeVerbeP22(
            ("mesuré",), "mesurer", "MESURER",
            "passif_patient_par_agent", "masculin", "singulier",
        ),
        EntreeVerbeP22(
            ("mesurées",), "mesurer", "MESURER",
            "passif_patient_par_agent", "feminin", "pluriel",
        ),
        EntreeVerbeP22(
            ("mesurés",), "mesurer", "MESURER",
            "passif_patient_par_agent", "masculin", "pluriel",
        ),
    )


class TestsD5P27(unittest.TestCase):
    def test_mesure_et_mesure_participe_ne_sont_pas_confondus(self):
        entites = entites_completes()
        verbes = verbes_accordes()
        actif = analyser_phrase_francaise(
            "Le capteur mesure la pression.", entites, verbes
        )
        passif = analyser_phrase_francaise(
            "Le niveau est mesuré par le capteur.", entites, verbes,
            verifier_accord_passif=True,
        )
        self.assertNotEqual(
            normaliser_forme_verbale("mesure"),
            normaliser_forme_verbale("mesuré"),
        )
        self.assertEqual(actif.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(passif.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(actif.proposition.voix, "active")
        self.assertEqual(passif.proposition.voix, "passive")

    def test_passif_feminin_singulier_accorde_en_mode_strict(self):
        r = analyser_phrase_francaise(
            "La pression est mesurée par le capteur.",
            entites_completes(), verbes_accordes(),
            verifier_accord_passif=True,
        )
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertIn(
            "accord_grammatical_patient_participe_auxiliaire_verifie",
            r.proposition.justification,
        )

    def test_passif_masculin_singulier_accorde_en_mode_strict(self):
        r = analyser_phrase_francaise(
            "Le niveau est mesuré par le capteur.",
            entites_completes(), verbes_accordes(),
            verifier_accord_passif=True,
        )
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertIn(
            "accord_grammatical_patient_participe_auxiliaire_verifie",
            r.proposition.justification,
        )

    def test_passif_feminin_pluriel_accorde_avec_sont(self):
        r = analyser_phrase_francaise(
            "Les pressions sont mesurées par les capteurs.",
            entites_completes(), verbes_accordes(),
            verifier_accord_passif=True,
        )
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.arguments[1].identifiant, "pressions-01")

    def test_mauvais_genre_du_participe_refuse(self):
        r = analyser_phrase_francaise(
            "La pression est mesuré par le capteur.",
            entites_completes(), verbes_accordes(),
            verifier_accord_passif=True,
        )
        self.assertEqual(r.statut, "REFUS")
        self.assertIn("accord_genre_patient_participe_incompatible", r.raisons)

    def test_mauvais_nombre_de_l_auxiliaire_refuse(self):
        r = analyser_phrase_francaise(
            "Les pressions est mesurées par les capteurs.",
            entites_completes(), verbes_accordes(),
            verifier_accord_passif=True,
        )
        self.assertEqual(r.statut, "REFUS")
        self.assertIn("accord_nombre_patient_auxiliaire_incompatible", r.raisons)

    def test_mauvais_nombre_du_participe_refuse(self):
        r = analyser_phrase_francaise(
            "Les pressions sont mesurée par les capteurs.",
            entites_completes(), verbes_accordes(),
            verifier_accord_passif=True,
        )
        self.assertEqual(r.statut, "REFUS")
        self.assertIn("accord_nombre_patient_participe_incompatible", r.raisons)

    def test_mode_strict_s_abstient_si_accord_non_documente(self):
        entites = {
            "pression": EntreeEntiteP22("pression-01", "grandeur"),
            "capteur": EntreeEntiteP22("capteur-01", "instrument"),
        }
        verbes = (
            EntreeVerbeP22(
                ("mesurée",), "mesurer", "MESURER",
                "passif_patient_par_agent",
            ),
        )
        r = analyser_phrase_francaise(
            "La pression est mesurée par le capteur.",
            entites, verbes, verifier_accord_passif=True,
        )
        self.assertEqual(r.statut, "INDETERMINE")
        self.assertIn("informations_accord_grammatical_incompletes", r.raisons)

    def test_mode_permissif_signale_accord_non_verifie(self):
        entites = {
            "pression": EntreeEntiteP22("pression-01", "grandeur"),
            "capteur": EntreeEntiteP22("capteur-01", "instrument"),
        }
        verbes = (
            EntreeVerbeP22(
                ("mesurée",), "mesurer", "MESURER",
                "passif_patient_par_agent",
            ),
        )
        r = analyser_phrase_francaise(
            "La pression est mesurée par le capteur.", entites, verbes
        )
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertIn(
            "accord_grammatical_non_verifie", r.proposition.justification
        )

    def test_accord_verifie_est_transmis_dans_observation_p17(self):
        r = convertir_phrase_en_observation_p17(
            "La pression est mesurée par le capteur.",
            RequeteObservationP23(
                "OBS-P27", "mesure", "DOC-P27", "doc:accord-01",
                ("contrôle d'accord",),
            ),
            entites_completes(), verbes_accordes(),
        )
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertIn(
            "accord_grammatical_patient_participe_auxiliaire_verifie",
            r.observation.contexte,
        )

    def test_phrase_active_reste_compatible_avec_mode_strict_passif(self):
        r = analyser_phrase_francaise(
            "Le capteur mesure la pression.",
            entites_completes(), verbes_accordes(),
            verifier_accord_passif=True,
        )
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.voix, "active")

    def test_accord_lexical_invalide_refuse_a_la_construction(self):
        with self.assertRaises(ValueError):
            EntreeEntiteP22("x", "grandeur", genre="neutre")
        with self.assertRaises(ValueError):
            EntreeEntiteP22("x", "grandeur", nombre="dual")
        with self.assertRaises(ValueError):
            EntreeVerbeP22(
                ("mesurée",), "mesurer", "MESURER",
                "passif_patient_par_agent", "neutre", "singulier",
            )

    def test_deux_lectures_de_meme_forme_et_de_valence_different_ambigues(self):
        entites = entites_completes()
        verbes = (
            EntreeVerbeP22(
                ("mesurée",), "mesurer", "MESURER",
                "passif_patient_par_agent", "feminin", "singulier",
            ),
            EntreeVerbeP22(
                ("mesurée",), "mesurer", "MESURER",
                "passif_patient_par_agent", "masculin", "singulier",
            ),
        )
        r = analyser_phrase_francaise(
            "La pression est mesurée par le capteur.", entites, verbes,
            verifier_accord_passif=True,
        )
        self.assertEqual(r.statut, "AMBIGU")
        self.assertIn("forme_verbale_polysemique", r.raisons)


if __name__ == "__main__":
    unittest.main(verbosity=2)
