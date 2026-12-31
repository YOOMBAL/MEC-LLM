# -*- coding: utf-8 -*-
"""Tests du composant e4 — autoévaluation (espace expérimental E).
Exécution : python3 tests_autoevaluation_e4.py
Couverture : prétentions par niveau avec REFUS DE CONSTRUCTION de
« capacite_generale » et de tout avancement sans preuve ; mesures réelles
(exécution subprocess d'une suite unittest, sortie parsée) et déclarées
(source obligatoire) ; couverture re-vérifiée avec DÉGRADATION automatique
et anomalie ouverte ; journal d'erreurs (cause racine + test régressif
obligatoires) ; prévisions/résultats à verdict CALCULÉ et immuable ;
rapport qualifié NON INDEPENDANTE avec taux réel et limites imposées ;
intégrité (chaînes, verdicts re-calculés, preuves sans mesure) ;
persistance avec détection d'altération."""
import json, os, tempfile, unittest

from autoevaluation_e4 import AutoEvaluation, ErreurAutoevaluation

FIXTURE_OK = '''# -*- coding: utf-8 -*-
import unittest
class T(unittest.TestCase):
    def test_a(self):
        self.assertTrue(True)
    def test_b(self):
        self.assertEqual(1, 1)
if __name__ == "__main__":
    unittest.main()
'''

FIXTURE_KO = '''# -*- coding: utf-8 -*-
import unittest
class T(unittest.TestCase):
    def test_a(self):
        self.assertTrue(True)
    def test_b(self):
        self.assertEqual(1, 2)  # échec volontaire (fixture de contrôle)
if __name__ == "__main__":
    unittest.main()
'''


