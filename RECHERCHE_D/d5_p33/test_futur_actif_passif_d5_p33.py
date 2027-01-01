# -*- coding: utf-8 -*-
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
for dossier in ("d5_p15", "d5_p22", "d5_p23", "d5_p26", "d5_p33"):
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


def actifs():
    return (
        EntreeVerbeP22(("mesure",), "mesurer", "MESURER"),
        EntreeVerbeP22(
            ("mesurera",), "mesurer", "MESURER",
            temps_grammatical="futur_simple",
            accord_sujet_nombre="singulier",
        ),
        EntreeVerbeP22(
            ("mesureront",), "mesurer", "MESURER",
            temps_grammatical="futur_simple",
            accord_sujet_nombre="pluriel",
        ),
    )


def passifs():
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


class TestsD5P33(unittest.TestCase):
    def test_actif_futur_singulier(self):
        r = analyser_phrase_francaise(
            "Le capteur mesurera la pression.", entites(), actifs()
        )
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.voix, "active")
        self.assertEqual(r.proposition.temps_grammatical, "futur_simple")

    def test_actif_futur_pluriel(self):
        r = analyser_phrase_francaise(
            "Les capteurs mesureront les pressions.", entites(), actifs()
        )
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.temps_grammatical, "futur_simple")

    def test_actif_futur_negatif(self):
        r = analyser_phrase_francaise(
            "Le capteur ne mesurera pas la pression.", entites(), actifs()
        )
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.polarite, "negative")
        self.assertEqual(r.proposition.temps_grammatical, "futur_simple")

    def test_passif_futur_feminin_singulier_strict(self):
        r = analyser_phrase_francaise(
            "La pression sera mesurée par le capteur.",
            entites(), passifs(), verifier_accord_passif=True,
        )
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.voix, "passive")
        self.assertEqual(r.proposition.temps_grammatical, "futur_simple")
        self.assertIn(
            "accord_grammatical_patient_participe_auxiliaire_verifie",
            r.proposition.justification,
        )

    def test_passif_futur_pluriel_strict(self):
        r = analyser_phrase_francaise(
            "Les pressions seront mesurées par les capteurs.",
            entites(), passifs(), verifier_accord_passif=True,
        )
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.arguments[1].identifiant, "PRESSIONS-01")

    def test_passif_futur_negatif(self):
        r = analyser_phrase_francaise(
            "La pression ne sera pas mesurée par le capteur.",
            entites(), passifs(), verifier_accord_passif=True,
        )
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.polarite, "negative")
        self.assertEqual(r.proposition.temps_grammatical, "futur_simple")

    def test_actif_et_passif_futur_ont_la_meme_signature(self):
        actif = analyser_phrase_francaise(
            "Le capteur mesurera la pression.", entites(), actifs()
        )
        passif = analyser_phrase_francaise(
            "La pression sera mesurée par le capteur.",
            entites(), passifs(), verifier_accord_passif=True,
        )
        comparaison = comparer_resultats_parse(actif, passif)
        self.assertTrue(comparaison.meme_signature)
        self.assertEqual(comparaison.gauche.temps_grammatical, "futur_simple")
        self.assertEqual(comparaison.droite.temps_grammatical, "futur_simple")

    def test_present_et_futur_restent_distincts(self):
        present = analyser_phrase_francaise(
            "Le capteur mesure la pression.", entites(), actifs()
        )
        futur = analyser_phrase_francaise(
            "Le capteur mesurera la pression.", entites(), actifs()
        )
        comparaison = comparer_resultats_parse(present, futur)
        self.assertFalse(comparaison.meme_signature)
        self.assertEqual(comparaison.differences, ("temps_grammatical",))

    def test_auxiliaire_futur_au_singulier_avec_patient_pluriel_refuse(self):
        r = analyser_phrase_francaise(
            "Les pressions sera mesurées par les capteurs.",
            entites(), passifs(), verifier_accord_passif=True,
        )
        self.assertEqual(r.statut, "REFUS")
        self.assertIn(
            "accord_nombre_patient_auxiliaire_incompatible", r.raisons
        )

    def test_forme_futur_singuliere_avec_sujet_pluriel_refuse(self):
        r = analyser_phrase_francaise(
            "Les capteurs mesurera les pressions.",
            entites(), actifs(),
        )
        self.assertEqual(r.statut, "REFUS")
        self.assertIn(
            "accord_nombre_sujet_forme_verbale_incompatible", r.raisons
        )

    def test_p23_conserve_le_temps_futur(self):
        r = convertir_phrase_en_observation_p17(
            "La pression sera mesurée par le capteur.",
            RequeteObservationP23(
                "OBS-P33", "mesure", "DOC-P33", "doc:p33:1"
            ),
            entites(), passifs(), verifier_accord_passif=True,
        )
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertIn("temps_grammatical:futur_simple", r.observation.contexte)

    def test_temps_verbal_invalide_refuse(self):
        with self.assertRaises(ValueError):
            EntreeVerbeP22(
                ("mesurera",), "mesurer", "MESURER",
                temps_grammatical="futur_lointain",
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
