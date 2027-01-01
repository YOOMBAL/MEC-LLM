# -*- coding: utf-8 -*-
from dataclasses import replace
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
for dossier in ("d5_p15", "d5_p22", "d5_p25", "d5_p26"):
    path = str(ROOT / dossier)
    if path not in sys.path:
        sys.path.insert(0, path)

from parseur_francais_prudent_d5_p22 import (
    ArgumentP22, EntreeEntiteP22, EntreeVerbeP22,
    PropositionP22, analyser_phrase_francaise,
)
from signature_canonique_p26 import (
    ErreurSignatureP26, comparer_resultats_parse,
    signer_proposition, signer_resultat_parse,
)


def lexiques():
    entites = {
        "capteur": EntreeEntiteP22("capteur-01", "instrument"),
        "pression": EntreeEntiteP22("pression-01", "grandeur"),
        "detecteur": EntreeEntiteP22("detecteur-01", "instrument"),
        "pompe": EntreeEntiteP22("pompe-01", "installation"),
    }
    verbes = (
        EntreeVerbeP22(("mesure",), "mesurer", "MESURER"),
        EntreeVerbeP22(("mesurée",), "mesurer", "MESURER",
                       valence="passif_patient_par_agent"),
        EntreeVerbeP22(("détecte",), "détecter", "DETECTER"),
    )
    return entites, verbes


def parse(texte, entites=None, verbes=None):
    if entites is None or verbes is None:
        entites, verbes = lexiques()
    return analyser_phrase_francaise(texte, entites, verbes)


class TestsD5P26(unittest.TestCase):
    def test_actif_passif_ont_la_meme_signature(self):
        actif = parse("Le capteur mesure la pression.")
        passif = parse("La pression est mesurée par le capteur.")
        comparaison = comparer_resultats_parse(actif, passif)
        self.assertTrue(comparaison.meme_signature)
        self.assertEqual(comparaison.statut, "MEME_SIGNATURE_STRUCTURELLE")
        self.assertEqual(comparaison.gauche.empreinte_sha256,
                         comparaison.droite.empreinte_sha256)

    def test_ponctuation_casse_et_offsets_sont_exclus(self):
        a = parse("Le capteur mesure la pression.")
        b = parse("  LE CAPTEUR MESURE LA PRESSION !  ")
        comparaison = comparer_resultats_parse(a, b)
        self.assertTrue(comparaison.meme_signature)

    def test_negation_change_la_signature(self):
        entites, verbes = lexiques()
        a = parse("Le capteur mesure la pression.", entites, verbes)
        # Négation active : la même relation, mais polarité opposée.
        b = parse("Le capteur ne mesure pas la pression.", entites, verbes)
        comparaison = comparer_resultats_parse(a, b)
        self.assertFalse(comparaison.meme_signature)
        self.assertEqual(comparaison.differences, ("polarite",))

    def test_inversion_agent_patient_change_la_signature(self):
        entites, verbes = lexiques()
        a = parse("Le capteur mesure la pression.", entites, verbes)
        b = parse("La pression mesure le capteur.", entites, verbes)
        comparaison = comparer_resultats_parse(a, b)
        self.assertFalse(comparaison.meme_signature)
        self.assertIn("identite_agent", comparaison.differences)
        self.assertIn("identite_patient", comparaison.differences)

    def test_changement_de_predicat_change_la_signature(self):
        entites, verbes = lexiques()
        a = parse("Le capteur mesure la pression.", entites, verbes)
        b = parse("Le capteur détecte la pression.", entites, verbes)
        comparaison = comparer_resultats_parse(a, b)
        self.assertFalse(comparaison.meme_signature)
        self.assertEqual(comparaison.differences, ("predicat",))

    def test_type_different_meme_identite_change_la_signature(self):
        entites, verbes = lexiques()
        a = parse("Le capteur mesure la pression.", entites, verbes)
        entites_modifies = dict(entites)
        entites_modifies["capteur"] = EntreeEntiteP22("capteur-01", "appareil")
        b = parse("Le capteur mesure la pression.", entites_modifies, verbes)
        comparaison = comparer_resultats_parse(a, b)
        self.assertFalse(comparaison.meme_signature)
        self.assertEqual(comparaison.differences, ("type_agent",))

    def test_sortie_ambigue_ne_peut_pas_etre_signee(self):
        entites, verbes = lexiques()
        entites["capteur"] = (
            EntreeEntiteP22("capteur-01", "instrument"),
            EntreeEntiteP22("capteur-02", "appareil"),
        )
        resultat = parse("Le capteur mesure la pression.", entites, verbes)
        self.assertEqual(resultat.statut, "AMBIGU")
        with self.assertRaises(ErreurSignatureP26):
            signer_resultat_parse(resultat)

    def test_identifiants_arguments_uniques_obligatoires(self):
        resultat = parse("Le capteur mesure la pression.")
        proposition = resultat.proposition
        mauvaise = replace(
            proposition,
            arguments=(
                proposition.arguments[0],
                replace(proposition.arguments[1], identifiant="capteur-01"),
            ),
        )
        with self.assertRaises(ErreurSignatureP26):
            signer_proposition(mauvaise)

    def test_temps_present_et_passe_compose_changent_la_signature(self):
        entites = {
            "pression": EntreeEntiteP22(
                "pression-01", "grandeur", genre="feminin", nombre="singulier"
            ),
            "capteur": EntreeEntiteP22(
                "capteur-01", "instrument", genre="masculin", nombre="singulier"
            ),
        }
        verbes = (
            EntreeVerbeP22(("mesurée",), "mesurer", "MESURER",
                "passif_patient_par_agent", "feminin", "singulier"),
        )
        present = analyser_phrase_francaise(
            "La pression est mesurée par le capteur.",
            entites, verbes, verifier_accord_passif=True,
        )
        passe = analyser_phrase_francaise(
            "La pression a été mesurée par le capteur.",
            entites, verbes, verifier_accord_passif=True,
        )
        comparaison = comparer_resultats_parse(present, passe)
        self.assertFalse(comparaison.meme_signature)
        self.assertEqual(comparaison.differences, ("temps_grammatical",))

    def test_meme_signature_ne_depend_pas_de_la_voix_ou_surface(self):
        resultat = parse("La pression est mesurée par le capteur.")
        proposition = resultat.proposition
        modifiee = replace(
            proposition, voix="active",
            texte_source="CAPTEUR MESURE PRESSION",
            fragment_source="CAPTEUR MESURE PRESSION",
            debut_source=100, fin_source=130,
        )
        self.assertEqual(
            signer_proposition(proposition).empreinte_sha256,
            signer_proposition(modifiee).empreinte_sha256,
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
