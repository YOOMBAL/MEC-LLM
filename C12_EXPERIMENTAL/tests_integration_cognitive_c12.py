# -*- coding: utf-8 -*-
"""Tests C12 — intégration cognitive (unitaires + intégration e1–e7).
Chaque test porte une capacité du mandat §4/§6/§10 — aucune capacité n'est
déclarée acquise « parce que le module existe » : les verdicts viennent des
campagnes ; ces tests établissent les mécanismes."""
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, "/home/user/MEC-LLM/ESPACE_EXP_E")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from memoire_connaissances_e1 import MemoireConnaissances
from relations_typees_e2 import MemoireRelations
from questions_hypotheses_e3 import MoteurQuestionsHypotheses
from decisions_e6 import RegistreDecisions
from memoire_longue_e7 import MemoireLongue
from integration_cognitive_c12 import (ComprehensionSituation, MoteurCognitif,
                                       MoteurDeduction, Raisonnement, ErreurCognitif,
                                       creer_conditions, _pred)

TEXTE_SITUATION = """OBJET: Rex le chien
FAIT: Rex appartient aux animaux domestiques
CONTRAINTE: tous les animaux domestiques doivent être vaccinés
TEMPORALITE: examen vétérinaire en semaine 12
QUESTION: doit_vacciner(Rex)?"""


def environnement():
    """Environnement e1–e7 neuf (aucun fichier réel touché)."""
    m = MemoireConnaissances()
    r = MemoireRelations(m)
    e3 = MoteurQuestionsHypotheses(m, r)
    e6 = RegistreDecisions(m)
    e7 = MemoireLongue(m, r, decisions=e6)
    return m, r, e3, e6, e7


REGLES_VETO = [{"id": "R-VETO-1", "version": 1,
                "si": ["appartient(?X,animaux_domestiques)"],
                "alors": "doit_vacciner(?X)", "mode": "suffisante",
                "notes": "contrainte : tout animal domestique vacciné"}]
TRANSITIFS = [{"predicat": "plus_fort",
               "justification": "relation d'ordre total déclarée (démo)"}]


def charger_connaissance(e7, m, predicat, enonce, source, confiance, statut="validee"):
    return m.ajouter("fait", {"predicat": predicat, "enonce": enonce}, source,
                     confiance, statut=statut)


class BaseC12(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="tests_c12_")
        self.m, self.r, self.e3, self.e6, self.e7 = environnement()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def peupler(self):
        """Connaissances de démonstration dans e1/e7 (statuts réels)."""
        charger_connaissance(self.e7, self.m, "appartient(Rex,animaux_domestiques)",
                             "Rex appartient aux animaux domestiques",
                             "registre-élevage", 0.9)
        charger_connaissance(self.e7, self.m,
                             "appartient(Felix,animaux_domestiques)",
                             "Felix appartient aux animaux domestiques",
                             "registre-élevage", 0.9)


# --------------------------------------------------- §4.1 compréhension
class TestsComprehension(BaseC12):
    def test_representation_complete_avec_justifications(self):
        s = ComprehensionSituation("DEMO-001", TEXTE_SITUATION, objectif="décider")
        rep = s.representer()
        self.assertEqual(rep["identifiant"], "DEMO-001")
        self.assertEqual(len(rep["objets"]), 1)
        self.assertEqual(len(rep["contraintes"]), 1)
        self.assertEqual(len(rep["temporalite"]), 1)
        self.assertEqual(rep["cible"]["predicat"], _pred("doit_vacciner(Rex)"))
        self.assertEqual(rep["justifications"]["2"], "FAIT: Rex appartient aux "
                         "animaux domestiques")

    def test_inconnues_et_ambiguites_conserves(self):
        texte = """OBJET: capteur C12
FAIT: la mesure du capteur C12 est 42
AMBIGU: le propriétaire a parlé d'un vaccin | ou d'un vermifuge
INCONNU: statut vaccinal actuel de Rex
QUESTION: doit_vacciner(Rex)?"""
        s = ComprehensionSituation("DEMO-002", texte)
        self.assertEqual(len(s.inconnues), 1)
        self.assertEqual(len(s.ambiguites), 1)
        self.assertEqual(len(s.ambiguites[0]["lectures"]), 2)
        rep = s.representer()
        self.assertEqual(len(rep["inconnues"]), 1)

    def test_anti_invention_fragment_sans_type_refuse(self):
        with self.assertRaises(ErreurCognitif):
            ComprehensionSituation("DEMO-003", "Rex est un chien sans type")
        with self.assertRaises(ErreurCognitif):
            ComprehensionSituation("DEMO-004", "INVENTE: un fait qui n'existe pas")

    def test_ambigu_sans_deux_lectures_refuse(self):
        with self.assertRaises(ErreurCognitif):
            ComprehensionSituation("DEMO-005", "AMBIGU: une seule lecture")

    def test_aucune_invention_invariant(self):
        s = ComprehensionSituation("DEMO-006", TEXTE_SITUATION)
        rep = s.representer()
        self.assertTrue(rep["aucune_invention"])
        self.assertTrue(all(v for v in rep["justifications"].values()))


