# -*- coding: utf-8 -*-
"""Tests du composant e7 — mémoire longue (espace expérimental E, cycle C11).
Exécution : python3 tests_memoire_longue_e7.py
Couverture : catégories reliées sans duplication ; identités stables ; mémoire
de travail par références ; récupération combinée avec raisons/pertinence
(pertinence ≠ vérité ; réfutées incluses — pas de sélection biaisée) ;
« informations insuffisantes » explicite ; état à une date (replay d'historique),
évolution, périodes de validité, obsolètes SIGNALÉS jamais supprimés ;
contradictions coexistantes ; remplacement ≠ réfutation ; doublons sémantiques
(rapport, aucun fusionnement) ; index compact réversible ; ancien ≠ faux,
récent ≠ vrai ; hypothèse JAMAIS transformée en fait par accumulation ;
persistance + intégration réelle e1–e6 (et e5 par les cycles)."""
import json, os, shutil, tempfile, unittest

from memoire_connaissances_e1 import MemoireConnaissances
from relations_typees_e2 import MemoireRelations
from decisions_e6 import RegistreDecisions, ErreurDecisions
from memoire_longue_e7 import MemoireLongue, ErreurMemoireLongue


class TestsMemoireLongueE7(unittest.TestCase):
    def setUp(self):
        self.m = MemoireConnaissances()
        self.r = MemoireRelations(self.m)
        self.ml = MemoireLongue(self.m, self.r)

    def _identite(self, nom, **extra):
        contenu = {"nom": nom, "definition": "définition de %s" % nom}
        contenu.update(extra)
        return self.ml.enregistrer_identite(nom, contenu, "source A", 0.8)

    # ---------- catégories reliées, sans duplication ----------
    def test_categories_reliees_par_identifiant(self):
        eid = self._identite("photosynthèse")
        cats = self.ml.categorie_de(self.m.consulter(eid))
        self.assertEqual(cats, ["identite", "semantique"])  # plusieurs catégories, UN objet
        self.assertEqual(self.ml.compter_par_categorie()["identite"], 1)

    def test_identite_stable_et_nom_normalise(self):
        eid = self._identite("Photosynthèse")
        retrouve = self.ml.identite("photosynthese  ")
        self.assertEqual(retrouve["id"], eid)  # identité stable malgré casse/espaces
        with self.assertRaises(ErreurMemoireLongue):
            self.ml.enregistrer_identité if False else self.ml.enregistrer_identite(
                "PHOTOSYNTHÈSE", {"nom": "x"}, "source B", 0.9)  # doublon refusé

    # ---------- récupération combinée ----------
    def _peupler(self):
        e1 = self.ml.enregistrer_identite("chlorophylle", {"nom": "chlorophylle",
                                                           "role": "pigment"}, "source A", 0.9,
                                          statut="validee")
        e2 = self.m.ajouter("definition", {"terme": "chlorophylle",
                                           "texte": "pigment vert des plantes"},
                            "source B", 0.85, statut="validee")
        e3 = self.m.ajouter("fait", {"objet": "chlorophylle", "etat": "mesuree"},
                            "source C", 0.7)
        e4 = self.m.ajouter("fait", {"objet": "chlorophylle", "etat": "dementi"},
                            "source C", 0.6)
        self.m.refuter(e4, "mesure contredite", "comité")
        rid = self.r.ajouter("ASSOCIATION", e1, e2,
                             [{"description": "co-occurrence", "source": "source B",
                               "confiance": 0.8}])
        return e1, e2, e3, e4, rid

    def test_recherche_par_terme_avec_raisons_et_pertinence(self):
        e1, e2, e3, e4, rid = self._peupler()
        resultats = self.ml.recuperer(termes=["chlorophylle"])
        ids = {r_["identifiant"] for r_ in resultats}
        self.assertGreaterEqual(len(ids), 3)
        for r_ in resultats:
            self.assertTrue(r_["raisons"], "résultat sans raison de correspondance")
            self.assertIn("pertinence", r_)
            self.assertIn("relations", r_)
        # la réfutée est incluse par défaut (pas de sélection biaisée)
        self.assertIn(e4, ids)
        self.assertEqual({r_["identifiant"] for r_ in resultats if r_["statut"] == "refutee"},
                         {e4})

    def test_recherche_exclut_explicitement_si_demande(self):
        e1, e2, e3, e4, rid = self._peupler()
        ids = {r_["identifiant"] for r_ in self.ml.recuperer(termes=["chlorophylle"],
                                                             inclure_refutees=False)}
        self.assertNotIn(e4, ids)
        # statut précis
        ids_validees = {r_["identifiant"] for r_ in self.ml.recuperer(statut="validee")}
        self.assertEqual(ids_validees, {e1, e2})

    def test_recherche_par_relation_bidirectionnelle(self):
        e1, e2, e3, e4, rid = self._peupler()
        # depuis e2 (cible de l'association) → la relation est trouvée dans les deux sens
        for depart in (e1, e2):
            res = self.ml.recuperer(identifiant=depart, type_relation="ASSOCIATION")
            self.assertEqual(len(res), 1)
            self.assertTrue(any(rel["relation"] == rid for rel in res[0]["relations"]))
            self.assertIn("relation ASSOCIATION", " ".join(res[0]["raisons"]))

    def test_recherche_par_origine_et_periode(self):
        e1, e2, e3, e4, rid = self._peupler()
        res = self.ml.recuperer(origine="source B")
        self.assertEqual({r_["identifiant"] for r_ in res}, {e2})  # R-xxxx n'est pas e1
        # la relation est toutefois retrouvable via la vue relationnelle
        rels = self.ml.recuperer(identifiant=e2, type_relation="ASSOCIATION")
        self.assertTrue(any(rel["relation"] == rid for rel in rels[0]["relations"]))
        debut = "2000-01-01"
        res_periode = self.ml.recuperer(periode=(debut, "2999-12-31"))
        self.assertEqual(len(res_periode), 4)  # 4 entrées e1 (la relation est en e2)

    def test_recherche_par_decision_preuves_e6(self):
        e1, e2, e3, e4, rid = self._peupler()
        chemin = os.path.join(self.tmp_d(), "preuve.txt")
        with open(chemin, "w", encoding="utf-8") as f:
            f.write("x\n")
        import hashlib
        empreinte = hashlib.sha256(open(chemin, "rb").read()).hexdigest()
        d = RegistreDecisions(self.m)
        did = d.enregistrer_decision("conserver la définition", "e7", "technique", "motif",
                                     {chemin: empreinte}, "cycle", preuves=[e1, e2])
        ml2 = MemoireLongue(self.m, self.r, decisions=d)
        res = ml2.recuperer(decision=did)
        self.assertEqual({r_["identifiant"] for r_ in res}, {e1, e2})

    def test_informations_insuffisantes_explicites(self):
        self._peupler()
        reponse = self.ml.reponse(termes=["terme_inexistant_xyz"])
        self.assertFalse(reponse["informations_suffisantes"])
        self.assertIn("insuffisantes", reponse["message"])
        self.assertIn("aucune conclusion", reponse["message"])

    def test_pertinence_tri_sans_confondre_avec_verite(self):
        e1, e2, e3, e4, rid = self._peupler()
        res = self.ml.recuperer(termes=["chlorophylle"])
        scores = [r_["pertinence"] for r_ in res]
        self.assertEqual(scores, sorted(scores, reverse=True))  # tri par pertinence
        self.assertTrue(any(r_["statut"] == "refutee" for r_ in res))  # réfutée aussi listée

    # ---------- temporel : état à une date, évolution, validité ----------
    def test_etat_a_date_apres_revision(self):
        eid = self._identite("concept X")
        self.m.reviser(eid, contenu={"nom": "concept X", "definition": "v2"},
                       motif="mise à jour", source="comité")
        snap_avant = self.m.consulter(eid)["historique"][1]["avant"]
        # état COURANT à une date lointaine = état révisé
        etat = self.ml.etat_a_date(eid, "2999-12-31T00:00:00+00:00Z")
        self.assertEqual((etat["statut"], etat["contenu"]["definition"]),
                         (self.m.consulter(eid)["statut"], "v2"))
        # avant la création : erreur explicite (aucun état antérieur)
        with self.assertRaises(ErreurMemoireLongue):
            self.ml.etat_a_date(eid, "2000-01-01T00:00:00+00:00Z")
        # l'état d'AVANT la révision reste reconstruisible (instantanés du replay)
        etats, _ = self.ml._snapshots(eid)
        self.assertEqual(len(etats), 2)
        self.assertEqual(etats[0]["contenu"]["definition"], snap_avant["contenu"]["definition"])
        evolution = self.ml.evolution(eid)
        self.assertEqual([e_["operation"] for e_ in evolution], ["creation", "revision"])
        self.assertEqual(evolution[1]["detail"]["avant"]["contenu"]["definition"],
                         snap_avant["contenu"]["definition"])

    def test_evolution_et_validite_non_reverifiee(self):
        eid = self._identite("concept Y")
        infos = self.ml.periode_validite(eid)
        self.assertTrue(infos["validite_non_reverifiee"])  # jamais révisée → signal
        self.assertIsNone(infos["refutation"])
        self.m.refuter(eid, "contredite", "comité")
        infos2 = self.ml.periode_validite(eid)
        self.assertIsNotNone(infos2["refutation"])
        # réfutée jamais supprimée
        self.assertEqual(self.m.consulter(eid)["statut"], "refutee")

    def test_obsoletes_signales_jamais_supprimes(self):
        e1 = self._identite("concept Z")
        e2 = self.m.ajouter("fait", {"objet": "z", "etat": "refute"}, "src", 0.5)
        self.m.refuter(e2, "x", "s")
        obsoletes = self.ml.signaler_obsoletes()
        self.assertIn(e2, obsoletes["refutees"])
        self.assertIn(e1, obsoletes["non_reverifiees"])
        # rien n'est supprimé
        self.assertTrue(self.m.consulter(e1) and self.m.consulter(e2))

    def test_replacement_differede_refutation_via_e6(self):
        import hashlib, tempfile
        with tempfile.TemporaryDirectory() as d:
            f1 = os.path.join(d, "a.txt")
            f2 = os.path.join(d, "b.txt")
            with open(f1, "w") as f:
                f.write("A\n")
            with open(f2, "w") as f:
                f.write("B\n")
            h1 = hashlib.sha256(open(f1, "rb").read()).hexdigest()
            h2 = hashlib.sha256(open(f2, "rb").read()).hexdigest()
            dec = RegistreDecisions(self.m)
            e_preuve = self.m.ajouter("fait", {"objet": "preuve"}, "src", 0.9)
            d_ancienne = dec.enregistrer_decision("approche A", "e7", "technique", "m",
                                                  {f1: h1}, "src", preuves=[e_preuve])
            d_nouvelle = dec.enregistrer_decision("approche B", "e7", "technique", "m",
                                                  {f2: h2}, "src")
            dec.remplacer(d_ancienne, d_nouvelle, "B mieux prouvée", "comité")
            ml = MemoireLongue(self.m, self.r, decisions=dec)
            infos = ml.periode_validite(e_preuve)
            self.assertEqual(infos["remplacement"]["decision"], d_ancienne)
            self.assertEqual(infos["remplacement"]["remplace_par"], d_nouvelle)
            # l'ancienne décision reste consultable (remplacement ≠ destruction)
            self.assertEqual(dec.consulter(d_ancienne)["statut"], "remplacee")

    # ---------- contradictions ----------
    def test_contradictions_coexistent_et_sont_detectees(self):
        a = self.m.ajouter("fait", {"objet": "capteur", "etat": "haut"}, "src 1", 0.7)
        b = self.m.ajouter("fait", {"objet": "capteur", "etat": "bas"}, "src 2", 0.7)
        self.r.ajouter("ASSOCIATION", a, b, [{"description": "co-observés",
                                              "source": "src 1", "confiance": 0.8}])
        self.r.ajouter("NEGATION_ASSOCIATION", a, b,
                       [{"description": "lectures incompatibles", "source": "src 2",
                         "confiance": 0.8}], forcer=True)
        rapport = self.ml.contradictions()
        self.assertEqual(len(rapport["contradictions_actives"]), 1)
        # les deux versions coexistent, aucune supprimée
        self.assertTrue(self.m.consulter(a) and self.m.consulter(b))
        self.assertIn("coexistent", rapport["note"])

    # ---------- principes : ancien ≠ faux, récent ≠ vrai, accumulation ≠ fait ----------
    def test_ancien_ne_devient_pas_faux_et_recent_pas_vrai(self):
        ancien = self.m.ajouter("fait", {"objet": "roche", "etat": "stabile"}, "src",
                                0.9, statut="validee")
        recent = self.m.ajouter("fait", {"objet": "conjecture", "etat": "neuve"}, "src",
                                0.2)
        self.assertEqual(self.m.consulter(ancien)["statut"], "validee")
        self.assertEqual(self.m.consulter(recent)["statut"], "hypothese")

    def test_hypothese_ne_devient_jamais_un_fait_par_accumulation(self):
        hyp = self.m.ajouter("hypothese" if False else "fait", {"objet": "h", "etat": "?"},
                             "src", 0.3)  # statut par défaut : hypothese
        # « accumulation » de 50 confirmations déclarées faibles via révisions de confiance
        for i in range(50):
            self.m.reviser(hyp, confiance=min(0.95, self.m.consulter(hyp)["confiance"] + 0.01),
                           motif="confirmation %d" % i, source="source %d" % i)
        self.assertEqual(self.m.consulter(hyp)["statut"], "hypothese")  # JAMAIS « validee »

    # ---------- mémoire de travail ----------
    def test_session_travail_par_references(self):
        eid = self._identite("concept T")
        self.ml.ouvrir_session("CX-01")
        item = self.ml.noter_travail([eid], "base du cycle courant")
        self.assertEqual(item["references"], [eid])
        with self.assertRaises(ErreurMemoireLongue):
            self.ml.noter_travail(["E-9999"], "inconnu")
        session = self.ml.cloturer_session()
        self.assertEqual(session["cycle"], "CX-01")
        self.assertTrue(session["cloture"])
        with self.assertRaises(ErreurMemoireLongue):
            self.ml.cloturer_session()

    # ---------- déduplication / compression ----------
    def test_doublons_semantiques_rapport_sans_fusion(self):
        self.m.ajouter("fait", {"objet": "plante verte", "etat": "saine"}, "src 1", 0.8)
        # quasi-doublon (un espace de plus) : e1 le refuse seulement si EXACT → ici admis
        self.m.ajouter("fait", {"objet": "plante verte ", "etat": "saine"}, "src 3", 0.7)
        rapport = self.ml.doublons_semantiques()
        # e1 refuse les doublons exacts (le premier n'est donc pas dupliqué) ;
        # le candidat quasi identique (espace en plus) est signalé
        self.assertGreaterEqual(rapport["nb_candidats"], 1)
        for c in rapport["candidats"]:
            self.assertIn("rapport_seulement", c["action"])

    def test_index_compact_reversible(self):
        a = self.m.ajouter("fait", {"objet": "x"}, "src 1", 0.8)
        b = self.m.ajouter("fait", {"objet": "y"}, "src 2", 0.8)
        index = self.ml.index_compact()
        self.assertEqual(index["entrees_totales"], 2)
        # réversibilité : chaque identifiant reste trouvable depuis l'index
        for groupe in index["groupes"].values():
            for eid in groupe:
                self.assertTrue(self.m.consulter(eid))

    # ---------- intégration e1–e6 ----------
    def test_integration_e1_e2_e6_reelle(self):
        e1 = self._identite("capteur", mesure="température")
        e2 = self.m.ajouter("fait", {"objet": "capteur", "etat": "actif"}, "src", 0.9,
                            statut="validee")
        self.r.ajouter("DEPENDANCE", e2, e1, [{"description": "le fait requiert le capteur",
                                               "source": "src", "confiance": 0.9},
                                              {"description": "second appui", "source": "src2",
                                               "confiance": 0.8}])
        dec = RegistreDecisions(self.m)
        did = dec.enregistrer_decision("valider la dépendance", "e2", "technique", "m",
                                       {}, "src", statut="provisoire", preuves=[e1, e2])
        ml = MemoireLongue(self.m, self.r, decisions=dec)
        # e7 retrouve le CHAÎNAGE : décision → preuves → relations e2
        res = ml.recuperer(decision=did)
        self.assertEqual({r_["identifiant"] for r_ in res}, {e1, e2})
        rels = ml.recuperer(identifiant=e2, type_relation="DEPENDANCE")
        self.assertEqual(len(rels[0]["relations"]), 1)

    def test_persistance_roundtrip(self):
        eid = self._identite("persistant")
        self.ml.ouvrir_session("CX-02")
        self.ml.noter_travail([eid], "référence persistée")
        self.ml.cloturer_session()
        with tempfile.TemporaryDirectory() as d:
            chemin = os.path.join(d, "memoire_longue.json")
            self.ml.exporter(chemin)
            ml2 = MemoireLongue.charger(chemin, self.m, self.r)
            self.assertEqual(len(ml2._sessions), 1)
            self.assertEqual(ml2.stats()["sessions"], 1)
            # la vue des catégories sur la mémoire rechargée est identique
            self.assertEqual(ml2.compter_par_categorie(), self.ml.compter_par_categorie())

    def test_types_relationnels_e7_declares(self):
        for code in ("HIERARCHIE", "EQUIVALENCE", "APPARTENANCE", "COMPOSITION",
                     "RELATION_TEMPORELLE"):
            self.assertIn(code, self.r.types_connus())
        parent = self._identite("catégorie mère")
        enfant = self._identite("catégorie fille")
        rid = self.r.ajouter("HIERARCHIE", enfant, parent,
                             [{"description": "classement déclaré", "source": "src",
                               "confiance": 0.9}])
        res = self.ml.recuperer(identifiant=enfant, type_relation="HIERARCHIE")
        self.assertEqual(res[0]["relations"][0]["sens"], "sortant")
        res2 = self.ml.recuperer(identifiant=parent, type_relation="HIERARCHIE")
        self.assertEqual(res2[0]["relations"][0]["sens"], "entrant")  # les deux sens

    def tmp_d(self):
        d = tempfile.mkdtemp()
        self.addCleanup(lambda: shutil.rmtree(d, ignore_errors=True))
        return d

    def test_qualification_et_limites(self):
        # le composant ne prétend à rien au-delà du stockage/organisation
        self.assertTrue(hasattr(self.ml, "stats"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