class TestsAutoEvaluationE4(unittest.TestCase):
    def setUp(self):
        self.ae = AutoEvaluation()

    # ---------- prétentions ----------
    def test_declarer_pretention_non_demontre_par_defaut(self):
        pid = self.ae.declarer_pretention("trier des relations par pertinence", "e2")
        pret = self.ae.consulter_pretention(pid)
        self.assertEqual((pid[:2], pret["niveau"]), ("P-", "non_demontre"))

    def test_capacite_generale_refusee_par_construction(self):
        for niveau in ("capacite_generale", "teste", "valide_domaine_limite"):
            with self.assertRaises(ErreurAutoevaluation):
                self.ae.declarer_pretention("comprendre un texte", "e3", niveau)

    def test_niveau_inconnu_refuse(self):
        with self.assertRaises(ErreurAutoevaluation):
            self.ae.declarer_pretention("x", "e1", "prouve_absolument")

    def test_avancer_sans_preuve_refuse(self):
        pid = self.ae.declarer_pretention("mémoire traçable", "e1")
        with self.assertRaises(ErreurAutoevaluation):
            self.ae.avancer_pretention(pid, "teste", "suite_absente", "src")

    def test_avancer_avec_suite_echouee_refuse(self):
        pid = self.ae.declarer_pretention("mémoire traçable", "e1")
        self.ae.enregistrer_mesure("suite_a", 10, 2, "run raté")
        with self.assertRaises(ErreurAutoevaluation):
            self.ae.avancer_pretention(pid, "teste", "suite_a", "src")

    def test_avancer_vers_teste_avec_preuve_passante(self):
        pid = self.ae.declarer_pretention("mémoire traçable", "e1")
        mesure = self.ae.enregistrer_mesure("suite_a", 30, 0, "run OK")
        pret = self.ae.avancer_pretention(pid, "teste", "suite_a", "comité interne")
        self.assertEqual(pret["niveau"], "teste")
        self.assertEqual(pret["preuves"][0]["mesure"], mesure["id"])
        self.assertEqual(pret["historique"][-1]["operation"], "avancement")

    def test_avancer_vers_valide_domaine_limite_exige_domaine(self):
        pid = self.ae.declarer_pretention("export/import e1", "e1")
        self.ae.enregistrer_mesure("suite_a", 30, 0, "run OK")
        with self.assertRaises(ErreurAutoevaluation):
            self.ae.avancer_pretention(pid, "valide_domaine_limite", "suite_a", "src")
        pret = self.ae.avancer_pretention(pid, "valide_domaine_limite", "suite_a", "src",
                                          domaine="persistence JSON simple")
        self.assertEqual(pret["domaine"], "persistence JSON simple")

    # ---------- mesures réelles ----------
    def test_mesurer_suite_reelle_passante(self):
        with tempfile.TemporaryDirectory() as tmp:
            chemin = os.path.join(tmp, "fixture_ok.py")
            with open(chemin, "w", encoding="utf-8") as f:
                f.write(FIXTURE_OK)
            mesure = self.ae.mesurer_suite(chemin)
            self.assertEqual((mesure["nb_tests"], mesure["nb_echecs"], mesure["mode"]),
                             (2, 0, "execute"))

    def test_mesurer_suite_reelle_echouee(self):
        with tempfile.TemporaryDirectory() as tmp:
            chemin = os.path.join(tmp, "fixture_ko.py")
            with open(chemin, "w", encoding="utf-8") as f:
                f.write(FIXTURE_KO)
            mesure = self.ae.mesurer_suite(chemin)
            self.assertEqual((mesure["nb_tests"], mesure["nb_echecs"]), (2, 1))
            self.assertGreater(mesure["nb_echecs"], 0)

    def test_mesurer_suite_introuvable_refuse(self):
        with self.assertRaises(ErreurAutoevaluation):
            self.ae.mesurer_suite("/chemin/inexistant/suite.py")

    def test_enregistrer_mesure_validations(self):
        with self.assertRaises(ErreurAutoevaluation):
            self.ae.enregistrer_mesure("suite", 5, 7, "src")   # échecs > tests
        with self.assertRaises(ErreurAutoevaluation):
            self.ae.enregistrer_mesure("suite", 5, 0, "")      # source vide
        with self.assertRaises(ErreurAutoevaluation):
            self.ae.enregistrer_mesure("suite", -1, 0, "src")  # négatif

    # ---------- couverture / dégradation ----------
    def test_degradation_automatique_si_preuve_tombe(self):
        pid = self.ae.declarer_pretention("relation typée", "e2")
        self.ae.enregistrer_mesure("suite_e2", 58, 0, "run OK")
        self.ae.avancer_pretention(pid, "teste", "suite_e2", "comité")
        self.ae.enregistrer_mesure("suite_e2", 58, 3, "ré-exécution ratée")
        couverture = self.ae.couverture_pretentions()
        self.assertFalse(couverture["ok"])
        self.assertEqual(couverture["pretentions_degradees"], [pid])
        pret = self.ae.consulter_pretention(pid)
        self.assertEqual(pret["niveau"], "implemente")
        self.assertEqual(pret["historique"][-1]["operation"], "retrogradation")
        ouvertes = self.ae.erreurs_ouvertes("autoevaluation")
        self.assertTrue(any(pid in e["description"] for e in ouvertes))

    def test_couverture_ok_si_tout_tient(self):
        pid = self.ae.declarer_pretention("mémoire", "e1")
        self.ae.enregistrer_mesure("suite_e1", 30, 0, "run OK")
        self.ae.avancer_pretention(pid, "teste", "suite_e1", "comité")
        self.assertTrue(self.ae.couverture_pretentions()["ok"])

    # ---------- journal d'erreurs ----------
    def test_cause_racine_obligatoire(self):
        with self.assertRaises(ErreurAutoevaluation):
            self.ae.declarer_erreur("e2", "symptôme flou", "   ")

    def test_correction_sans_test_regressif_refusee(self):
        eid = self.ae.declarer_erreur("e2", "clé non hachable après import",
                                      "round-trip JSON tuple→liste sans normalisation")
        with self.assertRaises(ErreurAutoevaluation):
            self.ae.corriger_erreur(eid, "normaliser en tuple", "   ", "src")
        self.ae.corriger_erreur(eid, "normaliser en tuple au chargement",
                                "tests_relations_e2.test_import_roundtrip", "moi")
        err = self.ae._erreurs[eid]
        self.assertEqual(err["statut"], "corrigee")
        with self.assertRaises(ErreurAutoevaluation):
            self.ae.corriger_erreur(eid, "double", "t", "src")

    def test_erreurs_ouvertes_filtrees_par_composant(self):
        e1 = self.ae.declarer_erreur("e1", "a", "cause a")
        self.ae.declarer_erreur("e2", "b", "cause b")
        self.ae.corriger_erreur(e1, "fix", "test fix", "src")
        self.assertEqual([e["composant"] for e in self.ae.erreurs_ouvertes("e2")], ["e2"])
        self.assertEqual(self.ae.erreurs_ouvertes("e1"), [])

    # ---------- prévisions / résultats ----------
    def test_verdict_calcule_direction_min(self):
        pid = self.ae.enregistrer_prevision("e1", "tests_passants", 30, "min")
        resultat = self.ae.enregistrer_resultat(pid, 30, "suite réelle")
        self.assertEqual(resultat["verdict"], "atteinte")
        pid2 = self.ae.enregistrer_prevision("e1", "tests_passants", 30, "min")
        self.assertEqual(self.ae.enregistrer_resultat(pid2, 29, "suite réelle")["verdict"],
                         "non_atteinte")

    def test_verdict_calcule_direction_max(self):
        pid = self.ae.enregistrer_prevision("e2", "anomalies_ouvertes", 0, "max")
        self.assertEqual(self.ae.enregistrer_resultat(pid, 0, "état réel")["verdict"], "atteinte")
        pid2 = self.ae.enregistrer_prevision("e2", "anomalies_ouvertes", 0, "max")
        self.assertEqual(self.ae.enregistrer_resultat(pid2, 1, "état réel")["verdict"],
                         "non_atteinte")

    def test_resultat_immuable(self):
        pid = self.ae.enregistrer_prevision("e1", "tests", 10, "min")
        self.ae.enregistrer_resultat(pid, 12, "src")
        with self.assertRaises(ErreurAutoevaluation):
            self.ae.enregistrer_resultat(pid, 99, "src modifiée")

    def test_verdict_falsifie_detecte(self):
        pid = self.ae.enregistrer_prevision("e1", "tests", 30, "min")
        self.ae.enregistrer_resultat(pid, 25, "src")
        self.ae._previsions[pid]["resultat"]["verdict"] = "atteinte"  # falsification simulée
        rapport = self.ae.verifier_integrite()
        self.assertFalse(rapport["ok"])
        self.assertTrue(any("verdict falsifié" in p for p in rapport["problemes"]))

    # ---------- rapport ----------
    def test_rapport_qualification_et_taux_reel(self):
        pid = self.ae.declarer_pretention("mémoire traçable", "e1")
        self.ae.enregistrer_mesure("suite_e1", 30, 0, "run OK")
        self.ae.avancer_pretention(pid, "teste", "suite_e1", "comité")
        rapport = self.ae.rapport_autoevaluation()
        self.assertEqual(rapport["qualification"], "NON INDEPENDANTE — ÉVALUATION INTERNE")
        self.assertFalse(rapport["capacite_generale_declaree"])
        self.assertEqual(rapport["pretentions_par_niveau"], {"teste": 1})
        self.assertEqual(rapport["tests_taux_reussite"], 100.0)  # 30/30 réels
        self.assertTrue(rapport["limites"])
        self.assertIn("aucune capacité générale démontrée", rapport["limites"][0])

    def test_rapport_sans_mesure_taux_none(self):
        rapport = self.ae.rapport_autoevaluation()
        self.assertIsNone(rapport["tests_taux_reussite"])
        self.assertEqual(rapport["pretentions_total"], 0)

    # ---------- intégrité / persistance ----------
    def test_integrite_chaine_et_preuves(self):
        pid = self.ae.declarer_pretention("mémoire", "e1")
        self.ae.enregistrer_mesure("suite", 10, 0, "src")
        self.ae.avancer_pretention(pid, "teste", "suite", "src")
        self.assertTrue(self.ae.verifier_integrite()["ok"])
        self.ae._pretentions[pid]["historique"][0]["operation"] = "pirate"  # falsification simulée
        rapport = self.ae.verifier_integrite()
        self.assertFalse(rapport["ok"])
        self.assertTrue(any("chaîne d'historique rompue" in p for p in rapport["problemes"]))

    def test_export_import_roundtrip_et_continuite(self):
        pid = self.ae.declarer_pretention("mémoire", "e1")
        self.ae.enregistrer_mesure("suite", 10, 0, "src")
        self.ae.avancer_pretention(pid, "teste", "suite", "src")
        eid = self.ae.declarer_erreur("e2", "anomalie", "cause")
        previd = self.ae.enregistrer_prevision("e1", "tests", 10, "min")
        self.ae.enregistrer_resultat(previd, 10, "src")
        with tempfile.TemporaryDirectory() as tmp:
            chemin = os.path.join(tmp, "autoeval.json")
            self.ae.exporter(chemin)
            ae2 = AutoEvaluation.charger(chemin)
            self.assertTrue(ae2.verifier_integrite()["ok"])
            self.assertEqual(ae2.consulter_pretention(pid)["niveau"], "teste")
            self.assertEqual(ae2._erreurs[eid]["cause_racine"], "cause")
            self.assertEqual(ae2._previsions[previd]["resultat"]["verdict"], "atteinte")
            pid2 = ae2.declarer_pretention("suite", "e1")   # continuité des identifiants
            self.assertEqual(pid2, "P-0002")

    def test_import_refuse_fichier_altere(self):
        self.ae.declarer_pretention("mémoire", "e1")
        with tempfile.TemporaryDirectory() as tmp:
            chemin = os.path.join(tmp, "autoeval.json")
            self.ae.exporter(chemin)
            doc = json.load(open(chemin, encoding="utf-8"))
            doc["pretentions"]["P-0001"]["niveau"] = "teste"
            json.dump(doc, open(chemin, "w", encoding="utf-8"))
            with self.assertRaises(ErreurAutoevaluation):
                AutoEvaluation.charger(chemin)


if __name__ == "__main__":
    unittest.main(verbosity=2)