# --------------------------------------------------- §4.4 moteur de déduction
class TestsMoteurDeduction(BaseC12):
    def test_regles_existantes_seulement(self):
        d = MoteurDeduction(self.r)
        with self.assertRaises(ErreurCognitif):
            d.appliquer_regle_unique("R-INTROUVABLE", set())

    def test_implication_simple(self):
        d = MoteurDeduction(self.r)
        d.declarer_regle("R-1", 1, ["appartient(?X,animaux_domestiques)"],
                         "doit_vacciner(?X)")
        f = d.appliquer_regle_unique("R-1",
                                     {("appartient", ("Rex", "animaux_domestiques"))})
        self.assertEqual(f, ("doit_vacciner", ("Rex",)))

    def test_conjonction_avec_variables_partagees(self):
        d = MoteurDeduction(self.r)
        d.declarer_regle("R-2", 1, ["parent(?X,?Y)", "parent(?Y,?Z)"],
                         "grand_parent(?X,?Z)")
        f = d.appliquer_regle_unique("R-2", {("parent", ("a", "b")),
                                             ("parent", ("b", "c"))})
        self.assertEqual(f, ("grand_parent", ("a", "c")))

    def test_disjonction_deux_regles_independantes(self):
        d = MoteurDeduction(self.r)
        d.declarer_regle("R-A", 1, ["feu(?X)"], "chaud(?X)")
        d.declarer_regle("R-B", 1, ["glace(?X)"], "froid(?X)")
        faits = {("feu", ("braise",)), ("glace", ("neige",))}
        self.assertEqual(d.appliquer_regle_unique("R-A", faits),
                         ("chaud", ("braise",)))
        self.assertEqual(d.appliquer_regle_unique("R-B", faits),
                         ("froid", ("neige",)))

    def test_transitivite_declaree_appliquee(self):
        d = MoteurDeduction(self.r)
        d.declarer_transitivite("plus_fort", "ordre total déclaré")
        faits, niveaux = d.chainer({("plus_fort", ("A", "B")),
                                    ("plus_fort", ("B", "C"))}, {},
                                   Raisonnement("T"))
        self.assertIn(("plus_fort", ("A", "C")), faits)

    def test_transitivite_non_declaree_refusee(self):
        d = MoteurDeduction(self.r)  # "plus_fort" PAS déclaré transitif
        faits, _ = d.chainer({("plus_fort", ("A", "B")), ("plus_fort", ("B", "C"))},
                             {}, Raisonnement("T"))
        self.assertNotIn(("plus_fort", ("A", "C")), faits)

    def test_causalite_documentee_autorisee(self):
        c1 = self.m.ajouter("fait", {"predicat": "cause(surcharge,coupure)",
                                     "enonce": "la surcharge cause la coupure"},
                            "expert", 0.9, statut="validee")
        c2 = self.m.ajouter("fait", {"predicat": "etat(coupure,observee)",
                                     "enonce": "une coupure est observée"},
                            "expert", 0.9, statut="validee")
        rid = self.r.ajouter("CAUSALITE", c1, c2,
                             [{"description": "mécanisme électrique : la surcharge "
                               "chauffe le fusible jusqu'à fusion",
                               "source": "expert-electricite", "confiance": 0.95},
                              {"description": "mesures d'intensité avant coupure "
                               "sur 12 incidents", "source": "journal-mesures",
                               "confiance": 0.9}],
                             mecanisme="surcharge chauffe le fusible")
        # liaison révisée de façon TRACÉE : la connaissance porte sa relation e2
        self.m.reviser(c1, contenu={"predicat": "cause(surcharge,coupure)",
                                    "enonce": "la surcharge cause la coupure",
                                    "origine_relation": rid},
                       motif="liaison à la relation documentée", source="expert")
        d = MoteurDeduction(self.r)
        d.declarer_regle("R-CAU", 1, ["cause(?X,?Y)"], "risque_coupure(?Y)",
                         mode="causale")
        conn = {"statut": "validee", "origine_relation": rid}
        faits, _ = d.chainer({("cause", ("surcharge", "coupure"))},
                             {("cause(surcharge,coupure)"): conn},
                             Raisonnement("CAU"))
        self.assertIn(("risque_coupure", ("coupure",)), faits)

    def test_association_ne_duit_jamais_une_causalite(self):
        c1 = self.m.ajouter("fait", {"predicat": "cause(a,b)", "enonce":
                            "a et b co-observés"}, "observateur", 0.5)
        c2 = self.m.ajouter("fait", {"predicat": "observé(b)", "enonce":
                            "b est observé"}, "observateur", 0.5)
        self.r.ajouter("ASSOCIATION", c1, c2, [{"description": "co-observation",
                                                "source": "observateur",
                                                "confiance": 0.5}])
        d = MoteurDeduction(self.r)
        d.declarer_regle("R-CAU", 1, ["cause(?X,?Y)"], "risque(?Y)", mode="causale")
        raz = Raisonnement("ASSO")
        faits, _ = d.chainer({("cause", ("a", "b"))},
                             {("cause(a,b)"): {"statut": "validee"}}, raz)
        self.assertNotIn(("risque", ("b",)), faits)
        self.assertTrue(any("association" in ref["motif"] or "causalité" in
                            ref["motif"] for ref in raz.refus))

    def test_versions_de_regles_tracees(self):
        d = MoteurDeduction(self.r)
        d.declarer_regle("R-V", 3, ["a(?X)"], "b(?X)")
        raz = Raisonnement("V")
        d.chainer({("a", ("x",))}, {("a(x)"): {"statut": "validee"}}, raz)
        self.assertEqual(raz.etapes[0]["version_regle"], 3)
        self.assertEqual(raz.etapes[0]["regle"], "R-V")


