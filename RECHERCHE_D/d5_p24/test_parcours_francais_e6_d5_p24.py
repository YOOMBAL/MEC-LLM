# -*- coding: utf-8 -*-
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for dossier in (
    ROOT / "ESPACE_EXP_E",
    ROOT / "C12_EXPERIMENTAL",
    ROOT / "RECHERCHE_D" / "d5_p15",
    ROOT / "RECHERCHE_D" / "d5_p16",
    ROOT / "RECHERCHE_D" / "d5_p17",
    ROOT / "RECHERCHE_D" / "d5_p18",
    ROOT / "RECHERCHE_D" / "d5_p19",
    ROOT / "RECHERCHE_D" / "d5_p22",
    ROOT / "RECHERCHE_D" / "d5_p23",
    ROOT / "RECHERCHE_D" / "d5_p24",
):
    sys.path.insert(0, str(dossier))

from memoire_connaissances_e1 import MemoireConnaissances
from relations_typees_e2 import MemoireRelations
from decisions_e6 import RegistreDecisions
from memoire_longue_e7 import MemoireLongue
from integration_cognitive_c12 import MoteurCognitif
from parseur_francais_prudent_d5_p22 import EntreeEntiteP22, EntreeVerbeP22
from parcours_francais_e6_d5_p24 import (
    ErreurParcoursP24, RequeteParcoursP24, lancer_parcours_francais_vers_e6,
)


def lexiques():
    entites = {
        "capteur": EntreeEntiteP22("capteur-01", "instrument"),
        "détecteur": EntreeEntiteP22("detecteur-01", "instrument"),
        "pression": EntreeEntiteP22("pression-01", "grandeur"),
        "pompe": EntreeEntiteP22("pompe-01", "installation"),
        "eau": EntreeEntiteP22("eau-01", "fluide"),
    }
    verbes = (
        EntreeVerbeP22(("mesure",), "mesurer", "MESURER"),
        EntreeVerbeP22(("détecte",), "détecter", "DETECTER"),
    )
    return entites, verbes


def requete(**kw):
    d = dict(
        situation_id="P24-S1",
        phrase_source="Le capteur mesure la pression.",
        phrase_cible="Le détecteur détecte la pression.",
        domaine_source="plomberie",
        domaine_cible="maintenance",
        observation_source_id="OBS-S",
        observation_cible_id="OBS-T",
        preuve_source_id="DOC-S",
        preuve_cible_id="DOC-T",
        localisateur_source="doc-source:p4",
        localisateur_cible="doc-cible:p8",
        justification_ancrage="Les fragments ont été construits à partir des deux analyses françaises contrôlées.",
        contexte_source=("instrument et grandeur",),
        contexte_cible=("instrument et grandeur",),
    )
    d.update(kw)
    return RequeteParcoursP24(**d)


def environnement():
    e1 = MemoireConnaissances()
    e2 = MemoireRelations(e1)
    e6 = RegistreDecisions(e1)
    e7 = MemoireLongue(e1, relations=e2, decisions=e6)
    c12 = MoteurCognitif(e1, e2, decisions=e6, memoire_longue=e7)
    return e1, e2, e6, e7, c12


class TestsD5P24(unittest.TestCase):
    def test_deux_phrases_francaises_creent_une_proposition_e6_non_appliquee(self):
        e1, e2, e6, e7, c12 = environnement()
        entites, verbes = lexiques()
        result = lancer_parcours_francais_vers_e6(
            e1, e6, e7, c12, requete(), entites, verbes
        )
        self.assertEqual(result.statut, "PROPOSITION_E6_CREEE")
        self.assertEqual(result.observation_source.observation.predicat, "MESURER")
        self.assertEqual(result.observation_cible.observation.predicat, "DETECTER")
        self.assertEqual(result.ancrage_p19.statut_ancrage, "OK")
        did = result.ancrage_p19.orchestration_p18.proposition_e6_id
        decision = e6.consulter(did)
        self.assertEqual(decision["statut"], "proposee")
        self.assertIsNone(decision["option_retenue"])
        # P22/P23 ne stockent pas de labels ni de faits dans E1.
        self.assertEqual(e1.nb(), 1)
        self.assertEqual(len(e1.chercher(type_entree="decision")), 1)

    def test_phrase_source_inconnue_bloque_la_chaine_sans_e6(self):
        e1, e2, e6, e7, c12 = environnement()
        entites, verbes = lexiques()
        r = lancer_parcours_francais_vers_e6(
            e1, e6, e7, c12,
            requete(phrase_source="Le moteur mesure la pression."),
            entites, verbes
        )
        self.assertEqual(r.statut, "INDETERMINE")
        self.assertIsNone(r.ancrage_p19)
        self.assertEqual(e6.nb(), 0)
        self.assertEqual(e1.nb(), 0)

    def test_phrase_cible_ambigue_bloque_la_chaine(self):
        e1, e2, e6, e7, c12 = environnement()
        entites, verbes = lexiques()
        entites["détecteur"] = (
            EntreeEntiteP22("detecteur-01", "instrument"),
            EntreeEntiteP22("detecteur-02", "capteur"),
        )
        r = lancer_parcours_francais_vers_e6(
            e1, e6, e7, c12, requete(), entites, verbes
        )
        self.assertEqual(r.statut, "AMBIGU")
        self.assertEqual(e6.nb(), 0)

    def test_domaines_identiques_refuses(self):
        with self.assertRaises(ErreurParcoursP24):
            requete(domaine_cible="plomberie")

    def test_memoires_non_partagees_refusees(self):
        e1, e2, e6, e7, c12 = environnement()
        autre_e1, autre_e2 = MemoireConnaissances(), None
        autre_e2 = MemoireRelations(autre_e1)
        autre_e6 = RegistreDecisions(autre_e1)
        autre_e7 = MemoireLongue(autre_e1, relations=autre_e2, decisions=autre_e6)
        mauvais_c12 = MoteurCognitif(
            autre_e1, autre_e2, decisions=autre_e6, memoire_longue=autre_e7
        )
        entites, verbes = lexiques()
        with self.assertRaises(ErreurParcoursP24):
            lancer_parcours_francais_vers_e6(
                e1, e6, e7, mauvais_c12, requete(), entites, verbes
            )

    def test_provenance_obligatoire_avant_analyse(self):
        with self.assertRaises(ErreurParcoursP24):
            requete(localisateur_cible=" ")

    def test_extraits_francais_exacts_sont_conserves_dans_observations(self):
        e1, e2, e6, e7, c12 = environnement()
        entites, verbes = lexiques()
        r = lancer_parcours_francais_vers_e6(
            e1, e6, e7, c12, requete(), entites, verbes
        )
        self.assertEqual(
            r.observation_source.observation.extrait_preuve,
            "Le capteur mesure la pression."
        )
        self.assertEqual(
            r.observation_cible.observation.extrait_preuve,
            "Le détecteur détecte la pression."
        )
        self.assertEqual(r.statut, "PROPOSITION_E6_CREEE")


if __name__ == "__main__":
    unittest.main(verbosity=2)
