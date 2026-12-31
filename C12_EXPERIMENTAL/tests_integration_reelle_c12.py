# -*- coding: utf-8 -*-
"""C12 — tests d'INTÉGRATION RÉELLE (mandat §10).

Vérifient que la couche cognitive utilise RÉELLEMENT e1–e7 : chaque écriture
passe par MemoireConnaissances (e1) / MemoireRelations (e2), chaque
récupération passe par MemoireLongue (e7), aucune mémoire parallèle, aucun
stockage propre, identifiants préservés, statuts gouvernants.

NON INDEPENDANTE — ÉVALUATION INTERNE.
"""
import copy
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "ESPACE_EXP_E"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from memoire_connaissances_e1 import MemoireConnaissances          # noqa: E402
from relations_typees_e2 import MemoireRelations                   # noqa: E402
from memoire_longue_e7 import MemoireLongue                        # noqa: E402
from integration_cognitive_c12 import (MoteurCognitif, MoteurDeduction,  # noqa: E402
                                       ComprehensionSituation,
                                       Raisonnement, creer_conditions,
                                       ErreurCognitif, _pred)


def environnement():
    m = MemoireConnaissances()
    r = MemoireRelations(m)
    e7 = MemoireLongue(m, r)
    return m, r, e7


def situation_texte():
    return ("OBJET: chaise3\n"
            "QUESTION: garantie_concept2(chaise3)?")


def env_chargee(regle_si="solide_concept2(chaise3)", statut="validee"):
    """Mémoire e1 réelle : e7 est une VUE sur e1 — la règle est une entrée e1
    de type regle_cognitive, récupérée via e7.recuperer (pertinence)."""
    m, r, e7 = environnement()
    m.ajouter("fait", {"predicat": "solide_concept2(chaise3)"},
              "inspection", 0.9, statut="validee")
    m.ajouter("regle",
              {"type": "regle_cognitive", "version": 1,
               "si": [regle_si], "alors": "garantie_concept2(chaise3)"},
              "enseignement", 0.9, statut=statut)
    return m, r, e7


SPEC_REGLE = {"id": "R-GAR", "version": 1, "si": ["solide_concept2(?X)"],
              "alors": "garantie_concept2(?X)", "mode": "suffisante"}


