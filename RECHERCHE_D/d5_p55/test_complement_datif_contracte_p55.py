# -*- coding: utf-8 -*-
from pathlib import Path
import hashlib
import sys
import unittest

ROOT=Path(__file__).resolve().parents[2]
for dossier in (
    "RECHERCHE_D/d5_p15","RECHERCHE_D/d5_p22","RECHERCHE_D/d5_p35",
    "RECHERCHE_D/d5_p36","RECHERCHE_D/d5_p45","RECHERCHE_D/d5_p54",
    "RECHERCHE_D/d5_p55",
):
    chemin=ROOT/dossier
    if str(chemin) not in sys.path:
        sys.path.insert(0,str(chemin))

from parseur_francais_prudent_d5_p22 import EntreeEntiteP22,EntreeVerbeP22
from pronoms_indirects_lui_leur_p45 import EntreeVerbeDativeP45
from pont_pronom_observation_p17_d5_p36 import RequeteObservationP36
from complement_datif_nominal_p54 import convertir_dative_explicite_p54_en_observation_p17
from complement_datif_contracte_p55 import (
    est_construction_dative_contractee_p55,
    resoudre_complement_datif_contracte_p55,
)


def donnees():
    entites={
        "technicien":EntreeEntiteP22("TECH-01","personne","masculin","singulier"),
        "techniciens":EntreeEntiteP22("TECHS-01","personne","masculin","pluriel"),
        "document":EntreeEntiteP22("DOC-01","objet","masculin","singulier"),
        "documents":EntreeEntiteP22("DOCS-01","objet","masculin","pluriel"),
        "client":EntreeEntiteP22("CLIENT-01","personne","masculin","singulier"),
        "opérateurs":EntreeEntiteP22("OPS-01","personne","masculin","pluriel"),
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


class TestsD5P55(unittest.TestCase):
    def resoudre(self,phrase,entites=None,cod=None,datif=None):
        e,c,d=donnees()
        return resoudre_complement_datif_contracte_p55(
            phrase,e if entites is None else entites,
            c if cod is None else cod,d if datif is None else datif,
        )

    def test_au_client_singulier(self):
        phrase="Le technicien donne le document au client."
        r=self.resoudre(phrase)
        self.assertEqual(r.statut,"CANDIDAT_A_VALIDER",msg=str(r.raisons))
        self.assertEqual(tuple(a.role for a in r.proposition.arguments),
                         ("agent","patient","destinataire"))
        self.assertEqual(r.proposition.arguments[2].identifiant,"CLIENT-01")
        self.assertEqual(r.proposition.arguments[2].surface,"au client")
        self.assertEqual(r.proposition.arguments[2].debut,phrase.index("au client"))

    def test_aux_operateurs_pluriel_sujet_pluriel(self):
        phrase="Les techniciens donnent les documents aux opérateurs."
        r=self.resoudre(phrase)
        self.assertEqual(r.statut,"CANDIDAT_A_VALIDER",msg=str(r.raisons))
        self.assertEqual(tuple(a.identifiant for a in r.proposition.arguments),
                         ("TECHS-01","DOCS-01","OPS-01"))
        self.assertEqual(r.proposition.arguments[2].surface,"aux opérateurs")
        self.assertEqual(r.proposition.arguments[2].debut,phrase.index("aux opérateurs"))

    def test_p17_conserve_phrase_originale_et_sha256(self):
        phrase="  Le technicien donne le document au client. "
        r=self.resoudre(phrase)
        self.assertEqual(r.statut,"CANDIDAT_A_VALIDER")
        obs=convertir_dative_explicite_p54_en_observation_p17(
            r,RequeteObservationP36("P55-OBS-1","distribution","DOC-P55","doc:p55:1")
        )
        self.assertEqual(obs.statut,"CANDIDAT_A_VALIDER")
        self.assertEqual(obs.observation.extrait_preuve,phrase)
        self.assertEqual(obs.observation.sha256_extrait,
                         hashlib.sha256(phrase.encode("utf-8")).hexdigest())
        self.assertEqual(obs.observation.roles,("agent","patient","destinataire"))

    def test_detecteur_au_aux(self):
        e,c,d=donnees()
        self.assertTrue(est_construction_dative_contractee_p55(
            "Le technicien donne le document au client.",c,d
        ))
        self.assertTrue(est_construction_dative_contractee_p55(
            "Les techniciens donnent les documents aux opérateurs.",c,d
        ))
        self.assertFalse(est_construction_dative_contractee_p55(
            "Le technicien donne le document à la cliente.",c,d
        ))

    def test_agent_ou_patient_absent_indetermine(self):
        e,c,d=donnees()
        del e["document"]
        r=self.resoudre("Le technicien donne le document au client.",entites=e)
        self.assertEqual(r.statut,"INDETERMINE")

    def test_destinataire_absent_indetermine(self):
        e,c,d=donnees()
        del e["client"]
        r=self.resoudre("Le technicien donne le document au client.",entites=e)
        self.assertEqual(r.statut,"INDETERMINE")

    def test_support_accord_pluriel_incompatible_refuse(self):
        e,c,d=donnees()
        d=(EntreeVerbeDativeP45(("donne",),"donner","DONNER","present","singulier"),)
        r=self.resoudre("Les techniciens donnent les documents aux opérateurs.",
                        entites=e,cod=c,datif=d)
        self.assertEqual(r.statut,"INDETERMINE")

    def test_au_aux_multiples_hors_perimetre(self):
        r=self.resoudre("Le technicien donne le document au client et aux opérateurs.")
        self.assertEqual(r.statut,"INDETERMINE")

    def test_au_contraction_et_a_explicite_mixte_hors_perimetre(self):
        r=self.resoudre("Le technicien donne le document au client à la cliente.")
        self.assertEqual(r.statut,"INDETERMINE")


if __name__=="__main__":
    unittest.main(verbosity=2)
