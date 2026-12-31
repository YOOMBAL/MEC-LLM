# -*- coding: utf-8 -*-
"""Tests du composant e3 — questions et hypothèses (espace expérimental E).
Exécution : python3 tests_questions_e3.py
Couverture : génération/déduplication de questions (vérification, arbitrage,
exploration, documentation, arbitrage de relation), priorités, inconnues,
dossiers d'hypothèses CONCURRENTES (refus mono-hypothèse, preuves pour/contre,
élimination tracée), classement non concluant, preuves nécessaires +
prédictions discriminantes, REFUS DE CONCLUSION (concurrentes vivantes,
soutien insuffisant, aucune vivante), conclusion jamais un fait,
fait/hypothèse/déduction (déduction refusée sur prémisse réfutée, jamais
confondue avec un fait), lacunes, intégrité référentielle + chaînes,
persistance avec détection d'altération."""
import json, os, tempfile, unittest

from memoire_connaissances_e1 import MemoireConnaissances
from relations_typees_e2 import MemoireRelations
from questions_hypotheses_e3 import (MoteurQuestionsHypotheses, ErreurQuestions,
                                     ErreurConclusionInsuffisante)

P1 = {"description": "observation 1", "source": "obs terrain", "confiance": 0.7}
P2 = {"description": "observation 2", "source": "capteur A", "confiance": 0.9}
P3 = {"description": "observation 3", "source": "capteur B", "confiance": 0.8}


