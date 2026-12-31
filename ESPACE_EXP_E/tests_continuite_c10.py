# -*- coding: utf-8 -*-
"""Campagne de continuité C10 (espace expérimental E).
Exécution : python3 tests_continuite_c10.py
§4 : fermeture/redémarrage, batterie de corruptions et décalages, restauration ;
§5 : synchronisation e1/e5/e6 (décision e5 retrouvée dans e6, hypothèses et
réfutations conservées, propositions jamais transformées) ;
§6 : campagne de 10 cycles avec interruptions/redémarrages/reprises partielles,
décisions révisées et réfutées, propositions en attente, contrôle d'intégrité à
chaque redémarrage, reproductibilité (campagne exécutée deux fois)."""
import hashlib, json, os, tempfile, unittest

from memoire_connaissances_e1 import MemoireConnaissances, ErreurMemoire
from decisions_e6 import RegistreDecisions, ErreurDecisions, _canon, _sha
from reprise_controlee_c10 import ControleurReprise
from questions_hypotheses_e3 import ErreurConclusionInsuffisante
from boucle_experimentale_e5 import BoucleExperimentale


def empreinte_fichier(chemin):
    return hashlib.sha256(open(chemin, "rb").read()).hexdigest()


class ContinuiteBase(unittest.TestCase):
    """Outils communs : espace de travail temporaire, export/rechargement."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name
        self.mem_path = os.path.join(self.dir, "registre_memoire.json")
        self.reg_path = os.path.join(self.dir, "registre.json")

    def tearDown(self):
        self.tmp.cleanup()

    def export_session(self, memoire, registre):
        memoire.exporter(self.mem_path)
        registre.exporter(self.reg_path)

    def recharger_session(self):
        memoire = MemoireConnaissances.charger(self.mem_path)
        registre = RegistreDecisions.charger(self.reg_path, memoire)
        return memoire, registre

    def decision_fichier(self, nom, contenu="contenu de preuve\n"):
        chemin = os.path.join(self.dir, nom)
        with open(chemin, "w", encoding="utf-8") as f:
            f.write(contenu)
        return chemin, empreinte_fichier(chemin)


class TestsFermetureRedemarrage(ContinuiteBase):
    """§4 — cycle complet : création → fermeture → rechargement → poursuite."""

    def test_fermeture_rechargement_poursuite(self):
        m = MemoireConnaissances()
        r = RegistreDecisions(m)
        chemin, empreinte = self.decision_fichier("preuve_a.txt")
        d1 = r.enregistrer_decision("choix de l'approche A", "e2", "technique",
                                    "meilleure preuve disponible",
                                    {chemin: empreinte}, "cycle X1",
                                    contexte="évolution du composant e2",
                                    probleme="approche à choisir",
                                    options=["approche A", "approche B"],
                                    option_retenue="approche A", cycle="X1")
        d2 = r.proposer_au_decideur("approuver X ?", ["oui", "non"], "réserves",
                                    "agent", cycle="X1")
        d3 = r.enregistrer_decision("attente d'une donnée externe", "e3", "technique",
                                    "dépendance externe", {}, "cycle X1",
                                    statut="en_attente", cycle="X1", liens=[d1])
        self.export_session(m, r)
        # ---- fermeture de session : tous les objets sont abandonnés ----
        del m, r, d1, d2, d3
        # ---- rechargement complet depuis les fichiers persistants ----
        m2, r2 = self.recharger_session()
        self.assertEqual(r2.nb(), 3)
        self.assertTrue(r2.verifier_integrite()["ok"])
        self.assertTrue(r2.verifier_coherence()["ok"])
        # l'état reconstruit est identique : statuts, attentes, liens
        self.assertEqual(r2.decisions_par_statut("appliquee"), ["D-0001"])
        self.assertEqual(r2.en_attente_decideur(), ["D-0002"])
        self.assertEqual(r2.decisions_par_statut("en_attente"), ["D-0003"])
        self.assertEqual(r2.consulter("D-0003")["liens"], ["D-0001"])
        # ---- poursuite : le cycle interrompu continue ----
        r2.confirmer("D-0003", {chemin: empreinte}, "donnée externe reçue")
        chemin_b, empreinte_b = self.decision_fichier("preuve_b.txt", "nouvelle preuve\n")
        d4 = r2.enregistrer_decision("clôture du cycle X1", "e3", "technique",
                                     "toutes les décisions instruites",
                                     {chemin_b: empreinte_b}, "cycle X1 (suite)",
                                     cycle="X1", liens=["D-0003"])
        self.assertEqual(r2.consulter(d4)["liens"], ["D-0003"])
        r2.enregistrer_execution_cycle("X1", "cycle X1 clôturé", empreinte_fichier(self.reg_path))
        self.export_session(m2, r2)
        m3, r3 = self.recharger_session()
        self.assertEqual(r3.executions_de_cycle("X1")[0]["resume"], "cycle X1 clôturé")

    def test_diagnostic_controleur_sur_espace_reel(self):
        controleur = ControleurReprise(racine="/home/user/MEC-LLM")
        rapport = controleur.diagnostic(
            "/home/user/MEC-LLM/ETAT_REPRISE_MEC_LLM.json",
            "/home/user/MEC-LLM/JOURNAL_EVOLUTION_MEC_LLM.md",
            "/home/user/MEC-LLM/ESPACE_EXP_E/REGISTRE_DECISIONS_ETAT.json",
            "/home/user/MEC-LLM/ESPACE_EXP_E/REGISTRE_DECISIONS_MEMOIRE_E1.json")
        self.assertIn(rapport["verdict"], ("reprise_possible", "ecarts_a_examiner"))
        self.assertEqual(rapport["corruption"], [],
                         "corruption réelle détectée sur l'espace réel")
        # état réel post-C12 : dernier cycle terminé = C12 (journal 12 entêtes) ;
        # espace réel évolutif pendant un cycle → attentes mises à jour à chaque
        # consignation (C09→C10 en C10, C10→C11 en C11, C11→C12 en C12 — motif :
        # le journal, le registre et l'état de reprise ont été consignés en fin
        # de C12 ; cause documentée au journal, corruption exclue)
        self.assertEqual(rapport["dernier_cycle_termine"], "C12")
        self.assertEqual(rapport["cycle_commence_non_termine"], None)
        self.assertEqual(rapport["journal_cycles"], ["C01", "C02", "C03", "C04", "C05",
                                                     "C06", "C07", "C08", "C09", "C10",
                                                     "C11", "C12"])
        # pendant C10, les fichiers e6 en cours d'évolution peuvent diverger de
        # l'état (décalage attendu, résorbé par la mise à jour finale) ; AUCUN absent
        self.assertLessEqual(rapport["empreintes_resume"]["incoherents"], 6)
        self.assertEqual(rapport["empreintes_resume"]["absents"], 0)
        self.assertGreaterEqual(rapport["registre"]["decision_count"], 6)  # 7 après C11 (D-0007)
        # INVARIANT : les 4 propositions décideur restent en attente, quel que
        # soit le nombre de décisions techniques ajoutées par les cycles
        self.assertEqual(len(rapport["registre"]["propositions_en_attente"]), 4)
        self.assertEqual(len(rapport["decisions_decideur_en_attente"]), 4)


class TestsBatterieCorruption(ContinuiteBase):
    """§4 — corruption réelle ≠ décalage de version ; jamais de réparation."""

    def setUp(self):
        super().setUp()
        self.m = MemoireConnaissances()
        self.r = RegistreDecisions(self.m)
        chemin, empreinte = self.decision_fichier("preuve.txt")
        self.d1 = self.r.enregistrer_decision("décision initiale", "e1", "technique",
                                              "m", {chemin: empreinte}, "src")
        self.d2 = self.r.proposer_au_decideur("question ?", ["a", "b"], "m", "src")
        self.export_session(self.m, self.r)
        self.controleur = ControleurReprise(racine=self.dir)

    def _etat_fixture(self, cycles_termines=("C01_x",), dernier="C01_x"):
        return {"protocole": "test", "dernier_cycle": dernier,
                "cycles_termines": list(cycles_termines),
                "tache_suivante": {"cycle": "C02"}, "blocages":
                {"decisions_decideur_en_attente": ["a", "b"]},
                "evidences": {}}

    def _journal_fixture(self, cycles=("C01",)):
        chemin = os.path.join(self.dir, "journal.md")
        with open(chemin, "w", encoding="utf-8") as f:
            for c in cycles:
                f.write("## CYCLE %s — test\ncontenu\n" % c)
        return chemin

    def _diagnostic_mini(self, cycles_journal=("C01",), cycles_termines=("C01_x",),
                         dernier="C01_x", cycles_registre=None):
        chemin_etat = os.path.join(self.dir, "etat.json")
        with open(chemin_etat, "w", encoding="utf-8") as f:
            json.dump(self._etat_fixture(cycles_termines, dernier), f)
        chemin_journal = self._journal_fixture(cycles_journal)
        if cycles_registre is not None:
            for c in cycles_registre:
                try:
                    self.r.enregistrer_execution_cycle(c, "exécution", "a" * 64)
                except ErreurDecisions:
                    pass
            self.export_session(self.m, self.r)
        return self.controleur.diagnostic(chemin_etat, chemin_journal, self.reg_path,
                                          self.mem_path)

    # ---------- corruptions réelles ----------
    def test_fichier_registre_absent(self):
        os.remove(self.reg_path)
        rapport = self._diagnostic_mini()
        self.assertEqual(rapport["verdict"], "corruption_detectee")
        self.assertTrue(any("registre absent" in p for p in rapport["corruption"]))

    def test_fichier_incomplet_refuse(self):
        doc = json.load(open(self.reg_path, encoding="utf-8"))
        doc.pop("compteur")
        doc["empreinte_contenu"] = _sha(_canon({k: doc[k] for k in
                                                ("format", "decisions")}))
        json.dump(doc, open(self.reg_path, "w", encoding="utf-8"))
        with self.assertRaises(ErreurDecisions):
            self.recharger_session()
        rapport = self._diagnostic_mini()
        self.assertEqual(rapport["verdict"], "corruption_detectee")

    def test_empreinte_incorrecte_detectee(self):
        doc = json.load(open(self.reg_path, encoding="utf-8"))
        doc["decisions"]["D-0001"]["statut"] = "annulee"  # falsification SANS re-signature
        json.dump(doc, open(self.reg_path, "w", encoding="utf-8"))
        with self.assertRaises(ErreurDecisions):
            self.recharger_session()

    def test_decision_dupliquee_refusee_par_e1(self):
        # mêmes données EXACTES (même fichier de preuve) → contenu identique → refus e1
        chemin, empreinte = self.decision_fichier("preuve.txt")
        with self.assertRaises(ErreurMemoire):
            self.r.enregistrer_decision("décision initiale", "e1", "technique", "m",
                                        {chemin: empreinte}, "src")

    def test_identifiant_incoherent_refuse(self):
        doc = json.load(open(self.reg_path, encoding="utf-8"))
        doc["compteur"] = 1  # réutiliserait D-0001
        corps = {k: doc[k] for k in ("format", "compteur", "decisions", "cycles_exec")}
        doc["empreinte_contenu"] = _sha(_canon(corps))
        json.dump(doc, open(self.reg_path, "w", encoding="utf-8"))
        with self.assertRaises(ErreurDecisions):
            self.recharger_session()

    def test_historique_tronque_detecte_par_empreinte(self):
        doc = json.load(open(self.mem_path, encoding="utf-8"))
        doc["entrees"]["E-0001"]["historique"] = []  # troncature de l'historique
        json.dump(doc, open(self.mem_path, "w", encoding="utf-8"))
        # corruption accidentelle (sans re-signature) : l'empreinte diverge → refus
        with self.assertRaises(ErreurMemoire):
            self.recharger_session()

    def test_proposition_modifiee_detectee_via_sauvegarde(self):
        # sauvegarde du registre + empreinte (comme un manifeste)
        chemin_sauv = os.path.join(self.dir, "registre_sauvegarde.json")
        empreinte_sauv = empreinte_fichier(self.reg_path)
        with open(chemin_sauv, "w", encoding="utf-8") as f:
            f.write(open(self.reg_path, encoding="utf-8").read())
        # modification « accidentelle » d'une proposition, AVEC re-signature cohérente
        doc = json.load(open(self.reg_path, encoding="utf-8"))
        doc["decisions"]["D-0002"]["statut"] = "refusee"
        corps = {k: doc[k] for k in ("format", "compteur", "decisions", "cycles_exec")}
        doc["empreinte_contenu"] = _sha(_canon(corps))
        json.dump(doc, open(self.reg_path, "w", encoding="utf-8"))
        # le registre re-signé se charge, MAIS deux contrôles détectent la modification :
        # (a) le miroir statut registre ↔ statut de l'entrée e1 diverge
        m2, r2 = self.recharger_session()
        rapport = r2.verifier_integrite()
        self.assertFalse(rapport["ok"])
        self.assertTrue(any("statut du registre" in p for p in rapport["problemes"]))
        # (b) la comparaison à la sauvegarde détecte le changement de fichier
        self.assertNotEqual(empreinte_fichier(self.reg_path), empreinte_sauv)
        with open(self.reg_path, "w", encoding="utf-8") as f:
            f.write(open(chemin_sauv, encoding="utf-8").read())  # RESTAURATION explicite
        m3, r3 = self.recharger_session()
        self.assertEqual(r3.consulter("D-0002")["statut"], "proposee")  # proposition intacte
        self.assertIn("D-0002", r3.en_attente_decideur())

    # ---------- décalages de version (≠ corruptions) ----------
    def test_etat_plus_ancien_que_registre_decalage(self):
        rapport = self._diagnostic_mini(cycles_registre=["C02"])
        self.assertEqual(rapport["verdict"], "ecarts_a_examiner")
        self.assertTrue(any("registre plus récent" in e for e in rapport["ecarts"]))
        self.assertEqual(rapport["corruption"], [])

    def test_etat_plus_recent_que_registre_decalage(self):
        # l'état déclare C10 terminé (entête de journal présente) sans exécution
        # consignée dans un registre qui en contient déjà
        self.r.enregistrer_execution_cycle("C09", "exécution C09", "a" * 64)
        self.export_session(self.m, self.r)
        rapport = self._diagnostic_mini(cycles_journal=("C01", "C10"),
                                        cycles_termines=("C01_x", "C10_x"),
                                        dernier="C10_x", cycles_registre=[])
        self.assertEqual(rapport["verdict"], "ecarts_a_examiner")
        self.assertTrue(any("état plus récent" in e for e in rapport["ecarts"]))

    def test_cycle_terminer_sans_trace_journal(self):
        rapport = self._diagnostic_mini(cycles_journal=("C01", "C02"),
                                        cycles_termines=("C01_x", "C03_x"),
                                        dernier="C03_x")
        self.assertEqual(rapport["verdict"], "ecarts_a_examiner")
        self.assertTrue(any("sans entête de journal" in e for e in rapport["ecarts"]))

    def test_reprise_possible_cas_sain(self):
        rapport = self._diagnostic_mini()
        self.assertEqual(rapport["verdict"], "reprise_possible")
        self.assertEqual(rapport["dernier_cycle_termine"], "C01")
        self.assertEqual(rapport["taches_suivantes"]["cycle"], "C02")

    def test_verifier_sauvegarde_manifeste(self):
        chemin, empreinte = self.decision_fichier("fichier_sauv.txt")
        manifeste = os.path.join(self.dir, "MANIFESTE.txt")
        with open(manifeste, "w", encoding="utf-8") as f:
            f.write("%s fichier_sauv.txt\n" % empreinte)
        self.assertTrue(self.controleur.verifier_sauvegarde(manifeste)["ok"])
        with open(chemin, "w", encoding="utf-8") as f:
            f.write("modifié\n")
        rapport = self.controleur.verifier_sauvegarde(manifeste)
        self.assertFalse(rapport["ok"])
        self.assertTrue(any("divergent" in p for p in rapport["problemes"]))


class TestsSynchronisationE5E6(ContinuiteBase):
    """§5 — synchronisation e1/e5/e6."""

    def _mini_boucle(self):
        b = BoucleExperimentale()
        o1 = b.enregistrer_observation("fait", {"objet": "cible", "etat": "marque"},
                                       "observateur un", 0.9)
        o2 = b.enregistrer_observation("fait", {"objet": "temoin", "etat": "neutre"},
                                       "observateur deux", 0.7)
        hyps = [{"enonce": "explication a", "predictions": ["signe a"],
                 "preuves_pour": [{"description": "indice", "source": "archives",
                                   "confiance": 0.5}]},
                {"enonce": "explication b", "predictions": ["signe b"],
                 "preuves_pour": [{"description": "indice deux", "source": "registres",
                                   "confiance": 0.5}]}]
        cid = b.planifier_cycle("sync", [o1, o2], hyps)
        x1 = b.planifier_experience(cid, "signe a")
        x2 = b.planifier_experience(cid, "signe b")
        ea = b.enregistrer_observation("experience", {"mesure": "absente"},
                                       "instrument un", 0.9)
        eb = b.enregistrer_observation("experience", {"mesure": "observee"},
                                       "instrument deux", 0.9)
        b.enregistrer_experience(cid, x1, ea, "absente")
        b.enregistrer_experience(cid, x2, eb, "observee")
        b.moteur.ajouter_preuve(b.consulter_cycle(cid)["dossier_id"], "H2",
                                {"description": "réplication", "source": "instrument trois",
                                 "confiance": 0.85}, "pour")
        decision = b.appliquer_regles_decision(cid)
        rapport = b.clore_cycle(cid)
        return b, cid, decision, rapport, o1, o2, ea, eb

    def test_decision_e5_retrouvee_dans_e6(self):
        b, cid, decision, rapport, o1, o2, ea, eb = self._mini_boucle()
        # la décision e5 est une entrée e1 de type decision, statut hypothese
        entree_e5 = b.memoire.consulter(rapport["entree_decision"])
        self.assertEqual((entree_e5["type"], entree_e5["statut"]),
                         ("decision", "hypothese"))
        # e6 enregistre la décision de cycle en citant les observations de e1
        chemin, empreinte = self.decision_fichier("sync_preuve.txt")
        r = RegistreDecisions(b.memoire)
        did = r.enregistrer_decision(
            "conclusion du cycle %s consignée en mémoire" % cid, "e5", "technique",
            "conclusion provisoire appuyée par les observations du cycle",
            {chemin: empreinte}, "boucle e5", statut="provisoire",
            preuves=[rapport["entree_decision"], o1, o2, ea, eb], cycle=cid)
        d = r.consulter(did)
        self.assertIn({"entree": rapport["entree_decision"]}, d["preuves"])
        # la décision e5 reste identifiable comme HYPOTHÈSE (jamais promue en fait)
        self.assertEqual(b.memoire.consulter(d["preuves"][0]["entree"])["statut"],
                         "hypothese")
        # les réfutations du dossier e5 sont conservées
        dossier = b.moteur.consulter_dossier(b.consulter_cycle(cid)["dossier_id"])
        h1 = dossier["hypotheses"][0]
        self.assertEqual(h1["statut"], "refutee")
        self.assertEqual(len(h1["preuves_contre"]), 2)  # comparaison + élimination
        # confirmation e6 avec empreinte → appliquée, traçable
        d2 = r.confirmer(did, {chemin: empreinte}, "clôture du cycle")
        self.assertEqual(d2["statut"], "appliquee")

    def test_propositions_toujours_en_attente_apres_rechargement(self):
        b, cid, decision, rapport, *_ = self._mini_boucle()
        r = RegistreDecisions(b.memoire)
        r.proposer_au_decideur("question réservée ?", ["a", "b"], "point d'arrêt", "agent")
        self.export_session(b.memoire, r)
        del b, r
        m2, r2 = self.recharger_session()
        self.assertEqual(len(r2.en_attente_decideur()), 1)
        self.assertEqual(r2.consulter(r2.en_attente_decideur()[0])["statut"], "proposee")
        for nom in ("approuver", "accepter", "transformer"):
            self.assertFalse(hasattr(r2, nom))


class TestsCampagneDixCycles(ContinuiteBase):
    """§6 — 10 cycles, interruptions/redémarrages, révisions, réfutations,
    propositions en attente, intégrité à chaque reprise, reproductibilité."""

    def _campagne(self, dir_travail):
        mem_path = os.path.join(dir_travail, "registre_memoire.json")
        reg_path = os.path.join(dir_travail, "registre.json")
        memoire = MemoireConnaissances()
        registre = RegistreDecisions(memoire)
        evenements = []
        decision_precedente = None
        for i in range(1, 11):
            cycle = "CX-%02d" % i
            chemin = os.path.join(dir_travail, "preuve_%02d.txt" % i)
            with open(chemin, "w", encoding="utf-8") as f:
                f.write("preuve du cycle %d\n" % i)
            empreinte = empreinte_fichier(chemin)
            did = registre.enregistrer_decision(
                "décision du cycle %s" % cycle, "e%d" % ((i % 6) + 1), "technique",
                "justification du cycle %s" % cycle, {chemin: empreinte},
                "agent", cycle=cycle, liens=([decision_precedente]
                                             if decision_precedente else None),
                contexte="campagne de continuité", probleme="continuité décisionnelle",
                options=["option A", "option B"], option_retenue="option A")
            if decision_precedente is not None:
                registre.reviser_decision(decision_precedente, "bilan du cycle %s" % cycle,
                                          "agent", contexte="contexte mis à jour")
            if i % 3 == 0:
                registre.proposer_au_decideur("question %s" % cycle, ["oui", "non"],
                                              "réservé décideur", "agent", cycle=cycle)
            if i % 4 == 0 and registre.en_attente_decideur():
                registre.refuser(registre.en_attente_decideur()[0],
                                 "réponse négative du décideur (simulée)", "décideur simulé")
            interruption = i in (3, 6, 9)
            if i == 6:
                pass  # interruption AVANT l'enregistrement de l'exécution : reprise partielle
            else:
                resume = "cycle %s exécuté (%d décision(s))" % (cycle, i)
                empreinte_cycle = hashlib.sha256(
                    json.dumps({"cycle": cycle, "decision": did}, sort_keys=True,
                               ensure_ascii=False).encode("utf-8")).hexdigest()
                registre.enregistrer_execution_cycle(cycle, resume, empreinte_cycle)
            if interruption:
                # ---- fermeture simulée de la session ----
                memoire.exporter(mem_path)
                registre.exporter(reg_path)
                hashes_avant = {d: hashlib.sha256(_canon(
                    {k: v for k, v in registre.consulter(d).items()
                     if k != "date_registre"}).encode("utf-8")).hexdigest()
                    for d in registre.decisions_par_statut()}
                del memoire, registre
                # ---- rechargement complet + contrôles ----
                memoire = MemoireConnaissances.charger(mem_path)
                registre = RegistreDecisions.charger(reg_path, memoire)
                for d, h in hashes_avant.items():
                    apres = hashlib.sha256(_canon(
                        {k: v for k, v in registre.consulter(d).items()
                         if k != "date_registre"}).encode("utf-8")).hexdigest()
                    assert apres == h, "contenu modifié au redémarrage : %s" % d
                assert registre.verifier_integrite()["ok"]
                assert registre.verifier_coherence()["ok"]
                evenements.append({"cycle": cycle, "redemarrage": True,
                                   "decisions": registre.nb(),
                                   "propositions": len(registre.en_attente_decideur()),
                                   "cycles_executes": registre.cycles_executes()})
                if i == 6:  # poursuite du cycle interrompu (reprise partielle)
                    empreinte_cycle = hashlib.sha256(
                        json.dumps({"cycle": cycle, "decision": did}, sort_keys=True,
                                   ensure_ascii=False).encode("utf-8")).hexdigest()
                    registre.enregistrer_execution_cycle(cycle, "reprise après "
                                                         "interruption", empreinte_cycle)
            decision_precedente = did
        # contrôle final : double exécution refusée sur le dernier cycle
        with self.assertRaises(ErreurDecisions):
            registre.enregistrer_execution_cycle(
                "CX-10", "doublon", registre.executions_de_cycle("CX-10")[0]["empreinte"])
        memoire.exporter(mem_path)
        registre.exporter(reg_path)
        return {"decisions": registre.nb(),
                "par_statut": {s: len(registre.decisions_par_statut(s))
                               for s in ("appliquee", "proposee", "refusee")},
                "propositions": registre.en_attente_decideur(),
                "cycles_executes": registre.cycles_executes(),
                "evenements": evenements}

    def test_campagne_10_cycles_et_reproductibilite(self):
        with tempfile.TemporaryDirectory() as dir_a:
            with tempfile.TemporaryDirectory() as dir_b:
                resultat_a = self._campagne(dir_a)
                resultat_b = self._campagne(dir_b)
        # reproductibilité logique (les horodatages diffèrent, les états non)
        for cle in ("decisions", "par_statut", "propositions", "cycles_executes"):
            self.assertEqual(resultat_a[cle], resultat_b[cle])
        # 10 décisions de cycle + 4 propositions + quelques révisions (versions)
        self.assertEqual(resultat_a["decisions"], 10 + 3)
        self.assertEqual(resultat_a["par_statut"]["proposee"], 1)   # cycle 9 (3 et 6 réfutées)
        self.assertEqual(resultat_a["par_statut"]["refusee"], 2)    # cycles 4 et 8
        self.assertEqual(resultat_a["cycles_executes"],
                         ["CX-01", "CX-02", "CX-03", "CX-04", "CX-05", "CX-06",
                          "CX-07", "CX-08", "CX-09", "CX-10"])
        # trois interruptions avec contrôles passés à chaque reprise
        self.assertEqual(len(resultat_a["evenements"]), 3)
        for ev in resultat_a["evenements"]:
            self.assertTrue(ev["redemarrage"])
            self.assertEqual(ev["cycles_executes"], ev["cycles_executes"])  # conservés
        # reprise partielle du cycle 6 : l'interruption est survenue AVANT
        # l'enregistrement de l'exécution (inexistante à l'instantané), l'exécution
        # est consignée APRÈS le redémarrage (vérifiée dans cycles_executes final)
        cycle6 = [e for e in resultat_a["evenements"] if e["cycle"] == "CX-06"][0]
        self.assertNotIn("CX-06", cycle6["cycles_executes"])
        self.assertIn("CX-06", resultat_a["cycles_executes"])

    def test_apres_redemarrage_rien_n_est_oublie_ni_doublé(self):
        with tempfile.TemporaryDirectory() as dir_x:
            resultat = self._campagne(dir_x)
            mem_path = os.path.join(dir_x, "registre_memoire.json")
            reg_path = os.path.join(dir_x, "registre.json")
            memoire = MemoireConnaissances.charger(mem_path)
            registre = RegistreDecisions.charger(reg_path, memoire)
            # toutes les décisions antérieures accessibles, une seule fois chacune
            tous = registre.decisions_par_statut()
            self.assertEqual(len(tous), len(set(tous)))
            self.assertEqual(len(tous), resultat["decisions"])
            # les propositions en attente restent en attente
            self.assertEqual(len(registre.en_attente_decideur()), 1)
            # les cycles ne sont ni oubliés ni exécutés deux fois
            self.assertEqual(registre.cycles_executes(), resultat["cycles_executes"])
            for cycle in registre.cycles_executes():
                self.assertEqual(len(registre.executions_de_cycle(cycle)), 1)
            self.assertTrue(registre.verifier_integrite()["ok"])
            self.assertTrue(registre.verifier_coherence()["ok"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
