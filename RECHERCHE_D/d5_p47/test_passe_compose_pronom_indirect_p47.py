# -*- coding: utf-8 -*-
from pathlib import Path
import hashlib
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
for dossier in (
    "RECHERCHE_D/d5_p15", "RECHERCHE_D/d5_p22", "RECHERCHE_D/d5_p35",
    "RECHERCHE_D/d5_p36", "RECHERCHE_D/d5_p45", "RECHERCHE_D/d5_p47",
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
from passe_compose_pronom_indirect_p47 import (
    EntreeParticipeDativeP47, ErreurResolutionP47,
    resoudre_pronom_indirect_passe_compose_p47,
)


def mention(texte, surface, ident, genre, nombre):
    debut = texte.index(surface)
    return MentionAntecedentP35(
        ident, "personne", genre, nombre, surface, debut, debut + len(surface),
        "DOC-" + ident, "doc:antecedent:" + ident,
    )


def lexiques():
    entites = {
        "technicien": EntreeEntiteP22("TECH-01", "personne", "masculin", "singulier"),
        "techniciens": EntreeEntiteP22("TECHS-01", "personne", "masculin", "pluriel"),
        "client": EntreeEntiteP22("CLIENT-01", "personne", "masculin", "singulier"),
        "conductrice": EntreeEntiteP22("CONDUCTRICE-01", "personne", "feminin", "singulier"),
        "opérateurs": EntreeEntiteP22("OPERATEURS-01", "personne", "masculin", "pluriel"),
    }
    verbes = (
        EntreeVerbeDativeP45(("parle",), "parler", "PARLER", "present", "singulier"),
        EntreeVerbeDativeP45(("parlent",), "parler", "PARLER", "present", "pluriel"),
        EntreeVerbeDativeP45(("répond",), "répondre", "REPONDRE", "present", "singulier"),
        EntreeVerbeDativeP45(("répondent",), "répondre", "REPONDRE", "present", "pluriel"),
    )
    participes = (
        EntreeParticipeDativeP47("parlé", "parler", "PARLER", "parle", "singulier"),
        EntreeParticipeDativeP47("parlé", "parler", "PARLER", "parlent", "pluriel"),
        EntreeParticipeDativeP47("répondu", "répondre", "REPONDRE", "répond", "singulier"),
        EntreeParticipeDativeP47("répondu", "répondre", "REPONDRE", "répondent", "pluriel"),
    )
    return entites, verbes, participes


class TestsD5P47(unittest.TestCase):
    def resoudre(self, phrase, ctx, *, entites=None, verbes=None, participes=None):
        e, v, p = lexiques()
        return resoudre_pronom_indirect_passe_compose_p47(
            phrase, ctx, entites or e, verbes or v, p if participes is None else participes
        )

    def test_lui_positif_avec_a(self):
        txt="Le client arrive."
        ctx=ContexteAnaphoriqueP35(txt,(mention(txt,"client","CLIENT-01","masculin","singulier"),))
        r=self.resoudre("Le technicien lui a parlé.",ctx)
        self.assertEqual(r.statut,"CANDIDAT_A_VALIDER", msg=f"raisons={r.raisons}; antecedent={r.antecedent}; pronom={r.pronom}")
        self.assertEqual(r.proposition.temps_grammatical,"passe_compose")
        self.assertEqual(tuple(a.role for a in r.proposition.arguments),("agent","destinataire"))

    def test_leur_positif_avec_a_pas_accord_COD(self):
        txt="Les opérateurs attendent."
        ctx=ContexteAnaphoriqueP35(txt,(mention(txt,"opérateurs","OPERATEURS-01","masculin","pluriel"),))
        # Sujet singulier, COI pluriel : aucun accord du participe avec le COI.
        r=self.resoudre("Le technicien leur a parlé.",ctx)
        self.assertEqual(r.statut,"CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.arguments[1].identifiant,"OPERATEURS-01")

    def test_leur_positif_avec_ont_et_sujet_pluriel(self):
        txt="Les opérateurs attendent."
        ctx=ContexteAnaphoriqueP35(txt,(mention(txt,"opérateurs","OPERATEURS-01","masculin","pluriel"),))
        r=self.resoudre("Les techniciens leur ont répondu.",ctx)
        self.assertEqual(r.statut,"CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.arguments[0].identifiant,"TECHS-01")

    def test_negatif_lui_avec_pas(self):
        txt="Le client arrive."
        ctx=ContexteAnaphoriqueP35(txt,(mention(txt,"client","CLIENT-01","masculin","singulier"),))
        r=self.resoudre("Le technicien ne lui a pas parlé.",ctx)
        self.assertEqual(r.statut,"CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.polarite,"negative")

    def test_negatif_leur_avec_jamais(self):
        txt="Les opérateurs attendent."
        ctx=ContexteAnaphoriqueP35(txt,(mention(txt,"opérateurs","OPERATEURS-01","masculin","pluriel"),))
        r=self.resoudre("Le technicien ne leur a jamais répondu.",ctx)
        self.assertEqual(r.statut,"CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.polarite,"negative")

    def test_negatif_plus(self):
        txt="Le client arrive."
        ctx=ContexteAnaphoriqueP35(txt,(mention(txt,"client","CLIENT-01","masculin","singulier"),))
        r=self.resoudre("Le technicien ne lui a plus parlé.",ctx)
        self.assertEqual(r.statut,"CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.polarite,"negative")

    def test_mauvais_a_ont_refuse(self):
        txt="Le client arrive."
        ctx=ContexteAnaphoriqueP35(txt,(mention(txt,"client","CLIENT-01","masculin","singulier"),))
        r=self.resoudre("Les techniciens lui a parlé.",ctx)
        self.assertEqual(r.statut,"REFUS")

    def test_nombre_sujet_inconnu_indetermine(self):
        txt="Le technicien arrive."
        ctx=ContexteAnaphoriqueP35(txt,(mention(txt,"technicien","TECH-01","masculin","singulier"),))
        entites, verbes, participes=lexiques()
        entites["technicien"]=EntreeEntiteP22("TECH-01","personne","masculin",None)
        r=self.resoudre("Le technicien lui a parlé.",ctx,entites=entites)
        self.assertEqual(r.statut,"INDETERMINE")

    def test_participe_absent_indetermine(self):
        txt="Le client arrive."
        ctx=ContexteAnaphoriqueP35(txt,(mention(txt,"client","CLIENT-01","masculin","singulier"),))
        r=self.resoudre("Le technicien lui a téléphoné.",ctx)
        self.assertEqual(r.statut,"INDETERMINE")

    def test_support_p45_absent_indetermine(self):
        txt="Le client arrive."
        ctx=ContexteAnaphoriqueP35(txt,(mention(txt,"client","CLIENT-01","masculin","singulier"),))
        verbes=(EntreeVerbeDativeP45(("parle",),"parler","PARLER","present","singulier"),)
        r=self.resoudre("Le technicien lui a répondu.",ctx,verbes=verbes)
        self.assertEqual(r.statut,"INDETERMINE")

    def test_antecedent_absent(self):
        ctx=ContexteAnaphoriqueP35("Le client arrive.",())
        r=self.resoudre("Le technicien lui a parlé.",ctx)
        self.assertEqual(r.statut,"INDETERMINE")

    def test_antecedents_ambigus(self):
        txt="Le client arrive. La conductrice arrive."
        ctx=ContexteAnaphoriqueP35(txt,(
            mention(txt,"client","CLIENT-01","masculin","singulier"),
            mention(txt,"conductrice","CONDUCTRICE-01","feminin","singulier"),
        ))
        r=self.resoudre("Le technicien lui a parlé.",ctx)
        self.assertEqual(r.statut,"AMBIGU")

    def test_phrases_multiples_ambigu(self):
        txt="Le client arrive."
        ctx=ContexteAnaphoriqueP35(txt,(mention(txt,"client","CLIENT-01","masculin","singulier"),))
        r=self.resoudre("Le technicien lui a parlé. Le capteur mesure.",ctx)
        self.assertEqual(r.statut,"AMBIGU")

    def test_p36_conserve_role_temps_polarite_et_sha256(self):
        txt="Le client arrive."
        ctx=ContexteAnaphoriqueP35(txt,(mention(txt,"client","CLIENT-01","masculin","singulier"),))
        phrase="  Le technicien ne lui a pas parlé. "
        r=self.resoudre(phrase,ctx)
        self.assertEqual(r.statut,"CANDIDAT_A_VALIDER")
        obs=convertir_resolution_p35_en_observation_p17(
            r,RequeteObservationP36("P47-OBS-1","communication","DOC-P47","doc:p47:1")
        )
        self.assertEqual(obs.statut,"CANDIDAT_A_VALIDER")
        self.assertEqual(obs.observation.roles,("agent","destinataire"))
        self.assertEqual(obs.observation.polarite,"negative")
        self.assertIn("temps_grammatical:passe_compose",obs.observation.contexte)
        self.assertEqual(obs.observation.extrait_preuve,phrase)
        self.assertEqual(obs.observation.sha256_extrait,hashlib.sha256(phrase.encode("utf-8")).hexdigest())

    def test_entree_participe_vide_rejetee(self):
        with self.assertRaises(ErreurResolutionP47):
            EntreeParticipeDativeP47("", "parler", "PARLER", "parle", "singulier")


if __name__ == "__main__":
    unittest.main(verbosity=2)
