# -*- coding: utf-8 -*-
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
for dossier in ("d5_p15", "d5_p22", "d5_p23", "d5_p26", "d5_p30"):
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


def entites_completes():
    return {
        "pression": EntreeEntiteP22(
            "PRESSION-01", "grandeur", "feminin", "singulier"
        ),
        "pressions": EntreeEntiteP22(
            "PRESSIONS-01", "grandeur", "feminin", "pluriel"
        ),
        "niveau": EntreeEntiteP22(
            "NIVEAU-01", "grandeur", "masculin", "singulier"
        ),
        "capteur": EntreeEntiteP22(
            "CAPTEUR-01", "instrument", "masculin", "singulier"
        ),
        "capteurs": EntreeEntiteP22(
            "CAPTEURS-01", "instrument", "masculin", "pluriel"
        ),
    }


def lexique_passe_compose():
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
    )


class TestsD5P30(unittest.TestCase):
    def analyser(self, phrase, *, strict=True):
        return analyser_phrase_francaise(
            phrase, entites_completes(), lexique_passe_compose(),
            verifier_accord_passif=strict,
        )

    def test_passif_passe_compose_feminin_singulier(self):
        r = self.analyser("La pression a été mesurée par le capteur.")
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.temps_grammatical, "passe_compose")
        self.assertEqual(r.proposition.voix, "passive")
        self.assertIn(
            "accord_grammatical_patient_participe_auxiliaire_verifie",
            r.proposition.justification,
        )

    def test_passif_passe_compose_masculin_singulier(self):
        r = self.analyser("Le niveau a été mesuré par le capteur.")
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.temps_grammatical, "passe_compose")

    def test_passif_passe_compose_feminin_pluriel(self):
        r = self.analyser("Les pressions ont été mesurées par les capteurs.")
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.temps_grammatical, "passe_compose")
        self.assertEqual(r.proposition.arguments[1].identifiant, "PRESSIONS-01")

    def test_passif_passe_compose_negatif(self):
        r = self.analyser("La pression n'a pas été mesurée par le capteur.")
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.polarite, "negative")
        self.assertEqual(r.proposition.temps_grammatical, "passe_compose")

    def test_mauvais_nombre_auxiliaire_avoir_refuse(self):
        r = self.analyser("Les pressions a été mesurées par les capteurs.")
        self.assertEqual(r.statut, "REFUS")
        self.assertIn("accord_nombre_patient_auxiliaire_incompatible", r.raisons)

    def test_mauvais_accord_du_participe_compose_refuse(self):
        r = self.analyser("La pression a été mesuré par le capteur.")
        self.assertEqual(r.statut, "REFUS")
        self.assertIn("accord_genre_patient_participe_incompatible", r.raisons)

    def test_mode_strict_s_abstient_si_traits_grammaticaux_absents(self):
        entites = {
            "pression": EntreeEntiteP22("PRESSION-01", "grandeur"),
            "capteur": EntreeEntiteP22("CAPTEUR-01", "instrument"),
        }
        verbes = (
            EntreeVerbeP22(
                ("mesurée",), "mesurer", "MESURER",
                "passif_patient_par_agent",
            ),
        )
        r = analyser_phrase_francaise(
            "La pression a été mesurée par le capteur.",
            entites, verbes, verifier_accord_passif=True,
        )
        self.assertEqual(r.statut, "INDETERMINE")

    def test_passif_compose_agent_absent_reste_indetermine(self):
        r = self.analyser("La pression a été mesurée.")
        self.assertEqual(r.statut, "INDETERMINE")
        self.assertIsNone(r.proposition)

    def test_p23_conserve_le_temps_compose(self):
        r = convertir_phrase_en_observation_p17(
            "La pression a été mesurée par le capteur.",
            RequeteObservationP23(
                "OBS-P30", "mesure", "DOC-P30", "doc:p30:1"
            ),
            entites_completes(), lexique_passe_compose(),
            verifier_accord_passif=True,
        )
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertIn("temps_grammatical:passe_compose", r.observation.contexte)
        self.assertIn("voix_grammaticale:passive", r.observation.contexte)

    def test_p26_distingue_present_et_passe_compose(self):
        present = analyser_phrase_francaise(
            "La pression est mesurée par le capteur.",
            entites_completes(), lexique_passe_compose(),
            verifier_accord_passif=True,
        )
        passe = self.analyser("La pression a été mesurée par le capteur.")
        comparaison = comparer_resultats_parse(present, passe)
        self.assertFalse(comparaison.meme_signature)
        self.assertEqual(comparaison.differences, ("temps_grammatical",))

    def test_actif_et_passif_present_conservent_la_meme_signature(self):
        actif = analyser_phrase_francaise(
            "Le capteur mesure la pression.",
            entites_completes(), lexique_passe_compose(),
        )
        passif = analyser_phrase_francaise(
            "La pression est mesurée par le capteur.",
            entites_completes(), lexique_passe_compose(),
            verifier_accord_passif=True,
        )
        comparaison = comparer_resultats_parse(actif, passif)
        self.assertTrue(comparaison.meme_signature)


if __name__ == "__main__":
    unittest.main(verbosity=2)
