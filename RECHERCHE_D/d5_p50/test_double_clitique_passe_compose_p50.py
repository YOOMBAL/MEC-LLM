# -*- coding: utf-8 -*-
from pathlib import Path
import hashlib
import sys
import unittest

ROOT=Path(__file__).resolve().parents[2]
for dossier in (
    "RECHERCHE_D/d5_p15","RECHERCHE_D/d5_p22","RECHERCHE_D/d5_p35",
    "RECHERCHE_D/d5_p36","RECHERCHE_D/d5_p38","RECHERCHE_D/d5_p40",
    "RECHERCHE_D/d5_p45","RECHERCHE_D/d5_p47","RECHERCHE_D/d5_p48",
    "RECHERCHE_D/d5_p50",
):
    chemin=ROOT/dossier
    if str(chemin) not in sys.path:
        sys.path.insert(0,str(chemin))

from parseur_francais_prudent_d5_p22 import EntreeEntiteP22,EntreeVerbeP22
from resolution_pronom_objet_p35 import ContexteAnaphoriqueP35,MentionAntecedentP35
from pont_pronom_observation_p17_d5_p36 import RequeteObservationP36
from resolution_pronom_compose_p40 import EntreeParticipePasseP40
from pronoms_indirects_lui_leur_p45 import EntreeVerbeDativeP45
from passe_compose_pronom_indirect_p47 import EntreeParticipeDativeP47
from double_clitique_cod_coi_p48 import convertir_double_clitique_p48_en_observation_p17
from double_clitique_passe_compose_p50 import (
    est_double_clitique_passe_compose_p50,
    resoudre_double_clitique_passe_compose_p50,
)


def mention(texte,surface,ident,type_,genre,nombre):
    debut=texte.index(surface)
    return MentionAntecedentP35(
        ident,type_,genre,nombre,surface,debut,debut+len(surface),
        "DOC-"+ident,"doc:"+ident,
    )


def donnees():
    entites={
        "technicien":EntreeEntiteP22("TECH-01","personne","masculin","singulier"),
        "formateur":EntreeEntiteP22("FORM-01","personne","masculin","singulier"),
        "techniciens":EntreeEntiteP22("TECHS-01","personne","masculin","pluriel"),
        "document":EntreeEntiteP22("DOC-01","objet","masculin","singulier"),
        "cliente":EntreeEntiteP22("CLI-01","personne","feminin","singulier"),
        "lettre":EntreeEntiteP22("LET-01","objet","feminin","singulier"),
        "opérateurs":EntreeEntiteP22("OPS-01","personne","masculin","pluriel"),
    }
    verbes=(EntreeVerbeP22(("donne",),"donner","DONNER"),)
    participes_cod=(
        EntreeParticipePasseP40("donné","donner","DONNER","donne","masculin","singulier"),
        EntreeParticipePasseP40("donnée","donner","DONNER","donne","feminin","singulier"),
    )
    datifs=(EntreeVerbeDativeP45(("donne",),"donner","DONNER","present","singulier"),)
    participes_datifs=(
        EntreeParticipeDativeP47("donné","donner","DONNER","donne","singulier"),
        EntreeParticipeDativeP47("donnée","donner","DONNER","donne","singulier"),
    )
    return entites,verbes,participes_cod,datifs,participes_datifs


