# -*- coding: utf-8 -*-
"""Tests du composant e6 — mémoire des décisions (espace expérimental E).
Exécution : python3 tests_decisions_e6.py"""
import hashlib, json, os, tempfile, unittest

from memoire_connaissances_e1 import MemoireConnaissances
from decisions_e6 import RegistreDecisions, ErreurDecisions


class TestsDecisionsE6(unittest.TestCase):
    def setUp(self):
        self.m = MemoireConnaissances()
        self.r = RegistreDecisions(self.m)
        self.tmp = tempfile.TemporaryDirectory()
        self.fichier = os.path.join(self.tmp.name, "composant.py")
        with open(self.fichier, "w", encoding="utf-8") as f:
            f.write("# version testée\n")
        self.empreinte = hashlib.sha256(open(self.fichier, "rb").read()).hexdigest()

    def tearDown(self):
        self.tmp.cleanup()

    def test_enregistrement_avec_preuves(self):
        did = self.r.enregistrer_decision(
            "normalisation de clé au chargement", "e2", "correctif",
            "round-trip JSON tuple→liste", {self.fichier: self.empreinte},
            "cycle C05")
        d = self.r.consulter(did)
        self.assertEqual((d["id"], d["statut_registre"]), ("D-0001", "appliquee"))
        self.assertEqual(d["contenu"]["empreintes_fichiers"][self.fichier], self.empreinte)
        # l'entrée e1 liée existe et est consultable
        self.m.consulter(d["id_entree"])

    def test_entree_e1_liee_type_decision(self):
        did = self.r.enregistrer_decision("x", "e1", "technique", "m",
                                          {self.fichier: self.empreinte}, "src")
        e = self.m.consulter(self.r.consulter(did)["id_entree"])
        self.assertEqual((e["type"], e["statut"]), ("decision", "hypothese"))

    def test_empreinte_invalide_refusee(self):
        for mauvaise in ("z" * 64, "ABC123", self.empreinte[:-1]):
            with self.assertRaises(ErreurDecisions):
                self.r.enregistrer_decision("x", "e1", "technique", "m",
                                            {self.fichier: mauvaise}, "src")

    def test_decision_appliquee_sans_empreintes_refusee(self):
        for empreintes in ({}, None):
            with self.assertRaises(ErreurDecisions):
                self.r.enregistrer_decision("x", "e1", "technique", "m",
                                            empreintes, "src")

    def test_motif_et_source_obligatoires(self):
        with self.assertRaises(ErreurDecisions):
            self.r.enregistrer_decision("x", "e1", "technique", "  ",
                                        {self.fichier: self.empreinte}, "src")
        with self.assertRaises(ErreurDecisions):
            self.r.enregistrer_decision("x", "e1", "technique", "m",
                                        {self.fichier: self.empreinte}, "")

    def test_proposition_decideur_en_attente(self):
        did = self.r.proposer_au_decideur(
            "approuver la candidate v1.0.3 ?", ["approuver", "corriger", "rejeter"],
            "réserves levées par C02", "agent (point d'arrêt)")
        self.assertEqual(self.r.consulter(did)["statut_registre"], "proposee")
        self.assertIn(did, self.r.en_attente_decideur())

    def test_annulation_tracee_sans_effacement(self):
        did = self.r.enregistrer_decision("x", "e1", "technique", "m",
                                          {self.fichier: self.empreinte}, "src")
        self.r.annuler(did, "approche remplacée", "agent")
        d = self.r.consulter(did)
        self.assertEqual(d["statut_registre"], "annulee")
        self.assertIn("annulation", d["contenu"])
        self.assertEqual(len(d["historique"]), 2)  # création + révision d'annulation
        with self.assertRaises(ErreurDecisions):
            self.r.annuler(did, "double", "src")

    def test_integrite_ok_et_fichier_evolue_signale(self):
        did = self.r.enregistrer_decision("x", "e1", "technique", "m",
                                          {self.fichier: self.empreinte}, "src")
        rapport = self.r.verifier_integrite()
        self.assertTrue(rapport["ok"], rapport["problemes"])
        with open(self.fichier, "w", encoding="utf-8") as f:
            f.write("# version suivante\n")  # évolution légitime
        rapport = self.r.verifier_integrite()
        self.assertTrue(rapport["ok"])  # évolution ≠ erreur (registre fige le passé)
        self.assertTrue(any("évolué" in p for p in rapport["problemes"]))

    def test_integrite_entree_manquante_detectee(self):
        did = self.r.enregistrer_decision("x", "e1", "technique", "m",
                                          {self.fichier: self.empreinte}, "src")
        self.m._entries.pop(self.r.consulter(did)["id_entree"])  # altération simulée
        rapport = self.r.verifier_integrite()
        self.assertFalse(rapport["ok"])
        self.assertTrue(any("manquante" in p for p in rapport["problemes"]))

    def test_support_e1_obligatoire(self):
        with self.assertRaises(ErreurDecisions):
            RegistreDecisions("pas une mémoire")

    def test_export_import_continuite(self):
        did = self.r.enregistrer_decision("x", "e1", "technique", "m",
                                          {self.fichier: self.empreinte}, "src")
        self.r.proposer_au_decideur("y ?", ["a", "b"], "m", "src")
        with tempfile.TemporaryDirectory() as d:
            chemin = os.path.join(d, "decisions.json")
            self.r.exporter(chemin)
            r2 = RegistreDecisions.charger(chemin, self.m)
            self.assertEqual(r2.nb(), 2)
            self.assertTrue(r2.verifier_integrite()["ok"])
            self.assertEqual(r2.enregistrer_decision(
                "z", "e1", "technique", "m", {self.fichier: self.empreinte}, "src"),
                "D-0003")

    def test_import_refuse_fichier_altere(self):
        self.r.enregistrer_decision("x", "e1", "technique", "m",
                                    {self.fichier: self.empreinte}, "src")
        with tempfile.TemporaryDirectory() as d:
            chemin = os.path.join(d, "decisions.json")
            self.r.exporter(chemin)
            doc = json.load(open(chemin, encoding="utf-8"))
            doc["decisions"]["D-0001"]["statut"] = "annulee"
            json.dump(doc, open(chemin, "w", encoding="utf-8"))
            with self.assertRaises(ErreurDecisions):
                RegistreDecisions.charger(chemin, self.m)


if __name__ == "__main__":
    unittest.main(verbosity=2)
