# -*- coding: utf-8 -*-
import hashlib
import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
for dossier in ("d5_p15", "d5_p22", "d5_p23"):
    chemin = str(ROOT / dossier)
    if chemin not in sys.path:
        sys.path.insert(0, chemin)

from parseur_francais_prudent_d5_p22 import EntreeEntiteP22, EntreeVerbeP22
from pont_p22_observation_p17_d5_p23 import (
    ErreurPontP23, RequeteObservationP23,
    convertir_phrase_en_observation_p17,
)


def lexiques():
    entites = {
        "capteur": EntreeEntiteP22("capteur-01", "instrument"),
        "détecteur": EntreeEntiteP22("detecteur-01", "instrument"),
        "pompe": EntreeEntiteP22("pompe-01", "installation"),
        "pression": EntreeEntiteP22("pression-01", "grandeur"),
        "eau": EntreeEntiteP22("eau-01", "fluide"),
    }
    verbes = (
        EntreeVerbeP22(("mesure",), "mesurer", "MESURER"),
        EntreeVerbeP22(("détecte",), "détecter", "DETECTER"),
        EntreeVerbeP22(("alimente",), "alimenter", "ALIMENTER"),
    )
    return entites, verbes


class TestsD5P23(unittest.TestCase):
    def request(self, ident="REL-001", domain="plomberie"):
        return RequeteObservationP23(
            ident, domain, "DOC-001", "registre:page-4",
            ("situation de mesure", "équipement"),
        )

    def test_phrase_francaise_devient_observation_p17_candidate(self):
        entities, verbs = lexiques()
        result = convertir_phrase_en_observation_p17(
            "Le capteur mesure la pression.", self.request(), entities, verbs
        )
        self.assertEqual(result.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(result.observation.predicat, "MESURER")
        self.assertEqual(result.observation.roles, ("agent", "patient"))
        self.assertEqual(result.observation.types_par_role, (
            ("agent", "instrument"), ("patient", "grandeur")
        ))
        self.assertEqual(
            result.observation.sha256_extrait,
            hashlib.sha256("Le capteur mesure la pression.".encode("utf-8")).hexdigest()
        )
        self.assertIn("aucune_ecriture_E1_ni_label_P17_cree", result.raisons)

    def test_negation_est_transmise_a_p17(self):
        entities, verbs = lexiques()
        result = convertir_phrase_en_observation_p17(
            "Le capteur ne mesure pas la pression.", self.request(), entities, verbs
        )
        self.assertEqual(result.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(result.observation.polarite, "negative")

    def test_domains_source_et_cible_sont_explicites_et_distincts(self):
        entities, verbs = lexiques()
        source = convertir_phrase_en_observation_p17(
            "Le capteur mesure la pression.",
            self.request("REL-S", "plomberie"), entities, verbs
        )
        target = convertir_phrase_en_observation_p17(
            "Le détecteur détecte la pression.",
            self.request("REL-T", "contrôle"), entities, verbs
        )
        self.assertEqual(source.observation.domaine, "plomberie")
        self.assertEqual(target.observation.domaine, "contrôle")
        self.assertNotEqual(source.observation.identifiant, target.observation.identifiant)

    def test_entite_inconnue_ne_cree_pas_observation(self):
        entities, verbs = lexiques()
        result = convertir_phrase_en_observation_p17(
            "Le moteur mesure la pression.", self.request(), entities, verbs
        )
        self.assertEqual(result.statut, "INDETERMINE")
        self.assertIsNone(result.observation)

    def test_verbe_inconnu_ne_cree_pas_observation(self):
        entities, verbs = lexiques()
        result = convertir_phrase_en_observation_p17(
            "Le capteur évalue la pression.", self.request(), entities, verbs
        )
        self.assertEqual(result.statut, "INDETERMINE")
        self.assertIsNone(result.observation)

    def test_ambiguité_lexicale_ne_devient_pas_observation(self):
        entities, verbs = lexiques()
        entities["capteur"] = (
            EntreeEntiteP22("capteur-01", "instrument"),
            EntreeEntiteP22("capteur-02", "appareil"),
        )
        result = convertir_phrase_en_observation_p17(
            "Le capteur mesure la pression.", self.request(), entities, verbs
        )
        self.assertEqual(result.statut, "AMBIGU")
        self.assertIsNone(result.observation)

    def test_provenance_absente_refusee_avant_parse(self):
        entities, verbs = lexiques()
        with self.assertRaises(ErreurPontP23):
            RequeteObservationP23("", "domaine", "preuve", "localisateur")
        self.assertEqual(len(entities), 5)
        self.assertEqual(len(verbs), 3)

    def test_hash_extrait_depuis_texte_exact(self):
        entities, verbs = lexiques()
        texte = "  Le capteur mesure la pression. "
        result = convertir_phrase_en_observation_p17(
            texte, self.request(), entities, verbs
        )
        extrait = result.observation.extrait_preuve
        self.assertEqual(extrait, "Le capteur mesure la pression.")
        self.assertEqual(
            result.observation.sha256_extrait,
            hashlib.sha256(extrait.encode("utf-8")).hexdigest()
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
