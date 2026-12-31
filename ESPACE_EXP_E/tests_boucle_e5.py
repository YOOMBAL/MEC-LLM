# -*- coding: utf-8 -*-
"""Tests du composant e5 — boucle expérimentale intégrée (espace expérimental E).
Exécution : python3 tests_boucle_e5.py
Couverture : observations e1 avec origine+statut ; analyse e3 réelle ; cycle ≥2
hypothèses concurrentes ; discriminants à la planification ; garde anti-sélection
(planification AVANT résultat, replanification refusée) ; séparation des données
(résultat = entrée « experience ») ; comparaison mécanique pour/contre ;
élimination par règle figée (seuil) ; refus (vivantes / non discriminant /
contradiction e2 / aucune vivante) ; conclusion provisoire jamais un fait ;
retour en mémoire (e1 décision statut hypothese + e2 associations + e4 prévision)
; rejouage (conformité, détection de falsification des règles et du dossier,
chaînes d'historique) ; persistance ; PURETÉ du moteur (aucun mot de domaine du
jeu de validation dans son code)."""
import json, os, re, tempfile, unicodedata, unittest

from memoire_connaissances_e1 import MemoireConnaissances
from relations_typees_e2 import MemoireRelations
from questions_hypotheses_e3 import (MoteurQuestionsHypotheses, ErreurQuestions,
                                     ErreurConclusionInsuffisante)
from autoevaluation_e4 import AutoEvaluation, ErreurAutoevaluation
from boucle_experimentale_e5 import (BoucleExperimentale, ErreurBoucle, REGLES_DEFAUT)

H1 = {"enonce": "première explication", "predictions": ["signe propre à la première"]}
H2 = {"enonce": "seconde explication", "predictions": ["signe propre à la seconde"]}


def petit_domaine(b, avec_resultat=("H1", "absente", 0.9), conflit=False):
    """Scénario minimal générique (sans aucun vocabulaire de domaine)."""
    o1 = b.enregistrer_observation("fait", {"objet": "cible", "etat": "marque"},
                                   "premier observateur", 0.9)
    o2 = b.enregistrer_observation("fait", {"objet": "temoin", "etat": "neutre"},
                                   "second observateur", 0.7)
    hyps = [{"enonce": "première explication", "predictions": ["signe propre à la première"],
             "preuves_pour": [{"description": " indice historique", "source": "archives internes",
                               "confiance": 0.5}]},
            {"enonce": "seconde explication", "predictions": ["signe propre à la seconde"],
             "preuves_pour": [{"description": "indice historique deux", "source": "registres internes",
                               "confiance": 0.5}]}]
    cid = b.planifier_cycle("mini", [o1, o2], hyps)
    x1 = b.planifier_experience(cid, "signe propre à la première")
    x2 = b.planifier_experience(cid, "signe propre à la seconde")
    if conflit:
        b.declarer_conflit(cid, o1, o2,
                           {"description": "lectures incompatibles au même instant",
                            "source": "registre de garde", "confiance": 0.9})
    if avec_resultat:
        hid, issue, conf = avec_resultat
        prediction = "signe propre à la première" if hid == "H1" else "signe propre à la seconde"
        eid = b.enregistrer_observation("experience", {"mesure": issue}, "instrument un", conf)
        b.enregistrer_experience(cid, x1 if hid == "H1" else x2, eid, issue)
    return cid, o1, o2


