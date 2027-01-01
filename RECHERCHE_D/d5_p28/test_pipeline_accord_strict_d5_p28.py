# -*- coding: utf-8 -*-
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
for dossier in (
    "ESPACE_EXP_E", "C12_EXPERIMENTAL", "d5_p15", "d5_p16", "d5_p17",
    "d5_p18", "d5_p19", "d5_p22", "d5_p23", "d5_p24", "d5_p25", "d5_p27",
    "d5_p28",
):
    chemin = (ROOT / "RECHERCHE_D" / dossier) if dossier.startswith("d5_") else (ROOT / dossier)
    if str(chemin) not in sys.path:
        sys.path.insert(0, str(chemin))

from memoire_connaissances_e1 import MemoireConnaissances
from relations_typees_e2 import MemoireRelations
from decisions_e6 import RegistreDecisions
from memoire_longue_e7 import MemoireLongue
from integration_cognitive_c12 import MoteurCognitif
from parseur_francais_prudent_d5_p22 import EntreeEntiteP22, EntreeVerbeP22
from pont_p22_observation_p17_d5_p23 import (
    RequeteObservationP23, convertir_phrase_en_observation_p17,
)
from parcours_francais_e6_d5_p24 import (
    RequeteParcoursP24, lancer_parcours_francais_vers_e6,
)


def lexique_complet():
    entites = {
        "capteur": EntreeEntiteP22(
            "capteur-01", "instrument", genre="masculin", nombre="singulier"
        ),
        "détecteur": EntreeEntiteP22(
            "detecteur-01", "instrument", genre="masculin", nombre="singulier"
        ),
        "pression": EntreeEntiteP22(
            "pression-01", "grandeur", genre="feminin", nombre="singulier"
        ),
    }
    verbes = (
        EntreeVerbeP22(("mesure",), "mesurer", "MESURER"),
        EntreeVerbeP22(
            ("mesurée",), "mesurer", "MESURER",
            "passif_patient_par_agent", "feminin", "singulier",
        ),
        EntreeVerbeP22(
            ("mesuré",), "mesurer", "MESURER",
            "passif_patient_par_agent", "masculin", "singulier",
        ),
    )
    return entites, verbes


def lexique_sans_traits():
    entites = {
        "capteur": EntreeEntiteP22("capteur-01", "instrument"),
        "détecteur": EntreeEntiteP22("detecteur-01", "instrument"),
        "pression": EntreeEntiteP22("pression-01", "grandeur"),
    }
    verbes = (
        EntreeVerbeP22(("mesure",), "mesurer", "MESURER"),
        EntreeVerbeP22(
            ("mesurée",), "mesurer", "MESURER", "passif_patient_par_agent"
        ),
    )
    return entites, verbes


def requete():
    return RequeteParcoursP24(
        situation_id="P28-S1",
        phrase_source="Le capteur mesure la pression.",
        phrase_cible="La pression est mesurée par le détecteur.",
        domaine_source="mesure",
        domaine_cible="contrôle",
        observation_source_id="P28-OBS-S",
        observation_cible_id="P28-OBS-T",
        preuve_source_id="DOC-P28-S",
        preuve_cible_id="DOC-P28-T",
        localisateur_source="doc:p28:1",
        localisateur_cible="doc:p28:2",
        justification_ancrage="Les deux fragments proviennent des phrases contrôlées fournies.",
    )


def memoires():
    e1 = MemoireConnaissances()
    e2 = MemoireRelations(e1)
    e6 = RegistreDecisions(e1)
    e7 = MemoireLongue(e1, relations=e2, decisions=e6)
    c12 = MoteurCognitif(e1, e2, decisions=e6, memoire_longue=e7)
    return e1, e2, e6, e7, c12


class TestsD5P28(unittest.TestCase):
    def test_p23_expose_mode_strict_et_bloque_lexique_incomplet(self):
        entites, verbes = lexique_sans_traits()
        resultat = convertir_phrase_en_observation_p17(
            "La pression est mesurée par le détecteur.",
            RequeteObservationP23(
                "P28-OBS", "contrôle", "DOC-P28", "doc:p28:3"
            ),
            entites, verbes, verifier_accord_passif=True,
        )
        self.assertEqual(resultat.statut, "INDETERMINE")
        self.assertIsNone(resultat.observation)

    def test_parcours_complet_strict_valide_accent_accord_et_e6(self):
        e1, e2, e6, e7, c12 = memoires()
        entites, verbes = lexique_complet()
        resultat = lancer_parcours_francais_vers_e6(
            e1, e6, e7, c12, requete(), entites, verbes,
            verifier_accord_passif=True,
        )
        self.assertEqual(resultat.statut, "PROPOSITION_E6_CREEE")
        self.assertIn(
            "accord_grammatical_patient_participe_auxiliaire_verifie",
            resultat.observation_cible.observation.contexte,
        )
        did = resultat.ancrage_p19.orchestration_p18.proposition_e6_id
        self.assertEqual(e6.consulter(did)["statut"], "proposee")
        self.assertIsNone(e6.consulter(did)["option_retenue"])

    def test_parcours_strict_s_abstient_si_traits_absents_sans_e6(self):
        e1, e2, e6, e7, c12 = memoires()
        entites, verbes = lexique_sans_traits()
        resultat = lancer_parcours_francais_vers_e6(
            e1, e6, e7, c12, requete(), entites, verbes,
            verifier_accord_passif=True,
        )
        self.assertEqual(resultat.statut, "INDETERMINE")
        self.assertIsNone(resultat.ancrage_p19)
        self.assertEqual(e6.nb(), 0)
        self.assertEqual(e1.nb(), 0)

    def test_parcours_permissif_conserve_candidate_et_signale_accord_non_verifie(self):
        e1, e2, e6, e7, c12 = memoires()
        entites, verbes = lexique_sans_traits()
        resultat = lancer_parcours_francais_vers_e6(
            e1, e6, e7, c12, requete(), entites, verbes,
            verifier_accord_passif=False,
        )
        self.assertEqual(resultat.statut, "PROPOSITION_E6_CREEE")
        self.assertIn(
            "accord_grammatical_non_verifie",
            resultat.observation_cible.observation.contexte,
        )

    def test_parcours_strict_refuse_un_participe_masculin_pour_patient_feminin(self):
        e1, e2, e6, e7, c12 = memoires()
        entites, verbes = lexique_complet()
        rq = requete()
        rq = RequeteParcoursP24(
            **{
                **rq.__dict__,
                "phrase_cible":"La pression est mesuré par le détecteur.",
            }
        )
        resultat = lancer_parcours_francais_vers_e6(
            e1, e6, e7, c12, rq, entites, verbes,
            verifier_accord_passif=True,
        )
        self.assertEqual(resultat.statut, "REFUS")
        self.assertEqual(e6.nb(), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