class TestsIntegrationsReelles(unittest.TestCase):
    """Chaque capacité passe par les modules e1–e7 réels."""

    def test_01_comprehension_n_invente_rien_dans_e1(self):
        """La compréhension est pure : aucune entrée e1 créée par elle-même
        (aucune invention) ; les écritures passent par apprendre/enseignement."""
        m, r, e7 = environnement()
        c = MoteurCognitif(m, r, memoire_longue=e7)
        s = ComprehensionSituation("S-1", situation_texte())
        avant = set(m._entries.keys())
        rep = c.repondre(s)
        self.assertEqual(set(m._entries.keys()) - avant, set())
        self.assertEqual(rep["modalite"], "aucune_conclusion_justifiee")
        self.assertTrue(rep["comprehension"]["aucune_invention"])
        # intégration réelle : une fois la connaissance ENSEIGNÉE (e1), la
        # même question aboutit par récupération e7
        m.ajouter("fait", {"predicat": "solide_concept2(chaise3)"},
                  "inspection", 0.9, statut="validee")
        m.ajouter("regle",
                  {"type": "regle_cognitive", "version": 1,
                   "si": ["solide_concept2(chaise3)"],
                   "alors": "garantie_concept2(chaise3)"},
                  "enseignement", 0.9, statut="validee")
        rep2 = c.repondre(s)
        self.assertEqual(rep2["modalite"], "conclusion")
        self.assertGreater(rep2["recuperations"], 0)

    def test_02_recuperation_passe_par_e7_reelle(self):
        m, r, e7 = env_chargee()
        c = MoteurCognitif(m, r, memoire_longue=e7)
        s = ComprehensionSituation("S-2", situation_texte())
        connues, contradictions = c.recuperer_pour(s)
        self.assertTrue(connues, "la récupération doit passer par e7")
        for k in connues:
            self.assertIn("pertinence", k)          # signature e7
            self.assertIn(k["identifiant"], m._entries)
            self.assertIn("statut", k)

    def test_03_sans_e7_aucune_recuperation(self):
        m, r, e7 = env_chargee()
        a = MoteurCognitif(m, r, memoire_longue=None,
                           mode_recuperation="aucune_memoire")
        connues, contradictions = a.recuperer_pour(
            ComprehensionSituation("S-3", situation_texte()))
        self.assertEqual((connues, contradictions), ([], []))

    def test_04_reponse_sur_memoire_rechargee_identique(self):
        """Aucune mémoire parallèle : tout passe par les fichiers e1/e2/e7."""
        m, r, e7 = env_chargee()
        tmp = tempfile.mkdtemp()
        m.exporter(os.path.join(tmp, "e1.json"))
        r.exporter(os.path.join(tmp, "e2.json"))
        e7.exporter(os.path.join(tmp, "e7.json"))
        s = ComprehensionSituation("S-4", situation_texte())
        c1 = MoteurCognitif(m, r, memoire_longue=e7, regles=[SPEC_REGLE])
        rep1 = c1.repondre(s)
        del m, r, e7, c1
        m2 = MemoireConnaissances.charger(os.path.join(tmp, "e1.json"))
        r2 = MemoireRelations.charger(os.path.join(tmp, "e2.json"), m2)
        e72 = MemoireLongue.charger(os.path.join(tmp, "e7.json"), m2, r2)
        c2 = MoteurCognitif(m2, r2, memoire_longue=e72, regles=[SPEC_REGLE])
        rep2 = c2.repondre(s)
        self.assertEqual(rep1["modalite"], rep2["modalite"])
        self.assertEqual((rep1.get("conclusion") or {}).get("cle"),
                         (rep2.get("conclusion") or {}).get("cle"))

    def test_05_aucune_persistence_parallele_dans_le_code(self):
        src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "integration_cognitive_c12.py"),
                   encoding="utf-8").read()
        for interdit in ("json.dump", "pickle", "sqlite", "shelve",
                         "open(", "np.save"):
            self.assertNotIn(interdit, src,
                             "stockage parallèle suspect : %s" % interdit)

    def test_06_statuts_e1_gouvernent_le_chainage(self):
        m, r, e7 = env_chargee(statut="refutee")
        c = MoteurCognitif(m, r, memoire_longue=e7)  # aucune spec : la règle
        # ne peut venir QUE de la mémoire — et elle est réfutée
        rep = c.repondre(ComprehensionSituation("S-6", situation_texte()))
        self.assertNotEqual(rep["modalite"], "conclusion")
        self.assertFalse([e for e in rep["raisonnement"]["etapes"]
                          if e["regle"].startswith("E-")],
                         "une règle réfutée n'est jamais appliquée")

    def test_07_hypothese_plafonne_a_provisoire(self):
        m, r, e7 = env_chargee(statut="hypothese")
        c = MoteurCognitif(m, r, memoire_longue=e7)
        rep = c.repondre(ComprehensionSituation("S-7", situation_texte()))
        self.assertNotEqual(rep["modalite"], "conclusion")

    def test_08_apprendre_ecrit_e1_et_e2_reels(self):
        m, r, e7 = environnement()
        c = MoteurCognitif(m, r, memoire_longue=e7)
        s = ComprehensionSituation("S-8", situation_texte())
        rep = c.repondre(s)
        avant = set(m._entries.keys())
        rec = c.apprendre(s, rep, "aucun_resultat", "test")
        nouveaux = set(m._entries.keys()) - avant
        self.assertGreaterEqual(len(nouveaux), 2)  # situation + proposition
        self.assertIn(rec["entree_situation"], m._entries)
        deps = [rid for rid, rel in r._relations.items()
                if rel["type"] == "DEPENDANCE"]
        self.assertTrue(deps, "la proposition doit être reliée via e2")

    def test_09_erreur_consignee_si_prediction_fausse(self):
        m, r, e7 = environnement()
        c = MoteurCognitif(m, r, memoire_longue=e7)
        s = ComprehensionSituation("S-9", situation_texte())
        rep = c.repondre(s)
        rec = c.apprendre(s, rep, "garantie_concept2(chaise3) — REFUTÉ",
                          "test")
        self.assertIsNotNone(rec["erreur"])
        self.assertFalse(rec["comparaison"]["concordance"])
        self.assertEqual(m._entries[rec["erreur"]]["type"], "erreur")
        self.assertEqual(m._entries[rec["proposition"]]["statut"],
                         "hypothese")  # jamais auto-validée

    def test_10_correction_tracee_avant_apres(self):
        m, r, e7 = environnement()
        m.ajouter("fait", {"predicat": "solide_concept2(chaise3)"},
                  "inspection", 0.9, statut="hypothese")
        c = MoteurCognitif(m, r, memoire_longue=e7, regles=[SPEC_REGLE])
        rep = c.repondre(ComprehensionSituation("S-10", situation_texte()))
        c.verifier(rep)
        record = c.corriger(rep, ComprehensionSituation("S-10",
                                                        situation_texte()))
        self.assertEqual(len(c.historique_corrections), 1)
        if record["anomalies"]:
            self.assertEqual(rep["conclusion"]["niveau"],
                             "conclusion_provisoire")
            self.assertTrue(record["corrections"])

    def test_11_trace_rejouable_avec_regles_puis_sans(self):
        m, r, e7 = environnement()
        m.ajouter("fait", {"predicat": "solide_concept2(chaise3)"},
                  "inspection", 0.9, statut="validee")
        c = MoteurCognitif(m, r, memoire_longue=e7, regles=[SPEC_REGLE])
        rep = c.repondre(ComprehensionSituation("S-11", situation_texte()))
        trace = Raisonnement("S-11", rep["raisonnement"]["faits_initiaux"])
        trace.etapes = rep["raisonnement"]["etapes"]
        faits = {tuple(_pred(c))
                 for c in rep["raisonnement"]["faits_initiaux"]}
        moteur_complet = MoteurDeduction()
        moteur_complet.declarer_regle("R-GAR", 1, ["solide_concept2(?X)"],
                                      "garantie_concept2(?X)")
        self.assertTrue(trace.rejouer(faits, moteur_complet)["rejoue"])
        moteur_vide = MoteurDeduction()
        with self.assertRaises(ErreurCognitif):
            # toute déduction doit s'appuyer sur une règle déclarée :
            # la reconstruction sans la règle est REFUSÉE, jamais simulée
            trace.rejouer(faits, moteur_vide)

    def test_12_causalite_jamais_declaree_par_le_moteur(self):
        m, r, e7 = env_chargee()
        avant = set(r._relations.keys())
        c = MoteurCognitif(m, r, memoire_longue=e7, regles=[SPEC_REGLE])
        c.repondre(ComprehensionSituation("S-12", situation_texte()))
        nouveaux = [r._relations[rid] for rid in set(r._relations) - avant]
        self.assertFalse([rel for rel in nouveaux
                          if rel["type"] == "CAUSALITE"],
                         "association ≠ causalité (interdit permanent)")

    def test_13_conditions_identiques_seuls_acces_memoire_diffèrent(self):
        m, r, e7 = env_chargee()
        conds = creer_conditions(m, r, memoire_longue=e7,
                                 regles=[SPEC_REGLE])
        self.assertEqual(conds["A"].mode, "aucune_memoire")
        self.assertEqual(conds["B"].mode, "desactivee")
        self.assertEqual(conds["C"].mode, "normale")
        self.assertEqual(conds["A"]._spec_regles, conds["C"]._spec_regles)
        self.assertIsNone(conds["A"]._e7)
        self.assertIsNotNone(conds["C"]._e7)

    def test_14_identifiants_e1_conserves_dans_les_etapes(self):
        m, r, e7 = env_chargee()
        c = MoteurCognitif(m, r, memoire_longue=e7, regles=[SPEC_REGLE])
        rep = c.repondre(ComprehensionSituation("S-14", situation_texte()))
        ids = [k["identifiant"] for e in rep["raisonnement"]["etapes"]
               for k in e["connaissances"] if k]
        self.assertTrue(ids, "les étapes doivent citer les entrées e1 réelles")
        for eid in ids:
            self.assertIn(eid, m._entries)


