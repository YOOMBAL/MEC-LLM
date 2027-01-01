# -*- coding: utf-8 -*-
import hashlib
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
for dossier in ("d5_p15", "d5_p22", "d5_p26", "d5_p35", "d5_p36"):
    chemin = str(ROOT / "RECHERCHE_D" / dossier)
    if chemin not in sys.path:
        sys.path.insert(0, chemin)

from parseur_francais_prudent_d5_p22 import EntreeEntiteP22, EntreeVerbeP22
from resolution_pronom_objet_p35 import (
    ContexteAnaphoriqueP35, MentionAntecedentP35, resoudre_pronom_objet_p35,
)
from pont_pronom_observation_p17_d5_p36 import (
    ErreurPontP36, RequeteObservationP36,
    convertir_resolution_p35_en_observation_p17,
)


def jeux():
    entites = {
        "capteur": EntreeEntiteP22("CAPTEUR-01", "instrument", "masculin", "singulier"),
        "pression": EntreeEntiteP22("PRESSION-01", "grandeur", "feminin", "singulier"),
        "niveau": EntreeEntiteP22("NIVEAU-01", "grandeur", "masculin", "singulier"),
    }
    verbes = (EntreeVerbeP22(("mesure",), "mesurer", "MESURER"),)
    return entites, verbes


def resolution(phrase="Le capteur la mesure."):
    entites, verbes = jeux()
    texte_contexte = "La pression est stable."
    debut = texte_contexte.index("pression")
    mention = MentionAntecedentP35(
        "PRESSION-01", "grandeur", "feminin", "singulier",
        "pression", debut, debut + len("pression"),
        "DOC-ANT-01", "registre:precedent:1",
    )
    ctx = ContexteAnaphoriqueP35(texte_contexte, (mention,))
    return resoudre_pronom_objet_p35(phrase, ctx, entites, verbes), mention


class TestsD5P36(unittest.TestCase):
    def requete(self):
        return RequeteObservationP36(
            "OBS-P36-001", "mesure", "DOC-PHRASE-01", "registre:phrase:2",
            ("situation de contrôle",),
        )

    def test_resolution_unique_devient_observation_p17(self):
        resultat, mention = resolution()
        r = convertir_resolution_p35_en_observation_p17(resultat, self.requete())
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.observation.predicat, "MESURER")
        self.assertEqual(r.observation.roles, ("agent", "patient"))
        self.assertEqual(r.observation.types_par_role, (
            ("agent", "instrument"), ("patient", "grandeur")
        ))
        self.assertEqual(r.observation.extrait_preuve, "Le capteur la mesure.")
        self.assertEqual(r.observation.definition_fr, "Le capteur la mesure.")
        self.assertIn("antecedent_id:PRESSION-01", r.observation.contexte)
        self.assertIn("antecedent_preuve_id:DOC-ANT-01", r.observation.contexte)
        self.assertEqual(r.observation.sha256_extrait,
                         hashlib.sha256(b"Le capteur la mesure.").hexdigest())
        self.assertIn("aucune_ecriture_E1_ni_label_humain_cree", r.raisons)

    def test_ambiguite_p35_ne_cree_pas_observation(self):
        resultat, _ = resolution()
        resultat_ambigu = type(resultat)(
            "AMBIGU", None, resultat.resultat_p22, "la", None,
            (), resultat.texte_original, ("plusieurs_antecedents",),
        )
        r = convertir_resolution_p35_en_observation_p17(
            resultat_ambigu, self.requete()
        )
        self.assertEqual(r.statut, "AMBIGU")
        self.assertIsNone(r.observation)

    def test_antecedent_non_resolu_ne_cree_pas_observation(self):
        resultat, _ = resolution()
        resultat_inconnu = type(resultat)(
            "INDETERMINE", None, None, "la", None, (),
            resultat.texte_original, ("aucun_antecedent",),
        )
        r = convertir_resolution_p35_en_observation_p17(
            resultat_inconnu, self.requete()
        )
        self.assertEqual(r.statut, "INDETERMINE")
        self.assertIsNone(r.observation)

    def test_patient_do_it_referencer_exactement_antecedent(self):
        resultat, _ = resolution()
        prop = resultat.proposition
        from dataclasses import replace
        proposition = replace(
            prop,
            arguments=(
                prop.arguments[0],
                replace(prop.arguments[1], identifiant="NIVEAU-01"),
            ),
        )
        resultat_incoherent = replace_resultat(resultat, proposition)
        with self.assertRaises(ErreurPontP36):
            convertir_resolution_p35_en_observation_p17(
                resultat_incoherent, self.requete()
            )

    def test_espaces_originaux_sont_conserves_et_haches(self):
        resultat, _ = resolution("  Le capteur la mesure. ")
        r = convertir_resolution_p35_en_observation_p17(
            resultat, self.requete()
        )
        self.assertEqual(resultat.proposition.texte_source, "  Le capteur la mesure. ")
        self.assertEqual(r.observation.extrait_preuve, "  Le capteur la mesure. ")
        self.assertEqual(
            r.observation.sha256_extrait,
            hashlib.sha256(b"  Le capteur la mesure. ").hexdigest(),
        )
        for argument in resultat.proposition.arguments:
            self.assertEqual(
                "  Le capteur la mesure. "[argument.debut:argument.fin],
                argument.surface,
            )

    def test_provenance_phrase_absente_refusee(self):
        with self.assertRaises(ErreurPontP36):
            RequeteObservationP36("", "mesure", "doc", "loc")

    def test_offsets_du_pronom_et_temps_sont_conserves(self):
        resultat, _ = resolution()
        phrase = resultat.texte_original
        r = convertir_resolution_p35_en_observation_p17(resultat, self.requete())
        offset_token = next(
            x for x in r.observation.contexte
            if x.startswith("offsets_pronom_source:")
        )
        start, end = map(int, offset_token.split(":")[1:])
        self.assertEqual(phrase[start:end], "la")
        self.assertIn("temps_grammatical:present", r.observation.contexte)


def replace_resultat(resultat, proposition):
    return type(resultat)(
        resultat.statut, proposition, resultat.resultat_p22,
        resultat.pronom, resultat.antecedent,
        resultat.mentions_compatibles, resultat.texte_original,
        resultat.raisons,
    )


if __name__ == "__main__":
    unittest.main(verbosity=2)
