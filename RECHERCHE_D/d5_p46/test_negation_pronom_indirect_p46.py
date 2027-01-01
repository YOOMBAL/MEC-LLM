# -*- coding: utf-8 -*-
from pathlib import Path
import hashlib
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
for dossier in (
    "RECHERCHE_D/d5_p15", "RECHERCHE_D/d5_p22", "RECHERCHE_D/d5_p35",
    "RECHERCHE_D/d5_p36", "RECHERCHE_D/d5_p45", "RECHERCHE_D/d5_p46",
):
    chemin = ROOT / dossier
    if str(chemin) not in sys.path:
        sys.path.insert(0, str(chemin))

from parseur_francais_prudent_d5_p22 import EntreeEntiteP22
from resolution_pronom_objet_p35 import ContexteAnaphoriqueP35, MentionAntecedentP35
from pont_pronom_observation_p17_d5_p36 import (
    RequeteObservationP36, convertir_resolution_p35_en_observation_p17,
)
from pronoms_indirects_lui_leur_p45 import EntreeVerbeDativeP45
from negation_pronom_indirect_p46 import resoudre_pronom_indirect_negatif_p46


def mention(texte, surface, ident, genre, nombre):
    debut = texte.index(surface)
    return MentionAntecedentP35(
        ident, "personne", genre, nombre, surface, debut, debut + len(surface),
        "DOC-" + ident, "doc:" + ident,
    )


def donnees():
    entites = {
        "technicien": EntreeEntiteP22("TECH-01", "personne", "masculin", "singulier"),
        "client": EntreeEntiteP22("CLIENT-01", "personne", "masculin", "singulier"),
        "opérateurs": EntreeEntiteP22("OPERATEURS-01", "personne", "masculin", "pluriel"),
    }
    verbes = (
        EntreeVerbeDativeP45(("parle",), "parler", "PARLER", "present", "singulier"),
        EntreeVerbeDativeP45(("répond",), "répondre", "REPONDRE", "present", "singulier"),
    )
    return entites, verbes


class TestsD5P46(unittest.TestCase):
    def resoudre(self, phrase, ctx):
        e, v = donnees()
        return resoudre_pronom_indirect_negatif_p46(phrase, ctx, e, v)

    def test_lui_negatif_pas(self):
        texte = "Le client arrive."
        ctx = ContexteAnaphoriqueP35(texte, (
            mention(texte, "client", "CLIENT-01", "masculin", "singulier"),
        ))
        r = self.resoudre("Le technicien ne lui parle pas.", ctx)
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.polarite, "negative")
        self.assertEqual(tuple(a.role for a in r.proposition.arguments), ("agent", "destinataire"))

    def test_leur_negatif_plus(self):
        texte = "Les opérateurs attendent."
        ctx = ContexteAnaphoriqueP35(texte, (
            mention(texte, "opérateurs", "OPERATEURS-01", "masculin", "pluriel"),
        ))
        r = self.resoudre("Le technicien ne leur répond plus.", ctx)
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.polarite, "negative")
        self.assertEqual(r.proposition.arguments[1].identifiant, "OPERATEURS-01")

    def test_marqueur_jamais(self):
        texte = "Le client arrive."
        ctx = ContexteAnaphoriqueP35(texte, (
            mention(texte, "client", "CLIENT-01", "masculin", "singulier"),
        ))
        r = self.resoudre("Le technicien ne lui parle jamais.", ctx)
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.polarite, "negative")

    def test_marqueur_point(self):
        texte = "Le client arrive."
        ctx = ContexteAnaphoriqueP35(texte, (
            mention(texte, "client", "CLIENT-01", "masculin", "singulier"),
        ))
        r = self.resoudre("Le technicien ne lui parle point.", ctx)
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")

    def test_nombre_de_destinataire_incompatible(self):
        texte = "Le client arrive."
        ctx = ContexteAnaphoriqueP35(texte, (
            mention(texte, "client", "CLIENT-01", "masculin", "singulier"),
        ))
        r = self.resoudre("Le technicien ne leur parle pas.", ctx)
        self.assertEqual(r.statut, "INDETERMINE")

    def test_antecedent_absent(self):
        ctx = ContexteAnaphoriqueP35("Le client arrive.", ())
        r = self.resoudre("Le technicien ne lui parle pas.", ctx)
        self.assertEqual(r.statut, "INDETERMINE")

    def test_antecedent_ambigu(self):
        texte = "Le client attend. Le technicien arrive."
        m1 = mention(texte, "client", "CLIENT-01", "masculin", "singulier")
        m2 = mention(texte, "technicien", "TECH-01", "masculin", "singulier")
        ctx = ContexteAnaphoriqueP35(texte, (m1, m2))
        r = self.resoudre("Le technicien ne lui parle pas.", ctx)
        self.assertEqual(r.statut, "AMBIGU")

    def test_negation_incomplete(self):
        texte = "Le client arrive."
        ctx = ContexteAnaphoriqueP35(texte, (
            mention(texte, "client", "CLIENT-01", "masculin", "singulier"),
        ))
        r = self.resoudre("Le technicien ne lui parle.", ctx)
        self.assertEqual(r.statut, "INDETERMINE")

    def test_negation_multiple(self):
        texte = "Le client arrive."
        ctx = ContexteAnaphoriqueP35(texte, (
            mention(texte, "client", "CLIENT-01", "masculin", "singulier"),
        ))
        r = self.resoudre("Le technicien ne lui parle jamais plus.", ctx)
        self.assertEqual(r.statut, "INDETERMINE")

    def test_p36_conserve_role_phrase_et_sha256(self):
        texte = "Le client arrive."
        ctx = ContexteAnaphoriqueP35(texte, (
            mention(texte, "client", "CLIENT-01", "masculin", "singulier"),
        ))
        phrase = "  Le technicien ne lui parle pas. "
        r = self.resoudre(phrase, ctx)
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        obs = convertir_resolution_p35_en_observation_p17(
            r, RequeteObservationP36("P46-OBS-1", "communication", "DOC-P46", "doc:p46:1")
        )
        self.assertEqual(obs.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(obs.observation.roles, ("agent", "destinataire"))
        self.assertEqual(obs.observation.polarite, "negative")
        self.assertEqual(obs.observation.extrait_preuve, phrase)
        self.assertEqual(obs.observation.sha256_extrait, hashlib.sha256(phrase.encode("utf-8")).hexdigest())


if __name__ == "__main__":
    unittest.main(verbosity=2)
