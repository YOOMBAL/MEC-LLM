import json
import unittest
from pathlib import Path
from evaluer_banc_d5_p12 import evaluer

PATH = Path(__file__).with_name("banc_contrastif_fr_d5_p12.json")
BANC = json.loads(PATH.read_text(encoding="utf-8"))


class TestsBancD5P12(unittest.TestCase):
    def test_banc_contient_au_moins_20_cas(self):
        self.assertGreaterEqual(len(BANC["cases"]), 20)

    def test_identifiants_uniques(self):
        ids = [x["id"] for x in BANC["cases"]]
        self.assertEqual(len(ids), len(set(ids)))

    def test_attendus_moteur_sont_reproduits(self):
        for cas in BANC["cases"]:
            decision, _, _ = evaluer(cas, BANC["threshold"], BANC["min_shared_tokens"])
            self.assertEqual(decision, cas["expected_engine"], cas["id"])

    def test_banc_contient_un_faux_positif_semantique_connu(self):
        faux_positifs = [
            x for x in BANC["cases"]
            if x["expected_engine"] == "PROPOSER" and x["gold"] == "NON_EQUIVALENT"
        ]
        self.assertGreaterEqual(len(faux_positifs), 1)

    def test_banc_contient_des_synonymies_manquees(self):
        manquees = [
            x for x in BANC["cases"]
            if x["gold"] == "EQUIVALENT" and x["expected_engine"] == "ABSTENTION"
        ]
        self.assertGreaterEqual(len(manquees), 1)

    def test_qualification_non_independante_explicite(self):
        self.assertIn("non indépendant", BANC["qualification"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
