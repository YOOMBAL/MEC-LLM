# -*- coding: utf-8 -*-
import copy, unittest
from evaluer_generalisation import evaluer_generalisation, verifier_rapport_generalisation, ErreurEvaluationGeneralisation

def manifest():
 return [
  {"case_id":"c1","attendu":"A","stratum":"GENERALISATION_COMPOSITIONNELLE","source_id":"s1","construction_id":"nouvelle_1"},
  {"case_id":"c2","attendu":"B","stratum":"GENERALISATION_COMPOSITIONNELLE","source_id":"s1","construction_id":"nouvelle_2"},
  {"case_id":"c3","attendu":"A","stratum":"GENERALISATION_LEXICALE","source_id":"s2","construction_id":"lexicale_1"},
  {"case_id":"c4","attendu":"B","stratum":"TRANSFERT_CONSTRUCTION","source_id":"s3","construction_id":"construction_3"},
  {"case_id":"c5","attendu":"A","stratum":"CONTROLE_DISTRIBUTION","source_id":"s4","construction_id":"controle_1"},
 ]
def preds():
 return [
  {"case_id":"c1","prediction":"A","abstention":False,"motif_abstention":None},
  {"case_id":"c2","prediction":None,"abstention":True,"motif_abstention":"incertitude"},
  {"case_id":"c3","prediction":"B","abstention":False,"motif_abstention":None},
  {"case_id":"c4","prediction":"B","abstention":False,"motif_abstention":None},
  {"case_id":"c5","prediction":"A","abstention":False,"motif_abstention":None},
 ]
FP="a"*64
class TestGeneralisation(unittest.TestCase):
 def evaluer(self,m=None,p=None,**kw):
  return evaluer_generalisation(manifest() if m is None else m,preds() if p is None else p,
   empreinte_paquet_val_attendue=FP,empreinte_paquet_val_fournie=FP,**kw)
 def test_mesures_globales(self):
  r=self.evaluer(baseline_majoritaire_train="A")
  self.assertEqual(r["mesures"]["global"]["cas"],5)
  self.assertEqual(r["mesures"]["global"]["reponses"],4)
  self.assertEqual(r["mesures"]["global"]["exactitude_tous_cas"],.6)
  self.assertEqual(r["mesures"]["global"]["couverture"],.8)
  self.assertEqual(r["mesures"]["global"]["exactitude_sur_reponses"],.75)
  self.assertTrue(verifier_rapport_generalisation(r))
 def test_ventilations_par_strate_source_construction(self):
  r=self.evaluer()
  self.assertEqual(len(r["mesures"]["par_stratum"]),4)
  self.assertEqual(len(r["mesures"]["par_source"]),4)
  self.assertEqual(len(r["mesures"]["par_construction"]),5)
 def test_refuse_empreinte_incoherente(self):
  with self.assertRaises(ErreurEvaluationGeneralisation):
   evaluer_generalisation(manifest(),preds(),empreinte_paquet_val_attendue=FP,empreinte_paquet_val_fournie="b"*64)
 def test_refuse_prediction_manquante(self):
  with self.assertRaises(ErreurEvaluationGeneralisation): self.evaluer(p=preds()[:-1])
 def test_refuse_prediction_dupliquee(self):
  p=preds(); p.append(p[0])
  with self.assertRaises(ErreurEvaluationGeneralisation): self.evaluer(p=p)
 def test_refuse_champs_supplementaires_et_fuite_attendu(self):
  p=preds(); p[0]["attendu"]="A"
  with self.assertRaises(ErreurEvaluationGeneralisation): self.evaluer(p=p)
 def test_refuse_abstention_avec_prediction(self):
  p=preds(); p[0]["abstention"]=True
  with self.assertRaises(ErreurEvaluationGeneralisation): self.evaluer(p=p)
 def test_refuse_strate_inconnue(self):
  m=manifest(); m[0]["stratum"]="FACILE"
  with self.assertRaises(ErreurEvaluationGeneralisation): self.evaluer(m=m)
 def test_refuse_source_absente(self):
  m=manifest(); m[0].pop("source_id")
  with self.assertRaises(ErreurEvaluationGeneralisation): self.evaluer(m=m)
 def test_integrite_rapport(self):
  r=self.evaluer(); r=copy.deepcopy(r); r["nombre_cas"]=100
  with self.assertRaises(ErreurEvaluationGeneralisation): verifier_rapport_generalisation(r)
 def test_refuse_baseline_vide(self):
  with self.assertRaises(ErreurEvaluationGeneralisation): self.evaluer(baseline_majoritaire_train="")
if __name__=="__main__": unittest.main(verbosity=2)
