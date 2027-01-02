# -*- coding: utf-8 -*-
import sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"d5_p82"))
from porte_preparation_val import (
    auditer_preparation, ErreurP114, SCHEMA, CATEGORIES, SYSTEMES_REQUIS
)

def fixture():
    cases=[]
    for category, number in CATEGORIES.items():
        for i in range(number):
            item={"case_id":f"{category}-{i:03d}","category":category,
                  "family_id":f"fam-{category}-{i:03d}","document_id":f"doc-{i%4}"}
            if category=="TRANSFERT_LEXICAL": item["lexical_novelty_verified"]=True
            if category=="TRANSFERT_STRUCTUREL": item["structural_novelty_verified"]=True
            if category=="CONTRE_EXEMPLE_MINIMAL":
                item.update(contrast_pair_id=f"pair-{i:03d}",contrast_pair_verified=True)
            if category=="HORS_DOMAINE_AMBIGU": item["abstention_required"]=True
            cases.append(item)
    docs=[{"document_id":f"doc-{i}","licence":"TEST-LICENCE",
           "droits_verifies":True,"attribution":"Attribution de test",
           "source_url":f"https://example.org/doc/{i}"} for i in range(4)]
    h="a"*64
    manifest={"schema_version":SCHEMA,"study_id":"etude-test",
        "frozen_commit":"b"*40,"cases_sha256":h,"references_sha256":"c"*64,
        "custodian_attestation_sha256":"d"*64,"case_count":240,
        "partition_counts":{"TRAIN":100,"DEV":100,"VAL-AVEUGLE":240},
        "references_stored_separately":True,"references_opened_after_prediction_seal":True,
        "custodian":{"independent":True,"member_of_development_team":False,
                     "communicated_items_before_freeze":False}}
    policy={"usage_declare":"recherche_interne","licences_autorisees":["TEST-LICENCE"]}
    annotation={"independent_annotators":2,"predictions_hidden_from_annotators":True,
        "disagreements_adjudicated":True,"references_frozen_before_scoring":True,
        "annotation_report_sha256":"e"*64}
    isolation={"network_disabled":True,"separate_process":True,"empty_workdir":True,
        "outputs_sealed_before_scoring":True,"timeout_seconds":120,"memory_limit_mb":2048}
    systems={name:{"frozen":True,"sha256":(str(i+1)*64)[:64],"version":"v1"}
             for i,name in enumerate(sorted(SYSTEMES_REQUIS))}
    return manifest,cases,docs,policy,annotation,isolation,systems

