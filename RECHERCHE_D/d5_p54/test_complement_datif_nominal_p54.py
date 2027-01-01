# -*- coding: utf-8 -*-
from pathlib import Path
import hashlib
import sys
import unittest

ROOT=Path(__file__).resolve().parents[2]
for dossier in (
    "RECHERCHE_D/d5_p15","RECHERCHE_D/d5_p22","RECHERCHE_D/d5_p35",
    "RECHERCHE_D/d5_p36","RECHERCHE_D/d5_p45","RECHERCHE_D/d5_p54",
):
    chemin=ROOT/dossier
    if str(chemin) not in sys.path:
        sys.path.insert(0,str(chemin))

from parseur_francais_prudent_d5_p22 import EntreeEntiteP22,EntreeVerbeP22
from pronoms_indirects_lui_leur_p45 import EntreeVerbeDativeP45
from pont_pronom_observation_p17_d5_p36 import RequeteObservationP36
from complement_datif_nominal_p54 import (
    est_construction_dative_explicite_p54,
    resoudre_complement_datif_nominal_p54,
    convertir_dative_explicite_p54_en_observation_p17,
)


def donnees():
    entites={
        "technicien":EntreeEntiteP22("TECH-01","personne","masculin","singulier"),
        "formateur":EntreeEntiteP22("FORM-01","personne","masculin","singulier"),
        "techniciens":EntreeEntiteP22("TECHS-01","personne","masculin","pluriel"),
        "document":EntreeEntiteP22("DOC-01","objet","masculin","singulier"),
        "dossier":EntreeEntiteP22("DOS-01","objet","masculin","singulier"),
        "cliente":EntreeEntiteP22("CLI-01","personne","feminin","singulier"),
        "conductrice":EntreeEntiteP22("COND-01","personne","feminin","singulier"),
        "client":EntreeEntiteP22("CLIENT-01","personne","masculin","singulier"),
    }
    cod=(
        EntreeVerbeP22(("donne",),"donner","DONNER",accord_sujet_nombre="singulier"),
        EntreeVerbeP22(("donnent",),"donner","DONNER",accord_sujet_nombre="pluriel"),
    )
    datif=(
        EntreeVerbeDativeP45(("donne",),"donner","DONNER","present","singulier"),
        EntreeVerbeDativeP45(("donnent",),"donner","DONNER","present","pluriel"),
    )
    return entites,cod,datif


class TestsD5P54(unittest.TestCase):
    def resoudre(self,phrase,entites=None,cod=None,datif=None):
        e,c,d=donnees()
        return resoudre_complement_datif_nominal_p54(
            phrase,
            e if entites is None else entites,
            c if cod is None else cod,
            d if datif is None else datif,
        )

    def test_phrase_nominale_dative_trois_roles_et_p17(self):
        phrase="Le technicien donne le document à la cliente."
        r=self.resoudre(phrase)
        self.assertEqual(r.statut,"CANDIDAT_A_VALIDER",msg=str(r.raisons))
        self.assertEqual(tuple(a.role for a in r.proposition.arguments),
                         ("agent","patient","destinataire"))
        self.assertEqual(tuple(a.identifiant for a in r.proposition.arguments),
                         ("TECH-01","DOC-01","CLI-01"))
        self.assertEqual(tuple(a.surface for a in r.proposition.arguments),
                         ("Le technicien","le document","la cliente"))
        obs=convertir_dative_explicite_p54_en_observation_p17(
            r,RequeteObservationP36("P54-OBS-1","distribution","DOC-P54","doc:p54:1")
        )
        self.assertEqual(obs.statut,"CANDIDAT_A_VALIDER")
        self.assertEqual(obs.observation.roles,("agent","patient","destinataire"))
        self.assertEqual(obs.observation.extrait_preuve,phrase)
        self.assertEqual(obs.observation.sha256_extrait,
                         hashlib.sha256(phrase.encode("utf-8")).hexdigest())

    def test_sujet_pluriel_accorde_avec_donnent(self):
        phrase="Les techniciens donnent le document à la cliente."
        r=self.resoudre(phrase)
        self.assertEqual(r.statut,"CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.temps_grammatical,"present")
        self.assertEqual(r.proposition.arguments[0].identifiant,"TECHS-01")

    def test_mauvais_accord_sujet_verbe_refuse(self):
        phrase="Les techniciens donne le document à la cliente."
        r=self.resoudre(phrase)
        self.assertEqual(r.statut,"REFUS")

    def test_patient_absent_indetermine(self):
        e,c,d=donnees()
        del e["document"]
        r=self.resoudre("Le technicien donne le document à la cliente.",entites=e)
        self.assertEqual(r.statut,"INDETERMINE")

    def test_destinataire_absent_indetermine(self):
        e,c,d=donnees()
        del e["cliente"]
        r=self.resoudre("Le technicien donne le document à la cliente.",entites=e)
        self.assertEqual(r.statut,"INDETERMINE")

    def test_agent_patient_destinataire_distincts(self):
        e,c,d=donnees()
        e["document"]=EntreeEntiteP22("TECH-01","personne","masculin","singulier")
        r=self.resoudre("Le technicien donne le document à la cliente.",entites=e)
        self.assertEqual(r.statut,"REFUS")

    def test_verbe_non_lexicalise_indetermine(self):
        r=self.resoudre("Le technicien remet le document à la cliente.",
                        cod=(),datif=())
        self.assertEqual(r.statut,"INDETERMINE")

    def test_lexiques_COD_COI_incompatibles_refuses(self):
        e,c,d=donnees()
        d=(EntreeVerbeDativeP45(("donne",),"remettre","REMETTRE","present","singulier"),)
        r=self.resoudre("Le technicien donne le document à la cliente.",datif=d)
        self.assertEqual(r.statut,"REFUS")

    def test_preposition_a_unique_requise(self):
        r=self.resoudre("Le technicien donne le document à la cliente et au client.")
        self.assertEqual(r.statut,"INDETERMINE")

    def test_au_contraction_hors_perimetre(self):
        r=self.resoudre("Le technicien donne le document au client.")
        self.assertEqual(r.statut,"INDETERMINE")

    def test_negation_hors_perimetre(self):
        r=self.resoudre("Le technicien ne donne pas le document à la cliente.")
        self.assertEqual(r.statut,"INDETERMINE")

    def test_detecteur_et_offset_source(self):
        phrase="  Le technicien donne le document à la cliente. "
        self.assertTrue(est_construction_dative_explicite_p54(phrase,*donnees()[1:]))
        r=self.resoudre(phrase)
        self.assertEqual(r.statut,"CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.texte_source,phrase)
        self.assertEqual(r.proposition.arguments[2].debut,phrase.index("la cliente"))


if __name__=="__main__":
    unittest.main(verbosity=2)