# --------------------------------------------------- §4.3 raisonnement
class TestsRaisonnement(BaseC12):
    def test_conclusion_rejouable_depuis_premisses(self):
        d = MoteurDeduction(self.r)
        d.declarer_regle("R-1", 1, ["appartient(?X,ad)"], "doit_vacciner(?X)")
        raz = Raisonnement("RJ")
        faits = {("appartient", ("Rex", "ad"))}
        d.chainer(faits, {("appartient(Rex,ad)"): {"statut": "validee"}}, raz)
        raz.conclure(("doit_vacciner", ("Rex",)), "deduction")
        resultat = raz.rejouer(faits, d)
        self.assertTrue(resultat["rejoue"])
        self.assertEqual(resultat["conclusion"], "doit_vacciner(Rex)")

    def test_certitude_plafonnee_hypothese_provisoire(self):
        d = MoteurDeduction(self.r)
        d.declarer_regle("R-1", 1, ["appartient(?X,ad)"], "doit_vacciner(?X)")
        raz = Raisonnement("CP")
        faits = {("appartient", ("Rex", "ad"))}
        faits, niveaux = d.chainer(faits, {("appartient(Rex,ad)"):
                                           {"statut": "hypothese"}}, raz)
        self.assertEqual(niveaux["doit_vacciner(Rex)"], "supposition")

    def test_hypothese_ne_devient_jamais_fait_valide(self):
        """Une chaîne déduite depuis une prémisse « hypothese » ne produit jamais
        fait_verifie/deduction — conversion interdite par construction."""
        d = MoteurDeduction(self.r)
        d.declarer_regle("R-1", 1, ["a(?X)"], "b(?X)")
        d.declarer_regle("R-2", 1, ["b(?X)"], "c(?X)")
        faits = {("a", ("x",))}
        faits, niveaux = d.chainer(faits, {("a(x)"): {"statut": "hypothese"}},
                                   Raisonnement("NV"))
        self.assertEqual(niveaux["c(x)"], "supposition")
        self.assertNotIn(niveaux["c(x)"], ("deduction", "fait_verifie"))

    def test_rejouer_detecte_une_alteration(self):
        raz = Raisonnement("ALT")
        d = MoteurDeduction(self.r)
        d.declarer_regle("R-1", 1, ["a(?X)"], "b(?X)")
        d.chainer({("a", ("x",))}, {("a(x)"): {"statut": "validee"}}, raz)
        raz.conclure(("b", ("x",)), "deduction")
        raz.etapes[0]["inference"] = "b(y)"  # altération volontaire
        self.assertFalse(raz.rejouer({("a", ("x",))}, d)["rejoue"])


