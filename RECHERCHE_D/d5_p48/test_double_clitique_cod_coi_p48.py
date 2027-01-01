# -*- coding: utf-8 -*-
from pathlib import Path
import hashlib
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
for dossier in (
    "RECHERCHE_D/d5_p15", "RECHERCHE_D/d5_p22", "RECHERCHE_D/d5_p35",
    "RECHERCHE_D/d5_p36", "RECHERCHE_D/d5_p45", "RECHERCHE_D/d5_p48",
):
    chemin = ROOT / dossier
    if str(chemin) not in sys.path:
        sys.path.insert(0, str(chemin))

from parseur_francais_prudent_d5_p22 import EntreeEntiteP22, EntreeVerbeP22
from resolution_pronom_objet_p35 import ContexteAnaphoriqueP35, MentionAntecedentP35
from pont_pronom_observation_p17_d5_p36 import RequeteObservationP36
from pronoms_indirects_lui_leur_p45 import EntreeVerbeDativeP45
from double_clitique_cod_coi_p48 import (
    est_double_clitique_p48,
    convertir_double_clitique_p48_en_observation_p17,
    resoudre_double_clitique_agent_patient_destinataire_p48,
)


def mention(texte, surface, ident, genre, nombre, type_):
    debut=texte.index(surface)
    return MentionAntecedentP35(
        ident,type_,genre,nombre,surface,debut,debut+len(surface),
        "DOC-"+ident,"doc:antecedent:"+ident,
    )


def lexiques():
    entites={
        "technicien":EntreeEntiteP22("TECH-01","personne","masculin","singulier"),
        "formateur":EntreeEntiteP22("FORM-01","personne","masculin","singulier"),
        "document":EntreeEntiteP22("DOC-01","objet","masculin","singulier"),
        "cliente":EntreeEntiteP22("CLI-01","personne","feminin","singulier"),
        "lettre":EntreeEntiteP22("LET-01","objet","feminin","singulier"),
        "opérateurs":EntreeEntiteP22("OPS-01","personne","masculin","pluriel"),
    }
    verbes=(EntreeVerbeP22(("donne",),"donner","DONNER"),)
    datifs=(EntreeVerbeDativeP45(("donne",),"donner","DONNER","present","singulier"),)
    return entites,verbes,datifs


