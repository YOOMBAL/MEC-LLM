# -*- coding: utf-8 -*-
import io
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "V61_EXPERIMENTAL" / "modules"))

from adaptateur_mec_v61 import (
    ErreurP115, predire_cas, predire_lot, traiter_flux,
    SCHEMA_ADAPTATEUR, SCHEMA_REP, VERSION_REP,
)


class TestsP115(unittest.TestCase):
    def setUp(self):
        self.cas = {
            "case_id": "C-P115-01",
            "partition": "DEV",
            "input": "Fatou a lavé les habits.",
        }

    def test_contrat_d5_p56(self):
        resultat = predire_cas(self.cas)
        self.assertEqual(
            set(("case_id", "prediction", "abstain", "rule_ids", "evidence_ids"))
            - set(resultat), set()
        )
        self.assertEqual(resultat["case_id"], self.cas["case_id"])
        self.assertIsInstance(resultat["abstain"], bool)
        self.assertIsInstance(resultat["rule_ids"], list)
        self.assertIsInstance(resultat["evidence_ids"], list)

    def test_moteur_est_m13_m14_v61(self):
        resultat = predire_cas(self.cas)
        diag = resultat["diagnostics"]
        self.assertEqual(diag["adapter_schema"], SCHEMA_ADAPTATEUR)
        self.assertEqual(diag["moteur"], "V61_M13_PERCEPTION_PLUS_M14_SEMANTIQUE")
        self.assertEqual(diag["rep_schema"], SCHEMA_REP)
        self.assertEqual(diag["rep_version"], VERSION_REP)
        self.assertEqual(diag["scope"], "M13_M14_MONO_PHRASE; M15_NON_INTEGRE")

    def test_rep_structuree_et_validee(self):
        resultat = predire_cas(self.cas)
        self.assertFalse(resultat["abstain"])
        rep = resultat["prediction"]
        self.assertIsInstance(rep, dict)
        self.assertEqual(rep["metadonnees"]["version_schema"], "1.0.0")
        self.assertEqual(rep["metadonnees"]["statut_validation"], "valide_structure")
        self.assertTrue(any(e["verbe"] == "laver" for e in rep["evenements"]))
        self.assertTrue(all(v["ok"] for v in resultat["diagnostics"]["rep_validation"]))

    def test_empreinte_source_sha256(self):
        resultat = predire_cas(self.cas)
        preuve = resultat["evidence_ids"][0]
        self.assertTrue(preuve.startswith("SURFACE_SHA256:"))
        self.assertEqual(len(preuve.split(":", 1)[1]), 64)

    def test_aucune_regle_activee_inventee(self):
        resultat = predire_cas(self.cas)
        self.assertEqual(resultat["rule_ids"], [])
        self.assertEqual(
            resultat["diagnostics"]["rule_traceability"],
            "NON_DISPONIBLE_AU_NIVEAU_REGLE_PAR_ASSERTION",
        )

    def test_absence_de_reference_dans_la_sortie(self):
        resultat = predire_cas(self.cas)
        self.assertNotIn("expected", resultat)
        self.assertNotIn("reference", resultat)
        self.assertNotIn("label", resultat)

    def test_reference_interdite_en_entree(self):
        cas = dict(self.cas, expected={"prediction": "volée", "abstain": False})
        with self.assertRaises(ErreurP115):
            predire_cas(cas)

    def test_label_interdit_en_entree(self):
        cas = dict(self.cas, label="A")
        with self.assertRaises(ErreurP115):
            predire_cas(cas)

    def test_champ_inconnu_refuse(self):
        cas = dict(self.cas, gold="A")
        with self.assertRaises(ErreurP115):
            predire_cas(cas)

    def test_case_id_requis(self):
        with self.assertRaises(ErreurP115):
            predire_cas({"input": "Le chat dort."})

    def test_input_non_textuel_refuse(self):
        with self.assertRaises(ErreurP115):
            predire_cas({"case_id": "C1", "input": {"surface": "Le chat dort."}})

    def test_input_vide_refuse(self):
        with self.assertRaises(ErreurP115):
            predire_cas({"case_id": "C1", "input": " "})

    def test_plusieurs_phrases_preservees_comme_reps_separees(self):
        cas = {"case_id": "C-MULTI", "input": "Fatou lave les habits. Ali dort."}
        resultat = predire_cas(cas)
        self.assertFalse(resultat["abstain"])
        self.assertIsInstance(resultat["prediction"], list)
        self.assertEqual(len(resultat["prediction"]), 2)
        self.assertEqual(len(resultat["diagnostics"]["rep_validation"]), 2)

    def test_lot_refuse_case_id_duplique(self):
        with self.assertRaises(ErreurP115):
            predire_lot([self.cas, self.cas])

    def test_flux_jsonl(self):
        entree = io.StringIO(
            json.dumps(self.cas, ensure_ascii=False) + "\n"
            + json.dumps({"case_id": "C2", "input": "Le chien dort."},
                         ensure_ascii=False) + "\n"
        )
        sortie = io.StringIO()
        nombre = traiter_flux(entree, sortie)
        lignes = [json.loads(x) for x in sortie.getvalue().splitlines()]
        self.assertEqual(nombre, 2)
        self.assertEqual(len(lignes), 2)
        self.assertEqual({x["case_id"] for x in lignes}, {"C-P115-01", "C2"})

    def test_flux_refuse_ligne_vide(self):
        with self.assertRaises(ErreurP115):
            traiter_flux(io.StringIO("\n"), io.StringIO())

    def test_flux_refuse_json_invalide(self):
        with self.assertRaises(ErreurP115):
            traiter_flux(io.StringIO("{cassé}\n"), io.StringIO())

    def test_abstention_sur_entree_sans_phrase(self):
        # La surface vide est invalide : le moteur ne doit pas inventer de REP.
        with self.assertRaises(ErreurP115):
            predire_cas({"case_id": "C-VIDE", "input": ""})

    def test_diagnostics_exposent_les_formes_inconnues(self):
        resultat = predire_cas({
            "case_id": "C-INCONNU",
            "input": "Xylophorax zentique.",
        })
        self.assertIsInstance(resultat["diagnostics"]["m13_unknown_forms"], list)

    def test_ids_source_deterministes(self):
        a = predire_cas(self.cas)
        b = predire_cas(self.cas)
        self.assertEqual(a["evidence_ids"], b["evidence_ids"])

if __name__ == "__main__":
    unittest.main()