# ------------------------------------------------- §4.2 + §6 récupération
class TestsRecuperationEtConditions(BaseC12):
    def test_recuperation_avec_justification_et_statut(self):
        self.peupler()
        regles = [dict(REGLES_VETO[0], version=1)]
        c = MoteurCognitif(self.m, self.r, memoire_longue=self.e7, regles=regles,
                           mode_recuperation="normale")
        s = ComprehensionSituation("REC-1", TEXTE_SITUATION)
        connues, contradictions = c.recuperer_pour(s)
        self.assertTrue(connues)
        self.assertTrue(all(x["justification"] and x["statut"] and
                            "identifiant" in x for x in connues))

    def test_pertinence_n_est_pas_la_verite(self):
        """Une connaissance RÉFUTÉE est récupérée (pertinence possible) mais ne
        fournit jamais un fait actif."""
        eid = charger_connaissance(self.e7, self.m,
                                   "appartient(Rex,animaux_domestiques)",
                                   "Rex appartient aux animaux domestiques",
                                   "registre", 0.9)
        self.m.refuter(eid, "réfutation de contrôle", "arbitre")
        regles = [dict(REGLES_VETO[0], version=1)]
        c = MoteurCognitif(self.m, self.r, memoire_longue=self.e7, regles=regles,
                           mode_recuperation="normale")
        s = ComprehensionSituation("REC-2", TEXTE_SITUATION)
        reponse = c.repondre(s)
        connues, _ = c.recuperer_pour(s)
        self.assertTrue(any(x["statut"] == "refutee" for x in connues))
        self.assertEqual(reponse["modalite"], "aucune_conclusion_justifiee")

    def test_anti_confirmation_cherche_les_contradictions(self):
        k1 = charger_connaissance(self.e7, self.m, "vaccin(Rex,rage)",
                                  "Rex a reçu le vaccin rage", "veto-A", 0.9)
        k2 = charger_connaissance(self.e7, self.m, "vaccin(Rex,vermifuge)",
                                  "Rex a reçu le vermifuge", "veto-B", 0.9)
        self.r.ajouter("ASSOCIATION", k1, k2, [{"description": "liés au dossier",
                                                "source": "veto-A",
                                                "confiance": 0.8}])
        self.r.ajouter("NEGATION_ASSOCIATION", k1, k2,
                       [{"description": "les deux comptes rendus ne peuvent pas "
                         "être vrais ensemble", "source": "contrôle",
                         "confiance": 0.9}], forcer=True)
        c = MoteurCognitif(self.m, self.r, memoire_longue=self.e7,
                           mode_recuperation="normale")
        s = ComprehensionSituation("REC-3",
                                   "OBJET: Rex\nQUESTION: vaccin(Rex,rage)?")
        connues, contradictions = c.recuperer_pour(s)
        self.assertTrue(contradictions, "l'anti-confirmation doit trouver les "
                        "contradicteurs")
        reponse = c.repondre(s)
        self.assertEqual(reponse["modalite"], "contradiction_non_resolue")

    def test_comparaison_avec_sans_memoire(self):
        """§6 — même moteur, mêmes règles : C conclut, A et B ne déduisent pas."""
        self.peupler()
        regles = [dict(REGLES_VETO[0], version=1)]
        conditions = creer_conditions(self.m, self.r, memoire_longue=self.e7,
                                      regles=regles)
        s = ComprehensionSituation("COMP-1", TEXTE_SITUATION)
        a = conditions["A"].repondre(ComprehensionSituation("COMP-1", TEXTE_SITUATION))
        b = conditions["B"].repondre(ComprehensionSituation("COMP-1", TEXTE_SITUATION))
        c = conditions["C"].repondre(ComprehensionSituation("COMP-1", TEXTE_SITUATION))
        self.assertEqual(c["modalite"], "conclusion")
        self.assertEqual(a["modalite"], "aucune_conclusion_justifiee")
        self.assertEqual(b["modalite"], "aucune_conclusion_justifiee")
        self.assertEqual(a["recuperations"], 0)

    def test_modes_inconnus_refuses(self):
        with self.assertRaises(ErreurCognitif):
            MoteurCognitif(self.m, self.r, mode_recuperation="triche")


