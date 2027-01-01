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
    "RECHERCHE_D/d5_p50","RECHERCHE_D/d5_p51",
):
    chemin=ROOT/dossier
    if str(chemin) not in sys.path:
        sys.path.insert(0,str(chemin))

from parseur_francais_prudent_d5_p22 import EntreeEntiteP22,EntreeVerbeP22
from resolution_pronom_objet_p35 import ContexteAnaphoriqueP35,MentionAntecedentP35
from resolution_pronom_compose_p40 import EntreeParticipePasseP40
from pronoms_indirects_lui_leur_p45 import EntreeVerbeDativeP45
from passe_compose_pronom_indirect_p47 import EntreeParticipeDativeP47
from pont_pronom_observation_p17_d5_p36 import RequeteObservationP36
from double_clitique_passe_compose_p50 import est_double_clitique_passe_compose_p50
from double_clitique_cod_coi_p48 import convertir_double_clitique_p48_en_observation_p17
from negation_double_clitique_passe_compose_p51 import (
    est_double_clitique_negatif_passe_compose_p51,
    resoudre_double_clitique_negatif_passe_compose_p51,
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
        "techniciens":EntreeEntiteP22("TECHS-01","personne","masculin","pluriel"),
        "formateur":EntreeEntiteP22("FORM-01","personne","masculin","singulier"),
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


class TestsD5P51(unittest.TestCase):
    def contextes(self, patient_surface="document", patient_id="DOC-01",
                  patient_gender="masculin", recipient_surface="cliente",
                  recipient_id="CLI-01", recipient_gender="feminin",
                  recipient_number="singulier"):
        tp=("La lettre est prête." if patient_gender=="feminin" else "Le document est prêt.")
        td=("Les opérateurs attendent." if recipient_number=="pluriel" else "La cliente attend.")
        pc=ContexteAnaphoriqueP35(tp,(
            mention(tp,patient_surface,patient_id,"objet",patient_gender,"singulier"),
        ))
        dc=ContexteAnaphoriqueP35(td,(
            mention(td,recipient_surface,recipient_id,"personne",
                    recipient_gender,recipient_number),
        ))
        return pc,dc

    def resoudre(self,phrase,pc=None,dc=None,entites=None,verbes=None,
                 participes_cod=None,datifs=None,participes_datifs=None):
        e,v,p,d,pd=donnees()
        if pc is None or dc is None:
            pc,dc=self.contextes()
        return resoudre_double_clitique_negatif_passe_compose_p51(
            phrase,pc,dc,entites or e,verbes or v,
            participes_cod or p,datifs or d,participes_datifs or pd,
        )

    def test_detecteur_forme_negative_composee(self):
        self.assertTrue(est_double_clitique_negatif_passe_compose_p51(
            "Le technicien ne le lui a jamais donné."
        ))
        self.assertFalse(est_double_clitique_negatif_passe_compose_p51(
            "Le technicien le lui a donné."
        ))

    def test_ne_le_lui_a_jamais_donne(self):
        phrase="Le technicien ne le lui a jamais donné."
        r=self.resoudre(phrase)
        self.assertEqual(r.statut,"CANDIDAT_A_VALIDER",msg=str(r.raisons))
        self.assertEqual(r.proposition.polarite,"negative")
        self.assertEqual(tuple(a.role for a in r.proposition.arguments),
                         ("agent","patient","destinataire"))

    def test_ne_la_leur_a_plus_donnee(self):
        phrase="Le formateur ne la leur a plus donnée."
        pc,dc=self.contextes(
            patient_surface="lettre",patient_id="LET-01",patient_gender="feminin",
            recipient_surface="opérateurs",recipient_id="OPS-01",
            recipient_gender="masculin",recipient_number="pluriel",
        )
        entities,verbs,parts,datifs,dparts=donnees()
        r=self.resoudre(phrase,pc,dc,entites=entities,verbes=verbs,
                        participes_cod=parts,datifs=datifs,participes_datifs=dparts)
        self.assertEqual(r.statut,"CANDIDAT_A_VALIDER",msg=str(r.raisons))
        self.assertEqual(r.proposition.polarite,"negative")
        self.assertEqual(r.proposition.arguments[1].identifiant,"LET-01")
        self.assertEqual(r.proposition.arguments[2].identifiant,"OPS-01")

    def test_mauvais_accord_COD_refuse(self):
        pc,dc=self.contextes(patient_surface="lettre",patient_id="LET-01",
                             patient_gender="feminin")
        r=self.resoudre("Le technicien ne la lui a pas donné.",pc,dc)
        self.assertEqual(r.statut,"REFUS")

    def test_mauvais_auxiliaire_refuse(self):
        r=self.resoudre("Les techniciens ne le lui a pas donné.")
        self.assertEqual(r.statut,"REFUS")

    def test_antecedent_patient_absent(self):
        _,dc=self.contextes()
        pc=ContexteAnaphoriqueP35("Le document est prêt.",())
        r=self.resoudre("Le technicien ne le lui a pas donné.",pc,dc)
        self.assertEqual(r.statut,"INDETERMINE")

    def test_antecedent_destinataire_absent(self):
        pc,_=self.contextes()
        dc=ContexteAnaphoriqueP35("La cliente attend.",())
        r=self.resoudre("Le technicien ne le lui a pas donné.",pc,dc)
        self.assertEqual(r.statut,"INDETERMINE")

    def test_double_negation_indetermine(self):
        r=self.resoudre("Le technicien ne le lui a jamais plus donné.")
        self.assertEqual(r.statut,"INDETERMINE")

    def test_p50_bridge_p17_conserve_polarite_phrase_sha(self):
        phrase="  Le technicien ne le lui a jamais donné. "
        r=self.resoudre(phrase)
        self.assertEqual(r.statut,"CANDIDAT_A_VALIDER")
        obs=convertir_double_clitique_p48_en_observation_p17(
            r,RequeteObservationP36("P51-OBS-1","distribution","DOC-P51","doc:p51:1")
        )
        self.assertEqual(obs.statut,"CANDIDAT_A_VALIDER")
        self.assertEqual(obs.observation.roles,("agent","patient","destinataire"))
        self.assertEqual(obs.observation.polarite,"negative")
        self.assertEqual(obs.observation.extrait_preuve,phrase)
        self.assertEqual(obs.observation.sha256_extrait,
                         hashlib.sha256(phrase.encode("utf-8")).hexdigest())


if __name__=="__main__":
    unittest.main(verbosity=2)
