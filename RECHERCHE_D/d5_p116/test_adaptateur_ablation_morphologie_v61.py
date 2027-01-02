# -*- coding: utf-8 -*-
import copy
import io
import json
import sys
import unittest
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "V61_EXPERIMENTAL" / "modules"))
sys.path.insert(0, str(ROOT / "RECHERCHE_D" / "d5_p115"))

from adaptateur_mec_v61 import predire_cas as predire_m
from adaptateur_ablation_morphologie_v61 import (
    ErreurP116, retirer_annotations_morphologiques,
    predire_cas_ablation, traiter_flux, SCHEMA_ABLATION,
)
from mec_m13_perception_v61 import PerceptionLinguistique


class TestsP116(unittest.TestCase):
    def test_ablation_declenchee_sur_verbe_conjugue(self):
        resultat = PerceptionLinguistique().analyser(
            "Mamadou dort.", identifiant="TEST-P116"
        )
        ablate, details = retirer_annotations_morphologiques(resultat)
        self.assertGreater(details["removed_token_count"], 0)
        self.assertEqual(details["schema"], SCHEMA_ABLATION)
        self.assertNotEqual(resultat, ablate)

    def test_ablation_ne_modifie_pas_le_resultat_m13_source(self):
        resultat = PerceptionLinguistique().analyser(
            "Mamadou dort.", identifiant="TEST-P116"
        )
        avant = copy.deepcopy(resultat)
        retirer_annotations_morphologiques(resultat)
        self.assertEqual(resultat, avant)

    def test_ablation_supprime_annotations_de_chaque_token_verbal(self):
        resultat = PerceptionLinguistique().analyser(
            "Mamadou dort.", identifiant="TEST-P116"
        )
        ablate, details = retirer_annotations_morphologiques(resultat)
        self.assertGreater(details["removed_token_count"], 0)
        for phrase in ablate["phrases"]:
            self.assertEqual(phrase["formes_verbales_conjuguees"], [])
            for token in phrase["tokens"]:
                if token.get("forme") == "dort":
                    self.assertNotIn("forme_verbale", token)
                    self.assertNotIn("forme_verbale_ambigue", token)

    def test_moteur_complet_identifie_verbe_dormir(self):
        cas = {"case_id": "C-M", "input": "Mamadou dort."}
        resultat = predire_m(cas)
        self.assertFalse(resultat["abstain"])
        self.assertTrue(any(
            ev["verbe"] == "dormir"
            for ev in resultat["prediction"]["evenements"]
        ))

    def test_ablation_retire_le_signal_morphologique_de_dormir(self):
        cas = {"case_id": "C-A", "input": "Mamadou dort."}
        resultat = predire_cas_ablation(cas)
        self.assertFalse(resultat["abstain"])
        self.assertGreater(
            resultat["diagnostics"]["ablation"]["removed_token_count"], 0
        )
        self.assertFalse(any(
            ev["verbe"] == "dormir"
            for ev in resultat["prediction"]["evenements"]
        ))

    def test_contrat_p56(self):
        resultat = predire_cas_ablation({
            "case_id": "C-A", "partition": "DEV", "input": "Mamadou dort."
        })
        for champ in ("case_id", "prediction", "abstain", "rule_ids", "evidence_ids"):
            self.assertIn(champ, resultat)
        self.assertEqual(resultat["diagnostics"]["system_id"], "A")

    def test_pas_de_regles_inventees(self):
        resultat = predire_cas_ablation({
            "case_id": "C-A", "input": "Mamadou dort."
        })
        self.assertEqual(resultat["rule_ids"], [])

    def test_pas_de_reference_en_entree(self):
        with self.assertRaises(ValueError):
            predire_cas_ablation({
                "case_id": "C-A", "input": "Mamadou dort.",
                "expected": {"prediction": None, "abstain": True},
            })

    def test_entree_non_textuelle_refusee(self):
        with self.assertRaises(ValueError):
            predire_cas_ablation({"case_id": "C-A", "input": {"text": "dort"}})

    def test_script_autonome_depuis_repertoire_neutre(self):
        script = Path(__file__).with_name("adaptateur_ablation_morphologie_v61.py")
        payload = json.dumps(
            {"case_id": "C-STANDALONE", "input": "Mamadou dort."},
            ensure_ascii=False,
        ) + "\\n"
        with tempfile.TemporaryDirectory() as workdir:
            process = subprocess.run(
                [sys.executable, str(script)],
                input=payload,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                cwd=workdir,
                timeout=30,
                check=False,
            )
        self.assertEqual(process.returncode, 0, process.stderr)
        prediction = json.loads(process.stdout.strip().splitlines()[0])
        self.assertEqual(prediction["case_id"], "C-STANDALONE")
        self.assertEqual(prediction["diagnostics"]["system_id"], "A")

    def test_flux_jsonl(self):
        entree = io.StringIO(
            '{"case_id":"C1","input":"Mamadou dort."}\n'
            '{"case_id":"C2","input":"Fatou mange."}\n'
        )
        sortie = io.StringIO()
        nombre = traiter_flux(entree, sortie)
        rows = [json.loads(x) for x in sortie.getvalue().splitlines()]
        self.assertEqual(nombre, 2)
        self.assertEqual({x["case_id"] for x in rows}, {"C1", "C2"})

    def test_flux_case_id_duplique_refuse(self):
        entree = io.StringIO(
            '{"case_id":"C1","input":"Mamadou dort."}\n'
            '{"case_id":"C1","input":"Fatou mange."}\n'
        )
        with self.assertRaises(ErreurP116):
            traiter_flux(entree, io.StringIO())

    def test_flux_json_invalide_refuse(self):
        with self.assertRaises(ErreurP116):
            traiter_flux(io.StringIO("{no-json}\n"), io.StringIO())

    def test_flux_ligne_vide_refuse(self):
        with self.assertRaises(ErreurP116):
            traiter_flux(io.StringIO("\n"), io.StringIO())

    def test_trace_source_preservee(self):
        m = predire_m({"case_id": "C1", "input": "Mamadou dort."})
        a = predire_cas_ablation({"case_id": "C1", "input": "Mamadou dort."})
        self.assertEqual(m["evidence_ids"], a["evidence_ids"])

if __name__ == "__main__":
    unittest.main()