# ------------------------------------------------ §4.5 modalités de réponse
class TestsModalites(BaseC12):
    def test_informations_insuffisantes(self):
        texte = TEXTE_SITUATION + "\nINCONNU: statut vaccinal actuel de Rex"
        c = MoteurCognitif(self.m, self.r,
                           regles=[dict(REGLES_VETO[0], version=1)],
                           mode_recuperation="aucune_memoire")
        reponse = c.repondre(ComprehensionSituation("M-1", texte))
        self.assertEqual(reponse["modalite"], "informations_insuffisantes")

    def test_plusieurs_explications_possibles(self):
        texte = """OBJET: la parcelle B
AMBIGU: jaunissement par manque d'eau | jaunissement par nématodes
QUESTION: cause_jaunissement(parcelle_B)?"""
        c = MoteurCognitif(self.m, self.r, mode_recuperation="aucune_memoire")
        reponse = c.repondre(ComprehensionSituation("M-2", texte))
        self.assertEqual(reponse["modalite"], "plusieurs_explications_possibles")

    def test_info_ancienne_vs_nouvelle_jamais_la_plus_recente_auto(self):
        """EXP D — deux ENTRÉES séparées, même prédicat, valeurs différentes :
        aucune préférence automatique pour la récente (ancien ≠ faux,
        récent ≠ vrai) → plusieurs explications possibles."""
        charger_connaissance(self.e7, self.m, "mesure(temperature,lundi,22)",
                             "température mesurée lundi : 22", "sonde-A", 0.9)
        charger_connaissance(self.e7, self.m, "mesure(temperature,vendredi,25)",
                             "température mesurée vendredi : 25", "sonde-A", 0.9)
        c = MoteurCognitif(self.m, self.r, memoire_longue=self.e7,
                           mode_recuperation="normale")
        s = ComprehensionSituation(
            "D-1", "OBJET: sonde-A\nQUESTION: mesure(temperature,semaine,valeur)?")
        reponse = c.repondre(s)
        self.assertEqual(reponse["modalite"], "plusieurs_explications_possibles")
        self.assertIn("ancien ≠ faux", reponse["explication"])

    def test_aucune_conclusion_justifiee(self):
        c = MoteurCognitif(self.m, self.r, mode_recuperation="aucune_memoire")
        reponse = c.repondre(ComprehensionSituation("M-3", TEXTE_SITUATION))
        self.assertEqual(reponse["modalite"], "aucune_conclusion_justifiee")
        self.assertIn("aucune règle déclarée", reponse["explication"])

    def test_conclusion_provisoire_via_memoire_hypothese(self):
        charger_connaissance(self.e7, self.m, "appartient(Rex,animaux_domestiques)",
                             "Rex appartient aux animaux domestiques",
                             "registre", 0.5, statut="hypothese")
        c = MoteurCognitif(self.m, self.r,
                           regles=[dict(REGLES_VETO[0], version=1)],
                           memoire_longue=self.e7, mode_recuperation="normale")
        reponse = c.repondre(ComprehensionSituation("M-4", TEXTE_SITUATION))
        self.assertEqual(reponse["modalite"], "conclusion_provisoire")
        self.assertEqual(reponse["conclusion"]["niveau"], "conclusion_provisoire")

    def test_refus_justifie_est_un_resultat_correct(self):
        """Les 6 modalités existent et un refus justifié porte son explication."""
        c = MoteurCognitif(self.m, self.r, mode_recuperation="aucune_memoire")
        reponse = c.repondre(ComprehensionSituation("M-5", TEXTE_SITUATION))
        self.assertIn(reponse["modalite"],
                      ("informations_insuffisantes", "plusieurs_explications_possibles",
                       "contradiction_non_resolue", "conclusion_provisoire",
                       "aucune_conclusion_justifiee", "conclusion"))
        self.assertTrue(reponse["explication"])


