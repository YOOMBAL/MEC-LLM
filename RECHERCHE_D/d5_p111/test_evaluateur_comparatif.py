# -*- coding: utf-8 -*-
import sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
for name in ("d5_p109", "d5_p110"):
    sys.path.insert(0, str(ROOT / name))
import adaptateurs_baselines as p109
import extracteur_surface_fr as p110
from evaluateur_comparatif import ErreurP111, evaluer_systeme, comparer_systemes

class TestsP111(unittest.TestCase):
    def setUp(self):
        self.train = p110.construire_lot([
            {"case_id":"t1","surface":"Le chat dort."},
            {"case_id":"t2","surface":"Les chiens courent."}])
        self.cases = p110.construire_lot([
            {"case_id":"v1","surface":"Le chat dort."},
            {"case_id":"v2","surface":"Un oiseau chante."},
            {"case_id":"v3","surface":"Les chiens courent."}])
        self.refs = {"v1":"A","v2":"B","v3":"A"}
        examples = p110.construire_exemples_train(self.train, {"t1":"A","t2":"B"})
        self.lex = p109.construire_lexique_train(examples)
    def b0(self): return p109.predire(self.cases, "B0")
    def b1(self): return p109.predire(self.cases, "B1", self.lex)
    def test_metrics_b1(self):
        m=evaluer_systeme(self.cases,self.refs,self.b1(),"VALIDATION",self.train)["metrics"]
        self.assertEqual((m["total"],m["covered"],m["correct"],m["incorrect"],m["abstentions"]),(3,2,1,1,1))
        self.assertAlmostEqual(m["coverage"],2/3)
        self.assertAlmostEqual(m["accuracy_covered"],1/2)
        self.assertAlmostEqual(m["accuracy_all"],1/3)
    def test_b0_abstains(self):
        m=evaluer_systeme(self.cases,self.refs,self.b0(),"TEST")["metrics"]
        self.assertEqual(m["abstentions"],3); self.assertEqual(m["coverage"],0)
    def test_novelty(self):
        n=evaluer_systeme(self.cases,self.refs,self.b1(),"TEST",self.train)["novelty_exact_lexical_key"]
        self.assertEqual(n["total_novel"],1); self.assertEqual(n["covered_novel"],0)
    def test_compare(self):
        r=comparer_systemes(self.cases,self.refs,{"B0":self.b0(),"B1":self.b1()},"TEST",self.train)
        self.assertEqual(set(r["systems"]),{"B0","B1"})
    def test_train_forbidden(self):
        with self.assertRaises(ErreurP111): evaluer_systeme(self.cases,self.refs,self.b0(),"TRAIN")
    def test_partition_case_sensitive(self):
        with self.assertRaises(ErreurP111): evaluer_systeme(self.cases,self.refs,self.b0(),"test")
    def test_missing_reference(self):
        with self.assertRaises(ErreurP111): evaluer_systeme(self.cases,{"v1":"A"},self.b0(),"TEST")
    def test_extra_reference(self):
        with self.assertRaises(ErreurP111): evaluer_systeme(self.cases,dict(self.refs,x="A"),self.b0(),"TEST")
    def test_missing_prediction(self):
        with self.assertRaises(ErreurP111): evaluer_systeme(self.cases,self.refs,self.b0()[:2],"TEST")
    def test_duplicate_prediction(self):
        p=self.b0()
        with self.assertRaises(ErreurP111): evaluer_systeme(self.cases,self.refs,p+[p[0]],"TEST")
    def test_extra_prediction_field(self):
        p=self.b0(); p[0]["reference"]="A"
        with self.assertRaises(ErreurP111): evaluer_systeme(self.cases,self.refs,p,"TEST")
    def test_bad_abstention(self):
        p=self.b0(); p[0]["prediction"]="A"
        with self.assertRaises(ErreurP111): evaluer_systeme(self.cases,self.refs,p,"TEST")
    def test_blank_reference_label(self):
        with self.assertRaises(ErreurP111):
            evaluer_systeme(self.cases,{"v1":"A","v2":"","v3":"A"},self.b0(),"TEST")
    def test_leakage_field_in_case(self):
        c=[dict(x) for x in self.cases]; c[0]=dict(c[0],reference="A")
        with self.assertRaises(ErreurP111): evaluer_systeme(c,self.refs,self.b0(),"TEST")
    def test_confusion_counts_covered_only(self):
        r=evaluer_systeme(self.cases,self.refs,self.b1(),"TEST")
        self.assertEqual(sum(sum(row.values()) for row in r["confusion_matrix"].values()),2)
    def test_per_label(self):
        r=evaluer_systeme(self.cases,self.refs,self.b0(),"TEST")
        self.assertEqual(r["per_label"]["A"]["total"],2)
    def test_wrong_prediction_id(self):
        p=self.b0(); p[0]["case_id"]="other"
        with self.assertRaises(ErreurP111): evaluer_systeme(self.cases,self.refs,p,"TEST")
    def test_duplicate_case_id(self):
        with self.assertRaises(ErreurP111):
            evaluer_systeme(self.cases+[self.cases[0]],self.refs,self.b0(),"TEST")
    def test_empty_predictions(self):
        with self.assertRaises(ErreurP111): evaluer_systeme(self.cases,self.refs,[],"TEST")
    def test_error_detail(self):
        r=evaluer_systeme(self.cases,self.refs,self.b1(),"TEST")
        self.assertTrue(any(x["status"]=="ERROR" for x in r["errors_and_abstentions"]))
    def test_abstentions_not_correct(self):
        m=evaluer_systeme(self.cases,self.refs,self.b0(),"TEST")["metrics"]
        self.assertEqual((m["correct"],m["incorrect"],m["abstentions"]),(0,0,3))
    def test_b2_compatible(self):
        model={"schema":p109.SCHEMA,"type":"MOTIFS_GELES",
               "patterns":[{"id":"r1","label":"A","conditions":{"first_word":"le"}}]}
        pred=p109.predire(self.cases,"B2",model)
        self.assertEqual(evaluer_systeme(self.cases,self.refs,pred,"TEST")["metrics"]["total"],3)
    def test_no_mutation(self):
        import copy
        c=copy.deepcopy(self.cases); refs=dict(self.refs); p=self.b0(); old=copy.deepcopy(p)
        evaluer_systeme(c,refs,p,"TEST",self.train)
        self.assertEqual(c,self.cases); self.assertEqual(refs,self.refs); self.assertEqual(p,old)
    def test_empty_comparison(self):
        with self.assertRaises(ErreurP111): comparer_systemes(self.cases,self.refs,{},"TEST")

if __name__=="__main__": unittest.main()
