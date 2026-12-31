# -*- coding: utf-8 -*-
"""Tests du composant e6 v2 — mémoire des décisions (espace expérimental E).
Exécution : python3 tests_decisions_e6.py
Couverture : décisions complètes (15 champs du mandat), 7 statuts avec
transitions (une proposition n'est JAMAIS transformée en décision appliquée),
révision = nouvelle version traçable, remplacement sans destruction,
liens + cycles de dépendance, preuves (entrées e1 / dictionnaires),
journal d'exécution des cycles (double exécution refusée), intégrité
(miroirs statut/version), chargement legacy format 1.0 sans réécriture."""
import hashlib, json, os, tempfile, unittest

from memoire_connaissances_e1 import MemoireConnaissances
from decisions_e6 import RegistreDecisions, ErreurDecisions, FORMAT, _canon, _sha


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

    def _decision(self, **kwargs):
        params = dict(description="normalisation de clé au chargement", composant="e2",
                      type_decision="correctif", motif="round-trip JSON tuple→liste",
                      empreintes_fichiers={self.fichier: self.empreinte}, source="cycle C05",
                      contexte="import d'une base de relations", probleme="clé non hachable")
        params.update(kwargs)
        return self.r.enregistrer_decision(**params)

    # ---------- enregistrement complet ----------
    def test_enregistrement_champs_complets(self):
        obs = self.m.ajouter("fait", {"objet": "validation"}, "source externe", 0.9)
        did = self._decision(preuves=[obs], hypotheses_utilisees=["H d'altération"],
                             cycle="C05", liens=None)
        d = self.r.consulter(did)
        for champ in ("description", "composant", "type", "contexte", "probleme",
                      "options", "option_retenue", "refus_de_decider", "justification",
                      "preuves", "hypotheses_utilisees", "confiance", "statut",
                      "empreintes_fichiers", "version", "auteur", "cycle_origine",
                      "date_creation", "liens", "remplace", "remplace_par",
                      "historique"):
            self.assertIn(champ, d, "champ manquant : %s" % champ)
        self.assertEqual((d["version"], d["statut"], d["legacy"]), (1, "appliquee", False))
        self.assertEqual(d["preuves"], [{"entree": "E-0001"}])

    def test_enregistrement_avec_preuves(self):
        did = self._decision()
        d = self.r.consulter(did)
        self.assertEqual((d["id"], d["statut_registre"] if "statut_registre" in d
                          else d["statut"]), ("D-0001", "appliquee"))
        self.assertEqual(d["empreintes_fichiers"][self.fichier], self.empreinte)
        self.m.consulter(d["id_entree"])

    def test_entree_e1_liee_type_decision(self):
        did = self._decision()
        e = self.m.consulter(self.r.consulter(did)["id_entree"])
        self.assertEqual((e["type"], e["statut"]), ("decision", "hypothese"))

    def test_empreinte_invalide_refusee(self):
        for mauvaise in ("z" * 64, "ABC123", self.empreinte[:-1]):
            with self.assertRaises(ErreurDecisions):
                self._decision(empreintes_fichiers={self.fichier: mauvaise})

    def test_decision_appliquee_sans_empreintes_refusee(self):
        for empreintes in ({}, None):
            with self.assertRaises(ErreurDecisions):
                self._decision(empreintes_fichiers=empreintes)

    def test_motif_et_source_obligatoires(self):
        with self.assertRaises(ErreurDecisions):
            self._decision(motif="  ")
        with self.assertRaises(ErreurDecisions):
            self._decision(source="")

    def test_statuts_de_creation_invalides_refuses(self):
        for statut in ("refusee", "remplacee", "annulee", "proposee", "nimporte"):
            with self.assertRaises(ErreurDecisions):
                self._decision(statut=statut)

    def test_option_retenue_et_refus_exclusifs(self):
        with self.assertRaises(ErreurDecisions):
            self._decision(option_retenue="A", refus_de_decider=True)

    # ---------- preuves ----------
    def test_preuves_validations(self):
        obs = self.m.ajouter("fait", {"objet": "x"}, "src", 0.9)
        self.assertEqual(self.r.consulter(self._decision(preuves=[obs]))["preuves"],
                         [{"entree": obs}])
        for preuves in (["E-9999"], [{"description": "x"}], [42]):
            with self.assertRaises(ErreurDecisions):
                self._decision(preuves=preuves)

    # ---------- proposition décideur : jamais approuvée automatiquement ----------
    def test_proposition_decideur_en_attente(self):
        did = self.r.proposer_au_decideur(
            "approuver la candidate v1.0.3 ?", ["approuver", "corriger", "rejeter"],
            "réserves levées par C02", "agent (point d'arrêt)")
        self.assertEqual(self.r.consulter(did)["statut"], "proposee")
        self.assertIn(did, self.r.en_attente_decideur())

    def test_proposition_ne_peut_jamais_devenir_appliquee(self):
        did = self.r.proposer_au_decideur("y ?", ["a", "b"], "m", "src")
        with self.assertRaises(ErreurDecisions):
            self.r.confirmer(did, {self.fichier: self.empreinte}, "src")
        with self.assertRaises(ErreurDecisions):
            self.r._changer_statut(did, "appliquee", "m", "src")
        for nom in ("approuver", "accepter", "valider_proposition", "transformer"):
            self.assertFalse(hasattr(self.r, nom), "méthode interdite : %s" % nom)

    # ---------- transitions ----------
    def test_provisoire_puis_confirmation(self):
        did = self._decision(statut="provisoire")
        with self.assertRaises(ErreurDecisions):  # sans empreintes : refus
            self.r.confirmer(did, {}, "src")
        d = self.r.confirmer(did, {self.fichier: self.empreinte}, "comité")
        self.assertEqual(d["statut"], "appliquee")
        self.assertEqual(d["empreintes_fichiers"][self.fichier], self.empreinte)
        self.assertEqual(d["historique"][-1]["operation"], "revision")

    def test_refus_tracé_et_statut_terminal(self):
        did = self._decision(statut="provisoire")
        d = self.r.refuser(did, "option abandonnée", "comité")
        self.assertEqual(d["statut"], "refusee")
        with self.assertRaises(ErreurDecisions):
            self.r.annuler(did, "double", "src")
        with self.assertRaises(ErreurDecisions):
            self.r.reviser_decision(did, "trop tard", "src", contexte="x")

    def test_en_attente_vers_appliquee_ou_provisoire(self):
        did = self._decision(statut="en_attente")
        d = self.r.confirmer(did, {self.fichier: self.empreinte}, "comité")
        self.assertEqual(d["statut"], "appliquee")
        did2 = self._decision(statut="en_attente", description="autre décision",
                              probleme="autre")
        d2 = self.r.reviser_decision(did2, "précisée", "src", refus_de_decider=False)
        self.assertEqual(d2["statut"], "en_attente")

    # ---------- révision = nouvelle version traçable ----------
    def test_revision_version_et_trace(self):
        did = self._decision()
        avant = self.r.consulter(did)
        apres = self.r.reviser_decision(did, "contexte précisé", "comité",
                                        contexte="import de base après audit")
        self.assertEqual(apres["version"], avant["version"] + 1)
        self.assertEqual(apres["historique"][-1]["operation"], "revision")
        self.assertEqual(apres["historique"][-1]["avant"]["contenu"]["contexte"],
                         avant["contenu"]["contexte"])  # ancien contenu conservé
        self.assertNotEqual(apres["contenu"]["contexte"], avant["contenu"]["contexte"])

    def test_revision_champs_invalides_refuses(self):
        did = self._decision()
        with self.assertRaises(ErreurDecisions):
            self.r.reviser_decision(did, "m", "src")  # aucun champ
        with self.assertRaises(ErreurDecisions):
            self.r.reviser_decision(did, "m", "src", statut="appliquee")  # statut protégé
        with self.assertRaises(ErreurDecisions):
            self.r.reviser_decision(did, "m", "src", champ_inconnu=1)

    # ---------- remplacement sans destruction ----------
    def test_remplacement_trace_non_destructif(self):
        ancienne = self._decision(description="approche A", probleme="P")
        nouvelle = self._decision(description="approche B", probleme="P")
        d = self.r.remplacer(ancienne, nouvelle, "approche B mieux prouvée", "comité")
        self.assertEqual((d["statut"], d["remplace_par"]), ("remplacee", nouvelle))
        d2 = self.r.consulter(nouvelle)
        self.assertEqual(d2["remplace"], ancienne)
        # rien n'est effacé : les deux restent consultables avec historique
        self.assertTrue(d["historique"] and d2["historique"])
        with self.assertRaises(ErreurDecisions):
            self.r.remplacer(ancienne, nouvelle, "double", "src")
        with self.assertRaises(ErreurDecisions):
            self.r.remplacer(ancienne, ancienne, "auto", "src")

    def test_remplacement_de_decision_annulee_refuse(self):
        ancienne = self._decision()
        self.r.annuler(ancienne, "obsolète", "src")
        nouvelle = self._decision(description="nouvelle approche", probleme="P")
        with self.assertRaises(ErreurDecisions):
            self.r.remplacer(ancienne, nouvelle, "m", "src")

    # ---------- annulation tracée ----------
    def test_annulation_tracee_sans_effacement(self):
        did = self._decision()
        self.r.annuler(did, "approche remplacée", "agent")
        d = self.r.consulter(did)
        self.assertEqual(d["statut"], "annulee")
        self.assertIn("annulation", d["contenu"])
        self.assertEqual(len(d["historique"]), 2)  # création + transition
        with self.assertRaises(ErreurDecisions):
            self.r.annuler(did, "double", "src")

    # ---------- liens et cycles de dépendance ----------
    def test_liens_et_cycles_detectes(self):
        a = self._decision(description="A", probleme="P")
        b = self._decision(description="B", probleme="P", liens=[a])
        self.assertTrue(self.r.verifier_coherence()["ok"])
        # cycle artificiel : A dépend de B (révision) alors que B dépend de A
        self.r.reviser_decision(a, "liaison croisée", "src", liens=[b])
        coherence = self.r.verifier_coherence()
        self.assertFalse(coherence["ok"])
        self.assertEqual(len(coherence["cycles"]), 1)
        with self.assertRaises(ErreurDecisions):
            self._decision(description="C", probleme="P", liens=["D-9999"])

    # ---------- journal d'exécution des cycles ----------
    def test_journal_cycles_double_execution_refusee(self):
        empreinte = self.empreinte
        self.r.enregistrer_execution_cycle("C10", "première exécution", empreinte)
        with self.assertRaises(ErreurDecisions):
            self.r.enregistrer_execution_cycle("C10", "re-exécution identique", empreinte)
        self.r.enregistrer_execution_cycle("C10", "exécution après évolution",
                                           "b" * 64)
        self.assertEqual(len(self.r.executions_de_cycle("C10")), 2)
        self.assertEqual(self.r.cycles_executes(), ["C10"])
        with self.assertRaises(ErreurDecisions):
            self.r.enregistrer_execution_cycle("C11", "x", "empreinte-invalide")

    # ---------- intégrité ----------
    def test_integrite_ok_et_fichier_evolue_signale(self):
        did = self._decision()
        self.assertTrue(self.r.verifier_integrite()["ok"])
        with open(self.fichier, "w", encoding="utf-8") as f:
            f.write("# version suivante\n")
        rapport = self.r.verifier_integrite()
        self.assertTrue(rapport["ok"])  # évolution ≠ erreur (le registre fige le passé)
        self.assertTrue(any("évolué" in p for p in rapport["problemes"]))

    def test_integrite_entree_manquante_et_miroirs_falsifies(self):
        did = self._decision()
        eid = self.r.consulter(did)["id_entree"]
        self.m._entries.pop(eid)  # altération simulée
        rapport = self.r.verifier_integrite()
        self.assertFalse(rapport["ok"])
        self.assertTrue(any("manquante" in p for p in rapport["problemes"]))
        # miroir de statut falsifié (contenu modifié hors méthodes)
        did2 = self._decision(description="autre", probleme="P")
        eid2 = self.r.consulter(did2)["id_entree"]
        self.m._entries[eid2]["contenu"]["statut"] = "annulee"
        rapport = self.r.verifier_integrite()
        self.assertFalse(rapport["ok"])
        self.assertTrue(any("statut du registre" in p for p in rapport["problemes"]))

    def test_support_e1_obligatoire(self):
        with self.assertRaises(ErreurDecisions):
            RegistreDecisions("pas une mémoire")

    # ---------- persistance + legacy ----------
    def test_export_import_continuite(self):
        did = self._decision()
        self.r.proposer_au_decideur("y ?", ["a", "b"], "m", "src")
        self.r.enregistrer_execution_cycle("C10", "exécution", self.empreinte)
        with tempfile.TemporaryDirectory() as d:
            chemin = os.path.join(d, "decisions.json")
            self.r.exporter(chemin)
            r2 = RegistreDecisions.charger(chemin, self.m)
            self.assertEqual(r2.nb(), 2)
            self.assertEqual(r2.cycles_executes(), ["C10"])
            self.assertTrue(r2.verifier_integrite()["ok"])
            self.assertEqual(r2.enregistrer_decision(
                "z", "e1", "technique", "m", {self.fichier: self.empreinte}, "src"),
                "D-0003")

    def test_import_refuse_fichier_altere(self):
        self._decision()
        with tempfile.TemporaryDirectory() as d:
            chemin = os.path.join(d, "decisions.json")
            self.r.exporter(chemin)
            doc = json.load(open(chemin, encoding="utf-8"))
            doc["decisions"]["D-0001"]["statut"] = "annulee"
            json.dump(doc, open(chemin, "w", encoding="utf-8"))
            with self.assertRaises(ErreurDecisions):
                RegistreDecisions.charger(chemin, self.m)

    def test_import_refuse_fichier_incomplet(self):
        self._decision()
        with tempfile.TemporaryDirectory() as d:
            chemin = os.path.join(d, "decisions.json")
            self.r.exporter(chemin)
            doc = json.load(open(chemin, encoding="utf-8"))
            doc.pop("compteur")
            doc["empreinte_contenu"] = _sha(_canon({k: doc[k] for k in
                                                    ("format", "decisions")}))
            json.dump(doc, open(chemin, "w", encoding="utf-8"))
            with self.assertRaises(ErreurDecisions):
                RegistreDecisions.charger(chemin, self.m)

    def test_chargement_legacy_sans_reecriture(self):
        # décision créée avec le contenu de l'ancien format v1 (pas de champ statut)
        eid = self.m.ajouter("decision",
                             {"registre": "e6", "description": "décision v1",
                              "composant": "e2", "type": "correctif",
                              "motif": "ancien format", "empreintes_fichiers": {}},
                             "ancien cycle", 0.9, statut="hypothese")
        with tempfile.TemporaryDirectory() as d:
            chemin = os.path.join(d, "legacy.json")
            corps = {"format": "MEC-LLM-decisions-E/1.0", "compteur": 2,
                     "decisions": {"D-0001": {"id": "D-0001", "id_entree": eid,
                                              "statut": "proposee",
                                              "date": "2026-12-30T20:16:23+00:00Z"}}}
            doc = dict(corps)
            doc["empreinte_contenu"] = _sha(_canon(corps))
            json.dump(doc, open(chemin, "w", encoding="utf-8"), ensure_ascii=False)
            r = RegistreDecisions.charger(chemin, self.m)
            v = r.consulter("D-0001")
            self.assertTrue(v["legacy"])                     # reconnue comme legacy
            self.assertEqual(v["statut"], "proposee")        # statut du registre
            self.assertEqual(v["version"], 1)                # version par défaut
            self.assertEqual(r.en_attente_decideur(), ["D-0001"])
            self.assertTrue(r.verifier_integrite()["ok"])    # rien n'est réécrit
            # une révision ultérieure crée une version 2 traçable (champ statut ajouté)
            v2 = r.reviser_decision("D-0001", "mise au format v2", "agent",
                                    contexte="migration")
            self.assertEqual((v2["version"], v2["legacy"]), (2, False))


if __name__ == "__main__":
    unittest.main(verbosity=2)