# ------------------------------------------------- §4.7 autocorrection
class TestsAutocorrection(BaseC12):
    def test_conclusion_trop_affirmative_detectee_et_corrigee(self):
        c = MoteurCognitif(self.m, self.r,
                           regles=[dict(REGLES_VETO[0], version=1)],
                           mode_recuperation="aucune_memoire")
        # situation AVEC prédicat situé : une déduction réelle à examiner
        s = ComprehensionSituation("AC-1",
                                   "PRED: appartient(Rex,animaux_domestiques)\n"
                                   "QUESTION: doit_vacciner(Rex)?")
        reponse = c.repondre(s)
        assert reponse["raisonnement"]["etapes"], "le cas doit déduire quelque chose"
        # fabrication contrôlée : forcer un niveau « conclusion » avec une prémisse
        # « fait_enregistre » (ce qu'aucun chemin normal ne devrait produire)
        reponse["raisonnement"]["etapes"][0]["niveau"] = "fait_enregistre"
        reponse["conclusion"] = {"cle": "doit_vacciner(Rex)",
                                 "niveau": "conclusion"}
        reponse["modalite"] = "conclusion"
        auto = c.verifier(reponse)
        types = [a["type"] for a in auto["anomalies"]]
        self.assertIn("conclusion_trop_affirmative", types)
        record = c.corriger(reponse, s)
        self.assertTrue(record["corrections"])
        self.assertEqual(reponse["modalite"], "conclusion_provisoire")
        self.assertEqual(c.historique_corrections[-1]["avant"]["niveau"],
                         "conclusion")

    def test_raisonnement_sain_sans_fausse_anomalie(self):
        c = MoteurCognitif(self.m, self.r,
                           regles=[dict(REGLES_VETO[0], version=1)],
                           mode_recuperation="aucune_memoire")
        s = ComprehensionSituation("AC-2", TEXTE_SITUATION)
        reponse = c.repondre(s)
        auto = c.verifier(reponse)
        self.assertEqual(auto["nb"], 0, "aucune fausse alerte sur un raisonnement "
                         "sain")

    def test_connaissance_obsolete_detectee(self):
        c = MoteurCognitif(self.m, self.r, mode_recuperation="aucune_memoire")
        reponse = c.repondre(ComprehensionSituation("AC-3", TEXTE_SITUATION))
        reponse["raisonnement"]["etapes"].append(
            {"index": 99, "premisses": ["appartient(Rex,animaux_domestiques)"],
             "connaissances": [{"identifiant": "E-999", "statut": "refutee"}],
             "regle": "R-FAB", "version_regle": 1,
             "inference": "doit_vacciner(Rex)", "niveau": "deduction"})
        auto = c.verifier(reponse)
        types = [a["type"] for a in auto["anomalies"]]
        self.assertIn("connaissance_obsolete", types)
        self.assertTrue(any("E-999" in a["cause"] for a in auto["anomalies"]))


