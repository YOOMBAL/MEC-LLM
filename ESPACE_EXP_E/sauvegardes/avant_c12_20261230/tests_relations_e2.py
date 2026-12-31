# -*- coding: utf-8 -*-
"""Tests du composant e2 — mémoire des relations typées (espace expérimental E).
Exécution : python3 tests_relations_e2.py
Couverture : validations d'ajout, registre des types (distinction association /
dépendance / causalité épingle par tests), documentation insuffisante, validation,
contradictions (détection, forçage tracé, résolution), révision sans destruction,
réfutation sans effacement, rouverture, recherche et pertinence, intégrité
(empreinte + chaîne d'historique), cohérence (cycles, causalités mal documentées),
persistance avec détection d'altération et de compteur falsifié."""
import json, os, tempfile, unittest

from memoire_connaissances_e1 import MemoireConnaissances
from relations_typees_e2 import (MemoireRelations, ErreurRelations,
                                 ContradictionDetectee, TYPES_DEFAUT)

P1 = {"description": "co-observation répétée", "source": "journal obs 12/2026", "confiance": 0.7}
P2 = {"description": "mesure instrumentale", "source": "capteur A", "confiance": 0.9}
P2B = {"description": "mesure instrumentale 2", "source": "capteur B", "confiance": 0.8}


