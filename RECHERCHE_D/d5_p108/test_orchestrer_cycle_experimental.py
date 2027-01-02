# -*- coding: utf-8 -*-
"""Tests synthétiques P108 : coordination, cloisonnement et non-invention."""
import unittest
from copy import deepcopy

from orchestrer_cycle_experimental import (
    ErreurP108, preparer_cycle, integrer_resultat_cycle
)


def hypothese(hid="H1"):
    return {"id": hid, "proposition": "Si A, alors B."}


def observation(oid, partition, consequent=True, hid="H1", exp=None):
    item = {
        "id": oid, "candidat_id": hid, "partition": partition,
        "forme": "A B", "antecedent_present": True,
        "consequent_present": consequent, "groupe_source": "G-" + oid,
        "reference_preuve": "REF-" + oid, "independance_declaree": False,
    }
    if exp is not None:
        item["experience_id"] = exp
    return item


def plan(partition="VALIDATION"):
    return {
        "id": "EXP-1", "action": "COLLECTER_PREMIERE_OBSERVATION_TRACABLE",
        "partition": partition, "hypotheses_cibles": ["H1"],
        "forme_proposee": "Chercher une occurrence nouvelle de A.",
    }


class TestP108(unittest.TestCase):
    def test_preparation_diagnostique_et_priorise(self):
        resultat = preparer_cycle(
            [hypothese()], {"H1": []}, [plan()]
        )
        self.assertEqual(resultat["schema"], "MEC-LLM-D5-P108-v1")
        self.assertEqual(resultat["diagnostics_par_hypothese"]["H1"]
                         ["diagnostics_separes"]["VALIDATION"]["diagnostic"],
                         "NON_ETABLIE")
        self.assertEqual(resultat["priorisation"]["experiences_classees"][0]["id"], "EXP-1")

    def test_deux_partitions_restees_distinctes(self):
        obs = [observation("V1", "VALIDATION"), observation("T1", "TEST")]
        resultat = preparer_cycle([hypothese()], {"H1": obs}, [plan()])
        diag = resultat["diagnostics_par_hypothese"]["H1"]["diagnostics_separes"]
        self.assertEqual(diag["VALIDATION"]["nombre_preuves_pour"], 1)
        self.assertEqual(diag["TEST"]["nombre_preuves_pour"], 1)

    def test_train_ne_devient_pas_preuve_externe(self):
        resultat = preparer_cycle(
            [hypothese()], {"H1": [observation("TR1", "TRAIN")]}, [plan()]
        )
        diag = resultat["diagnostics_par_hypothese"]["H1"]
        self.assertEqual(diag["diagnostics_separes"]["VALIDATION"]["diagnostic"], "NON_ETABLIE")
        self.assertEqual(diag["observations_train_exclues"], ["TR1"])

    def test_entrees_non_modifiees(self):
        hs, obs, plans = [hypothese()], {"H1": []}, [plan()]
        avant = deepcopy((hs, obs, plans))
        preparer_cycle(hs, obs, plans)
        self.assertEqual((hs, obs, plans), avant)

    def test_hypotheses_vides_refusees(self):
        with self.assertRaises(ErreurP108):
            preparer_cycle([], {}, [])

    def test_doublon_hypothese_refuse(self):
        with self.assertRaises(ErreurP108):
            preparer_cycle([hypothese(), hypothese()], {"H1": []}, [plan()])

    def test_observations_map_invalide(self):
        with self.assertRaises(ErreurP108):
            preparer_cycle([hypothese()], [], [plan()])

    def test_plan_cible_absente_refuse(self):
        p = plan()
        p["hypotheses_cibles"] = ["INCONNUE"]
        with self.assertRaises(ValueError):
            preparer_cycle([hypothese()], {"H1": []}, [p])

    def test_validation_integree_et_cycle_reouvert(self):
        resultat = integrer_resultat_cycle(
            plan(), hypothese(), [],
            [observation("NEW1", "VALIDATION", exp="EXP-1")]
        )
        self.assertTrue(resultat["cycle_reouvert"])
        self.assertEqual(resultat["resultat_integration"]["mode"], "MISE_A_JOUR_VALIDATION")
        self.assertEqual(resultat["resultat_integration"]["nombre_observations_ajoutees"], 1)

    def test_test_isole_ne_modifie_pas_dossier(self):
        ancien = [observation("V1", "VALIDATION")]
        hist = [{"trace": "conservee"}]
        avant = deepcopy((ancien, hist))
        resultat = integrer_resultat_cycle(
            plan("TEST"), hypothese(), ancien,
            [observation("T2", "TEST", exp="EXP-1")], hist
        )
        self.assertTrue(resultat["evaluation_test_isolee"])
        self.assertEqual(resultat["resultat_integration"]["observations_conservees"], avant[0])
        self.assertEqual(resultat["resultat_integration"]["historique_conserve"], avant[1])

    def test_mauvais_id_experience_refuse(self):
        mauvais = observation("NEW2", "VALIDATION", exp="AUTRE")
        with self.assertRaises(ValueError):
            integrer_resultat_cycle(plan(), hypothese(), [], [mauvais])

    def test_mauvaise_partition_refusee(self):
        mauvais = observation("NEW3", "TEST", exp="EXP-1")
        with self.assertRaises(ValueError):
            integrer_resultat_cycle(plan(), hypothese(), [], [mauvais])

    def test_mauvaise_hypothese_refusee(self):
        with self.assertRaises(ValueError):
            integrer_resultat_cycle(plan(), hypothese("H2"), [],
                                    [observation("NEW4", "VALIDATION", hid="H2", exp="EXP-1")])

    def test_aucune_promotion_automatique(self):
        resultat = preparer_cycle([hypothese()], {"H1": []}, [plan()])
        self.assertFalse(resultat["promotion_automatique"])
        self.assertIsNone(resultat["decision_automatique"])
        self.assertFalse(resultat["plans_experimentaux_executes"])

    def test_plan_test_marque_evaluation_seulement(self):
        resultat = preparer_cycle([hypothese()], {"H1": []}, [plan("TEST")])
        classe = resultat["priorisation"]["experiences_classees"][0]
        self.assertTrue(classe["test_reste_evaluation_seulement"])
        self.assertFalse(classe["alimente_induction"])

    def test_pas_de_resultat_vide(self):
        with self.assertRaises(ValueError):
            integrer_resultat_cycle(plan(), hypothese(), [], [])

    def test_sortie_indique_absence_authentification_sources(self):
        resultat = preparer_cycle([hypothese()], {"H1": []}, [plan()])
        self.assertFalse(resultat["sources_externes_authentifiees"])


if __name__ == "__main__":
    unittest.main()
