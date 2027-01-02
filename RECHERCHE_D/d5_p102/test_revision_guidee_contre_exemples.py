# -*- coding: utf-8 -*-
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
from revision_guidee_contre_exemples import (
    ErreurP102, proposer_affinements, evaluer_affinements
)
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "d5_p101")))
from revision_regles import creer_dossier, ajouter_observation


def fixture():
    d = creer_dossier({"antecedent": ["A"], "consequent": ["B"], "statut": "CANDIDATE"})
    rows = [
        ("e1", "TEMOIN", "parler", "g1", "p1"),
        ("e2", "TEMOIN", "manger", "g2", "p2"),
        ("e3", "CONTRE_EXEMPLE", "chat", "g3", "p3"),
    ]
    obs = []
    for eid, typ, forme, groupe, preuve in rows:
        d = ajouter_observation(d, identifiant=eid, type_observation=typ,
                                reference_preuve=preuve, groupe_source=groupe)
        obs.append({"evenement_id": eid, "forme": forme, "antecedent_present": True,
                    "consequent_present": typ == "TEMOIN", "groupe_source": groupe,
                    "reference_preuve": preuve})
    return d, obs


class TestP102(unittest.TestCase):
    def test_propose_finale_r(self):
        d, obs = fixture()
        p = proposer_affinements(d, obs)
        self.assertTrue(any(c["condition"] == {"caracteristique": "finale", "valeur": "r"} for c in p["candidats"]))

    def test_contre_exemple_p101_obligatoire(self):
        d = creer_dossier({"antecedent": ["A"], "consequent": ["B"], "statut": "CANDIDATE"})
        with self.assertRaisesRegex(ErreurP102, "contre_exemple"):
            proposer_affinements(d, [])

    def test_journal_complet_obligatoire(self):
        d, obs = fixture()
        with self.assertRaisesRegex(ErreurP102, "chaque_evenement"):
            proposer_affinements(d, obs[:-1])

    def test_correspondance_type_journal(self):
        d, obs = fixture()
        obs[0]["consequent_present"] = False
        with self.assertRaisesRegex(ErreurP102, "incoherente"):
            proposer_affinements(d, obs)

    def test_correspondance_source(self):
        d, obs = fixture()
        obs[0]["groupe_source"] = "autre"
        with self.assertRaisesRegex(ErreurP102, "incoherente"):
            proposer_affinements(d, obs)

    def test_aucun_candidat_si_pas_discriminant(self):
        d, obs = fixture()
        obs[2]["forme"] = "finir"
        p = proposer_affinements(d, obs)
        self.assertEqual(p["candidats"], [])

    def test_evaluation_validation_contredit(self):
        d, obs = fixture()
        p = proposer_affinements(d, obs)
        val = [
            {"forme": "courir", "antecedent_present": True, "consequent_present": True, "groupe_source": "v1", "reference_preuve": "v1"},
            {"forme": "venir", "antecedent_present": True, "consequent_present": False, "groupe_source": "v2", "reference_preuve": "v2"},
        ]
        r = evaluer_affinements(p, val)
        finale = next(x for x in r["resultats"] if x["candidat_id"] == "affinement_finale_r")
        self.assertEqual(finale["statut"], "CONTREDIT_SUR_VALIDATION")

    def test_validation_ne_modifie_pas_proposition(self):
        d, obs = fixture()
        p = proposer_affinements(d, obs)
        avant = repr(p)
        evaluer_affinements(p, [])
        self.assertEqual(repr(p), avant)

    def test_aucune_promotion(self):
        d, obs = fixture()
        p = proposer_affinements(d, obs)
        self.assertTrue(p["aucune_promotion_automatique"])
        self.assertTrue(all(c["statut"] == "HYPOTHESE_CANDIDATE_NON_VALIDEE" for c in p["candidats"]))

    def test_doublon_evenement_refuse(self):
        d, obs = fixture()
        obs[1]["evenement_id"] = obs[0]["evenement_id"]
        with self.assertRaisesRegex(ErreurP102, "duplique"):
            proposer_affinements(d, obs)

    def test_groupes_independants_minimum(self):
        d, obs = fixture()
        obs[1]["groupe_source"] = obs[0]["groupe_source"]
        # The mismatch against P101 ledger is caught before any candidate is made.
        with self.assertRaisesRegex(ErreurP102, "incoherente"):
            proposer_affinements(d, obs)


if __name__ == "__main__":
    unittest.main()
