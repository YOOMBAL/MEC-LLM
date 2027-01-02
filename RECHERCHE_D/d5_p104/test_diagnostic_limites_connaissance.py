# -*- coding: utf-8 -*-
"""Tests synthétiques P104 : états épistémiques et abstention."""
import unittest
from copy import deepcopy

from diagnostic_limites_connaissance import diagnostiquer, diagnostiquer_lot, ErreurP104


def base(statut="OBSERVATION", preuves=None):
    return {"id": "p1", "proposition": "La proposition est soutenue.",
            "statut": statut, "preuves": preuves or []}


def preuve(pid, groupe, position="POUR", independante=False):
    return {"id": pid, "reference": "ref-" + pid,
            "source_group": groupe, "position": position,
            "independante": independante}


class TestDiagnosticLimites(unittest.TestCase):
    def test_aucune_preuve_non_etablie(self):
        self.assertEqual(diagnostiquer(base())["diagnostic"], "NON_ETABLIE")

    def test_un_seul_groupe_faible_etayage(self):
        r = diagnostiquer(base(preuves=[preuve("e1", "g1")]))
        self.assertEqual(r["diagnostic"], "FAIBLEMENT_ETAYEE")

    def test_deux_groupes_etayage_prudent(self):
        r = diagnostiquer(base(preuves=[preuve("e1", "g1"), preuve("e2", "g2")]))
        self.assertEqual(r["diagnostic"], "ETAYEE_SANS_CONTRE_EXEMPLE_OBSERVE")

    def test_contradiction_explicite(self):
        r = diagnostiquer(base(preuves=[
            preuve("e1", "g1", "POUR"), preuve("e2", "g2", "CONTRE")]))
        self.assertEqual(r["diagnostic"], "CONTRADICTOIRE")

    def test_preuve_contraire_seule(self):
        r = diagnostiquer(base(preuves=[preuve("e1", "g1", "CONTRE")]))
        self.assertEqual(r["diagnostic"], "CONTREDITE_PAR_LES_ELEMENTS_FOURNIS")

    def test_hypothese_n_est_jamais_promue(self):
        r = diagnostiquer(base("HYPOTHESE", [
            preuve("e1", "g1"), preuve("e2", "g2")]))
        self.assertFalse(r["promotion_automatique"])
        self.assertIn("conserver_comme_hypothese_sans_promotion_automatique",
                      r["actions_suivantes"])

    def test_decision_humaine_reste_distincte(self):
        r = diagnostiquer(base("DECISION_HUMAINE", [preuve("e1", "g1")]))
        self.assertEqual(r["diagnostic"], "DECISION_HUMAINE_REQUISE")

    def test_independance_declaree_n_est_pas_verifiee(self):
        r = diagnostiquer(base(preuves=[
            preuve("e1", "g1", independante=True),
            preuve("e2", "g2", independante=True)]))
        self.assertFalse(r["independance_verifiee"])
        self.assertFalse(r["verite_objective_etablie"])

    def test_identifiant_preuve_duplique_refuse(self):
        p = preuve("e1", "g1")
        with self.assertRaises(ErreurP104):
            diagnostiquer(base(preuves=[p, p]))

    def test_reference_et_groupe_obligatoires(self):
        p = preuve("e1", "g1")
        p["reference"] = " "
        with self.assertRaises(ErreurP104):
            diagnostiquer(base(preuves=[p]))

    def test_position_invalide_refusee(self):
        with self.assertRaises(ErreurP104):
            diagnostiquer(base(preuves=[preuve("e1", "g1", "PEUT_ETRE")]))

    def test_lot_refuse_identifiants_proposition_dupliques(self):
        with self.assertRaises(ErreurP104):
            diagnostiquer_lot([base(), base()])

    def test_entree_non_modifiee(self):
        entree = base(preuves=[preuve("e1", "g1"), preuve("e2", "g2")])
        avant = deepcopy(entree)
        diagnostiquer(entree)
        self.assertEqual(entree, avant)

    def test_lot_vide_est_valide(self):
        r = diagnostiquer_lot([])
        self.assertEqual(r["nombre_propositions"], 0)
        self.assertTrue(r["aucune_promotion_automatique"])


if __name__ == "__main__":
    unittest.main()