# --------------------------------- §4.6 apprentissage + intégration e1–e7 (§10)
class TestsApprentissageEtIntegration(BaseC12):
    def test_apprentissage_trace_avec_comparaison(self):
        self.peupler()
        c = MoteurCognitif(self.m, self.r, regles=[dict(REGLES_VETO[0], version=1)],
                           memoire_longue=self.e7, mode_recuperation="normale")
        s = ComprehensionSituation("AP-1", TEXTE_SITUATION)
        reponse = c.repondre(s)
        apprentissage = c.apprendre(s, reponse, "doit_vacciner(Rex)", "banc-dev")
        self.assertTrue(apprentissage["comparaison"]["concordance"])
        # proposition d'amélioration : HYPOTHÈSE, jamais validée automatiquement
        prop = self.m.consulter(apprentissage["proposition"])
        self.assertEqual(prop["statut"], "hypothese")
        self.assertEqual(prop["contenu"]["type"], "proposition_amelioration")

    def test_erreur_enregistree_si_prediction_fausse(self):
        c = MoteurCognitif(self.m, self.r, mode_recuperation="aucune_memoire")
        s = ComprehensionSituation("AP-2", TEXTE_SITUATION)
        reponse = c.repondre(s)  # aucune règle → refus
        apprentissage = c.apprendre(s, reponse, "doit_vacciner(Rex)", "banc-dev")
        self.assertFalse(apprentissage["comparaison"]["concordance"])
        self.assertIsNotNone(apprentissage["erreur"])
        err = self.m.consulter(apprentissage["erreur"])
        self.assertEqual(err["type"], "erreur")
        # lien e2 DEPENDANCE entre l'analyse et la proposition
        liens = self.r.chercher(id_entree=apprentissage["erreur"])
        self.assertTrue(any(x["type"] == "DEPENDANCE" and
                            x["cible_id"] == apprentissage["proposition"]
                            for x in liens))

    def test_reutilisation_apres_redemarrage(self):
        """EXP E (§5) — apprendre, fermer, recharger, réutiliser."""
        self.peupler()
        c = MoteurCognitif(self.m, self.r, regles=[dict(REGLES_VETO[0], version=1)],
                           memoire_longue=self.e7, mode_recuperation="normale")
        s = ComprehensionSituation("AP-3", TEXTE_SITUATION)
        reponse = c.repondre(s)
        self.assertEqual(reponse["modalite"], "conclusion")
        c.apprendre(s, reponse, "doit_vacciner(Rex)", "banc-dev")
        dossier = os.path.join(self.tmp, "reprise")
        os.mkdir(dossier)
        chemins = {k: os.path.join(dossier, k + ".json")
                   for k in ("memoire", "relations", "e7")}
        self.m.exporter(chemins["memoire"])
        self.r.exporter(chemins["relations"])
        self.e7.exporter(chemins["e7"])
        del self.m, self.r, self.e3, self.e6, self.e7
        m2 = MemoireConnaissances.charger(chemins["memoire"])
        r2 = MemoireRelations.charger(chemins["relations"], m2)
        e7_2 = MemoireLongue.charger(chemins["e7"], m2, r2)
        c2 = MoteurCognitif(m2, r2, regles=[dict(REGLES_VETO[0], version=1)],
                            memoire_longue=e7_2, mode_recuperation="normale")
        s2 = ComprehensionSituation("AP-3-apres-redemarrage",
                                    "OBJET: Rex le chien\n"
                                    "FAIT: Rex appartient aux animaux domestiques\n"
                                    "QUESTION: doit_vacciner(Rex)?")
        reponse2 = c2.repondre(s2)
        self.assertEqual(reponse2["modalite"], "conclusion")
        self.assertTrue(reponse2["recuperations"], "la connaissance apprise doit "
                        "être retrouvée après redémarrage")
        self.assertTrue(any(x["statut"] == "validee" for x in c2.recuperer_pour(s2)[0]))

    def test_integration_identifiants_preserves(self):
        """§10 — le moteur crée dans e1/e2 avec les identifiants e1 préfixés et
        n'écrase rien ; e7 reste consultable."""
        avant = self.m.nb()
        c = MoteurCognitif(self.m, self.r, regles=[dict(REGLES_VETO[0], version=1)],
                           memoire_longue=self.e7, mode_recuperation="normale")
        s = ComprehensionSituation("INT-1", TEXTE_SITUATION)
        c.repondre(s)
        c.apprendre(s, c.repondre(s), "doit_vacciner(Rex)", "banc")
        self.assertGreater(self.m.nb(), avant)
        for e in self.m.chercher():
            self.assertTrue(e["id"].startswith("E-"))
            self.assertIn(e["type"], ("identite", "definition", "fait", "relation",
                                      "regle", "methode", "experience", "erreur",
                                      "decision", "source"))


