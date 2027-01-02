# -*- coding: utf-8 -*-
import copy
import unittest
from appliquer_resultats import (
    appliquer_resultats, verifier_historique_p107, ErreurP107
)

def hypothesis():
    return {"id":"H1","proposition":"Si le sujet est pluriel, le verbe porte la marque du pluriel."}

def plan(partition="VALIDATION"):
    return {"id":"EXP-1","partition":partition,"hypotheses_cibles":["H1"]}

def obs(oid="O2", partition="VALIDATION", consequence=True, ref="DOC-2"):
    return {"id":oid,"candidat_id":"H1","partition":partition,"forme":"Les élèves arrivent.",
            "antecedent_present":True,"consequent_present":consequence,
            "groupe_source":"GROUPE-2","reference_preuve":ref,"experience_id":"EXP-1"}

class TestP107(unittest.TestCase):
    def test_validation_ajoute_observation_et_rediagnostique(self):
        r=appliquer_resultats(plan(),hypothesis(),[],[obs()])
        self.assertEqual(r["mode"],"MISE_A_JOUR_VALIDATION")
        self.assertEqual(r["nombre_observations_ajoutees"],1)
        self.assertEqual(r["diagnostic"]["diagnostics_separes"]["VALIDATION"]["diagnostic"],"FAIBLEMENT_ETAYEE")

    def test_validation_conserve_les_anciennes_observations(self):
        old={"id":"O1","candidat_id":"H1","partition":"VALIDATION","forme":"Le garçon arrive.",
             "antecedent_present":True,"consequent_present":True,"groupe_source":"G1",
             "reference_preuve":"DOC-1"}
        r=appliquer_resultats(plan(),hypothesis(),[old],[obs()])
        self.assertEqual(len(r["observations_conservees"]),2)

    def test_test_isole_sans_modifier_dossier(self):
        before=[]
        r=appliquer_resultats(plan("TEST"),hypothesis(),before,[obs(partition="TEST")])
        self.assertEqual(r["mode"],"EVALUATION_TEST_ISOLEE")
        self.assertEqual(r["observations_conservees"],[])
        self.assertFalse(r["resultats_test_integrables_au_dossier"])
        self.assertFalse(r["resultats_test_utilises_pour_induction"])

    def test_test_ne_modifie_pas_historique(self):
        hist=[{"trace":"existante"}]
        r=appliquer_resultats(plan("TEST"),hypothesis(),[],[obs(partition="TEST")],hist)
        self.assertEqual(r["historique_conserve"],hist)

    def test_hypothese_non_ciblee_refusee(self):
        p=plan(); p["hypotheses_cibles"]=["H2"]
        with self.assertRaises(ErreurP107):
            appliquer_resultats(p,hypothesis(),[],[obs()])

    def test_partition_incoherente_refusee(self):
        with self.assertRaises(ErreurP107):
            appliquer_resultats(plan(),hypothesis(),[],[obs(partition="TEST")])

    def test_experience_non_rattachee_refusee(self):
        o=obs(); o["experience_id"]="EXP-OTHER"
        with self.assertRaises(ErreurP107):
            appliquer_resultats(plan(),hypothesis(),[],[o])

    def test_mauvaise_hypothese_dans_resultat_refusee(self):
        o=obs(); o["candidat_id"]="H2"
        with self.assertRaises(ErreurP107):
            appliquer_resultats(plan(),hypothesis(),[],[o])

    def test_reference_deja_utilisee_refusee(self):
        old=obs("O1",ref="DOC-2")
        with self.assertRaises(ErreurP107):
            appliquer_resultats(plan(),hypothesis(),[old],[obs()])

    def test_identifiant_observation_deja_utilise_refuse(self):
        old=obs("O2",ref="DOC-OLD")
        with self.assertRaises(ErreurP107):
            appliquer_resultats(plan(),hypothesis(),[old],[obs()])

    def test_doublon_dans_nouveaux_resultats_refuse(self):
        with self.assertRaises(ErreurP107):
            appliquer_resultats(plan(),hypothesis(),[],[obs(),obs("O3")])

    def test_historique_append_only_verifiable(self):
        r=appliquer_resultats(plan(),hypothesis(),[],[obs()])
        self.assertTrue(verifier_historique_p107(r["historique"])["valide"])

    def test_historique_altere_detecte(self):
        r=appliquer_resultats(plan(),hypothesis(),[],[obs()])
        h=copy.deepcopy(r["historique"])
        h[0]["references_ajoutees"]=["FAUSSE"]
        with self.assertRaises(ErreurP107):
            verifier_historique_p107(h)

    def test_entrees_non_modifiees(self):
        p,h,old,new=plan(),hypothesis(),[],[obs()]
        avant=copy.deepcopy((p,h,old,new))
        appliquer_resultats(p,h,old,new)
        self.assertEqual((p,h,old,new),avant)

    def test_pas_de_promotion_automatique(self):
        r=appliquer_resultats(plan(),hypothesis(),[],[obs()])
        self.assertFalse(r["promotion_automatique"])
        self.assertIsNone(r["decision_automatique"])

    def test_diagnostic_test_non_confondu_avec_validation(self):
        r=appliquer_resultats(plan("TEST"),hypothesis(),[],[obs(partition="TEST",consequence=False)])
        self.assertIn("diagnostic_evaluation",r)
        self.assertNotIn("diagnostic",r)

if __name__=="__main__":
    unittest.main()