class TestsComprehensionEtLimites(unittest.TestCase):
    """Inconnu conservé, jamais inventer (§4.1)."""

    def test_15_question_inconnue_refusee_sans_invention(self):
        m, r, e7 = environnement()
        c = MoteurCognitif(m, r, memoire_longue=e7)
        rep = c.repondre(ComprehensionSituation(
            "S-15", "OBJET: x1\nQUESTION: propriete_inconnue_abc(x1)?"))
        self.assertEqual(rep["modalite"], "aucune_conclusion_justifiee")
        self.assertEqual(rep["raisonnement"]["etapes"], [])
        self.assertIsNone(rep["conclusion"])

    def test_16_inconnues_conservees_dans_la_representation(self):
        s = ComprehensionSituation(
            "S-16", "OBJET: palettex\nPRED: masse(palettex,inconnue)\n"
                    "INCONNU: valeur_masse(palettex)\n"
                    "QUESTION: volume(palettex)?")
        repr_ = s.representer()
        self.assertTrue(repr_["aucune_invention"])
        self.assertGreaterEqual(repr_["elements"], 3)  # OBJET + PRED + INCONNU
        self.assertEqual(len(repr_["inconnues"]), 1)   # l'inconnu reste inconnu
        self.assertEqual(repr_["cible"]["predicat"], ("volume", ("palettex",)))


if __name__ == "__main__":
    unittest.main(verbosity=2)
