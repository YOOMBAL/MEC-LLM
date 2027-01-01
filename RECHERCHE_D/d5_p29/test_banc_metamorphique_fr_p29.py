# -*- coding: utf-8 -*-
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
for dossier in ("d5_p15", "d5_p22", "d5_p26", "d5_p29"):
    chemin = str(ROOT / "RECHERCHE_D" / dossier)
    if chemin not in sys.path:
        sys.path.insert(0, chemin)

from banc_metamorphique_fr_p29 import (
    CAS, QUALIFICATION, executer_banc,
)


class TestsD5P29(unittest.TestCase):
    def test_banc_complet_conforme(self):
        rapport = executer_banc()
        self.assertEqual(rapport["nombre_cas"], 16)
        self.assertEqual(rapport["conformes"], 16)
        self.assertEqual(rapport["echecs"], 0)
        self.assertEqual(rapport["conclusion"], "BANDE_METAMORPHIQUE_INTERNE_CONFORME")

    def test_qualification_non_independante_explicite(self):
        self.assertIn("NON_INDEPENDANT", QUALIFICATION)
        self.assertIn("non indépendant", executer_banc()["limite"])

    def test_actifs_passifs_demeurent_identiques(self):
        rapport = executer_banc()
        memes = [
            r for r in rapport["resultats"]
            if r["attendu"] == "MEME_SIGNATURE"
        ]
        self.assertEqual(len(memes), 5)
        self.assertTrue(all(r["meme_signature"] is True for r in memes))

    def test_negation_et_inversion_sont_distinguees(self):
        rapport = executer_banc()
        ids = {"M06", "M07"}
        resultats = [r for r in rapport["resultats"] if r["identifiant"] in ids]
        self.assertEqual(len(resultats), 2)
        self.assertTrue(all(r["obtenu"] == "SIGNATURE_DIFFERENTE" for r in resultats))

    def test_changement_de_type_est_mesure_entre_lexiques(self):
        rapport = executer_banc()
        cas = next(r for r in rapport["resultats"] if r["identifiant"] == "M11")
        self.assertEqual(cas["obtenu"], "SIGNATURE_DIFFERENTE")
        self.assertEqual(cas["differences"], ("type_agent",))

    def test_ambiguous_et_unknown_ne_deviennent_pas_equivalents(self):
        rapport = executer_banc()
        ids = {"M13", "M14", "M15", "M16"}
        resultats = [r for r in rapport["resultats"] if r["identifiant"] in ids]
        self.assertEqual(len(resultats), 4)
        self.assertTrue(all(not r["meme_signature"] for r in resultats))


if __name__ == "__main__":
    unittest.main(verbosity=2)
