# -*- coding: utf-8 -*-
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
for dossier in ("d5_p15", "d5_p22", "d5_p23", "d5_p25"):
    chemin = str(ROOT / dossier)
    if chemin not in sys.path:
        sys.path.insert(0, chemin)

from parseur_francais_prudent_d5_p22 import (
    EntreeEntiteP22, EntreeVerbeP22, analyser_phrase_francaise,
)
from pont_p22_observation_p17_d5_p23 import (
    RequeteObservationP23, convertir_phrase_en_observation_p17,
)


def lexiques():
    entites = {
        "capteur": EntreeEntiteP22("capteur-01", "instrument"),
        "détecteur": EntreeEntiteP22("detecteur-01", "instrument"),
        "pression": EntreeEntiteP22("pression-01", "grandeur"),
        "pompe": EntreeEntiteP22("pompe-01", "installation"),
    }
    verbes = (
        EntreeVerbeP22(("mesure",), "mesurer", "MESURER"),
        EntreeVerbeP22(
            ("mesurée",), "mesurer", "MESURER",
            valence="passif_patient_par_agent",
        ),
    )
    return entites, verbes


class TestsD5P25(unittest.TestCase):
    def test_active_et_passive_produisent_les_memes_roles_canoniques(self):
        entites, verbes = lexiques()
        actif = analyser_phrase_francaise(
            "Le capteur mesure la pression.", entites, verbes
        )
        passif = analyser_phrase_francaise(
            "La pression est mesurée par le capteur.", entites, verbes
        )
        self.assertEqual(actif.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(passif.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(actif.proposition.voix, "active")
        self.assertEqual(passif.proposition.voix, "passive")
        self.assertEqual(
            [(a.role, a.identifiant) for a in actif.proposition.arguments],
            [(a.role, a.identifiant) for a in passif.proposition.arguments],
        )
        self.assertEqual(
            [(a.role, a.identifiant) for a in passif.proposition.arguments],
            [("agent", "capteur-01"), ("patient", "pression-01")],
        )

    def test_negation_passive_est_preservee(self):
        entites, verbes = lexiques()
        resultat = analyser_phrase_francaise(
            "La pression n'est pas mesurée par le capteur.", entites, verbes
        )
        self.assertEqual(resultat.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(resultat.proposition.polarite, "negative")
        self.assertEqual(resultat.proposition.voix, "passive")

    def test_passif_sans_agent_exprime_reste_indetermine(self):
        entites, verbes = lexiques()
        resultat = analyser_phrase_francaise(
            "La pression est mesurée.", entites, verbes
        )
        self.assertEqual(resultat.statut, "INDETERMINE")
        self.assertIsNone(resultat.proposition)
        self.assertIn("agent_passif_non_exprime", " ".join(resultat.raisons))

    def test_passif_agent_inconnu_reste_indetermine(self):
        entites, verbes = lexiques()
        resultat = analyser_phrase_francaise(
            "La pression est mesurée par le moteur.", entites, verbes
        )
        self.assertEqual(resultat.statut, "INDETERMINE")
        self.assertIsNone(resultat.proposition)

    def test_agent_ambigu_reste_ambigu(self):
        entites, verbes = lexiques()
        entites["capteur"] = (
            EntreeEntiteP22("capteur-01", "instrument"),
            EntreeEntiteP22("capteur-02", "appareil"),
        )
        resultat = analyser_phrase_francaise(
            "La pression est mesurée par le capteur.", entites, verbes
        )
        self.assertEqual(resultat.statut, "AMBIGU")

    def test_participe_non_liste_ne_devient_pas_forme_verbale(self):
        entites, verbes = lexiques()
        resultat = analyser_phrase_francaise(
            "La pression est mesurée par le capteur.", entites,
            (EntreeVerbeP22(("mesure",), "mesurer", "MESURER"),)
        )
        self.assertEqual(resultat.statut, "INDETERMINE")

    def test_offsets_pointent_les_arguments_dans_le_passif(self):
        entites, verbes = lexiques()
        texte = "  La pression est mesurée par le capteur. "
        resultat = analyser_phrase_francaise(texte, entites, verbes)
        self.assertEqual(resultat.statut, "CANDIDAT_A_VALIDER")
        for argument in resultat.proposition.arguments:
            self.assertEqual(texte[argument.debut:argument.fin], argument.surface)

    def test_passif_converti_vers_p17_conserve_les_roles_et_la_voix(self):
        entites, verbes = lexiques()
        resultat = convertir_phrase_en_observation_p17(
            "La pression est mesurée par le capteur.",
            RequeteObservationP23(
                "REL-PASSIVE", "mesure", "DOC-PASSIVE", "doc:page-1",
                ("essai",),
            ),
            entites, verbes,
        )
        self.assertEqual(resultat.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(resultat.observation.roles, ("agent", "patient"))
        self.assertEqual(
            resultat.observation.types_par_role,
            (("agent", "instrument"), ("patient", "grandeur")),
        )
        self.assertIn("voix_grammaticale:passive", resultat.observation.contexte)


if __name__ == "__main__":
    unittest.main(verbosity=2)