class TestsP114(unittest.TestCase):
    def run_gate(self, *args, **kwargs):
        return auditer_preparation(*args, **kwargs)
    def test_complete_fixture_ready_only_for_human_review(self):
        r=self.run_gate(*fixture())
        self.assertEqual(r["statut"],"PRET_POUR_REVUE_HUMAINE_AVANT_VAL")
        self.assertFalse(r["autorise_ouverture_val"])
        self.assertEqual(r["case_count"],240)
    def test_minimum_240_enforced(self):
        m,c,d,p,a,i,s=fixture()
        with self.assertRaises(ErreurP114): self.run_gate(m,c[:-1],d,p,a,i,s)
        m["case_count"]=239; m["partition_counts"]["VAL-AVEUGLE"]=239
        r=self.run_gate(m,c[:-1],d,p,a,i,s)
        self.assertIn("MOINS_DE_240_CAS_VAL",r["blockers"])
    def test_each_stratum_minimum_enforced(self):
        m,c,d,p,a,i,s=fixture()
        c=[x for x in c if not (x["category"]=="TRANSFERT_LEXICAL" and x["case_id"].endswith("059"))]
        m["case_count"]=239; m["partition_counts"]["VAL-AVEUGLE"]=239
        r=self.run_gate(m,c,d,p,a,i,s)
        self.assertIn("EFFECTIF_INSUFFISANT_TRANSFERT_LEXICAL",r["blockers"])
    def test_manifest_count_mismatch(self):
        m,c,d,p,a,i,s=fixture(); m["case_count"]=241
        r=self.run_gate(m,c,d,p,a,i,s)
        self.assertIn("NOMBRE_CAS_MANIFESTE_INCOHERENT",r["blockers"])
    def test_wrong_commit_hash_rejected(self):
        m,c,d,p,a,i,s=fixture(); m["frozen_commit"]="bad"
        self.assertIn("COMMIT_GELE_INVALIDE",self.run_gate(m,c,d,p,a,i,s)["blockers"])
    def test_missing_hash_rejected(self):
        m,c,d,p,a,i,s=fixture(); m["references_sha256"]="xyz"
        self.assertIn("EMPREINTE_REFERENCES_SHA256_INVALIDE",self.run_gate(m,c,d,p,a,i,s)["blockers"])
    def test_custodian_must_be_independent(self):
        m,c,d,p,a,i,s=fixture(); m["custodian"]["independent"]=False
        self.assertIn("DEPOSITAIRE_NON_INDEPENDANT_NON_ATTESTE",self.run_gate(m,c,d,p,a,i,s)["blockers"])
    def test_pre_freeze_contact_rejected(self):
        m,c,d,p,a,i,s=fixture(); m["custodian"]["communicated_items_before_freeze"]=True
        self.assertIn("ABSENCE_DE_FUITE_NON_ATTESTEE",self.run_gate(m,c,d,p,a,i,s)["blockers"])
    def test_catalogue_rejects_surface_or_label(self):
        m,c,d,p,a,i,s=fixture(); c[0]["surface"]="phrase cachée"
        self.assertIn("CATALOGUE_CONTIENT_TEXTE_LABEL_OU_CHAMP_INTERDIT",self.run_gate(m,c,d,p,a,i,s)["blockers"])
    def test_duplicate_case_id(self):
        m,c,d,p,a,i,s=fixture(); c[1]["case_id"]=c[0]["case_id"]
        self.assertIn("CASE_ID_DUPLIQUE",self.run_gate(m,c,d,p,a,i,s)["blockers"])
    def test_train_dev_family_overlap(self):
        m,c,d,p,a,i,s=fixture()
        r=self.run_gate(m,c,d,p,a,i,s,familles_train_dev=[c[0]["family_id"]])
        self.assertIn("FAMILLES_TRAIN_DEV_REUTILISEES_DANS_VAL",r["blockers"])
    def test_lexical_novelty_required(self):
        m,c,d,p,a,i,s=fixture(); c[0]["lexical_novelty_verified"]=False
        self.assertIn("NOUVEAUTE_LEXICALE_NON_ETABLIE",self.run_gate(m,c,d,p,a,i,s)["blockers"])
    def test_structural_novelty_required(self):
        m,c,d,p,a,i,s=fixture()
        x=next(x for x in c if x["category"]=="TRANSFERT_STRUCTUREL")
        x["structural_novelty_verified"]=False
        self.assertIn("NOUVEAUTE_STRUCTURELLE_NON_ETABLIE",self.run_gate(m,c,d,p,a,i,s)["blockers"])
    def test_minimal_pair_required(self):
        m,c,d,p,a,i,s=fixture()
        x=next(x for x in c if x["category"]=="CONTRE_EXEMPLE_MINIMAL")
        x["contrast_pair_verified"]=False
        self.assertIn("PAIRE_CONTRE_EXEMPLE_NON_VERIFIEE",self.run_gate(m,c,d,p,a,i,s)["blockers"])
    def test_ood_requires_abstention(self):
        m,c,d,p,a,i,s=fixture()
        x=next(x for x in c if x["category"]=="HORS_DOMAINE_AMBIGU")
        x["abstention_required"]=False
        self.assertIn("ABSTENTION_REQUISE_NON_ANNOTEE",self.run_gate(m,c,d,p,a,i,s)["blockers"])
    def test_missing_source_document(self):
        m,c,d,p,a,i,s=fixture(); d.pop()
        self.assertIn("DOCUMENT_SOURCE_CAS_INCONNU",self.run_gate(m,c,d,p,a,i,s)["blockers"])
    def test_unapproved_license_blocked(self):
        m,c,d,p,a,i,s=fixture()
        r=self.run_gate(m,c,d,p, a,i,s)
        self.assertNotIn("DOCUMENTS_REFUSES_PAR_POLITIQUE_LICENCE",r["blockers"])
        p["licences_autorisees"]=[]
        self.assertIn("POLITIQUE_LICENCE_NON_VERIFIABLE",self.run_gate(m,c,d,p,a,i,s)["blockers"])
    def test_two_independent_annotators_required(self):
        m,c,d,p,a,i,s=fixture(); a["independent_annotators"]=1
        self.assertIn("MOINS_DE_DEUX_ANNOTATEURS_INDEPENDANTS",self.run_gate(m,c,d,p,a,i,s)["blockers"])
    def test_annotators_must_be_blind(self):
        m,c,d,p,a,i,s=fixture(); a["predictions_hidden_from_annotators"]=False
        self.assertIn("ANNOTATEURS_NON_AVEUGLES_AUX_PREDICTIONS",self.run_gate(m,c,d,p,a,i,s)["blockers"])
    def test_disagreements_must_be_adjudicated(self):
        m,c,d,p,a,i,s=fixture(); a["disagreements_adjudicated"]=False
        self.assertIn("DESACCORDS_NON_ARBITRES",self.run_gate(m,c,d,p,a,i,s)["blockers"])
    def test_network_must_be_disabled(self):
        m,c,d,p,a,i,s=fixture(); i["network_disabled"]=False
        self.assertIn("RESEAU_NON_DESACTIVE",self.run_gate(m,c,d,p,a,i,s)["blockers"])
    def test_sealed_outputs_required(self):
        m,c,d,p,a,i,s=fixture(); i["outputs_sealed_before_scoring"]=False
        self.assertIn("SORTIES_NON_SCELLEES_AVANT_SCORING",self.run_gate(m,c,d,p,a,i,s)["blockers"])
    def test_all_five_systems_required_including_m_and_ablation(self):
        m,c,d,p,a,i,s=fixture(); s.pop("M"); s.pop("A")
        r=self.run_gate(m,c,d,p,a,i,s)
        self.assertTrue(any(x.startswith("SYSTEMES_REQUIS_ABSENTS") for x in r["blockers"]))
    def test_system_hash_required(self):
        m,c,d,p,a,i,s=fixture(); s["M"]["sha256"]="bad"
        self.assertIn("SYSTEME_NON_GELE_OU_SANS_EMPREINTE:M",self.run_gate(m,c,d,p,a,i,s)["blockers"])
    def test_no_reference_opening_before_predictions(self):
        m,c,d,p,a,i,s=fixture(); m["references_opened_after_prediction_seal"]=False
        self.assertIn("ORDRE_PREDICTION_SCORING_NON_ATTESTE",self.run_gate(m,c,d,p,a,i,s)["blockers"])
    def test_empty_catalogue_type_rejected(self):
        m,c,d,p,a,i,s=fixture()
        with self.assertRaises(ErreurP114): self.run_gate(m,None,d,p,a,i,s)
    def test_never_authorizes_opening_val_automatically(self):
        m,c,d,p,a,i,s=fixture()
        r=self.run_gate(m,c,d,p,a,i,s)
        self.assertFalse(r["autorise_ouverture_val"])
        self.assertEqual(r["decision"],"REVUE_HUMAINE_INDEPENDANTE_REQUISE")

if __name__=="__main__": unittest.main()