class TestsD5P50(unittest.TestCase):
    def ctxs(self,patient_text="Le document est prêt.",patient_word="document",
             patient_id="DOC-01",patient_gender="masculin",recipient_text="La cliente attend.",
             recipient_word="cliente",recipient_id="CLI-01",recipient_gender="feminin",
             recipient_number="singulier"):
        pc=ContexteAnaphoriqueP35(patient_text,(
            mention(patient_text,patient_word,patient_id,"objet",patient_gender,"singulier"),
        ))
        dc=ContexteAnaphoriqueP35(recipient_text,(
            mention(recipient_text,recipient_word,recipient_id,"personne",
                    recipient_gender,recipient_number),
        ))
        return pc,dc

    def resoudre(self,phrase,pc=None,dc=None,entites=None,verbes=None,
                 participes_cod=None,datifs=None,participes_datifs=None):
        e,v,p,d,pd=donnees()
        pc,dc=self.ctxs() if pc is None or dc is None else (pc,dc)
        return resoudre_double_clitique_passe_compose_p50(
            phrase,pc,dc,entites or e,verbes or v,
            participes_cod or p,datifs or d,participes_datifs or pd,
        )

    def test_detecteur_compose_double(self):
        self.assertTrue(est_double_clitique_passe_compose_p50("Le technicien le lui a donné."))
        self.assertFalse(est_double_clitique_passe_compose_p50("Le technicien le lui donne."))

    def test_le_lui_a_donne_roles_accord_cod_masculin(self):
        phrase="Le technicien le lui a donné."
        r=self.resoudre(phrase)
        self.assertEqual(r.statut,"CANDIDAT_A_VALIDER",msg=str(r.raisons))
        self.assertEqual(tuple(a.role for a in r.proposition.arguments),
                         ("agent","patient","destinataire"))
        self.assertEqual(tuple(a.identifiant for a in r.proposition.arguments),
                         ("TECH-01","DOC-01","CLI-01"))
        self.assertEqual(r.proposition.temps_grammatical,"passe_compose")

    def test_la_leur_a_donnee_roles_accord_cod_feminin(self):
        phrase="Le formateur la leur a donnée."
        pc,dc=self.ctxs(
            patient_text="La lettre est prête.",patient_word="lettre",
            patient_id="LET-01",patient_gender="feminin",
            recipient_text="Les opérateurs attendent.",recipient_word="opérateurs",
            recipient_id="OPS-01",recipient_gender="masculin",recipient_number="pluriel",
        )
        r=self.resoudre(phrase,pc,dc)
        self.assertEqual(r.statut,"CANDIDAT_A_VALIDER",msg=str(r.raisons))
        self.assertEqual(r.proposition.arguments[1].identifiant,"LET-01")
        self.assertEqual(r.proposition.arguments[2].identifiant,"OPS-01")

    def test_mauvais_accord_participe_COD_refuse(self):
        pc,dc=self.ctxs(
            patient_text="La lettre est prête.",patient_word="lettre",
            patient_id="LET-01",patient_gender="feminin",
        )
        r=self.resoudre("Le technicien le lui a donné.",pc,dc)
        self.assertEqual(r.statut,"REFUS")

    def test_mauvais_auxiliaire_a_ont_refuse(self):
        r=self.resoudre("Les techniciens le lui a donné.")
        self.assertEqual(r.statut,"REFUS")

    def test_antecedent_patient_absent(self):
        _,dc=self.ctxs()
        pc=ContexteAnaphoriqueP35("Le document est prêt.",())
        r=self.resoudre("Le technicien le lui a donné.",pc,dc)
        self.assertEqual(r.statut,"INDETERMINE")

    def test_antecedent_destinataire_absent(self):
        pc,_=self.ctxs()
        dc=ContexteAnaphoriqueP35("La cliente attend.",())
        r=self.resoudre("Le technicien le lui a donné.",pc,dc)
        self.assertEqual(r.statut,"INDETERMINE")

    def test_predicats_COD_COI_incoherents_refuses(self):
        e,v,p,d,pd=donnees()
        d=(EntreeVerbeDativeP45(("donne",),"remettre","REMETTRE","present","singulier"),)
        r=self.resoudre("Le technicien le lui a donné.",entites=e,verbes=v,
                        participes_cod=p,datifs=d,participes_datifs=pd)
        self.assertEqual(r.statut,"INDETERMINE")

    def test_elision_et_negation_hors_perimetre(self):
        self.assertEqual(self.resoudre("Le technicien l'a lui donné.").statut,"INDETERMINE")
        self.assertEqual(self.resoudre("Le technicien ne le lui a pas donné.").statut,"INDETERMINE")

    def test_p17_bridge_ternaire_preserve_texte_et_sha256(self):
        phrase="  Le technicien ne le lui a pas donné. "
        # P50 lui-même est positif uniquement ; le négatif reste INDETERMINE.
        self.assertEqual(self.resoudre(phrase).statut,"INDETERMINE")
        phrase="  Le technicien le lui a donné. "
        r=self.resoudre(phrase)
        self.assertEqual(r.statut,"CANDIDAT_A_VALIDER")
        obs=convertir_double_clitique_p48_en_observation_p17(
            r,RequeteObservationP36("P50-OBS-1","distribution","DOC-P50","doc:p50:1")
        )
        self.assertEqual(obs.statut,"CANDIDAT_A_VALIDER")
        self.assertEqual(obs.observation.roles,("agent","patient","destinataire"))
        self.assertIn("temps_grammatical:passe_compose",obs.observation.contexte)
        self.assertEqual(obs.observation.extrait_preuve,phrase)
        self.assertEqual(obs.observation.sha256_extrait,hashlib.sha256(phrase.encode("utf-8")).hexdigest())


if __name__=="__main__":
    unittest.main(verbosity=2)