class TestsQuestionsE3(unittest.TestCase):
    def setUp(self):
        self.m = MemoireConnaissances()
        self.fait_pluie = self.m.ajouter("fait", {"sujet": "pluie", "etat": "intense"},
                                         "obs terrain", 0.95, statut="validee")
        self.hyp_sol = self.m.ajouter("fait", {"sujet": "sol", "etat": "mouille"},
                                      "hypothèse de terrain", 0.4)  # statut par défaut : hypothese
        self.hyp_arro = self.m.ajouter("fait", {"sujet": "arrosoir", "etat": "renverse"},
                                       "voisin", 0.9)  # statut par défaut : hypothese
        self.r = MemoireRelations(self.m)
        self.e = MoteurQuestionsHypotheses(self.m, self.r)

    # ---------- génération de questions ----------
    def test_question_verification_depuis_hypothese(self):
        questions = self.e.generer_questions()
        verif = [q for q in questions if q["type"] == "verification"]
        self.assertEqual(len(verif), 2)  # deux entrées « hypothese »
        ancrages = {a for q in verif for a in q["ancrages"]}
        self.assertEqual(ancrages, {self.hyp_sol, self.hyp_arro})
        for q in verif:
            self.assertTrue(q["informations_manquantes"])
            self.assertEqual(q["priorite"], round(1.0 - self.m.consulter(
                q["ancrages"][0])["confiance"], 3))

    def test_priorite_verification_inverse_confiance(self):
        questions = self.e.generer_questions()
        verif = sorted((q for q in questions if q["type"] == "verification"),
                       key=lambda q: q["id"])
        self.assertGreater(verif[0]["priorite"], verif[1]["priorite"])  # hyp 0.4 avant hyp 0.9

    def test_question_arbitrage_depuis_contested(self):
        self.m.contester(self.hyp_arro, "deux témoins divergents", "comité interne")
        questions = [q for q in self.e.generer_questions() if q["type"] == "arbitrage"]
        self.assertEqual(len(questions), 1)
        self.assertEqual(questions[0]["ancrages"], [self.hyp_arro])

    def test_inconnue_declaree_generer_question_exploration(self):
        uid = self.e.declarer_inconnue("variation saisonnière du ruissellement")
        q = [x for x in self.e.generer_questions() if x["type"] == "exploration"]
        self.assertEqual(len(q), 1)
        self.assertEqual(q[0]["ancrages"], [uid])
        self.assertIn("ruissellement", q[0]["texte"])

    def test_inconnue_doublon_refuse(self):
        self.e.declarer_inconnue("sujet X")
        with self.assertRaises(ErreurQuestions):
            self.e.declarer_inconnue("sujet X")

    def test_inconnue_combler_tracee_et_doublon_refuse(self):
        uid = self.e.declarer_inconnue("sujet Y")
        eid = self.m.ajouter("fait", {"sujet": "Y", "mesure": "12 mm"}, "capteur", 0.9,
                             statut="validee")
        self.e.combler_inconnue(uid, eid, "mesure directe disponible", "comité interne")
        with self.assertRaises(ErreurQuestions):
            self.e.combler_inconnue(uid, eid, "x", "s")
        with self.assertRaises(ErreurQuestions):
            self.e.combler_inconnue(uid, "E-9999", "x", "s")

    def test_question_documentation_relation_causalite_insuffisante(self):
        rid = self.r.ajouter("CAUSALITE", self.fait_pluie, self.hyp_sol, [P1],
                             mecanisme="écoulement de surface")
        questions = [q for q in self.e.generer_questions() if q["type"] == "documentation"]
        self.assertEqual(len(questions), 1)
        self.assertEqual(questions[0]["ancrages"], [rid])
        self.assertIn("R-0001", questions[0]["texte"])

    def test_question_arbitrage_relation_contradiction_active(self):
        self.r.ajouter("ASSOCIATION", self.fait_pluie, self.hyp_sol, [P1])
        self.r.ajouter("NEGATION_ASSOCIATION", self.fait_pluie, self.hyp_sol, [P1],
                       forcer=True)
        questions = [q for q in self.e.generer_questions() if q["type"] == "arbitrage_relation"]
        self.assertEqual(len(questions), 1)
        self.assertEqual(sorted(questions[0]["ancrages"]), ["R-0001", "R-0002"])

    def test_memoire_vide_questions_vide_sans_erreur(self):
        e = MoteurQuestionsHypotheses(MemoireConnaissances())
        self.assertEqual(e.generer_questions(), [])

    def test_questions_dedupliquees(self):
        premiers = {q["id"] for q in self.e.generer_questions()}
        seconds = {q["id"] for q in self.e.generer_questions()}
        self.assertEqual(premiers, seconds)  # même état de connaissance → mêmes questions
        self.assertEqual(len(self.e.generer_questions()), len(premiers))

    # ---------- dossiers d'hypothèses concurrentes ----------
    def _dossier(self):
        return self.e.ouvrir_dossier(
            [self.fait_pluie],
            [{"enonce": "la pluie a mouillé le sol", "predictions": ["trace de pluie"]},
             {"enonce": "un arrosoir a mouillé le sol", "predictions": ["trace d'arrosoir"]}])

    def test_dossier_refuse_moins_de_2_hypotheses(self):
        for hyps in ([], [{"enonce": "une seule"}]):
            with self.assertRaises(ErreurQuestions):
                self.e.ouvrir_dossier([self.fait_pluie], hyps)

    def test_dossier_observations_inconnues_refusees(self):
        with self.assertRaises(ErreurQuestions):
            self.e.ouvrir_dossier(["E-9999"],
                                  [{"enonce": "a"}, {"enonce": "b"}])

    def test_dossier_enonces_vide_ou_duplique_refuses(self):
        with self.assertRaises(ErreurQuestions):
            self.e.ouvrir_dossier([self.fait_pluie], [{"enonce": ""}, {"enonce": "b"}])
        with self.assertRaises(ErreurQuestions):
            self.e.ouvrir_dossier([self.fait_pluie],
                                  [{"enonce": "même énoncé"}, {"enonce": "même énoncé"}])

    def test_dossier_ok_hypotheses_concurrentes(self):
        did = self._dossier()
        d = self.e.consulter_dossier(did)
        self.assertEqual((did, d["statut"]), ("D-0001", "ouvert"))
        self.assertEqual([h["id"] for h in d["hypotheses"]], ["H1", "H2"])
        self.assertEqual(len(d["historique"]), 1)

    def test_ajouter_preuve_pour_et_contre(self):
        did = self._dossier()
        self.e.ajouter_preuve(did, "H1", P1, "pour")
        self.e.ajouter_preuve(did, "H1", P2, "pour")
        self.e.ajouter_preuve(did, "H2", P3, "pour")
        d = self.e.consulter_dossier(did)
        self.assertEqual(len(d["hypotheses"][0]["preuves_pour"]), 2)
        with self.assertRaises(ErreurQuestions):
            self.e.ajouter_preuve(did, "H1", P1, "cote")  # orientation invalide
        with self.assertRaises(ErreurQuestions):
            self.e.ajouter_preuve(did, "H1", {"description": "x", "source": "", "confiance": 0.5}, "pour")

    def test_eliminer_marque_refutee_et_conserve(self):
        did = self._dossier()
        self.e.eliminer(did, "H2", {"description": "aucune trace d'arrosoir",
                                    "source": "constat visuel", "confiance": 0.95},
                        "prédiction discriminante non vérifiée")
        d = self.e.consulter_dossier(did)
        h2 = [h for h in d["hypotheses"] if h["id"] == "H2"][0]
        self.assertEqual((h2["statut"], len(h2["preuves_contre"])), ("refutee", 1))
        self.assertEqual(d["historique"][-1]["operation"], "elimination")
        with self.assertRaises(ErreurQuestions):
            self.e.eliminer(did, "H2", P1, "double élimination")

    def test_classer_non_concluant_si_concurrentes_vivantes(self):
        did = self._dossier()
        self.e.ajouter_preuve(did, "H1", P1, "pour")
        self.e.ajouter_preuve(did, "H1", P2, "pour")
        c = self.e.classer(did)
        self.assertTrue(c["classement_non_concluant"])
        self.assertEqual(c["classement"][0]["id"], "H1")  # en tête malgré tout
        self.assertFalse(c["soutien_faible"])

    def test_classer_soutien_faible_signale(self):
        did = self._dossier()
        c = self.e.classer(did)
        self.assertTrue(c["soutien_faible"])  # aucune preuve → soutien 0 < 1.0

    def test_preuves_necessaires_et_discriminants(self):
        did = self.e.ouvrir_dossier(
            [self.fait_pluie],
            [{"enonce": "H pluie", "predictions": ["flaque", "ciel couvert"]},
             {"enonce": "H arrosoir", "predictions": ["flaque"]}])
        self.e.ajouter_preuve(did, "H1", P1, "pour")
        necess = {n["hypothese"]: n for n in self.e.preuves_necessaires(did)}
        self.assertEqual(necess["H1"]["discriminants_possibles"], ["ciel couvert"])
        self.assertEqual(necess["H2"]["discriminants_possibles"], [])
        self.assertIn("preuves pour : 0/2", necess["H2"]["manquants"])
        self.assertIn("éliminer ou départager : H1", necess["H2"]["manquants"])

    # ---------- refus de conclusion ----------
    def test_conclure_refuse_hypotheses_vivantes(self):
        did = self._dossier()
        self.e.ajouter_preuve(did, "H1", P1, "pour")
        self.e.ajouter_preuve(did, "H1", P2, "pour")
        with self.assertRaises(ErreurConclusionInsuffisante) as ctx:
            self.e.conclure(did)
        self.assertTrue(any("vivantes" in r for r in ctx.exception.raisons))

    def test_conclure_refuse_soutien_insuffisant(self):
        did = self._dossier()
        self.e.eliminer(did, "H2", P3, "prédiction non vérifiée")
        with self.assertRaises(ErreurConclusionInsuffisante) as ctx:  # 0 preuve pour H1
            self.e.conclure(did)
        self.assertIn("preuves pour : 0/2", ctx.exception.raisons)
        self.assertIn("sources distinctes pour : 0/2", ctx.exception.raisons)

    def test_conclure_accepte_apres_elimination_et_soutien_suffisant(self):
        did = self._dossier()
        self.e.eliminer(did, "H2", P3, "prédiction non vérifiée")
        self.e.ajouter_preuve(did, "H1", P1, "pour")
        self.e.ajouter_preuve(did, "H1", P2, "pour")
        conclusion = self.e.conclure(did)
        self.assertEqual((conclusion["statut"], conclusion["niveau"]),
                         ("hypothese_mieux_soutenue", "provisoire"))
        self.assertTrue(conclusion["jamais_un_fait"])
        self.assertEqual(conclusion["concurrentes_eliminees"], ["H2"])
        d = self.e.consulter_dossier(did)
        self.assertEqual((d["statut"], d["historique"][-1]["operation"]), ("conclu", "conclusion"))

    def test_conclusion_jamais_un_fait(self):
        did = self._dossier()
        self.e.eliminer(did, "H2", P3, "prédiction non vérifiée")
        self.e.ajouter_preuve(did, "H1", P1, "pour")
        self.e.ajouter_preuve(did, "H1", P2, "pour")
        conclusion = self.e.conclure(did)
        self.assertNotEqual(conclusion["statut"], "fait")          # jamais un fait
        self.assertNotEqual(conclusion["statut"], "validee")       # vocabulaire e1 respecté
        self.assertEqual(conclusion["statut"], "hypothese_mieux_soutenue")

    def test_conclure_aucune_vivante_refuse(self):
        did = self._dossier()
        self.e.eliminer(did, "H1", P1, "réfutée")
        self.e.eliminer(did, "H2", P2, "réfutée")
        with self.assertRaises(ErreurConclusionInsuffisante):
            self.e.conclure(did)

    def test_conclure_deja_conclu_refuse(self):
        did = self._dossier()
        self.e.eliminer(did, "H2", P3, "prédiction non vérifiée")
        self.e.ajouter_preuve(did, "H1", P1, "pour")
        self.e.ajouter_preuve(did, "H1", P2, "pour")
        self.e.conclure(did)
        with self.assertRaises(ErreurQuestions):
            self.e.conclure(did)
        with self.assertRaises(ErreurQuestions):
            self.e.eliminer(did, "H1", P1, "dossier clos")

    # ---------- fait / hypothèse / déduction ----------
    def test_statut_epistemique(self):
        self.assertEqual(self.e.statut_epistemique(self.fait_pluie), "fait")
        self.assertEqual(self.e.statut_epistemique(self.hyp_sol), "hypothese")
        self.m.refuter(self.hyp_arro, "contredite par observation", "comité interne")
        self.assertEqual(self.e.statut_epistemique(self.hyp_arro), "refute")

    def test_faits_disponibles_exclusif(self):
        faits = self.e.faits_disponibles()
        self.assertEqual([f["id"] for f in faits], [self.fait_pluie])

    def test_deduction_depuis_faits_solide_mais_jamais_un_fait(self):
        xid = self.e.deduire([self.fait_pluie, self.fait_pluie],
                             "toute pluie intense mouille un sol perméable",
                             "le sol est mouillé")
        d = [x for x in self.e.lister_deductions() if x["id"] == xid][0]
        self.assertEqual(d["statut"], "deduction_solide")   # ≠ fait, même avec des faits
        self.assertNotIn("fait", d["statut"])
        self.assertEqual(d["statuts_premisses"], {self.fait_pluie: "validee"})

    def test_deduction_avec_hypothese_speculative(self):
        xid = self.e.deduire([self.fait_pluie, self.hyp_sol],
                             "si sol mouillé et pluie, alors écoulement",
                             "écoulement probable")
        d = [x for x in self.e.lister_deductions() if x["id"] == xid][0]
        self.assertEqual(d["statut"], "deduction_speculative")

    def test_deduction_premisse_refutee_ou_inconnue_refusee(self):
        self.m.refuter(self.hyp_arro, "x", "s")
        with self.assertRaises(ErreurQuestions):
            self.e.deduire([self.hyp_arro], "règle", "conclusion")
        with self.assertRaises(ErreurQuestions):
            self.e.deduire(["E-9999"], "règle", "conclusion")
        with self.assertRaises(ErreurQuestions):
            self.e.deduire([], "règle", "conclusion")

    def test_deduction_regle_et_conclusion_obligatoires(self):
        with self.assertRaises(ErreurQuestions):
            self.e.deduire([self.fait_pluie], "  ", "c")
        with self.assertRaises(ErreurQuestions):
            self.e.deduire([self.fait_pluie], "r", "")

    # ---------- lacunes ----------
    def test_identifier_lacunes(self):
        uid = self.e.declarer_inconnue("origine exacte de l'eau")
        lacunes = self.e.identifier_lacunes()
        self.assertIn(self.hyp_sol, lacunes["hypotheses_faibles"])   # confiance 0.4 < 0.5
        self.assertNotIn(self.hyp_arro, lacunes["hypotheses_faibles"])
        self.assertIn(uid, lacunes["inconnues_ouvertes"])
        rid = self.r.ajouter("CAUSALITE", self.fait_pluie, self.hyp_sol, [P1],
                             mecanisme="écoulement")
        lacunes2 = self.e.identifier_lacunes()  # recalcul APRÈS l'ajout
        self.assertIn(rid, lacunes2["relations_a_documenter"])

    # ---------- intégrité / persistance ----------
    def test_verifier_integrite_ok(self):
        did = self._dossier()
        self.e.ajouter_preuve(did, "H1", P1, "pour")
        self.e.declarer_inconnue("sujet Z")
        self.e.generer_questions()
        rapport = self.e.verifier_integrite()
        self.assertTrue(rapport["ok"], rapport["problemes"])

    def test_integrite_detecte_ancrage_manquant(self):
        self.e.generer_questions()
        self.m._entries.pop(self.hyp_arro)  # suppression simulée hors méthodes
        rapport = self.e.verifier_integrite()
        self.assertFalse(rapport["ok"])
        self.assertTrue(any("ancrage e1 manquant" in p for p in rapport["problemes"]))

    def test_integrite_detecte_chaine_rompue(self):
        did = self._dossier()
        self.e.ajouter_preuve(did, "H1", P1, "pour")
        self.e._dossiers[did]["historique"][0]["operation"] = "pirate"  # falsification simulée
        rapport = self.e.verifier_integrite()
        self.assertFalse(rapport["ok"])
        self.assertTrue(any("chaîne d'historique rompue" in p for p in rapport["problemes"]))

    def test_export_import_roundtrip(self):
        did = self._dossier()
        self.e.eliminer(did, "H2", P3, "prédiction non vérifiée")
        self.e.ajouter_preuve(did, "H1", P1, "pour")
        self.e.ajouter_preuve(did, "H1", P2, "pour")
        self.e.conclure(did)
        self.e.declarer_inconnue("sujet W")
        self.e.generer_questions()
        self.e.deduire([self.fait_pluie], "règle test", "conclusion test")
        with tempfile.TemporaryDirectory() as tmp:
            chemin = os.path.join(tmp, "questions.json")
            self.e.exporter(chemin)
            e2 = MoteurQuestionsHypotheses.charger(chemin, self.m, self.r)
            self.assertEqual(e2.stats(), self.e.stats())
            self.assertTrue(e2.verifier_integrite()["ok"])
            self.assertEqual(e2.consulter_dossier(did), self.e.consulter_dossier(did))
            self.assertEqual(e2.conclure.__self__._next["D"], 2)  # compteur conservé

    def test_import_refuse_fichier_altere(self):
        did = self._dossier()
        self.e.ajouter_preuve(did, "H1", P1, "pour")
        with tempfile.TemporaryDirectory() as tmp:
            chemin = os.path.join(tmp, "questions.json")
            self.e.exporter(chemin)
            doc = json.load(open(chemin, encoding="utf-8"))
            doc["dossiers"]["D-0001"]["statut"] = "conclu"
            json.dump(doc, open(chemin, "w", encoding="utf-8"))
            with self.assertRaises(ErreurQuestions):
                MoteurQuestionsHypotheses.charger(chemin, self.m, self.r)

    def test_id_dossier_continu_apres_import(self):
        did = self._dossier()
        with tempfile.TemporaryDirectory() as tmp:
            chemin = os.path.join(tmp, "questions.json")
            self.e.exporter(chemin)
            e2 = MoteurQuestionsHypotheses.charger(chemin, self.m, self.r)
            did2 = e2.ouvrir_dossier([self.fait_pluie],
                                     [{"enonce": "x"}, {"enonce": "y"}])
            self.assertEqual(did2, "D-0002")

    def test_support_relations_optionnel(self):
        e = MoteurQuestionsHypotheses(self.m)  # sans e2 : fonctionne, sans questions de relations
        questions = e.generer_questions()
        self.assertFalse([q for q in questions if q["type"].startswith(("documentation",
                                                                        "arbitrage_relation"))])
        with self.assertRaises(ErreurQuestions):
            MoteurQuestionsHypotheses("pas une mémoire")


if __name__ == "__main__":
    unittest.main(verbosity=2)
