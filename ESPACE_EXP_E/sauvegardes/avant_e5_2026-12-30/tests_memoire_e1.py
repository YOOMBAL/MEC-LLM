# -*- coding: utf-8 -*-
"""Tests du composant e1 — mémoire de connaissances (espace expérimental E).
Exécution : python3 tests_memoire_e1.py"""
import json, os, shutil, tempfile, unittest

from memoire_connaissances_e1 import MemoireConnaissances, ErreurMemoire

CONTENU_A = {"sujet": "EVL-038", "forme": "garantit", "lemme": "garantir"}
CONTENU_B = {"sujet": "regle-H01", "texte": "lemme confirmé seulement si validé au lexique"}
SRC = "test interne e1"


class TestsMemoireE1(unittest.TestCase):
    def setUp(self):
        self.m = MemoireConnaissances()

    # ---------- validations à l'ajout ----------
    def test_type_inconnu(self):
        with self.assertRaises(ErreurMemoire):
            self.m.ajouter("concept_inconnu", CONTENU_A, SRC, 0.5)

    def test_source_vide(self):
        for s in ("", "   ", None):
            with self.assertRaises(ErreurMemoire):
                self.m.ajouter("fait", CONTENU_A, s, 0.5)

    def test_contenu_non_dict(self):
        for c in ("texte", [], {}):
            with self.assertRaises(ErreurMemoire):
                self.m.ajouter("fait", c, SRC, 0.5)

    def test_confiance_hors_bornes(self):
        for c in (1.5, -0.1, "haut", True):
            with self.assertRaises(ErreurMemoire):
                self.m.ajouter("fait", CONTENU_A, SRC, c)

    def test_statut_inconnu(self):
        with self.assertRaises(ErreurMemoire):
            self.m.ajouter("fait", CONTENU_A, SRC, 0.5, statut="prouve")

    # ---------- ajout et identité ----------
    def test_ajouter_ok(self):
        eid = self.m.ajouter("fait", CONTENU_A, SRC, 0.5)
        e = self.m.consulter(eid)
        self.assertEqual(e["type"], "fait")
        self.assertEqual(e["statut"], "hypothese")
        self.assertEqual(len(e["historique"]), 1)

    def test_ids_sequentiels(self):
        a = self.m.ajouter("fait", CONTENU_A, SRC, 0.5)
        b = self.m.ajouter("regle", CONTENU_B, SRC, 0.8)
        self.assertEqual((a, b), ("E-0001", "E-0002"))

    def test_doublon_exact_refuse(self):
        self.m.ajouter("fait", CONTENU_A, SRC, 0.5)
        with self.assertRaises(ErreurMemoire):
            self.m.ajouter("fait", dict(CONTENU_A), SRC, 0.9)

    def test_meme_contenu_autre_type_ok(self):
        self.m.ajouter("fait", CONTENU_A, SRC, 0.5)
        eid = self.m.ajouter("identite", dict(CONTENU_A), SRC, 0.5)
        self.assertEqual(eid, "E-0002")

    def test_consulter_absent(self):
        with self.assertRaises(KeyError):
            self.m.consulter("E-9999")

    # ---------- recherche ----------
    def _peupler(self):
        self.m.ajouter("fait", CONTENU_A, SRC, 0.5)
        self.m.ajouter("regle", CONTENU_B, SRC, 0.8, statut="validee")

    def test_chercher_par_type(self):
        self._peupler()
        self.assertEqual(len(self.m.chercher(type_entree="fait")), 1)
        self.assertEqual(len(self.m.chercher(type_entree="regle")), 1)

    def test_chercher_par_texte(self):
        self._peupler()
        self.assertEqual(len(self.m.chercher(texte="garantit")), 1)
        self.assertEqual(len(self.m.chercher(texte="lexique")), 1)
        self.assertEqual(len(self.m.chercher(texte="inexistant")), 0)

    def test_chercher_par_statut(self):
        self._peupler()
        self.assertEqual(len(self.m.chercher(statut="validee")), 1)
        self.assertEqual(len(self.m.chercher(statut="hypothese")), 1)

    def test_chercher_combine(self):
        self._peupler()
        self.assertEqual(len(self.m.chercher(type_entree="regle", statut="validee")), 1)
        self.assertEqual(len(self.m.chercher(type_entree="fait", statut="validee")), 0)

    # ---------- révision ----------
    def test_reviser_contenu(self):
        eid = self.m.ajouter("fait", CONTENU_A, SRC, 0.5)
        nouveau = dict(CONTENU_A, lemme="garantir", methode="lexique")
        self.m.reviser(eid, contenu=nouveau, motif="correction documentaire", source="audit")
        e = self.m.consulter(eid)
        self.assertEqual(e["contenu"]["methode"], "lexique")
        self.assertEqual(e["historique"][1]["avant"]["contenu"], CONTENU_A)

    def test_reviser_statut(self):
        eid = self.m.ajouter("fait", CONTENU_A, SRC, 0.5)
        self.m.reviser(eid, statut="validee", motif="contrôle externe", source="audit")
        self.assertEqual(self.m.consulter(eid)["statut"], "validee")

    def test_reviser_motif_obligatoire(self):
        eid = self.m.ajouter("fait", CONTENU_A, SRC, 0.5)
        with self.assertRaises(ErreurMemoire):
            self.m.reviser(eid, statut="validee", motif="  ", source="audit")

    def test_reviser_source_obligatoire(self):
        eid = self.m.ajouter("fait", CONTENU_A, SRC, 0.5)
        with self.assertRaises(ErreurMemoire):
            self.m.reviser(eid, statut="validee", motif="ok", source="")

    def test_reviser_statut_inconnu(self):
        eid = self.m.ajouter("fait", CONTENU_A, SRC, 0.5)
        with self.assertRaises(ErreurMemoire):
            self.m.reviser(eid, statut="certifie", motif="ok", source="audit")

    def test_reviser_confiance_et_validation(self):
        eid = self.m.ajouter("fait", CONTENU_A, SRC, 0.5)
        self.m.reviser(eid, confiance=0.9, motif="ok", source="audit")
        self.assertEqual(self.m.consulter(eid)["confiance"], 0.9)
        with self.assertRaises(ErreurMemoire):
            self.m.reviser(eid, confiance=2.0, motif="ok", source="audit")

    def test_apres_revision_lancien_contenu_n_est_plus_un_doublon(self):
        eid = self.m.ajouter("fait", CONTENU_A, SRC, 0.5)
        nouveau = dict(CONTENU_A, methode="lexique")
        self.m.reviser(eid, contenu=nouveau, motif="correction", source="audit")
        eid2 = self.m.ajouter("fait", dict(CONTENU_A), SRC, 0.4)  # l'ancien contenu redevient ajoutable
        self.assertEqual(eid2, "E-0002")
        with self.assertRaises(ErreurMemoire):
            self.m.ajouter("fait", dict(nouveau), SRC, 0.4)  # le nouveau contenu reste unique

    def test_historique_saccumule(self):
        eid = self.m.ajouter("fait", CONTENU_A, SRC, 0.5)
        for i in range(3):
            self.m.reviser(eid, confiance=0.5 + 0.1 * i, motif="étape %d" % i, source="test")
        self.assertEqual(len(self.m.consulter(eid)["historique"]), 4)

    # ---------- contestation / réfutation : la donnée reste ----------
    def test_contester(self):
        eid = self.m.ajouter("fait", CONTENU_A, SRC, 0.5)
        self.m.contester(eid, motif="source contestée", source="revue")
        e = self.m.consulter(eid)
        self.assertEqual(e["statut"], "contested")
        self.assertEqual(e["contenu"], CONTENU_A)

    def test_refuter_conserve_la_donnee(self):
        eid = self.m.ajouter("fait", CONTENU_A, SRC, 0.5)
        self.m.refuter(eid, motif="contre-exemple", source="expérience")
        e = self.m.consulter(eid)
        self.assertEqual(e["statut"], "refutee")
        self.assertIn(e["id"], [x["id"] for x in self.m.chercher()])

    # ---------- statistiques ----------
    def test_stats(self):
        self._peupler()
        s = self.m.stats()
        self.assertEqual(s["total"], 2)
        self.assertEqual(s["par_type"], {"fait": 1, "regle": 1})
        self.assertEqual(s["par_statut"], {"hypothese": 1, "validee": 1})

    # ---------- persistance et empreinte ----------
    def test_exporter_importer_roundtrip(self):
        self._peupler()
        eid = self.m.consulter("E-0001")["id"]
        self.m.reviser(eid, statut="validee", motif="ok", source="audit")
        tmp = os.path.join(tempfile.mkdtemp(), "memoire_e1.json")
        emp = self.m.exporter(tmp)
        self.assertTrue(os.path.exists(tmp))
        m2 = MemoireConnaissances.charger(tmp)
        self.assertEqual(m2.nb(), 2)
        self.assertEqual(m2.consulter(eid), self.m.consulter(eid))
        self.assertEqual(len(m2.consulter(eid)["historique"]), 2)
        doc = json.load(open(tmp, encoding="utf-8"))
        self.assertEqual(doc["empreinte_contenu"], emp)

    def test_charger_detecte_alteration(self):
        self._peupler()
        tmp = os.path.join(tempfile.mkdtemp(), "memoire_e1.json")
        self.m.exporter(tmp)
        doc = json.load(open(tmp, encoding="utf-8"))
        doc["entrees"]["E-0001"]["contenu"]["lemme"] = "TRUQUÉ"
        tmp2 = tmp.replace(".json", "_alt.json")
        json.dump(doc, open(tmp2, "w", encoding="utf-8"), ensure_ascii=False)
        with self.assertRaises(ErreurMemoire):
            MemoireConnaissances.charger(tmp2)

    def test_charger_detecte_compteur_faux(self):
        self._peupler()
        tmp = os.path.join(tempfile.mkdtemp(), "memoire_e1.json")
        self.m.exporter(tmp)
        doc = json.load(open(tmp, encoding="utf-8"))
        doc["nb_entrees"] = 99
        tmp2 = tmp.replace(".json", "_cpt.json")
        json.dump(doc, open(tmp2, "w", encoding="utf-8"), ensure_ascii=False)
        with self.assertRaises(ErreurMemoire):
            MemoireConnaissances.charger(tmp2)

    def test_ids_continuent_apres_chargement(self):
        self._peupler()
        tmp = os.path.join(tempfile.mkdtemp(), "memoire_e1.json")
        self.m.exporter(tmp)
        m2 = MemoireConnaissances.charger(tmp)
        eid = m2.ajouter("decision", {"choix": "attendre décideur"}, SRC, 1.0)
        self.assertEqual(eid, "E-0003")

    def test_confiance_arrondie(self):
        eid = self.m.ajouter("fait", CONTENU_A, SRC, 0.55555)
        self.assertEqual(self.m.consulter(eid)["confiance"], 0.556)


if __name__ == "__main__":
    unittest.main(verbosity=2)
