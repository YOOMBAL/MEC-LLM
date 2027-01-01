# -*- coding: utf-8 -*-
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
for dossier in ("d5_p15", "d5_p22", "d5_p23", "d5_p26", "d5_p31"):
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


def lexique_actif_compose():
    return (
        EntreeVerbeP22(
            ("mesuré",), "mesurer", "MESURER",
            "actif_passe_compose_agent_patient",
        ),
    )


def lexique_passif_compose():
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


class TestsD5P31(unittest.TestCase):
    def test_actif_passe_compose_feminin_singulier(self):
        r = analyser_phrase_francaise(
            "Le capteur a mesuré la pression.",
            entites(), lexique_actif_compose(),
        )
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.voix, "active")
        self.assertEqual(r.proposition.temps_grammatical, "passe_compose")
        self.assertEqual(
            [(a.role, a.identifiant) for a in r.proposition.arguments],
            [("agent", "CAPTEUR-01"), ("patient", "PRESSION-01")],
        )

    def test_actif_passe_compose_pluriel(self):
        r = analyser_phrase_francaise(
            "Les capteurs ont mesuré les pressions.",
            entites(), lexique_actif_compose(),
        )
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertIn(
            "accord_nombre_agent_auxiliaire_verifie",
            r.proposition.justification,
        )

    def test_actif_passe_compose_negatif(self):
        r = analyser_phrase_francaise(
            "Le capteur n'a pas mesuré la pression.",
            entites(), lexique_actif_compose(),
        )
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.polarite, "negative")
        self.assertEqual(r.proposition.temps_grammatical, "passe_compose")

    def test_actif_compose_et_passif_compose_ont_meme_signature(self):
        actif = analyser_phrase_francaise(
            "Le capteur a mesuré la pression.",
            entites(), lexique_actif_compose(),
        )
        passif = analyser_phrase_francaise(
            "La pression a été mesurée par le capteur.",
            entites(), lexique_passif_compose(),
            verifier_accord_passif=True,
        )
        comparaison = comparer_resultats_parse(actif, passif)
        self.assertTrue(comparaison.meme_signature)
        self.assertEqual(comparaison.gauche.temps_grammatical, "passe_compose")
        self.assertEqual(comparaison.droite.temps_grammatical, "passe_compose")

    def test_actif_passe_compose_nombre_auxiliaire_incompatible_refuse(self):
        r = analyser_phrase_francaise(
            "Les capteurs a mesuré les pressions.",
            entites(), lexique_actif_compose(),
        )
        self.assertEqual(r.statut, "REFUS")
        self.assertIn(
            "accord_nombre_agent_auxiliaire_avoir_incompatible", r.raisons
        )

    def test_sujet_actif_absent_reste_indetermine(self):
        r = analyser_phrase_francaise(
            "A mesuré la pression.",
            entites(), lexique_actif_compose(),
        )
        self.assertEqual(r.statut, "INDETERMINE")
        self.assertIsNone(r.proposition)

    def test_p23_conserve_le_temps_de_l_actif_compose(self):
        r = convertir_phrase_en_observation_p17(
            "Le capteur a mesuré la pression.",
            RequeteObservationP23(
                "OBS-P31", "mesure", "DOC-P31", "doc:p31:1"
            ),
            entites(), lexique_actif_compose(),
        )
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertIn("temps_grammatical:passe_compose", r.observation.contexte)
        self.assertIn("voix_grammaticale:active", r.observation.contexte)

    def test_present_et_passe_compose_actifs_different_par_le_temps(self):
        present = analyser_phrase_francaise(
            "Le capteur mesure la pression.",
            entites(),
            (EntreeVerbeP22(("mesure",), "mesurer", "MESURER"),),
        )
        passe = analyser_phrase_francaise(
            "Le capteur a mesuré la pression.",
            entites(), lexique_actif_compose(),
        )
        comparaison = comparer_resultats_parse(present, passe)
        self.assertFalse(comparaison.meme_signature)
        self.assertEqual(comparaison.differences, ("temps_grammatical",))


if __name__ == "__main__":
    unittest.main(verbosity=2)