class TestsBoucleE5(unittest.TestCase):
    def setUp(self):
        self.b = BoucleExperimentale()

    # ---------- observations ----------
    def test_observation_avec_origine_et_statut(self):
        eid = self.b.enregistrer_observation("fait", {"objet": "x", "etat": "y"},
                                             "observateur A", 0.8)
        e = self.b.memoire.consulter(eid)
        self.assertEqual((e["type"], e["source"], e["statut"], e["confiance"]),
                         ("fait", "observateur A", "hypothese", 0.8))

    def test_type_observation_invalide_refuse(self):
        for t in ("relation", "hypothese", "erreur"):
            with self.assertRaises(ErreurBoucle):
                self.b.enregistrer_observation(t, {"x": 1}, "src", 0.5)

    # ---------- analyse (e3 réel) ----------
    def test_analyse_etat_questions_reelles(self):
        self.b.enregistrer_observation("fait", {"objet": "x", "etat": "y"}, "src", 0.3)
        analyse = self.b.analyser_etat()
        self.assertTrue(analyse["questions"])
        self.assertTrue(all("texte" in q and "ancrages" in q for q in analyse["questions"]))
        self.assertIn("hypotheses_faibles", analyse["lacunes"])

    # ---------- planification ----------
    def test_cycle_refuse_moins_de_deux_hypotheses(self):
        o1 = self.b.enregistrer_observation("fait", {"objet": "x"}, "src", 0.9)
        for hyps in ([], [H1]):
            with self.assertRaises(ErreurQuestions):
                self.b.planifier_cycle("c", [o1], hyps)

    def test_cycle_refuse_observation_inconnue_et_regles_invalides(self):
        o1 = self.b.enregistrer_observation("fait", {"objet": "x"}, "src", 0.9)
        with self.assertRaises(ErreurBoucle):
            self.b.planifier_cycle("c", ["E-9999"], [H1, H2])
        for regles in ({"seuil_refutation": 1.5}, {"autre_cle": 1}, {"seuil_refutation": "haut"}):
            with self.assertRaises(ErreurBoucle):
                self.b.planifier_cycle("c", [o1], [H1, H2], regles=regles)

    def test_planification_ok_regles_figees_et_discriminants(self):
        cid, _, _ = petit_domaine(self.b, avec_resultat=None)
        cycle = self.b.consulter_cycle(cid)
        self.assertEqual((cycle["id"], cycle["statut"], cycle["verdict"]),
                         ("C-0001", "planifie", None))
        self.assertEqual(cycle["regles"], REGLES_DEFAUT)
        self.assertEqual(cycle["discriminants_plan"]["H1"], ["signe propre à la première"])
        self.assertEqual(cycle["discriminants_plan"]["H2"], ["signe propre à la seconde"])

    # ---------- planification d'expériences (anti-sélection) ----------
    def test_planification_experience_inconnue_refusee(self):
        cid, _, _ = petit_domaine(self.b, avec_resultat=None)
        with self.assertRaises(ErreurBoucle):
            self.b.planifier_experience(cid, "signe inexistant")

    def test_resultat_sur_experience_non_planifiee_refuse(self):
        cid, o1, _ = petit_domaine(self.b, avec_resultat=None)
        eid = self.b.enregistrer_observation("experience", {"mesure": "absente"},
                                             "instrument un", 0.9)
        # x1 existe mais on vise un identifiant non planifié
        with self.assertRaises(ErreurBoucle):
            self.b.enregistrer_experience(cid, "XP-9999", eid, "absente")

    def test_replanification_apres_resultat_refusee(self):
        cid, _, _ = petit_domaine(self.b, avec_resultat=("H1", "absente", 0.9))
        with self.assertRaises(ErreurBoucle):
            self.b.planifier_experience(cid, "signe propre à la première")

    def test_resultat_unique_par_experience(self):
        cid, _, _ = petit_domaine(self.b, avec_resultat=("H1", "absente", 0.9))
        eid = self.b.enregistrer_observation("experience", {"mesure": "x"}, "src", 0.9)
        xp = self.b.consulter_cycle(cid)["experiences_planifiees"][0]
        with self.assertRaises(ErreurBoucle):
            self.b.enregistrer_experience(cid, xp["id"], eid, "observee")

    def test_resultat_doit_etre_entree_experience(self):
        cid, _, _ = petit_domaine(self.b, avec_resultat=None)
        xp = self.b.consulter_cycle(cid)["experiences_planifiees"][0]
        fait = self.b.enregistrer_observation("fait", {"mesure": "x"}, "src", 0.9)
        with self.assertRaises(ErreurBoucle):
            self.b.enregistrer_experience(cid, xp["id"], fait, "absente")
        with self.assertRaises(ErreurBoucle):
            self.b.enregistrer_experience(cid, xp["id"], fait, "peut_etre")

    # ---------- comparaison mécanique ----------
    def test_comparaison_pour_et_contre_dans_dossier(self):
        cid, _, _ = petit_domaine(self.b, avec_resultat=("H1", "absente", 0.9))
        dossier = self.b.moteur.consulter_dossier(
            self.b.consulter_cycle(cid)["dossier_id"])
        h1 = dossier["hypotheses"][0]
        self.assertEqual(len(h1["preuves_contre"]), 1)
        self.assertIn("absente", h1["preuves_contre"][0]["description"])

    def test_resultat_observee_produit_preuve_pour(self):
        cid, _, _ = petit_domaine(self.b, avec_resultat=("H2", "observee", 0.85))
        dossier = self.b.moteur.consulter_dossier(
            self.b.consulter_cycle(cid)["dossier_id"])
        h2 = dossier["hypotheses"][1]
        self.assertEqual(len(h2["preuves_pour"]), 2)  # initiale + expérience

    # ---------- décision ----------
    def test_elimination_par_regle_figee(self):
        cid, _, _ = petit_domaine(self.b, avec_resultat=("H1", "absente", 0.9))
        decision = self.b.appliquer_regles_decision(cid)
        self.assertEqual((decision["verdict"], decision["eliminations"][0]["hypothese"]),
                         ("refus", "H1"))
        dossier = self.b.moteur.consulter_dossier(
            self.b.consulter_cycle(cid)["dossier_id"])
        self.assertEqual(dossier["hypotheses"][0]["statut"], "refutee")  # sans effacement
        # 2 preuves contre : la comparaison mécanique + la trace d'élimination
        self.assertEqual(len(dossier["hypotheses"][0]["preuves_contre"]), 2)

    def test_sous_le_seuil_pas_d_elimination(self):
        cid, _, _ = petit_domaine(self.b, avec_resultat=("H1", "absente", 0.5))
        decision = self.b.appliquer_regles_decision(cid)
        self.assertEqual(decision["eliminations"], [])
        self.assertTrue(any("vivantes" in r for r in decision["raisons"]))

    def test_prediction_partagee_non_discriminante(self):
        o1 = self.b.enregistrer_observation("fait", {"objet": "x"}, "src", 0.9)
        hyps = [{"enonce": "a", "predictions": ["signe commun", "signe propre a"]},
                {"enonce": "b", "predictions": ["signe commun", "signe propre b"]}]
        cid = self.b.planifier_cycle("partage", [o1], hyps)
        xp = self.b.planifier_experience(cid, "signe commun")
        self.assertFalse(self.b.consulter_cycle(cid)["experiences_planifiees"][0]["discriminante"])
        eid = self.b.enregistrer_observation("experience", {"mesure": "absente"}, "src", 0.95)
        self.b.enregistrer_experience(cid, xp, eid, "absente")
        decision = self.b.appliquer_regles_decision(cid)
        self.assertEqual((decision["verdict"], decision["eliminations"]), ("refus", []))
        self.assertTrue(any("discriminantes" in r for r in decision["raisons"]))

    def test_refus_observations_contradictoires(self):
        cid, o1, o2 = petit_domaine(self.b, avec_resultat=("H1", "absente", 0.9),
                                     conflit=False)
        # rendre la contradiction ACTIVE au sens e2 : une association opposée existe
        self.b.relations.ajouter("ASSOCIATION", o1, o2,
                                 [{"description": "co-occurrence des lectures",
                                   "source": "registre de garde", "confiance": 0.8}])
        self.b.declarer_conflit(cid, o1, o2,
                                {"description": "lectures incompatibles au même instant",
                                 "source": "registre de garde", "confiance": 0.9})
        coherence = self.b.relations.verifier_coherence()
        self.assertFalse(coherence["ok"])  # e2 voit la contradiction
        decision = self.b.appliquer_regles_decision(cid)
        self.assertEqual(decision["verdict"], "refus")
        self.assertTrue(any("contradictoires" in r for r in decision["raisons"]))

    def test_resolution_conflit_puis_conclusion(self):
        cid, _, _ = petit_domaine(self.b, avec_resultat=("H1", "absente", 0.9),
                                   conflit=True)
        self.b.resoudre_conflit(cid, "registre corrigé après vérification",
                                "arbitre désigné")
        # soutien de H2 insuffisant ici (1 preuve) → refus de conclusion, pas d'erreur
        decision = self.b.appliquer_regles_decision(cid)
        self.assertFalse(any("contradictoires" in r for r in decision["raisons"]))

    def test_conclusion_provisoire_jamais_un_fait(self):
        cid, _, _ = petit_domaine(self.b, avec_resultat=("H1", "absente", 0.9))
        # ajouter une 2ᵉ preuve pour H2 (2 sources distinctes) pour réunir les critères
        cycle = self.b.consulter_cycle(cid)
        dossier_id = cycle["dossier_id"]
        self.b.moteur.ajouter_preuve(dossier_id, "H2",
                                     {"description": "réplication indépendante du signe",
                                      "source": "instrument deux", "confiance": 0.8}, "pour")
        decision = self.b.appliquer_regles_decision(cid)
        self.assertEqual(decision["verdict"], "conclusion_provisoire")
        self.assertEqual(decision["conclusion"]["statut"], "hypothese_mieux_soutenue")
        self.assertEqual(decision["conclusion"]["niveau"], "provisoire")
        self.assertTrue(decision["conclusion"]["jamais_un_fait"])
        self.assertNotEqual(decision["conclusion"]["statut"], "fait")

    def test_rededision_refusee(self):
        cid, _, _ = petit_domaine(self.b, avec_resultat=("H1", "absente", 0.9))
        self.b.appliquer_regles_decision(cid)
        with self.assertRaises(ErreurBoucle):
            self.b.appliquer_regles_decision(cid)

    def test_refus_avec_aucune_vivante(self):
        o1 = self.b.enregistrer_observation("fait", {"objet": "x"}, "src", 0.9)
        hyps = [{"enonce": "a", "predictions": ["signe propre a"]},
                {"enonce": "b", "predictions": ["signe propre b"]}]
        cid = self.b.planifier_cycle("double", [o1], hyps)
        for numero, pred in enumerate(("signe propre a", "signe propre b"), start=1):
            xp = self.b.planifier_experience(cid, pred)
            eid = self.b.enregistrer_observation("experience",
                                                 {"mesure": "absente", "protocole": numero},
                                                 "instrument un", 0.9)
            self.b.enregistrer_experience(cid, xp, eid, "absente")
        decision = self.b.appliquer_regles_decision(cid)
        self.assertEqual(decision["verdict"], "refus")
        self.assertTrue(any("vivante" in r for r in decision["raisons"]))
        self.assertEqual(sorted(decision["eliminations"][i]["hypothese"]
                                for i in range(2)), ["H1", "H2"])

    def test_resistance_au_trompeur_soutien_initial(self):
        """Une hypothèse d'abord FORTEMENT soutenue doit être éliminée par la
        règle, jamais protégée par son soutien initial."""
        o1 = self.b.enregistrer_observation("fait", {"objet": "x"}, "src", 0.9)
        hyps = [{"enonce": "favorisee", "predictions": ["signe propre a"],
                 "preuves_pour": [{"description": "témoin convaincant", "source": "source forte",
                                   "confiance": 0.95},
                                  {"description": "témoin convaincant 2", "source": "source forte 2",
                                   "confiance": 0.9}]},
                {"enonce": "concurrente", "predictions": ["signe propre b"]}]
        cid = self.b.planifier_cycle("trompeur", [o1], hyps)
        xa = self.b.planifier_experience(cid, "signe propre a")
        xb = self.b.planifier_experience(cid, "signe propre b")
        ea = self.b.enregistrer_observation("experience", {"mesure": "absente"},
                                            "instrument un", 0.9)
        eb = self.b.enregistrer_observation("experience", {"mesure": "observee"},
                                            "instrument deux", 0.9)
        self.b.enregistrer_experience(cid, xa, ea, "absente")
        self.b.enregistrer_experience(cid, xb, eb, "observee")
        self.b.moteur.ajouter_preuve(self.b.consulter_cycle(cid)["dossier_id"], "H2",
                                     {"description": "second appui de la concurrente",
                                      "source": "instrument trois", "confiance": 0.85}, "pour")
        decision = self.b.appliquer_regles_decision(cid)
        self.assertEqual((decision["verdict"],
                          decision["conclusion"]["hypothese"]),
                         ("conclusion_provisoire", "H2"))

    # ---------- clôture : retour en mémoire ----------
    def test_cloture_conclusion_en_memoire(self):
        ae = AutoEvaluation()
        b = BoucleExperimentale(autoeval=ae)
        cid, _, _ = petit_domaine(b, avec_resultat=("H1", "absente", 0.9))
        b.moteur.ajouter_preuve(b.consulter_cycle(cid)["dossier_id"], "H2",
                                {"description": "réplication indépendante", "source": "instrument deux",
                                 "confiance": 0.8}, "pour")
        b.appliquer_regles_decision(cid)
        nb_avant = b.memoire.nb()
        rapport = b.clore_cycle(cid)
        self.assertEqual(rapport["qualification"], "NON INDEPENDANTE — ÉVALUATION INTERNE")
        self.assertTrue(rapport["limites"])
        eid = rapport["entree_decision"]
        e = b.memoire.consulter(eid)
        self.assertEqual((e["type"], e["statut"]), ("decision", "hypothese"))  # JAMAIS fait
        self.assertEqual(e["contenu"]["issue"], "conclusion_provisoire")
        self.assertEqual(b.memoire.nb(), nb_avant + 1)
        # associations e2 entre la conclusion et les observations d'ancrage
        assocs = b.relations.chercher(type_rel="ASSOCIATION")
        self.assertEqual(len(assocs), 2)
        # e4 : prévision de reproductibilité avec verdict calculé
        previsions = [p for p in ae._previsions.values()
                      if p["metrique"].startswith("rejouer_conforme")]
        self.assertEqual(len(previsions), 1)
        self.assertEqual(previsions[0]["resultat"]["verdict"], "atteinte")
        self.assertTrue(b.rejouer(cid)["conforme"])

    def test_cloture_refus_en_memoire(self):
        cid, _, _ = petit_domaine(self.b, avec_resultat=("H1", "absente", 0.5))
        self.b.appliquer_regles_decision(cid)
        rapport = self.b.clore_cycle(cid)
        self.assertEqual(rapport["verdict"], "refus")
        e = self.b.memoire.consulter(rapport["entree_decision"])
        self.assertEqual((e["type"], e["statut"], e["contenu"]["issue"]),
                         ("decision", "hypothese", "refus"))
        self.assertTrue(self.b.rejouer(cid)["conforme"])

    def test_cloture_sans_decision_refusee(self):
        cid, _, _ = petit_domaine(self.b, avec_resultat=None)
        with self.assertRaises(ErreurBoucle):
            self.b.clore_cycle(cid)

    # ---------- reproductibilité ----------
    def test_rejouer_conforme_et_detection_falsification_regles(self):
        cid, _, _ = petit_domaine(self.b, avec_resultat=("H1", "absente", 0.9))
        self.b.appliquer_regles_decision(cid)
        self.assertTrue(self.b.rejouer(cid)["conforme"])
        # falsification simulée : réduction du seuil après coup (critère assoupli)
        self.b._cycles[cid]["regles"]["seuil_refutation"] = 0.95
        rejouage = self.b.rejouer(cid)
        self.assertFalse(rejouage["conforme"])
        self.assertTrue(any("verdict" in d or "éliminations" in d or "raisons" in d
                            for d in rejouage["divergences"]))

    def test_rejouer_detection_modification_dossier_apres_decision(self):
        cid, _, _ = petit_domaine(self.b, avec_resultat=("H1", "absente", 0.9))
        self.b.appliquer_regles_decision(cid)
        dossier_id = self.b.consulter_cycle(cid)["dossier_id"]
        # falsification simulée : preuve ajoutée après décision (hors méthodes)
        dossier = self.b.moteur._dossiers[dossier_id]
        dossier["hypotheses"][1]["preuves_pour"].append(
            {"description": "preuve fabriquée", "source": "faussaire", "confiance": 0.9})
        rejouage = self.b.rejouer(cid)
        self.assertFalse(rejouage["conforme"])
        self.assertTrue(any("empreinte du dossier divergente" in d
                            for d in rejouage["divergences"]))

    def test_rejouer_detecte_chaine_historique_rompue(self):
        cid, _, _ = petit_domaine(self.b, avec_resultat=("H1", "absente", 0.9))
        self.b.appliquer_regles_decision(cid)
        self.b._cycles[cid]["historique"][0]["operation"] = "falsifie"
        rejouage = self.b.rejouer(cid)
        self.assertFalse(rejouage["conforme"])
        self.assertTrue(any("chaîne d'historique rompue" in d
                            for d in rejouage["divergences"]))

    def test_experiences_discriminantes_vue(self):
        cid, _, _ = petit_domaine(self.b, avec_resultat=None)
        vues = self.b.experiences_discriminantes(cid)
        planifiees = [v for v in vues if v["experience"]]
        self.assertEqual(len(planifiees), 2)
        self.assertTrue(all(v["discriminante"] for v in planifiees))

    # ---------- intégrité ----------
    def test_verifier_integrite_ok_et_entree_resultat_manquante(self):
        cid, _, _ = petit_domaine(self.b, avec_resultat=("H1", "absente", 0.9))
        self.b.appliquer_regles_decision(cid)
        self.assertTrue(self.b.verifier_integrite()["ok"])
        eid = self.b.consulter_cycle(cid)["experiences_planifiees"][0]["resultat"]["observation_id"]
        self.b.memoire._entries.pop(eid)  # altération simulée hors méthodes
        rapport = self.b.verifier_integrite()
        self.assertFalse(rapport["ok"])
        self.assertTrue(any("entrée résultat manquante" in p for p in rapport["problemes"]))

    # ---------- persistance ----------
    def test_export_import_roundtrip_continuite_et_rejouage(self):
        ae = AutoEvaluation()
        b = BoucleExperimentale(autoeval=ae)
        cid, _, _ = petit_domaine(b, avec_resultat=("H1", "absente", 0.9))
        b.moteur.ajouter_preuve(b.consulter_cycle(cid)["dossier_id"], "H2",
                                {"description": "réplication", "source": "instrument deux",
                                 "confiance": 0.8}, "pour")
        b.appliquer_regles_decision(cid)
        b.clore_cycle(cid)
        with tempfile.TemporaryDirectory() as d:
            chemin = os.path.join(d, "boucle.json")
            b.exporter(chemin)
            m2 = b.memoire  # même support mémoire pour rejouer le cycle importé
            b2 = BoucleExperimentale.charger(chemin, memoire=m2,
                                             relations=b.relations, moteur=b.moteur,
                                             autoeval=ae)
            self.assertTrue(b2.rejouer(cid)["conforme"])
            self.assertEqual(b2.stats(), b.stats())
            o_suite = b2.enregistrer_observation("fait", {"objet": "suite"},
                                                 "observateur un", 0.9)
            nouveau = b2.planifier_cycle("suite", [o_suite],
                                         [{"enonce": "x", "predictions": ["p x"]},
                                          {"enonce": "y", "predictions": ["p y"]}])
            self.assertEqual(nouveau, "C-0002")

    def test_import_refuse_fichier_altere(self):
        cid, _, _ = petit_domaine(self.b, avec_resultat=("H1", "absente", 0.9))
        self.b.appliquer_regles_decision(cid)
        with tempfile.TemporaryDirectory() as d:
            chemin = os.path.join(d, "boucle.json")
            self.b.exporter(chemin)
            doc = json.load(open(chemin, encoding="utf-8"))
            doc["cycles"]["C-0001"]["verdict"] = "conclusion_provisoire"
            json.dump(doc, open(chemin, "w", encoding="utf-8"))
            with self.assertRaises(ErreurBoucle):
                BoucleExperimentale.charger(chemin, memoire=self.b.memoire)

    # ---------- intégration réelle des composants ----------
    def test_composants_reellement_appelles(self):
        ae = AutoEvaluation()
        b = BoucleExperimentale(autoeval=ae)
        cid, _, _ = petit_domaine(b, avec_resultat=("H1", "absente", 0.9))
        b.moteur.ajouter_preuve(b.consulter_cycle(cid)["dossier_id"], "H2",
                                {"description": "réplication", "source": "instrument deux",
                                 "confiance": 0.8}, "pour")
        b.appliquer_regles_decision(cid)
        b.clore_cycle(cid)
        # e1 : observations + résultat + décision
        self.assertGreaterEqual(b.memoire.nb(), 4)
        # e2 : au moins la NEGATION si conflit… ici associations de conclusion
        self.assertGreaterEqual(len(b.relations.chercher(type_rel="ASSOCIATION")), 2)
        # e3 : dossier conclu
        dossier = b.moteur.consulter_dossier(b.consulter_cycle(cid)["dossier_id"])
        self.assertEqual(dossier["statut"], "conclu")
        # e4 : prévision enregistrée
        self.assertGreaterEqual(len(ae._previsions), 1)

    def test_coherence_supports_imposee(self):
        m1 = MemoireConnaissances()
        r = MemoireRelations(m1)
        with self.assertRaises(ErreurBoucle):
            BoucleExperimentale(memoire=MemoireConnaissances(), relations=r)
        with self.assertRaises(ErreurBoucle):
            BoucleExperimentale(memoire=MemoireConnaissances(),
                                moteur=MoteurQuestionsHypotheses(m1))
        with self.assertRaises(ErreurBoucle):
            BoucleExperimentale(autoeval="pas une autoévaluation")

    def test_aucune_methode_de_modification_d_observations(self):
        """Surface d'API : aucune voie publique pour retoucher une observation
        (les données ne sont jamais modifiées pour faciliter la réussite)."""
        interdits = [nom for nom in dir(BoucleExperimentale)
                     if nom.startswith(("modifier_", "corriger_observation", "reduire_",
                                        "assouplir_", "changer_regles"))]
        self.assertEqual(interdits, [])

    # ---------- PURETÉ du moteur (anti-codage des conclusions) ----------
    def test_purete_lexicale_moteur_sans_mots_de_domaine(self):
        """Aucun mot distinctif des jeux DEV/VAL ne figure dans le code du
        moteur : les conclusions ne sont pas codées en dur."""
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               "boucle_experimentale_e5.py"), encoding="utf-8") as f:
            source = f.read()
        source_norm = unicodedata.normalize("NFD", source.lower())
        source_norm = "".join(c for c in source_norm if not unicodedata.combining(c))
        generiques = {"aucun", "aucune", "valeur", "valeurs", "normale", "nominale",
                      "position", "dates", "temoin", "constat", "releve", "registre",
                      "essai", "essais", "archives", "archive", "double", "image",
                      "source", "sources", "mesure", "mesures", "instrument",
                      "instruments", "protocole", "observation", "observations",
                      "hypothese", "hypotheses", "prediction", "predictions",
                      "conclusion", "conclusions", "description", "verdict",
                      "experience", "experiences", "eliminee", "eliminees",
                      "elimination", "discriminante", "discriminantes", "mecanisme",
                      "relation", "relations", "preuve", "preuves", "confiance",
                      "statut", "dossier", "cycle", "cycles", "question", "questions",
                      "raison", "raisons", "soutien", "vivante", "vivantes",
                      "porteur", "porteurs", "resultat", "resultats", "seuil",
                      "refutation", "concourir", "concurrentes", "semaine", "plateau",
                      "chaud", "chaude", "froid", "basse", "haute", "zone", "local",
                      "locale", "existe", "reste", "restent", "sous", "leur", "leurs",
                      # méta-langage technique générique (docstrings du module) :
                      "analyse", "anterieurs", "anterieure", "apres", "autre",
                      "autres", "courant", "detectee", "erreur", "garde",
                      "generale", "generales", "mecanique", "niveau", "selon",
                      "traces", "trace",
                      # vocabulaire d'API du moteur (états de comparaison)
                      "observee", "absente"}
        suspects = []
        for nom_jeu in ("DEV_scenarios.json", "VAL_scenarios.json"):
            chemin = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                  "jeux_experimentaux", nom_jeu)
            jeu = json.load(open(chemin, encoding="utf-8"))
            textes = []

            def ajouter_texte(x):
                """Ne moissonne que les CONTENUS de données (jamais les clés,
                commentaires, descriptions ni les verdicts attendus)."""
                if isinstance(x, dict):
                    for cle, v in x.items():
                        if cle in ("description", "source", "enonce", "mecanisme"):
                            if isinstance(v, str):
                                textes.append(v)
                        else:
                            ajouter_texte(v)
                elif isinstance(x, list):
                    for v in x:
                        ajouter_texte(v)
                elif isinstance(x, str):
                    textes.append(x)  # valeurs simples (prédictions, mesures…)

            for sc in jeu["scenarios"]:
                for obs in sc["observations"]:
                    ajouter_texte(obs["contenu"])
                    textes.append(obs["source"])
                for hyp in sc["hypotheses"]:
                    textes.append(hyp["enonce"])
                    textes.extend(hyp["predictions"])
                    for sens in ("preuves_pour", "preuves_contre"):
                        for p in hyp.get(sens, []):
                            textes.append(p["description"])
                            textes.append(p["source"])
                for conflit in sc.get("conflits", []):
                    textes.append(conflit["preuve"]["description"])
                    textes.append(conflit["preuve"]["source"])
                for res in sc.get("resultats", []):
                    if "observation" in res:  # sinon : réutilisation (observation_ref)
                        ajouter_texte(res["observation"]["contenu"])
                        textes.append(res["observation"]["source"])
                for rel in sc.get("relations", []):
                    textes.append(rel.get("mecanisme") or "")
                    for p in rel.get("preuves", []):
                        textes.append(p["description"])
                        textes.append(p["source"])
            for texte in textes:
                for mot in re.findall(r"[a-zà-ÿ]{5,}", texte.lower()):
                    mot_norm = unicodedata.normalize("NFD", mot)
                    mot_norm = "".join(c for c in mot_norm if not unicodedata.combining(c))
                    if mot_norm not in generiques \
                            and re.search(r"\b%s\b" % re.escape(mot_norm),
                                          source_norm):
                        suspects.append("%s ← %s" % (mot_norm, nom_jeu))
        self.assertEqual(suspects, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
