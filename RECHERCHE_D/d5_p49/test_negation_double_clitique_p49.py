# -*- coding: utf-8 -*-
from pathlib import Path
import hashlib
import sys
import unittest

ROOT=Path(__file__).resolve().parents[2]
for dossier in (
    "RECHERCHE_D/d5_p15","RECHERCHE_D/d5_p22","RECHERCHE_D/d5_p35",
    "RECHERCHE_D/d5_p36","RECHERCHE_D/d5_p45","RECHERCHE_D/d5_p48",
    "RECHERCHE_D/d5_p49",
):
    chemin=ROOT/dossier
    if str(chemin) not in sys.path:
        sys.path.insert(0,str(chemin))

from parseur_francais_prudent_d5_p22 import EntreeEntiteP22,EntreeVerbeP22
from resolution_pronom_objet_p35 import ContexteAnaphoriqueP35,MentionAntecedentP35
from pronoms_indirects_lui_leur_p45 import EntreeVerbeDativeP45
from double_clitique_cod_coi_p48 import (
    convertir_double_clitique_p48_en_observation_p17,
)
from pont_pronom_observation_p17_d5_p36 import RequeteObservationP36
from negation_double_clitique_p49 import (
    est_double_clitique_negatif_p49,resoudre_double_clitique_negatif_p49,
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
        "document":EntreeEntiteP22("DOC-01","objet","masculin","singulier"),
        "cliente":EntreeEntiteP22("CLI-01","personne","feminin","singulier"),
        "opérateurs":EntreeEntiteP22("OPS-01","personne","masculin","pluriel"),
    }
    verbes=(EntreeVerbeP22(("donne",),"donner","DONNER"),)
    datifs=(EntreeVerbeDativeP45(("donne",),"donner","DONNER","present","singulier"),)
    return entites,verbes,datifs


class TestsD5P49(unittest.TestCase):
    def ctx(self):
        tp="Le document est prêt."
        td="La cliente attend."
        pc=ContexteAnaphoriqueP35(tp,(
            mention(tp,"document","DOC-01","objet","masculin","singulier"),
        ))
        dc=ContexteAnaphoriqueP35(td,(
            mention(td,"cliente","CLI-01","personne","feminin","singulier"),
        ))
        return pc,dc

    def resoudre(self,phrase,pc=None,dc=None):
        entites,verbes,datifs=donnees()
        if pc is None or dc is None:
            pc,dc=self.ctx()
        return resoudre_double_clitique_negatif_p49(
            phrase,pc,dc,entites,verbes,datifs
        )

    def test_detecteur_suffixe_negatif(self):
        self.assertTrue(est_double_clitique_negatif_p49("Le technicien ne le lui donne pas."))
        self.assertTrue(est_double_clitique_negatif_p49("Le technicien ne le lui donne jamais."))
        self.assertFalse(est_double_clitique_negatif_p49("Le technicien le lui donne."))

    def test_negation_pas_conserve_roles_et_polarite(self):
        phrase="Le technicien ne le lui donne pas."
        r=self.resoudre(phrase)
        self.assertEqual(r.statut,"CANDIDAT_A_VALIDER",msg=str(r.raisons))
        self.assertEqual(r.proposition.polarite,"negative")
        self.assertEqual(tuple(a.role for a in r.proposition.arguments),
                         ("agent","patient","destinataire"))
        self.assertEqual(r.proposition.arguments[1].debut,phrase.index("le"))
        self.assertEqual(r.proposition.arguments[2].debut,phrase.index("lui"))

    def test_negation_jamais(self):
        r=self.resoudre("Le technicien ne le lui donne jamais.")
        self.assertEqual(r.statut,"CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.polarite,"negative")

    def test_negation_plus(self):
        r=self.resoudre("Le technicien ne le lui donne plus.")
        self.assertEqual(r.statut,"CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.polarite,"negative")

    def test_negation_point(self):
        r=self.resoudre("Le technicien ne le lui donne point.")
        self.assertEqual(r.statut,"CANDIDAT_A_VALIDER")

    def test_contexte_patient_absent_indetermine(self):
        _,dc=self.ctx()
        pc=ContexteAnaphoriqueP35("Le document est prêt.",())
        r=self.resoudre("Le technicien ne le lui donne pas.",pc,dc)
        self.assertEqual(r.statut,"INDETERMINE")

    def test_contexte_destinataire_absent_indetermine(self):
        pc,_=self.ctx()
        dc=ContexteAnaphoriqueP35("La cliente attend.",())
        r=self.resoudre("Le technicien ne le lui donne pas.",pc,dc)
        self.assertEqual(r.statut,"INDETERMINE")

    def test_double_negation_indetermine(self):
        r=self.resoudre("Le technicien ne le lui donne jamais plus.")
        self.assertEqual(r.statut,"INDETERMINE")

    def test_negation_mal_placee_indetermine(self):
        r=self.resoudre("Le technicien le lui ne donne pas.")
        self.assertEqual(r.statut,"INDETERMINE")

    def test_plusieurs_phrases_ambigu(self):
        r=self.resoudre("Le technicien ne le lui donne pas. Le formateur travaille.")
        self.assertEqual(r.statut,"AMBIGU")

    def test_polarite_et_preuve_p17_conservees(self):
        phrase="  Le technicien ne le lui donne pas. "
        r=self.resoudre(phrase)
        self.assertEqual(r.statut,"CANDIDAT_A_VALIDER")
        obs=convertir_double_clitique_p48_en_observation_p17(
            r,RequeteObservationP36("P49-OBS-1","distribution","DOC-P49","doc:p49:1")
        )
        self.assertEqual(obs.statut,"CANDIDAT_A_VALIDER")
        self.assertEqual(obs.observation.polarite,"negative")
        self.assertEqual(obs.observation.roles,("agent","patient","destinataire"))
        self.assertEqual(obs.observation.extrait_preuve,phrase)
        self.assertEqual(obs.observation.sha256_extrait,hashlib.sha256(phrase.encode("utf-8")).hexdigest())


if __name__=="__main__":
    unittest.main(verbosity=2)
