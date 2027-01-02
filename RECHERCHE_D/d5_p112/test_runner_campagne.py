# -*- coding: utf-8 -*-
import json, sys, tempfile, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
for n in ("d5_p109","d5_p110","d5_p111"):
    sys.path.insert(0,str(ROOT/n))
from runner_campagne import ErreurP112, executer_campagne

class TestsP112(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.root=Path(self.tmp.name)
        self.train=self.root/"train.jsonl"
        self.surfaces=self.root/"surfaces.jsonl"
        self.refs=self.root/"references.jsonl"
        self.out=self.root/"out"
        self.train.write_text(
            '{"case_id":"t1","surface":"Le chat dort.","label":"A"}\n'
            '{"case_id":"t2","surface":"Les chiens courent.","label":"B"}\n',encoding="utf-8")
        self.surfaces.write_text(
            '{"case_id":"v1","surface":"Le chat dort."}\n'
            '{"case_id":"v2","surface":"Un oiseau chante."}\n',encoding="utf-8")
        self.refs.write_text(
            '{"case_id":"v1","label":"A"}\n'
            '{"case_id":"v2","label":"B"}\n',encoding="utf-8")
    def tearDown(self): self.tmp.cleanup()
    def run_it(self, **kw):
        args=dict(train_path=self.train,surfaces_path=self.surfaces,
                  references_path=self.refs,output_dir=self.out,partition="VALIDATION")
        args.update(kw)
        return executer_campagne(**args)
    def test_run_writes_reports_and_predictions(self):
        r=self.run_it()
        self.assertTrue((self.out/"rapport_comparatif.json").exists())
        self.assertTrue((self.out/"manifest_experience.json").exists())
        self.assertTrue((self.out/"predictions_B0.jsonl").exists())
        self.assertTrue((self.out/"predictions_B1.jsonl").exists())
        self.assertEqual(set(r["report"]["systems"]),{"B0","B1"})
    def test_statistical_report_is_written(self):
        result = self.run_it()
        path = self.out / "analyse_statistique.json"
        self.assertTrue(path.exists())
        saved = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(saved["schema"], "MEC-LLM-D5-P113-v1")
        self.assertEqual(set(saved["systems"]), {"B0", "B1"})
        self.assertIn("B0_vs_B1", saved["paired_comparisons"])
        self.assertEqual(result["statistical_report"], saved)

    def test_manifest_hashes_both_reports(self):
        import hashlib
        manifest = self.run_it()["manifest"]
        for key, filename in (
            ("rapport_comparatif", "rapport_comparatif.json"),
            ("analyse_statistique", "analyse_statistique.json"),
        ):
            actual = hashlib.sha256((self.out / filename).read_bytes()).hexdigest()
            self.assertEqual(manifest["output_sha256"][key], actual)

    def test_manifest_declares_late_reference_read(self):
        m=self.run_it()["manifest"]
        self.assertLess(m["execution_order"].index("persistance_et_hashage_des_predictions"),
                        m["execution_order"].index("lecture_des_references"))
        self.assertTrue(m["claims"]["references_read_after_prediction_persistence"])
        self.assertFalse(m["claims"]["external_blindness_proven"])
    def test_hashes_are_sha256(self):
        m=self.run_it()["manifest"]
        self.assertEqual(len(m["input_sha256"]["train"]),64)
        self.assertEqual(len(m["prediction_sha256"]["B1"]),64)
    def test_reference_mismatch_keeps_predictions(self):
        self.refs.write_text('{"case_id":"wrong","label":"A"}\n',encoding="utf-8")
        with self.assertRaises(ValueError): self.run_it()
        self.assertTrue((self.out/"predictions_B0.jsonl").exists())
        self.assertTrue((self.out/"predictions_B1.jsonl").exists())
    def test_same_input_file_rejected(self):
        with self.assertRaises(ErreurP112):
            executer_campagne(self.train,self.surfaces,self.surfaces,self.out)
    def test_train_extra_label_field_in_eval_rejected(self):
        self.surfaces.write_text('{"case_id":"v1","surface":"x","label":"A"}\n',encoding="utf-8")
        with self.assertRaises(ErreurP112): self.run_it()
    def test_duplicate_train_id_rejected(self):
        self.train.write_text(
            '{"case_id":"t1","surface":"Le chat dort.","label":"A"}\n'
            '{"case_id":"t1","surface":"Autre.","label":"B"}\n',encoding="utf-8")
        with self.assertRaises(ErreurP112): self.run_it()
    def test_blank_reference_rejected_after_predictions(self):
        self.refs.write_text('{"case_id":"v1","label":"A"}\n{"case_id":"v2","label":""}\n',encoding="utf-8")
        with self.assertRaises(ValueError): self.run_it()
        self.assertTrue((self.out/"predictions_B1.jsonl").exists())
    def test_test_partition(self):
        r=self.run_it(partition="TEST")
        self.assertEqual(r["report"]["partition"],"TEST")
    def test_invalid_partition_rejected(self):
        with self.assertRaises(ErreurP112): self.run_it(partition="TRAIN")
    def test_empty_file_rejected(self):
        self.surfaces.write_text("",encoding="utf-8")
        with self.assertRaises(ErreurP112): self.run_it()
    def test_invalid_jsonl_rejected(self):
        self.train.write_text("{broken}\n",encoding="utf-8")
        with self.assertRaises(ErreurP112): self.run_it()
    def test_prediction_files_contain_no_reference_field(self):
        self.run_it()
        for p in (self.out/"predictions_B0.jsonl",self.out/"predictions_B1.jsonl"):
            rows=[json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()]
            self.assertTrue(all("reference" not in x and "label" not in x for x in rows))
    def test_b2_is_included_when_frozen_model_supplied(self):
        model=self.root/"b2.json"
        model.write_text(json.dumps({"schema":"MEC-LLM-D5-P109-v1","type":"MOTIFS_GELES",
            "patterns":[{"id":"r1","label":"A","conditions":{"first_word":"le"}}]}),encoding="utf-8")
        r=self.run_it(b2_model_path=model)
        self.assertIn("B2",r["report"]["systems"])
        self.assertTrue((self.out/"predictions_B2.jsonl").exists())

if __name__=="__main__": unittest.main()
