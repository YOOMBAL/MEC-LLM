# -*- coding: utf-8 -*-
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
for dossier in ("d5_p15", "d5_p22", "d5_p26", "d5_p34"):
    chemin = str(ROOT / "RECHERCHE_D" / dossier)
    if chemin not in sys.path:
        sys.path.insert(0, chemin)

from banc_temps_grammaticaux_p34 import CAS, QUALIFICATION, executer_banc


class TestsD5P34(unittest.TestCase):
    def test_banc_temporel_entierement_conforme(self):
        rapport = executer_banc()
        self.assertEqual(rapport["nombre_cas"], 22)
        self.assertEqual(rapport["conformes"], 22)
        self.assertEqual(rapport["echecs"], 0)
        self.assertEqual(rapport["conclusion"], "BANC_TEMPOREL_INTERNE_CONFORME")

    def test_quatre_temps_actif_passif_meme_signature(self):
        rapport = executer_banc()
        ids = {"T01", "T02", "T03", "T04"}
        resultats = [r for r in rapport["resultats"] if r["identifiant"] in ids]
        self.assertEqual(len(resultats), 4)
        self.assertTrue(all(r["meme_signature"] is True for r in resultats))

    def test_temps_distincts_ne_sont_pas_confondus(self):
        rapport = executer_banc()
        ids = {"T05", "T06", "T07", "T08", "T22"}
        resultats = [r for r in rapport["resultats"] if r["identifiant"] in ids]
        self.assertEqual(len(resultats), 5)
        self.assertTrue(all(r["obtenu"] == "SIGNATURE_DIFFERENTE" for r in resultats))
        self.assertTrue(all(r["differences"] == ("temps_grammatical",) for r in resultats))

    def test_négation_roles_et_identites_sont_distingués(self):
        rapport = executer_banc()
        ids = {"T09", "T10", "T11", "T12", "T13", "T14", "T15"}
        resultats = [r for r in rapport["resultats"] if r["identifiant"] in ids]
        self.assertEqual(len(resultats), 7)
        self.assertTrue(all(r["obtenu"] == "SIGNATURE_DIFFERENTE" for r in resultats))

    def test_ambiguites_inconnus_et_conflits_ne_produisent_pas_signature(self):
        rapport = executer_banc()
        ids = {"T16", "T17", "T18", "T19", "T20", "T21"}
        resultats = [r for r in rapport["resultats"] if r["identifiant"] in ids]
        self.assertEqual(len(resultats), 6)
        self.assertTrue(all(r["meme_signature"] is None for r in resultats))

    def test_banc_signale_son_statut_interne(self):
        self.assertIn("NON_INDEPENDANT", QUALIFICATION)
        self.assertIn("non indépendant", executer_banc()["limite"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
