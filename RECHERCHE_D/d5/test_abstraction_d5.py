import unittest
from abstraction_d5 import *
def mk(**kw):
 d=dict(identifiant="R-1",variables=(Variable("x","installation"),Variable("y","fluide")),
 premisses=(Atome("CONTIENT",("x","y")),),conclusion=Atome("PEUT_CIRCULER",("y","x")),
 preconditions=("vanne_ouverte",),exceptions=("fuite",),domaines_valides=("irrigation","hydraulique"),
 provenance=("source-A",),confiance_declarative=.8);d.update(kw);return RegleAbstraite(**d)
def fact(statut="hypothese",pred="CONTIENT",typ="installation"):
 return FaitStructure(Atome(pred,("cuve_1","eau")),{"cuve_1":typ,"eau":"fluide"},"doc-1",statut,"irrigation")
class TestsD5(unittest.TestCase):
 def test_candidate_is_hypothesis(self):
  r=proposer_transfert(mk(),[fact("validee")],"irrigation",["vanne_ouverte"])
  self.assertEqual(r.statut,"CANDIDAT_A_VERIFIER");self.assertEqual(r.statut_epistemique,"hypothese");self.assertLessEqual(r.confiance_max,.4)
 def test_hypothesis_premise_flagged(self):
  r=proposer_transfert(mk(),[fact()],"irrigation",["vanne_ouverte"]);self.assertIn("au_moins_une_premisse_non_validee",r.raisons)
 def test_domain_refused(self):
  r=proposer_transfert(mk(),[fact()],"pisciculture",["vanne_ouverte"]);self.assertIn("domaine_hors_validite",r.raisons)
 def test_precondition_refused(self):
  r=proposer_transfert(mk(),[fact()],"irrigation");self.assertTrue(any(x.startswith("preconditions_manquantes") for x in r.raisons))
 def test_exception_refused(self):
  r=proposer_transfert(mk(),[fact()],"irrigation",["vanne_ouverte"],["fuite"]);self.assertTrue(any(x.startswith("exception_active") for x in r.raisons))
 def test_type_mismatch_refused(self):
  r=proposer_transfert(mk(),[fact("validee",typ="animal")],"irrigation",["vanne_ouverte"]);self.assertEqual(r.statut,"REFUS")
 def test_lexical_near_match_not_enough(self):
  r=proposer_transfert(mk(),[fact("validee",pred="ABRITE")],"irrigation",["vanne_ouverte"]);self.assertEqual(r.statut,"REFUS")
 def test_missing_premise_refused(self):
  rule=mk(premisses=(Atome("CONTIENT",("x","y")),Atome("ALIMENTE",("x","y"))))
  r=proposer_transfert(rule,[fact("validee")],"irrigation",["vanne_ouverte"]);self.assertEqual(r.statut,"REFUS")
 def test_inconsistent_variable_binding_refused(self):
  rule=mk(premisses=(Atome("CONTIENT",("x","y")),Atome("ALIMENTE",("x","y"))))
  f2=FaitStructure(Atome("ALIMENTE",("cuve_2","eau")),{"cuve_2":"installation","eau":"fluide"},"doc2","validee","irrigation")
  r=proposer_transfert(rule,[fact("validee"),f2],"irrigation",["vanne_ouverte"]);self.assertEqual(r.statut,"REFUS")
 def test_provenance_required(self):
  with self.assertRaises(ErreurAbstraction): mk(provenance=())
if __name__=="__main__": unittest.main(verbosity=2)
