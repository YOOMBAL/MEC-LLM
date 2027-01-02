# -*- coding: utf-8 -*-
"""Tests synthétiques P105 : cloisonnement des partitions et mémoire des révisions."""
import unittest
from copy import deepcopy

from diagnostic_limites_connaissance import SCHEMA as SCHEMA_P104
from diagnostic_limites_connaissance import diagnostiquer
from diagnostiquer_hypothese import (
    SCHEMA, ErreurP105, diagnostiquer_hypothese,
    enregistrer_revision, verifier_historique,
)


def obs(i, partition, groupe, consequent=True, antecedent=True):
    return {
        "id": "o" + str(i), "candidat_id": "h1",
        "partition": partition, "forme": "forme" + str(i),
        "antecedent_present": antecedent, "consequent_present": consequent,
        "groupe_source": groupe, "reference_preuve": "ref" + str(i),
        "independance_declaree": True,
    }


class TestP105(unittest.TestCase):
    def setUp(self):
        self.h = {"id": "h1", "proposition": "Si A alors B."}

    def test_train_exclu_des_preuves(self):
        r = diagnostiquer_hypothese(self.h, [obs(1, "TRAIN", "train")])
        self.assertEqual(r["diagnostics_separes"]["VALIDATION"]["diagnostic"], "NON_ETABLIE")
        self.assertEqual(r["observations_train_exclues"], ["o1"])
        self.assertFalse(r["train_utilise_comme_preuve_externe"])

    def test_validation_et_test_separes(self):
        r = diagnostiquer_hypothese(self.h, [
            obs(1, "VALIDATION", "v1", True),
            obs(2, "TEST", "t1", False),
        ])
        self.assertEqual(r["diagnostics_separes"]["VALIDATION"]["diagnostic"], "FAIBLEMENT_ETAYEE")
        self.assertEqual(r["diagnostics_separes"]["TEST"]["diagnostic"],
                         "CONTREDITE_PAR_LES_ELEMENTS_FOURNIS")
        self.assertTrue(r["aucun_melange_validation_test"])

    def test_plusieurs_groupes_ne_promouvoient_pas_hypothese(self):
        r = diagnostiquer_hypothese(self.h, [
            obs(1, "TEST", "g1"), obs(2, "TEST", "g2")])
        d = r["diagnostics_separes"]["TEST"]
        self.assertEqual(d["diagnostic"], "ETAYEE_SANS_CONTRE_EXEMPLE_OBSERVE")
        self.assertFalse(r["promotion_automatique"])
        self.assertEqual(d["statut_epistemique_fourni"], "HYPOTHESE")

    def test_contradiction_preservee_dans_la_partition(self):
        r = diagnostiquer_hypothese(self.h, [
            obs(1, "TEST", "g1", True), obs(2, "TEST", "g2", False)])
        self.assertEqual(r["diagnostics_separes"]["TEST"]["diagnostic"], "CONTRADICTOIRE")

    def test_observation_hors_antecedent_exclue(self):
        r = diagnostiquer_hypothese(self.h, [obs(1, "TEST", "g1", False, False)])
        self.assertEqual(r["diagnostics_separes"]["TEST"]["diagnostic"], "NON_ETABLIE")
        self.assertEqual(r["observations_hors_antecedent_exclues"], ["o1"])

    def test_reference_ne_peut_pas_fuiter_entre_partitions(self):
        a, b = obs(1, "TRAIN", "g1"), obs(2, "TEST", "g2")
        b["reference_preuve"] = a["reference_preuve"]
        with self.assertRaises(ErreurP105):
            diagnostiquer_hypothese(self.h, [a, b])

    def test_candidat_et_observation_doivent_correspondre(self):
        a = obs(1, "TEST", "g1")
        a["candidat_id"] = "autre"
        with self.assertRaises(ErreurP105):
            diagnostiquer_hypothese(self.h, [a])

    def test_identifiant_observation_duplique_refuse(self):
        a = obs(1, "TEST", "g1")
        with self.assertRaises(ErreurP105):
            diagnostiquer_hypothese(self.h, [a, dict(a)])

    def test_entree_non_modifiee(self):
        h = deepcopy(self.h)
        observations = [obs(1, "TEST", "g1")]
        avant = deepcopy(observations)
        diagnostiquer_hypothese(h, observations)
        self.assertEqual(observations, avant)
        self.assertEqual(h, self.h)

    def test_historique_append_only_et_verifiable(self):
        d = diagnostiquer_hypothese(self.h, [obs(1, "TEST", "g1")])
        h0 = []
        r1 = enregistrer_revision(h0, d, "MAINTENIR_HYPOTHESE", "evaluateur-A")
        r2 = enregistrer_revision(r1["historique"], d, "DEMANDER_CONTRE_EXEMPLES", "evaluateur-A")
        self.assertEqual(len(h0), 0)
        self.assertEqual(r1["nombre_evenements"], 1)
        self.assertEqual(r2["nombre_evenements"], 2)
        self.assertTrue(verifier_historique(r2["historique"])["valide"])

    def test_historique_altere_est_detecte(self):
        d = diagnostiquer_hypothese(self.h, [obs(1, "TEST", "g1")])
        r = enregistrer_revision([], d, "A_REVOIR", "evaluateur")
        altered = deepcopy(r["historique"])
        altered[0]["decision_humaine_declaree"] = "VALIDER"
        with self.assertRaises(ErreurP105):
            verifier_historique(altered)

    def test_ordre_historique_invalide_refuse(self):
        d = diagnostiquer_hypothese(self.h, [obs(1, "TEST", "g1")])
        r = enregistrer_revision([], d, "A_REVOIR", "evaluateur")
        with self.assertRaises(ErreurP105):
            verifier_historique(r["historique"] + r["historique"])

    def test_decision_humaine_non_authentifiee(self):
        d = diagnostiquer_hypothese(self.h, [obs(1, "TEST", "g1")])
        r = enregistrer_revision([], d, "VALIDER", "personne-declaree")
        self.assertFalse(r["decision_humaine_verifiee"])
        self.assertFalse(r["verite_objective_etablie"])

    def test_lot_vide_donne_deux_diagnostics_non_etablis(self):
        r = diagnostiquer_hypothese(self.h, [])
        self.assertEqual(r["diagnostics_separes"]["VALIDATION"]["diagnostic"], "NON_ETABLIE")
        self.assertEqual(r["diagnostics_separes"]["TEST"]["diagnostic"], "NON_ETABLIE")


if __name__ == "__main__":
    unittest.main()
