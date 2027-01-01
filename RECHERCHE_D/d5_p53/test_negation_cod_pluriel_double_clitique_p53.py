# -*- coding: utf-8 -*-
from pathlib import Path
import hashlib
import sys
import unittest

ROOT=Path(__file__).resolve().parents[2]
for dossier in (
    "RECHERCHE_D/d5_p15","RECHERCHE_D/d5_p22","RECHERCHE_D/d5_p35",
    "RECHERCHE_D/d5_p36","RECHERCHE_D/d5_p38","RECHERCHE_D/d5_p40",
    "RECHERCHE_D/d5_p45",
    "RECHERCHE_D/d5_p47","RECHERCHE_D/d5_p48","RECHERCHE_D/d5_p50",
    "RECHERCHE_D/d5_p51","RECHERCHE_D/d5_p52","RECHERCHE_D/d5_p53",
):
    chemin=ROOT/dossier
    if str(chemin) not in sys.path:
        sys.path.insert(0,str(chemin))

from parseur_francais_prudent_d5_p22 import EntreeEntiteP22,EntreeVerbeP22
from pronoms_indirects_lui_leur_p45 import EntreeVerbeDativeP45
from resolution_pronom_objet_p35 import ContexteAnaphoriqueP35,MentionAntecedentP35
from accords_cod_pluriel_double_clitique_p52 import EntreeAccordDoubleP52, ErreurLexiqueAccordP52
from pont_pronom_observation_p17_d5_p36 import RequeteObservationP36
from double_clitique_cod_coi_p48 import convertir_double_clitique_p48_en_observation_p17
from negation_double_clitique_passe_compose_p51 import est_double_clitique_negatif_passe_compose_p51
from negation_cod_pluriel_double_clitique_p53 import (
    ErreurNegationCODPlurielP53,
    resoudre_negation_double_clitique_cod_pluriel_passe_compose_p53,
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
        "documents":EntreeEntiteP22("DOCS-01","objet","masculin","pluriel"),
        "lettres":EntreeEntiteP22("LETS-01","objet","feminin","pluriel"),
        "clients":EntreeEntiteP22("CLIENTS-01","personne","masculin","pluriel"),
        "opérateurs":EntreeEntiteP22("OPS-01","personne","masculin","pluriel"),
    }
    cod=(EntreeVerbeP22(("donne",),"donner","DONNER"),)
    datifs=(
        EntreeVerbeDativeP45(("donne",),"donner","DONNER","present","singulier"),
        EntreeVerbeDativeP45(("donnent",),"donner","DONNER","present","pluriel"),
    )
    declarations=(
        EntreeAccordDoubleP52("donné","donner","DONNER","masculin","singulier",
                              "donne","donne","donnent"),
        EntreeAccordDoubleP52("donnée","donner","DONNER","feminin","singulier",
                              "donne","donne","donnent"),
        EntreeAccordDoubleP52("donnés","donner","DONNER","masculin","pluriel",
                              "donne","donne","donnent"),
        EntreeAccordDoubleP52("données","donner","DONNER","feminin","pluriel",
                              "donne","donne","donnent"),
    )
    return entites,cod,datifs,declarations