# --------------------------------------- EXP H : calcul et raisonnement quantitatif
class TestsCalcul(BaseC12):
    def test_somme_exacte(self):
        d = MoteurDeduction(self.r)
        d.declarer_regle_calcul("C-SOM", 1, ["valeur(?T,?a)", "valeur(?T2,?b)"],
                                "total", ("?T", "?T2"), "+")
        faits, niveaux = d.chainer({("valeur", ("boiteA", "12")),
                                    ("valeur", ("boiteB", "7"))},
                                   {("valeur(boiteA,12)"): {"statut": "validee"},
                                    ("valeur(boiteB,7)"): {"statut": "validee"}},
                                   Raisonnement("CALC1"))
        self.assertIn(("total", ("boiteA", "boiteB", "19")), faits)
        self.assertEqual(niveaux["total(boiteA,boiteB,19)"], "deduction")

    def test_fractions_exactes(self):
        d = MoteurDeduction(self.r)
        d.declarer_regle_calcul("C-DIV", 1, ["valeur(?X,?a)", "valeur(?Y,?b)"],
                                "quotient", ("?X", "?Y"), "/")
        faits, _ = d.chainer({("valeur", ("longueur", "3")),
                              ("valeur", ("largeur", "4"))}, {},
                             Raisonnement("CALC2"))
        self.assertIn(("quotient", ("longueur", "largeur", "3/4")), faits)

    def test_division_par_zero_refusee_tracee(self):
        d = MoteurDeduction(self.r)
        d.declarer_regle_calcul("C-DIV", 1, ["valeur(?X,?a)", "valeur(?Y,?b)"],
                                "quotient", ("?X", "?Y"), "/")
        raz = Raisonnement("CALC3")
        faits, _ = d.chainer({("valeur", ("n", "0")), ("valeur", ("d", "5"))},
                             {}, raz)
        # 0/5 = 0 est calculé (légitime) ; 5/0 est REFUSÉ et TRACÉ
        self.assertNotIn(("quotient", ("d", "n", "5")), faits)
        self.assertTrue(any("division par zéro" in ref["motif"] for ref in raz.refus))

    def test_valeur_non_numerique_refusee_separement(self):
        """EXP H : les erreurs ARITHMÉTIQUES (valeurs non numériques) sont tracées
        séparément des erreurs de raisonnement (aucune règle)."""
        d = MoteurDeduction(self.r)
        d.declarer_regle_calcul("C-MUL", 1, ["valeur(?X,?a)"], "double",
                                ("?X",), "k*", constante=2)
        raz = Raisonnement("CALC4")
        faits, _ = d.chainer({("valeur", ("capteur", "non-numerique"))}, {}, raz)
        self.assertTrue(any("non numérique" in ref["motif"] for ref in raz.refus))
        self.assertNotIn(("double", ("capteur", "?")), faits)

    def test_proportion_verifiee_et_refusee(self):
        d = MoteurDeduction(self.r)
        d.declarer_regle_calcul("C-PROP", 1, ["valeur(?P1,?a)", "valeur(?P2,?b)",
                                              "valeur(?P3,?c)", "valeur(?P4,?d)"],
                                "proportionnels", ("?P1", "?P2", "?P3", "?P4"),
                                "proportion")
        raz = Raisonnement("CALC5")
        faits, _ = d.chainer({("valeur", ("m1", "2")), ("valeur", ("m2", "3")),
                              ("valeur", ("m3", "4")), ("valeur", ("m4", "6"))},
                             {}, raz)
        self.assertIn(("proportionnels", ("m1", "m2", "m3", "m4")), faits)
        raz2 = Raisonnement("CALC6")
        faits2, _ = d.chainer({("valeur", ("m1", "2")), ("valeur", ("m2", "3")),
                               ("valeur", ("m3", "4")), ("valeur", ("m4", "7"))},
                              {}, raz2)
        self.assertNotIn(("proportionnels", ("m1", "m2", "m3", "m4")), faits2)
        self.assertTrue(any("proportion non vérifiée" in ref["motif"]
                            for ref in raz2.refus))

    def test_etape_calcul_rejouable(self):
        d = MoteurDeduction(self.r)
        d.declarer_regle_calcul("C-SOM", 1, ["valeur(?T,?a)", "valeur(?T2,?b)"],
                                "total", ("?T", "?T2"), "+")
        raz = Raisonnement("CALC7")
        initiaux = {("valeur", ("a", "3")), ("valeur", ("b", "4"))}
        d.chainer(set(initiaux), {}, raz)
        raz.conclure(("total", ("a", "b", "7")), "deduction")
        self.assertTrue(raz.rejouer(set(initiaux), d)["rejoue"])


if __name__ == "__main__":
    unittest.main(verbosity=1)
