# -*- coding: utf-8 -*-
import copy, unittest
from diversite_sources import auditer_diversite_sources, verifier_diversite_sources, ErreurDiversiteSources

def docs():
 return [
  {"document_id":"A","createur":"Auteur 1","source_url":"https://www.alpha.example/a"},
  {"document_id":"B","createur":"Auteur 1","source_url":"https://beta.example/b"},
  {"document_id":"C","createur":"Auteur 2","source_url":"https://gamma.example/c"},
  {"document_id":"D","createur":"Auteur 3","source_url":"https://delta.example/d"},
 ]
class TestDiversiteSources(unittest.TestCase):
 def test_meme_createur_relie_deux_hotes(self):
  r=auditer_diversite_sources(docs())
  self.assertIn(["A","B"],r["groupes_documents"])
 def test_meme_hote_relie_createurs_differents(self):
  d=docs(); d[1]["source_url"]="https://alpha.example/b"; d[1]["createur"]="Auteur B"
  r=auditer_diversite_sources(d)
  self.assertIn(["A","B"],r["groupes_documents"])
 def test_diversite_et_hhi(self):
  r=auditer_diversite_sources(docs())
  self.assertEqual(r["nombre_composantes_dependance_potentielle"],3)
  self.assertAlmostEqual(r["indice_concentration_hhi"],.375)
 def test_metadonnees_manquantes_signalees(self):
  d=docs(); d[0].pop("createur"); d[0].pop("source_url")
  r=auditer_diversite_sources(d)
  self.assertEqual(r["nombre_documents_sans_createur_ni_hote"],1)
  self.assertEqual(r["statut"],"METADONNEES_SOURCE_INCOMPLETES")
 def test_determinisme_et_integrite(self):
  a=auditer_diversite_sources(docs()); b=auditer_diversite_sources(docs())
  self.assertEqual(a,b); self.assertTrue(verifier_diversite_sources(a))
 def test_modification_detectee(self):
  r=auditer_diversite_sources(docs()); r=copy.deepcopy(r); r["nombre_documents"]=99
  with self.assertRaises(ErreurDiversiteSources): verifier_diversite_sources(r)
 def test_refuse_ids_dupliques(self):
  d=docs(); d[1]["document_id"]="A"
  with self.assertRaises(ErreurDiversiteSources): auditer_diversite_sources(d)
 def test_refuse_url_invalide(self):
  d=docs(); d[0]["source_url"]="ftp://invalid.example"
  with self.assertRaises(ErreurDiversiteSources): auditer_diversite_sources(d)
 def test_aucune_certification_automatique(self):
  r=auditer_diversite_sources(docs())
  self.assertFalse(r["independance_reelle_certifiee"])
  self.assertIsNone(r["decision_automatique_exclusion"])
if __name__=="__main__": unittest.main(verbosity=2)