class TestsD5P53(unittest.TestCase):
    def contextes(self,patient_text,patient_word,patient_id,patient_gender,
                  recipient_text,recipient_word,recipient_id):
        pc=ContexteAnaphoriqueP35(patient_text,(
            mention(patient_text,patient_word,patient_id,"objet",
                    patient_gender,"pluriel"),
        ))
        dc=ContexteAnaphoriqueP35(recipient_text,(
            mention(recipient_text,recipient_word,recipient_id,"personne",
                    "masculin","pluriel"),
        ))
        return pc,dc

    def resoudre(self,phrase,pc,dc,*,entities=None,cod=None,datifs=None,declarations=None):
        e,c,d,x=donnees()
        return resoudre_negation_double_clitique_cod_pluriel_passe_compose_p53(
            phrase,pc,dc,entities or e,cod or c,datifs or d,
            x if declarations is None else declarations,
        )

    def test_cod_masculin_pluriel_sujet_pluriel(self):
        ps="Les documents sont prêts."
        ds="Les clients attendent."
        pc,dc=self.contextes(ps,"documents","DOCS-01","masculin",
                            ds,"clients","CLIENTS-01")
        phrase="Les techniciens ne les leur ont jamais donnés."
        r=self.resoudre(phrase,pc,dc)
        self.assertEqual(r.statut,"CANDIDAT_A_VALIDER",msg=str(r.raisons))
        self.assertEqual(r.proposition.polarite,"negative")
        self.assertEqual(r.proposition.temps_grammatical,"passe_compose")
        self.assertEqual(tuple(a.identifiant for a in r.proposition.arguments),
                         ("TECHS-01","DOCS-01","CLIENTS-01"))

    def test_cod_feminin_pluriel_sujet_singulier(self):
        ps="Les lettres sont prêtes."
        ds="Les opérateurs attendent."
        pc,dc=self.contextes(ps,"lettres","LETS-01","feminin",
                            ds,"opérateurs","OPS-01")
        phrase="Le technicien ne les leur a plus données."
        r=self.resoudre(phrase,pc,dc)
        self.assertEqual(r.statut,"CANDIDAT_A_VALIDER",msg=str(r.raisons))
        self.assertEqual(r.proposition.polarite,"negative")
        self.assertEqual(tuple(a.identifiant for a in r.proposition.arguments),
                         ("TECH-01","LETS-01","OPS-01"))

    def test_mauvais_accord_COD_feminin_pluriel_refuse(self):
        ps="Les lettres sont prêtes."
        ds="Les opérateurs attendent."
        pc,dc=self.contextes(ps,"lettres","LETS-01","feminin",
                            ds,"opérateurs","OPS-01")
        r=self.resoudre("Le technicien ne les leur a plus donnés.",pc,dc)
        self.assertEqual(r.statut,"REFUS")

    def test_supports_verbe_singulier_pluriel_requis(self):
        ps="Les documents sont prêts."
        ds="Les clients attendent."
        pc,dc=self.contextes(ps,"documents","DOCS-01","masculin",
                            ds,"clients","CLIENTS-01")
        entities,cod,datifs,declarations=donnees()
        datifs=datifs[:1]
        with self.assertRaises(ErreurLexiqueAccordP52):
            self.resoudre(
                "Les techniciens ne les leur ont jamais donnés.",pc,dc,
                entities=entities,cod=cod,datifs=datifs,declarations=declarations,
            )

    def test_declarations_sans_cod_pluriel_rejetees(self):
        ps="Les documents sont prêts."
        ds="Les clients attendent."
        pc,dc=self.contextes(ps,"documents","DOCS-01","masculin",
                            ds,"clients","CLIENTS-01")
        _,_,_,declarations=donnees()
        with self.assertRaises(ErreurNegationCODPlurielP53):
            self.resoudre(
                "Le technicien ne les leur a jamais donnés.",pc,dc,
                declarations=declarations[:2],
            )

    def test_antecedent_patient_absent_indetermine(self):
        ds="Les clients attendent."
        dc=ContexteAnaphoriqueP35(ds,(
            mention(ds,"clients","CLIENTS-01","personne","masculin","pluriel"),
        ))
        pc=ContexteAnaphoriqueP35("Les documents sont prêts.",())
        r=self.resoudre("Le technicien ne les leur a jamais donnés.",pc,dc)
        self.assertEqual(r.statut,"INDETERMINE")

    def test_phrase_sha_et_polarite_conservees(self):
        ps="Les documents sont prêts."
        ds="Les clients attendent."
        pc,dc=self.contextes(ps,"documents","DOCS-01","masculin",
                            ds,"clients","CLIENTS-01")
        phrase="  Les techniciens ne les leur ont jamais donnés. "
        r=self.resoudre(phrase,pc,dc)
        self.assertEqual(r.statut,"CANDIDAT_A_VALIDER")
        obs=convertir_double_clitique_p48_en_observation_p17(
            r,RequeteObservationP36("P53-OBS-1","distribution","DOC-P53","doc:p53:1")
        )
        self.assertEqual(obs.statut,"CANDIDAT_A_VALIDER")
        self.assertEqual(obs.observation.polarite,"negative")
        self.assertEqual(obs.observation.roles,("agent","patient","destinataire"))
        self.assertEqual(obs.observation.extrait_preuve,phrase)
        self.assertEqual(obs.observation.sha256_extrait,
                         hashlib.sha256(phrase.encode("utf-8")).hexdigest())


if __name__=="__main__":
    unittest.main(verbosity=2)
