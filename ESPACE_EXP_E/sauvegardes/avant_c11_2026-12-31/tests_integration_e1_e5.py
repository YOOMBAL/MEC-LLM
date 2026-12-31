# -*- coding: utf-8 -*-
"""Tests d'INTÉGRATION e1–e5 (espace expérimental E, cycle C08).
Exécution : python3 tests_integration_e1_e5.py
Couverture : exécution réelle des scénarios DEV (développement) et VAL
(validation indépendante) par le pilote — verdicts comparés aux « attendu »
lus SEULEMENT par ce test (jamais passés au moteur) ; e2 : dépendance et
causalité validées dans VAL-1 ; reproductibilité par paquet e1+e2+e3+e5
(export → reconstruction → rejouage conforme) ; NON-RÉGRESSION RÉELLE par
exécution des suites e1–e5 (subprocess — jamais de test « simplement préparé »)."""
import json, os, subprocess, sys, tempfile, unittest

from pilote_c08 import (JEU_DEV, JEU_VAL, charger_jeu, executer_scenario,
                        exporter_bundle, charger_bundle)

REPERTOIRE = os.path.dirname(os.path.abspath(__file__))


class TestsIntegrationE1E5(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.dev = charger_jeu(JEU_DEV)
        cls.val = charger_jeu(JEU_VAL)

    def executer_et_verifier(self, scenario):
        sortie = executer_scenario(scenario)  # le moteur ne voit JAMAIS « attendu »
        attendu = scenario["attendu"]
        self.assertEqual(sortie["verdict"], attendu["verdict"],
                         "%s : verdict %s ≠ attendu %s (raisons : %s)"
                         % (scenario["id"], sortie["verdict"], attendu["verdict"],
                            sortie["raisons"]))
        self.assertEqual(sortie["eliminations"], attendu["eliminees"],
                         "%s : éliminées %s ≠ attendu %s"
                         % (scenario["id"], sortie["eliminations"], attendu["eliminees"]))
        if attendu["verdict"] == "conclusion_provisoire":
            self.assertEqual(sortie["vivante"], attendu["vivante"])
        for fragment in attendu.get("raisons_contiennent", []):
            self.assertTrue(any(fragment in r for r in sortie["raisons"]),
                            "%s : raison « %s » absente de %s"
                            % (scenario["id"], fragment, sortie["raisons"]))
        return sortie

    # ---------- jeu de développement ----------
    def test_dev_a_conclusion_h2_causalite_non_validee(self):
        sortie = self.executer_et_verifier(self.dev[0])
        rel_causal = [r for r in sortie["relations"] if r["type"] == "CAUSALITE"][0]
        self.assertFalse(rel_causal["validee"])  # insuffisamment documentée → jamais validée

    def test_dev_b_refus_vivantes(self):
        self.executer_et_verifier(self.dev[1])

    def test_dev_c_refus_contradiction(self):
        self.executer_et_verifier(self.dev[2])

    def test_dev_d_hypothese_privilegiee_invalidee(self):
        self.executer_et_verifier(self.dev[3])

    def test_dev_e_refus_non_discriminant(self):
        self.executer_et_verifier(self.dev[4])

    # ---------- jeu de validation indépendant ----------
    def test_val_1_conclusion_et_relations_validees(self):
        sortie = self.executer_et_verifier(self.val[0])
        self.assertTrue(sortie["rejouer"]["conforme"])
        rels = {r["type"]: r for r in sortie["relations"]}
        self.assertTrue(rels["DEPENDANCE"]["validee"])  # dépendance validée
        self.assertTrue(rels["CAUSALITE"]["validee"])   # causalité avec mécanisme validée

    def test_val_2_refus_vivantes(self):
        self.executer_et_verifier(self.val[1])

    def test_val_3_refus_contradiction(self):
        self.executer_et_verifier(self.val[2])

    # ---------- intégration réelle des composants ----------
    def test_composants_e1_e2_e3_e4_reellement_utilises(self):
        from autoevaluation_e4 import AutoEvaluation
        ae = AutoEvaluation()
        sortie = executer_scenario(self.dev[0], autoeval=ae)
        b = sortie["_boucle"]
        # e1 : observations + entrées expérience + entrée décision (issue) consignée
        decisions = b.memoire.chercher(type_entree="decision")
        self.assertEqual(len(decisions), 1)
        self.assertEqual(decisions[0]["statut"], "hypothese")  # jamais un fait
        # e2 : relation causale tentée (insuffisante) présente et non validée
        causales = b.relations.chercher(type_rel="CAUSALITE")
        self.assertEqual(len(causales), 1)
        self.assertFalse(causales[0]["documentation"]["suffisante"])
        # e3 : dossier conclu
        dossier = b.moteur.consulter_dossier(
            b.consulter_cycle(sortie["cycle"])["dossier_id"])
        self.assertEqual(dossier["statut"], "conclu")
        # e4 : prévision de reproductibilité à verdict calculé
        self.assertTrue(any(p["metrique"].startswith("rejouer_conforme")
                            for p in ae._previsions.values()))
        self.assertTrue(sortie["rejouer"]["conforme"])

    # ---------- reproductibilité (paquet complet, tiers extérieur) ----------
    def test_reproductibilité_paquet_complet(self):
        for scenario in self.dev + self.val:
            sortie = executer_scenario(scenario)
            b = sortie["_boucle"]
            with tempfile.TemporaryDirectory() as d:
                chemin = os.path.join(d, scenario["id"] + ".json")
                exporter_bundle(b, chemin)
                b2 = charger_bundle(chemin)  # reconstruction SANS l'objet d'origine
                rejouage = b2.rejouer(sortie["cycle"])
                self.assertTrue(rejouage["conforme"],
                                "%s : %s" % (scenario["id"], rejouage["divergences"]))
                cycle = b2.consulter_cycle(sortie["cycle"])
                self.assertEqual(cycle["verdict"], sortie["verdict"])
                self.assertTrue(b2.verifier_integrite()["ok"])

    def test_paquet_altere_refuse(self):
        sortie = executer_scenario(self.dev[0])
        b = sortie["_boucle"]
        with tempfile.TemporaryDirectory() as d:
            chemin = os.path.join(d, "paquet.json")
            exporter_bundle(b, chemin)
            doc = json.load(open(chemin, encoding="utf-8"))
            doc["e1"]["nb_entrees"] = 999
            json.dump(doc, open(chemin, "w", encoding="utf-8"))
            with self.assertRaises(ValueError):
                charger_bundle(chemin)

    # ---------- NON-RÉGRESSION RÉELLE (exécution, pas préparation) ----------
    def test_non_regression_reelle_suites_e1_a_e5(self):
        suites = ["tests_memoire_e1.py", "tests_relations_e2.py",
                  "tests_questions_e3.py", "tests_autoevaluation_e4.py",
                  "tests_boucle_e5.py"]
        for suite in suites:
            proc = subprocess.run([sys.executable, os.path.join(REPERTOIRE, suite)],
                                  capture_output=True, text=True, timeout=300)
            sortie = proc.stdout + proc.stderr
            self.assertEqual(proc.returncode, 0, "%s : échec réel\n%s" % (suite, sortie))
            self.assertIn("\nOK", sortie, "%s : unittest n'a pas rapporté OK" % suite)


if __name__ == "__main__":
    unittest.main(verbosity=2)