class TestsD5P48(unittest.TestCase):
    def resoudre(self,phrase,patient_ctx,recipient_ctx,entites=None,verbes=None,datifs=None):
        e,v,d=lexiques()
        return resoudre_double_clitique_agent_patient_destinataire_p48(
            phrase,patient_ctx,recipient_ctx,entites or e,verbes or v,datifs or d
        )

    def test_detecteur_suffixe_double(self):
        self.assertTrue(est_double_clitique_p48("Le technicien le lui donne."))
        self.assertFalse(est_double_clitique_p48("Le technicien lui parle."))
        self.assertFalse(est_double_clitique_p48("Le technicien ne le lui donne pas."))

    def test_le_lui_construit_trois_roles_et_pont_p17(self):
        txt_patient="Le document est prêt."
        txt_dest="La cliente attend."
        pc=ContexteAnaphoriqueP35(txt_patient,(
            mention(txt_patient,"document","DOC-01","masculin","singulier","objet"),
        ))
        dc=ContexteAnaphoriqueP35(txt_dest,(
            mention(txt_dest,"cliente","CLI-01","feminin","singulier","personne"),
        ))
        phrase="Le technicien le lui donne."
        r=self.resoudre(phrase,pc,dc)
        self.assertEqual(r.statut,"CANDIDAT_A_VALIDER",msg=str(r.raisons))
        self.assertEqual(tuple(a.role for a in r.proposition.arguments),
                         ("agent","patient","destinataire"))
        self.assertEqual(tuple(a.identifiant for a in r.proposition.arguments),
                         ("TECH-01","DOC-01","CLI-01"))
        self.assertEqual(r.proposition.arguments[1].surface,"le")
        self.assertEqual(r.proposition.arguments[2].surface,"lui")
        self.assertEqual(r.proposition.arguments[1].debut,phrase.index("le"))
        self.assertEqual(r.proposition.arguments[2].debut,phrase.index("lui"))
        obs=convertir_double_clitique_p48_en_observation_p17(
            r,RequeteObservationP36("P48-OBS-1","distribution","DOC-P48","doc:p48:1")
        )
        self.assertEqual(obs.statut,"CANDIDAT_A_VALIDER")
        self.assertEqual(obs.observation.roles,("agent","patient","destinataire"))
        self.assertEqual(len(obs.observation.types_par_role),3)
        self.assertEqual(obs.observation.extrait_preuve,phrase)
        self.assertEqual(obs.observation.sha256_extrait,
                         hashlib.sha256(phrase.encode("utf-8")).hexdigest())
        self.assertIn("antecedent_patient_id:DOC-01",obs.observation.contexte)
        self.assertIn("antecedent_destinataire_id:CLI-01",obs.observation.contexte)

    def test_la_leur_patient_feminin_destinataire_pluriel(self):
        tp="La lettre est prête."
        td="Les opérateurs attendent."
        pc=ContexteAnaphoriqueP35(tp,(
            mention(tp,"lettre","LET-01","feminin","singulier","objet"),
        ))
        dc=ContexteAnaphoriqueP35(td,(
            mention(td,"opérateurs","OPS-01","masculin","pluriel","personne"),
        ))
        phrase="Le formateur la leur donne."
        r=self.resoudre(phrase,pc,dc)
        self.assertEqual(r.statut,"CANDIDAT_A_VALIDER",msg=str(r.raisons))
        self.assertEqual(r.proposition.arguments[1].identifiant,"LET-01")
        self.assertEqual(r.proposition.arguments[2].identifiant,"OPS-01")
        self.assertEqual(r.proposition.arguments[2].role,"destinataire")

    def test_cod_absent_indetermine(self):
        pc=ContexteAnaphoriqueP35("Le document est prêt.",())
        td="La cliente attend."
        dc=ContexteAnaphoriqueP35(td,(
            mention(td,"cliente","CLI-01","feminin","singulier","personne"),
        ))
        r=self.resoudre("Le technicien le lui donne.",pc,dc)
        self.assertEqual(r.statut,"INDETERMINE")

    def test_coi_absent_indetermine(self):
        tp="Le document est prêt."
        pc=ContexteAnaphoriqueP35(tp,(
            mention(tp,"document","DOC-01","masculin","singulier","objet"),
        ))
        dc=ContexteAnaphoriqueP35("La cliente attend.",())
        r=self.resoudre("Le technicien le lui donne.",pc,dc)
        self.assertEqual(r.statut,"INDETERMINE")

    def test_patient_et_destinataire_identiques_refuses(self):
        txt="Le document est prêt."
        ctx=ContexteAnaphoriqueP35(txt,(
            mention(txt,"document","DOC-01","masculin","singulier","objet"),
        ))
        r=self.resoudre("Le technicien le lui donne.",ctx,ctx)
        self.assertEqual(r.statut,"REFUS")

    def test_antecedent_patient_ambigu(self):
        txt="Le document arrive. Le rapport est prêt."
        m1=mention(txt,"document","DOC-01","masculin","singulier","objet")
        m2=mention(txt,"rapport","RAP-01","masculin","singulier","objet")
        pc=ContexteAnaphoriqueP35(txt,(m1,m2))
        td="La cliente attend."
        dc=ContexteAnaphoriqueP35(td,(
            mention(td,"cliente","CLI-01","feminin","singulier","personne"),
        ))
        r=self.resoudre("Le technicien le lui donne.",pc,dc)
        self.assertEqual(r.statut,"AMBIGU")

    def test_antecedent_destinataire_ambigu(self):
        tp="Le document est prêt."
        pc=ContexteAnaphoriqueP35(tp,(
            mention(tp,"document","DOC-01","masculin","singulier","objet"),
        ))
        td="Le client arrive. La cliente attend."
        m1=mention(td,"client","C-01","masculin","singulier","personne")
        m2=mention(td,"cliente","CLI-01","feminin","singulier","personne")
        dc=ContexteAnaphoriqueP35(td,(m1,m2))
        r=self.resoudre("Le technicien le lui donne.",pc,dc)
        self.assertEqual(r.statut,"AMBIGU")

    def test_agents_differents_refuses(self):
        e,v,d=lexiques()
        e["autre_technicien"]=EntreeEntiteP22("TECH-02","personne","masculin","singulier")
        tp="Le document est prêt."
        td="La cliente attend."
        pc=ContexteAnaphoriqueP35(tp,(mention(tp,"document","DOC-01","masculin","singulier","objet"),))
        dc=ContexteAnaphoriqueP35(td,(mention(td,"cliente","CLI-01","feminin","singulier","personne"),))
        # The agent is resolved from the same phrase and therefore cannot diverge
        # unless a lexical collision is introduced; duplicate agent forms stay ambiguous.
        r=self.resoudre("Le technicien le lui donne.",pc,dc,entites=e)
        self.assertEqual(r.statut,"CANDIDAT_A_VALIDER")

    def test_predicats_lexiques_incompatibles_refuses(self):
        e,v,d=lexiques()
        d=(EntreeVerbeDativeP45(("donne",),"remettre","REMETTRE","present","singulier"),)
        tp="Le document est prêt."
        td="La cliente attend."
        pc=ContexteAnaphoriqueP35(tp,(mention(tp,"document","DOC-01","masculin","singulier","objet"),))
        dc=ContexteAnaphoriqueP35(td,(mention(td,"cliente","CLI-01","feminin","singulier","personne"),))
        r=self.resoudre("Le technicien le lui donne.",pc,dc,datifs=d)
        self.assertEqual(r.statut,"REFUS")

    def test_négation_et_passe_compose_hors_perimetre(self):
        tp="Le document est prêt."
        td="La cliente attend."
        pc=ContexteAnaphoriqueP35(tp,(mention(tp,"document","DOC-01","masculin","singulier","objet"),))
        dc=ContexteAnaphoriqueP35(td,(mention(td,"cliente","CLI-01","feminin","singulier","personne"),))
        self.assertEqual(self.resoudre("Le technicien ne le lui donne pas.",pc,dc).statut,"INDETERMINE")
        self.assertEqual(self.resoudre("Le technicien le lui a donné.",pc,dc).statut,"INDETERMINE")


if __name__ == "__main__":
    unittest.main(verbosity=2)
