# -*- coding: utf-8 -*-
import copy, unittest
from temoins_placebo import analyser_temoins_placebo, verifier_temoins_placebo, ErreurTemoinsPlacebo, _corpus_placebo

def p83(cid, score):
    return {"schema":"MEC-LLM-D5-P83-1","empreinte_train":("a" if cid=="A" else "b")*64,"concepts":[{"identifiant":cid,"formes":["chat","chien"],"paires_evidence":[{"forme_a":"chat","forme_b":"chien","similarite_jaccard":score,"contextes_communs":["GAUCHE:le"]}]}]}
def hypotheses():
    return [{"hypothese_id":"H-A","rapport_p83":p83("A",.9)},{"hypothese_id":"H-B","rapport_p83":p83("B",.1)}]
def documents():
    return [
      {"document_id":"D1","phrases":["Le chat mange la pomme.","Le chien mange le pain.","Le chat observe le jardin.","Le chien observe la route."]},
      {"document_id":"D2","phrases":["Le chat poursuit le ballon.","Le chien poursuit la balle.","Le chat regarde les oiseaux.","Le chien regarde les voitures."]},
      {"document_id":"D3","phrases":["Le chat cherche une souris.","Le chien cherche un jouet.","Le chat dort dans la maison.","Le chien dort dans le jardin."]},
    ]
class TestTemoinsPlacebo(unittest.TestCase):
    def run_report(self,seed=11):
        return analyser_temoins_placebo(hypotheses(),documents(),nombre_temoins=19,repetitions_permutation_p87=19,graine=seed)
    def test_19_temoins_et_verification(self):
        r=self.run_report(); self.assertEqual(len(r["temoins"]),19); self.assertTrue(verifier_temoins_placebo(r))
    def test_determinisme(self):
        self.assertEqual(self.run_report(12),self.run_report(12))
    def test_multiensemble_tokens_conserve(self):
        source=documents(); placebo=_corpus_placebo(source,123)
        for a,b in zip(source,placebo):
            for x,y in zip(a["phrases"],b["phrases"]): self.assertEqual(sorted(x.split()),sorted(y.split()))
    def test_ordre_modifie(self):
        source=documents(); placebo=_corpus_placebo(source,456)
        self.assertTrue(any(x!=y for a,b in zip(source,placebo) for x,y in zip(a["phrases"],b["phrases"])))
    def test_refuse_moins_de_19(self):
        with self.assertRaises(ErreurTemoinsPlacebo):
            analyser_temoins_placebo(hypotheses(),documents(),nombre_temoins=18,repetitions_permutation_p87=2)
    def test_refuse_phrase_trop_courte(self):
        d=documents(); d[0]["phrases"][0]="Chat."
        with self.assertRaises(ErreurTemoinsPlacebo):
            analyser_temoins_placebo(hypotheses(),d,repetitions_permutation_p87=2)
    def test_integrite(self):
        r=self.run_report(); r=copy.deepcopy(r); r["configuration"]["graine"]=77
        with self.assertRaises(ErreurTemoinsPlacebo): verifier_temoins_placebo(r)
    def test_refuse_decision_automatique(self):
        r=self.run_report(); r["decision_automatique"]="ACCEPTER"
        with self.assertRaises(ErreurTemoinsPlacebo): verifier_temoins_placebo(r)
    def test_refuse_ids_dupliques(self):
        d=documents(); d[1]["document_id"]="D1"
        with self.assertRaises(ErreurTemoinsPlacebo):
            analyser_temoins_placebo(hypotheses(),d,repetitions_permutation_p87=2)
if __name__=="__main__": unittest.main(verbosity=2)