class TestsRelationsE2(unittest.TestCase):
    def setUp(self):
        self.m = MemoireConnaissances()
        self.a = self.m.ajouter("fait", {"sujet": "pluie", "etat": "intense"}, "obs terrain", 0.8)
        self.b = self.m.ajouter("fait", {"sujet": "sol", "etat": "mouille"}, "obs terrain", 0.9)
        self.c = self.m.ajouter("fait", {"sujet": "ciel", "etat": "couvert"}, "obs terrain", 0.6)
        self.r = MemoireRelations(self.m)

    # ---------- validations à l'ajout ----------
    def test_type_non_declare_refuse(self):
        with self.assertRaises(ErreurRelations):
            self.r.ajouter("cause_dire", self.a, self.b, [P1])

    def test_entrees_inconnues_refusees(self):
        for (s, c) in (("E-9999", self.b), (self.a, "E-9999")):
            with self.assertRaises(ErreurRelations):
                self.r.ajouter("ASSOCIATION", s, c, [P1])

    def test_auto_relation_refusee(self):
        with self.assertRaises(ErreurRelations):
            self.r.ajouter("ASSOCIATION", self.a, self.a, [P1])

    def test_preuves_vides_refusees(self):
        for preuves in ([], "texte"):
            with self.assertRaises(ErreurRelations):
                self.r.ajouter("ASSOCIATION", self.a, self.b, preuves)

    def test_preuve_sans_source_refusee(self):
        for s in ("", "   ", None):
            with self.assertRaises(ErreurRelations):
                self.r.ajouter("ASSOCIATION", self.a, self.b,
                               [{"description": "x", "source": s, "confiance": 0.5}])

    def test_preuve_confiance_invalide(self):
        for v in (1.5, -0.1, "haut", True):
            with self.assertRaises(ErreurRelations):
                self.r.ajouter("ASSOCIATION", self.a, self.b,
                               [{"description": "x", "source": "s", "confiance": v}])

    def test_causalite_sans_mecanisme_refusee(self):
        with self.assertRaises(ErreurRelations):
            self.r.ajouter("CAUSALITE", self.a, self.b, [P1, P2])

    # ---------- création et identité ----------
    def test_creation_association_ok(self):
        rid = self.r.ajouter("ASSOCIATION", self.a, self.b, [P1])
        rel = self.r.consulter(rid)
        self.assertEqual((rid, rel["statut"], len(rel["historique"])), ("R-0001", "hypothese", 1))
        self.assertTrue(rel["documentation"]["suffisante"])
        self.assertTrue(rel["empreinte"])

    def test_ids_sequentiels(self):
        r1 = self.r.ajouter("ASSOCIATION", self.a, self.b, [P1])
        r2 = self.r.ajouter("DEPENDANCE", self.a, self.c, [P1, P2])
        self.assertEqual((r1, r2), ("R-0001", "R-0002"))

    def test_doublon_meme_type_meme_paire_refuse(self):
        self.r.ajouter("ASSOCIATION", self.a, self.b, [P1])
        with self.assertRaises(ErreurRelations):
            self.r.ajouter("ASSOCIATION", self.a, self.b, [P2])

    def test_doublon_symetrique_paire_inversee_refuse(self):
        self.r.ajouter("ASSOCIATION", self.a, self.b, [P1])
        with self.assertRaises(ErreurRelations):
            self.r.ajouter("ASSOCIATION", self.b, self.a, [P2])

    def test_meme_paire_type_different_ok(self):
        r1 = self.r.ajouter("ASSOCIATION", self.a, self.b, [P1])
        r2 = self.r.ajouter("DEPENDANCE", self.a, self.b, [P1, P2])
        self.assertNotEqual(r1, r2)

    # ---------- registre des types ----------
    def test_registre_epingle_distinction_association_causalite(self):
        # La distinction association ≠ causalité est épingle par les tests :
        spec_c = self.r.spec_type("CAUSALITE")
        self.assertTrue(spec_c["exigences"]["mecanisme_requis"])
        self.assertEqual(spec_c["exigences"]["sources_distinctes_min"], 2)
        self.assertIn("ASSOCIATION", spec_c["entraine"])
        self.assertIn("causalité", self.r.spec_type("ASSOCIATION")["n_affirme_pas"])
        self.assertIn("PRODUIT", self.r.spec_type("DEPENDANCE")["n_affirme_pas"])
        self.assertIn("ASSOCIATION", TYPES_DEFAUT)

    def test_declarer_type_personnalise_ok(self):
        self.r.declarer_type("SIMILARITE", True, "les deux entrées partagent une propriété",
                             "aucune influence déclarée", [], None,
                             {"nb_preuves_min": 2, "sources_distinctes_min": 1,
                              "mecanisme_requis": False})
        rid = self.r.ajouter("SIMILARITE", self.a, self.c, [P1])
        self.assertFalse(self.r.consulter(rid)["documentation"]["suffisante"])

    def test_declarer_type_ecrasement_refuse(self):
        with self.assertRaises(ErreurRelations):
            self.r.declarer_type("ASSOCIATION", True, "x", "y", [], None,
                                 {"nb_preuves_min": 1, "sources_distinctes_min": 1,
                                  "mecanisme_requis": False})

    def test_declarer_type_references_inconnues_refusees(self):
        with self.assertRaises(ErreurRelations):
            self.r.declarer_type("T1", False, "x", "y", [], "INCONNU",
                                 {"nb_preuves_min": 1, "sources_distinctes_min": 1,
                                  "mecanisme_requis": False})
        with self.assertRaises(ErreurRelations):
            self.r.declarer_type("T2", False, "x", "y", ["INCONNU"], None,
                                 {"nb_preuves_min": 1, "sources_distinctes_min": 1,
                                  "mecanisme_requis": False})

    def test_declarer_type_exigences_invalides_refusees(self):
        for ex in ({"nb_preuves_min": 0, "sources_distinctes_min": 1, "mecanisme_requis": False},
                   {"nb_preuves_min": 1, "sources_distinctes_min": 1}):
            with self.assertRaises(ErreurRelations):
                self.r.declarer_type("T3", True, "x", "y", [], None, ex)

    # ---------- documentation et validation ----------
    def test_association_1_preuve_validee_ok(self):
        rid = self.r.ajouter("ASSOCIATION", self.a, self.b, [P1])
        self.r.valider(rid, "preuve unique sourcée suffisante pour une association", "comité interne")
        self.assertEqual(self.r.consulter(rid)["statut"], "validee")

    def test_causalite_documentation_insuffisante(self):
        rid = self.r.ajouter("CAUSALITE", self.a, self.b, [P1], mecanisme="capillarité")
        rel = self.r.consulter(rid)
        self.assertFalse(rel["documentation"]["suffisante"])
        self.assertIn("preuves : 1/2", rel["documentation"]["manquants"])
        self.assertIn("sources distinctes : 1/2", rel["documentation"]["manquants"])

    def test_validation_refusee_documentation_insuffisante(self):
        rid = self.r.ajouter("CAUSALITE", self.a, self.b, [P1], mecanisme="capillarité")
        with self.assertRaises(ErreurRelations):
            self.r.valider(rid, "tentative", "src")

    def test_causalite_validee_apres_2_preuves_2_sources(self):
        rid = self.r.ajouter("CAUSALITE", self.a, self.b, [P1], mecanisme="capillarité")
        self.r.ajouter_preuve(rid, P2["description"], P2["source"], P2["confiance"])
        rel = self.r.consulter(rid)
        self.assertTrue(rel["documentation"]["suffisante"])
        self.assertAlmostEqual(rel["confiance"], 0.8)
        self.r.valider(rid, "2 preuves indépendantes + mécanisme", "comité interne")
        self.assertEqual(self.r.consulter(rid)["statut"], "validee")

    def test_dependance_2_preuves_meme_source_validee(self):
        rid = self.r.ajouter("DEPENDANCE", self.a, self.c, [P1, P2])
        self.assertTrue(self.r.consulter(rid)["documentation"]["suffisante"])
        self.r.valider(rid, "2 preuves sourcées", "comité interne")
        self.assertEqual(self.r.consulter(rid)["statut"], "validee")

    def test_ajout_preuve_recalcule_documentation_et_confiance(self):
        rid = self.r.ajouter("CAUSALITE", self.a, self.b, [P1], mecanisme="capillarité")
        self.assertFalse(self.r.consulter(rid)["documentation"]["suffisante"])
        self.r.ajouter_preuve(rid, P2B["description"], P2B["source"], P2B["confiance"])
        rel = self.r.consulter(rid)
        self.assertTrue(rel["documentation"]["suffisante"])
        self.assertEqual(len(rel["preuves"]), 2)
        self.assertEqual([ev["operation"] for ev in rel["historique"]],
                         ["creation", "ajout_preuve"])

    # ---------- contradictions ----------
    def test_negation_association_contredit_association(self):
        r1 = self.r.ajouter("ASSOCIATION", self.a, self.b, [P1])
        with self.assertRaises(ContradictionDetectee) as ctx:
            self.r.ajouter("NEGATION_ASSOCIATION", self.a, self.b, [P1])
        self.assertEqual(ctx.exception.conflits[0]["relation"], r1)

    def test_negation_association_contredit_causalite_existante(self):
        r1 = self.r.ajouter("CAUSALITE", self.a, self.b, [P1, P2], mecanisme="capillarité")
        with self.assertRaises(ContradictionDetectee) as ctx:
            self.r.ajouter("NEGATION_ASSOCIATION", self.a, self.b, [P1])
        self.assertEqual(ctx.exception.conflits[0]["relation"], r1)

    def test_causalite_contredit_negation_association_existante(self):
        r1 = self.r.ajouter("NEGATION_ASSOCIATION", self.a, self.b, [P1])
        with self.assertRaises(ContradictionDetectee) as ctx:
            self.r.ajouter("CAUSALITE", self.a, self.b, [P1, P2], mecanisme="capillarité")
        self.assertEqual(ctx.exception.conflits[0]["relation"], r1)

    def test_dependance_contredit_negation_association(self):
        r1 = self.r.ajouter("NEGATION_ASSOCIATION", self.a, self.b, [P1])
        with self.assertRaises(ContradictionDetectee):
            self.r.ajouter("DEPENDANCE", self.a, self.b, [P1, P2])

    def test_negation_causalite_meme_direction_contredit(self):
        r1 = self.r.ajouter("CAUSALITE", self.a, self.b, [P1, P2], mecanisme="capillarité")
        with self.assertRaises(ContradictionDetectee) as ctx:
            self.r.ajouter("NEGATION_CAUSALITE", self.a, self.b, [P1])
        self.assertEqual(ctx.exception.conflits[0]["relation"], r1)

    def test_negation_causalite_direction_opposee_autorisee(self):
        # « A cause B » et « B ne cause pas A » ne se contredisent pas.
        self.r.ajouter("CAUSALITE", self.a, self.b, [P1, P2], mecanisme="capillarité")
        rid = self.r.ajouter("NEGATION_CAUSALITE", self.b, self.a, [P1])
        self.assertEqual(self.r.consulter(rid)["statut"], "hypothese")

    def test_conflit_avec_relation_refutee_ignore(self):
        r1 = self.r.ajouter("ASSOCIATION", self.a, self.b, [P1])
        self.r.refuter(r1, "la co-observation n'a pas été répliquée", "comité interne")
        rid = self.r.ajouter("NEGATION_ASSOCIATION", self.a, self.b, [P1])
        self.assertEqual(self.r.consulter(rid)["statut"], "hypothese")

    def test_forcer_statut_contested_avec_contradictions(self):
        r1 = self.r.ajouter("ASSOCIATION", self.a, self.b, [P1])
        r2 = self.r.ajouter("NEGATION_ASSOCIATION", self.a, self.b, [P1], forcer=True)
        rel = self.r.consulter(r2)
        self.assertEqual((rel["statut"], rel["contradictions"]), ("contested", [r1]))
        coherence = self.r.verifier_coherence()
        self.assertFalse(coherence["ok"])
        self.assertEqual(coherence["contradictions_actives"][0]["relation"], r2)

    def test_validation_refusee_pendant_contradiction_active(self):
        self.r.ajouter("ASSOCIATION", self.a, self.b, [P1])
        r2 = self.r.ajouter("NEGATION_ASSOCIATION", self.a, self.b, [P1], forcer=True)
        with self.assertRaises(ErreurRelations):
            self.r.valider(r2, "tentative de validation en contradiction", "src")

    def test_resolution_contradiction_puis_validation(self):
        r1 = self.r.ajouter("ASSOCIATION", self.a, self.b, [P1])
        r2 = self.r.ajouter("NEGATION_ASSOCIATION", self.a, self.b, [P1], forcer=True)
        self.r.resoudre_contradiction(r2, r1, "la négation est mieux sourcée", "comité interne")
        self.assertEqual(self.r.consulter(r1)["statut"], "refutee")
        self.assertTrue(self.r.verifier_coherence()["ok"])
        self.r.valider(r2, "contradiction résolue", "comité interne")
        self.assertEqual(self.r.consulter(r2)["statut"], "validee")

    # ---------- révision ----------
    def test_revision_type_tracee_sans_perte(self):
        rid = self.r.ajouter("DEPENDANCE", self.a, self.c, [P1, P2])
        self.r.reviser(rid, type_rel="ASSOCIATION",
                       motif="la preuve ne montre qu'une co-variance", source="comité interne")
        rel = self.r.consulter(rid)
        self.assertEqual((rel["type"], len(rel["preuves"])), ("ASSOCIATION", 2))
        ev = rel["historique"][-1]
        self.assertEqual((ev["operation"], ev["avant"]["type"], ev["apres"]["type"]),
                         ("revision", "DEPENDANCE", "ASSOCIATION"))

    def test_revision_vers_causalite_sans_mecanisme_refusee(self):
        rid = self.r.ajouter("DEPENDANCE", self.a, self.c, [P1, P2])
        with self.assertRaises(ErreurRelations):
            self.r.reviser(rid, type_rel="CAUSALITE", motif="x", source="s")

    def test_revision_downgrade_validee_vers_hypothese(self):
        # DEPENDANCE : 2 preuves de MÊME source suffisent (sources_distinctes_min=1),
        # mais une CAUSALITE exige 2 sources distinctes → la validité est perdue.
        rid = self.r.ajouter("DEPENDANCE", self.a, self.c,
                             [P1, {"description": "réplication locale", "source": P1["source"],
                                   "confiance": 0.6}])
        self.r.valider(rid, "2 preuves", "comité interne")
        self.r.reviser(rid, type_rel="CAUSALITE", mecanisme="capillarité",
                       motif="la dépendance semble causale", source="comité interne")
        rel = self.r.consulter(rid)
        self.assertEqual(rel["statut"], "hypothese")  # validité perdue (1 source < 2)
        self.assertFalse(rel["documentation"]["suffisante"])
        self.assertEqual(rel["historique"][-1]["apres"]["statut"], "hypothese")

    def test_revision_motif_et_source_obligatoires(self):
        rid = self.r.ajouter("ASSOCIATION", self.a, self.b, [P1])
        with self.assertRaises(ErreurRelations):
            self.r.reviser(rid, note="x", motif=None, source="s")
        with self.assertRaises(ErreurRelations):
            self.r.reviser(rid, note="x", motif="m", source="  ")

    def test_revision_inconnue_refusee(self):
        with self.assertRaises(ErreurRelations):
            self.r.reviser("R-9999", note="x", motif="m", source="s")

    def test_revision_vers_type_deja_pris_refusee(self):
        self.r.ajouter("ASSOCIATION", self.a, self.b, [P1])
        rid = self.r.ajouter("DEPENDANCE", self.a, self.b, [P1, P2])
        with self.assertRaises(ErreurRelations):
            self.r.reviser(rid, type_rel="ASSOCIATION", motif="m", source="s")

    def test_revision_avec_contradiction_forcee_contested(self):
        r1 = self.r.ajouter("NEGATION_CAUSALITE", self.a, self.b, [P1])
        r2 = self.r.ajouter("DEPENDANCE", self.a, self.b, [P1, P2])
        with self.assertRaises(ContradictionDetectee):
            self.r.reviser(r2, type_rel="CAUSALITE", mecanisme="capillarité",
                           motif="m", source="s")
        self.r.reviser(r2, type_rel="CAUSALITE", mecanisme="capillarité",
                       motif="m", source="s", forcer=True)
        rel = self.r.consulter(r2)
        self.assertEqual((rel["type"], rel["statut"]), ("CAUSALITE", "contested"))
        self.assertIn(r1, rel["contradictions"])

    # ---------- réfutation / rouverture ----------
    def test_refuter_conserve_preuves(self):
        rid = self.r.ajouter("ASSOCIATION", self.a, self.b, [P1])
        self.r.refuter(rid, "aucune réplication trouvée", "comité interne")
        rel = self.r.consulter(rid)
        self.assertEqual((rel["statut"], len(rel["preuves"])), ("refutee", 1))
        self.assertEqual(rel["preuves"][0]["description"], P1["description"])
        self.assertEqual(rel["historique"][-1]["operation"], "refutation")

    def test_refuter_deja_refutee_refuse(self):
        rid = self.r.ajouter("ASSOCIATION", self.a, self.b, [P1])
        self.r.refuter(rid, "m", "s")
        with self.assertRaises(ErreurRelations):
            self.r.refuter(rid, "m2", "s")

    def test_ajout_preuve_sur_refutee_refuse(self):
        rid = self.r.ajouter("ASSOCIATION", self.a, self.b, [P1])
        self.r.refuter(rid, "m", "s")
        with self.assertRaises(ErreurRelations):
            self.r.ajouter_preuve(rid, "nouvelle preuve", "src", 0.9)

    def test_rouvrir_tracee(self):
        rid = self.r.ajouter("ASSOCIATION", self.a, self.b, [P1])
        self.r.refuter(rid, "m", "s")
        self.r.rouvrir(rid, "nouvelle donnée externe", "comité interne")
        rel = self.r.consulter(rid)
        self.assertEqual(rel["statut"], "hypothese")
        self.assertEqual([ev["operation"] for ev in rel["historique"]],
                         ["creation", "refutation", "reouverture"])

    # ---------- recherche ----------
    def test_chercher_par_entree_deux_directions(self):
        r1 = self.r.ajouter("ASSOCIATION", self.a, self.b, [P1])
        r2 = self.r.ajouter("DEPENDANCE", self.c, self.a, [P1, P2])
        self.assertEqual({rel["id"] for rel in self.r.chercher(id_entree=self.a)}, {r1, r2})

    def test_chercher_par_type_et_statut(self):
        r1 = self.r.ajouter("ASSOCIATION", self.a, self.b, [P1])
        self.r.valider(r1, "m", "s")
        self.r.ajouter("DEPENDANCE", self.a, self.c, [P1, P2])
        self.assertEqual([rel["id"] for rel in self.r.chercher(type_rel="ASSOCIATION")], [r1])
        self.assertEqual([rel["id"] for rel in self.r.chercher(statut="validee")], [r1])

    def test_chercher_par_texte(self):
        rid = self.r.ajouter("ASSOCIATION", self.a, self.b, [P1])
        self.assertEqual([rel["id"] for rel in self.r.chercher(texte="capteur")], [])
        self.r.ajouter_preuve(rid, "replication", "capteur A", 0.9)
        self.assertEqual([rel["id"] for rel in self.r.chercher(texte="capteur")], [rid])

    def test_relations_pertinentes_tri_et_exclusion(self):
        ra = self.r.ajouter("ASSOCIATION", self.a, self.b, [P1])
        rc = self.r.ajouter("CAUSALITE", self.a, self.c, [P1, P2], mecanisme="capillarité")
        self.r.valider(rc, "2 preuves + mécanisme", "comité interne")
        rx = self.r.ajouter("ASSOCIATION", self.a, self.c, [P1])
        self.r.refuter(rx, "m", "s")
        pertinents = self.r.relations_pertinentes(self.a)
        self.assertEqual([rel["id"] for rel in pertinents], [rc, ra])  # causalité validée d'abord
        tous = self.r.relations_pertinentes(self.a, incluses_refutees=True)
        self.assertEqual([rel["id"] for rel in tous], [rc, ra, rx])

    # ---------- intégrité / cohérence ----------
    def test_verifier_integrite_ok_apres_operations(self):
        rid = self.r.ajouter("CAUSALITE", self.a, self.b, [P1], mecanisme="capillarité")
        self.r.ajouter_preuve(rid, P2["description"], P2["source"], P2["confiance"])
        self.r.refuter(self.r.ajouter("ASSOCIATION", self.a, self.c, [P1]), "m", "s")
        rapport = self.r.verifier_integrite()
        self.assertTrue(rapport["ok"], rapport["problemes"])
        self.assertEqual(rapport["relations_verifiees"], 2)

    def test_integrite_detecte_alteration_champ(self):
        rid = self.r.ajouter("ASSOCIATION", self.a, self.b, [P1])
        self.r._relations[rid]["note"] = "pirate"  # altération simulée HORS méthodes
        rapport = self.r.verifier_integrite()
        self.assertFalse(rapport["ok"])
        self.assertTrue(any("empreinte divergente" in p for p in rapport["problemes"]))

    def test_integrite_detecte_chaine_historique_rompue(self):
        rid = self.r.ajouter("ASSOCIATION", self.a, self.b, [P1])
        self.r._relations[rid]["historique"][0]["operation"] = "pirate"  # falsification simulée
        rapport = self.r.verifier_integrite()
        self.assertFalse(rapport["ok"])
        self.assertTrue(any("chaîne d'historique rompue" in p for p in rapport["problemes"]))

    def test_coherence_cycle_dependance(self):
        self.r.ajouter("DEPENDANCE", self.a, self.b, [P1, P2])
        self.r.ajouter("DEPENDANCE", self.b, self.a, [P1, P2])
        coherence = self.r.verifier_coherence()
        self.assertFalse(coherence["ok"])
        self.assertEqual(len(coherence["cycles_dependance"]), 1)

    def test_coherence_causalites_non_documentees(self):
        rid = self.r.ajouter("CAUSALITE", self.a, self.b, [P1], mecanisme="capillarité")
        coherence = self.r.verifier_coherence()
        self.assertEqual(coherence["causalites_non_documentees"], [rid])

    # ---------- persistance ----------
    def test_export_import_roundtrip(self):
        rid = self.r.ajouter("CAUSALITE", self.a, self.b, [P1], mecanisme="capillarité")
        self.r.ajouter_preuve(rid, P2["description"], P2["source"], P2["confiance"])
        self.r.valider(rid, "m", "s")
        with tempfile.TemporaryDirectory() as d:
            chemin = os.path.join(d, "relations.json")
            emp = self.r.exporter(chemin)
            r2 = MemoireRelations.charger(chemin, self.m)
            self.assertEqual(r2.nb(), 1)
            self.assertTrue(r2.verifier_integrite()["ok"])
            self.assertEqual(r2.consulter(rid), self.r.consulter(rid))
            self.assertTrue(r2.consulter(rid)["empreinte"])

    def test_import_refuse_fichier_altere(self):
        self.r.ajouter("ASSOCIATION", self.a, self.b, [P1])
        with tempfile.TemporaryDirectory() as d:
            chemin = os.path.join(d, "relations.json")
            self.r.exporter(chemin)
            doc = json.load(open(chemin, encoding="utf-8"))
            doc["relations"]["R-0001"]["statut"] = "validee"
            json.dump(doc, open(chemin, "w", encoding="utf-8"))
            with self.assertRaises(ErreurRelations):
                MemoireRelations.charger(chemin, self.m)

    def test_import_refuse_compteur_falsifie(self):
        self.r.ajouter("ASSOCIATION", self.a, self.b, [P1])
        self.r.ajouter("ASSOCIATION", self.a, self.c, [P1])
        with tempfile.TemporaryDirectory() as d:
            chemin = os.path.join(d, "relations.json")
            self.r.exporter(chemin)
            doc = json.load(open(chemin, encoding="utf-8"))
            doc["compteur"] = 1  # réutiliserait R-0001
            json.dump(doc, open(chemin, "w", encoding="utf-8"))
            with self.assertRaises(ErreurRelations):
                MemoireRelations.charger(chemin, self.m)

    def test_compteur_continu_apres_import(self):
        self.r.ajouter("ASSOCIATION", self.a, self.b, [P1])
        self.r.ajouter("ASSOCIATION", self.a, self.c, [P1])
        with tempfile.TemporaryDirectory() as d:
            chemin = os.path.join(d, "relations.json")
            self.r.exporter(chemin)
            r2 = MemoireRelations.charger(chemin, self.m)
            self.assertEqual(r2.ajouter("ASSOCIATION", self.b, self.c, [P1]), "R-0003")

    def test_stats(self):
        self.r.ajouter("ASSOCIATION", self.a, self.b, [P1])
        s = self.r.stats()
        self.assertEqual((s["total"], s["par_type"]["ASSOCIATION"], s["par_statut"]["hypothese"]),
                         (1, 1, 1))


if __name__ == "__main__":
    unittest.main(verbosity=2)
