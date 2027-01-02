# -*- coding: utf-8 -*-
import sys,tempfile,unittest,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"RECHERCHE_D"/"d5_p71"));sys.path.insert(0,str(ROOT/"RECHERCHE_D"/"d5_p73"))
from charger_corpus_externe import CorpusPartitionne,DocumentSource
from registre_provenance import construire_registre
from verifier_provenance_campagne import ErreurP121,verifier_cas_contre_registre,verifier_fichier_cas
def fixture():
 rows=[("a","Le chat mange. Le chat dort."),("b","Le chien court. Le chien dort."),("c","La femme lit. La femme écrit."),("d","Un homme marche. Un homme parle.")]
 docs=[DocumentSource(document_id=i,titre="Titre "+i,createur="Auteur fixture",source_url="https://example.org/"+i,licence="CC0 fixture",attribution="Fixture synthétique",droits_verifies=True,texte=t) for i,t in rows]
 p=CorpusPartitionne(train=("Le chat mange.","Le chat dort.","Le chien court.","Le chien dort."),test=("La femme lit.","La femme écrit.","Un homme marche.","Un homme parle."),documents_train=("a","b"),documents_test=("c","d"),empreinte_manifeste="a"*64,graine="fixture-seed")
 return construire_registre(docs,p)
class TestsP121(unittest.TestCase):
 def setUp(self): self.reg=fixture();self.cases=[{"case_id":"C1","document_id":"c"},{"case_id":"C2","document_id":"d"}]
 def test_validates_heldout_docs(self):
  r=verifier_cas_contre_registre(self.cases,self.reg);self.assertEqual(r["status"],"VERIFIED");self.assertEqual(r["distinct_document_count"],2);self.assertFalse(r["source_text_read_by_p121"])
 def test_missing_document(self):
  with self.assertRaisesRegex(ErreurP121,"DOCUMENT_ID_ABSENT"):verifier_cas_contre_registre([{"case_id":"C1"}],self.reg)
 def test_unknown_document(self):
  with self.assertRaisesRegex(ErreurP121,"DOCUMENT_ABSENT"):verifier_cas_contre_registre([{"case_id":"C1","document_id":"ghost"}],self.reg)
 def test_train_document_refused(self):
  with self.assertRaisesRegex(ErreurP121,"DOCUMENT_TRAIN_INTERDIT"):verifier_cas_contre_registre([{"case_id":"C1","document_id":"a"}],self.reg)
 def test_tampered_registry_refused(self):
  x=json.loads(json.dumps(self.reg));x["documents"][0]["titre"]="altéré"
  with self.assertRaises(ErreurP121):verifier_cas_contre_registre(self.cases,x)
 def test_file_hash_recorded(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/"r.json";p.write_text(json.dumps(self.reg),encoding="utf-8")
   r,h=verifier_fichier_cas(self.cases,p);self.assertEqual(r["registry_file_sha256"],h);self.assertEqual(len(h),64)
 def test_missing_case_id(self):
  with self.assertRaisesRegex(ErreurP121,"CASE_ID_INVALIDE"):verifier_cas_contre_registre([{"document_id":"c"}],self.reg)
 def test_no_legal_claim(self):
  self.assertFalse(verifier_cas_contre_registre(self.cases,self.reg)["rights_legal_validity_certified"])
if __name__=="__main__":unittest.main(verbosity=2)
