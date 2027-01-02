# -*- coding: utf-8 -*-
import sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
for n in ("d5_p109","d5_p110","d5_p111"):
    sys.path.insert(0,str(ROOT/n))
import adaptateurs_baselines as p109
import extracteur_surface_fr as p110
from analyseur_incertitude import ErreurP113, intervalle_wilson, analyser_incertitude, _mcnemar_exact

class TestsP113(unittest.TestCase):
    def setUp(self):
        self.train=p110.construire_lot([{"case_id":"t1","surface":"Le chat dort."}])
        self.cases=p110.construire_lot([
            {"case_id":"v1","surface":"Le chat dort."},
            {"case_id":"v2","surface":"Un oiseau chante."},
            {"case_id":"v3","surface":"Le chat dort !"}])
        self.refs={"v1":"A","v2":"B","v3":"A"}
        self.lex=p109.construire_lexique_train(
            p110.construire_exemples_train(self.train,{"t1":"A"}))
        self.b0=p109.predire(self.cases,"B0")
        self.b1=p109.predire(self.cases,"B1",self.lex)
    def test_wilson_zero(self):
        self.assertEqual(intervalle_wilson(0,0)["n"],0)
    def test_wilson_all_successes(self):
        r=intervalle_wilson(10,10)
        self.assertLess(r["lower"],1); self.assertEqual(r["upper"],1)
    def test_wilson_all_failures(self):
        r=intervalle_wilson(0,10)
        self.assertEqual(r["lower"],0); self.assertGreater(r["upper"],0)
    def test_wilson_invalid_counts(self):
        with self.assertRaises(ErreurP113): intervalle_wilson(3,2)
    def test_wilson_invalid_negative(self):
        with self.assertRaises(ErreurP113): intervalle_wilson(-1,3)
    def test_mcnemar_no_discordance(self):
        self.assertEqual(_mcnemar_exact(0,0),1)
    def test_mcnemar_one_sided_discordance(self):
        self.assertEqual(_mcnemar_exact(5,0),0.0625)
    def test_mcnemar_symmetric(self):
        self.assertEqual(_mcnemar_exact(2,2),1)
    def test_reports_intervals(self):
        r=analyser_incertitude(self.cases,self.refs,{"B0":self.b0,"B1":self.b1},
                               "VALIDATION",self.train)
        self.assertIn("coverage",r["systems"]["B1"]["intervals_95_wilson"])
        self.assertEqual(r["systems"]["B1"]["intervals_95_wilson"]["accuracy_all"]["n"],3)
    def test_pairwise_counts(self):
        r=analyser_incertitude(self.cases,self.refs,{"B0":self.b0,"B1":self.b1},"TEST")
        c=r["paired_comparisons"]["B0_vs_B1"]
        self.assertEqual(c["left_correct_right_not"]+c["right_correct_left_not"],1)
    def test_abstention_is_incorrect_for_pairing(self):
        r=analyser_incertitude(self.cases,self.refs,{"B0":self.b0,"B1":self.b1},"TEST")
        c=r["paired_comparisons"]["B0_vs_B1"]
        self.assertEqual(c["left_correct_right_not"],0)
    def test_invalid_partition_rejected(self):
        with self.assertRaises(ErreurP113):
            analyser_incertitude(self.cases,self.refs,{"B0":self.b0},"TRAIN")
    def test_same_case_set_required(self):
        with self.assertRaises(ErreurP113):
            analyser_incertitude(self.cases,self.refs,{"B0":self.b0[:-1]},"TEST")
    def test_empty_systems_rejected(self):
        with self.assertRaises(ErreurP113):
            analyser_incertitude(self.cases,self.refs,{},"TEST")
if __name__=="__main__": unittest.main()
