# -*- coding: utf-8 -*-
import os
import sys
import unittest
sys.path.insert(0, os.path.dirname(__file__))
from comparaison_hypotheses import comparer_hypotheses, ErreurP103


def cas(forme, consequent, ref, groupe):
    return {"forme": forme, "antecedent_present": True, "consequent_present": consequent,
            "groupe_source": groupe, "reference_preuve": ref}


class TestP103(unittest.TestCase):
    def setUp(self):
        self.candidats = [
            {"id": "finale_r", "condition": {"caracteristique": "finale", "valeur": "r"}},
            {"id": "initiale_p", "condition": {"caracteristique": "initiale", "valeur": "p"}},
        ]
        self.validation = [cas("parler", True, "v1", "s1"), cas("partir", False, "v2", "s2"),
                           cas("manger", True, "v3", "s3"), cas("chat", False, "v4", "s4")]

    def test_compare_plusieurs_hypotheses(self):
        r = comparer_hypotheses(self.candidats, self.validation)
        self.assertEqual(r["nombre_candidats"], 2)
        self.assertEqual(len(r["resultats"]), 2)

    def test_detecte_contre_exemple(self):
        r = comparer_hypotheses(self.candidats, self.validation)
        a = next(x for x in r["resultats"] if x["candidat_id"] == "finale_r")
        self.assertEqual(a["contre_exemples"], 1)
        self.assertEqual(a["statut"], "CONTREDIT")

    def test_desaccord_couverture(self):
        r = comparer_hypotheses(self.candidats, self.validation)
        self.assertTrue(r["desaccords"])

    def test_aucun_classement_automatique(self):
        r = comparer_hypotheses(self.candidats, self.validation)
        self.assertIsNone(r["classement_automatique"])
        self.assertTrue(r["decision_humaine_requise"])

    def test_ignore_cas_sans_antecedent(self):
        rows = self.validation + [{"forme":"parler", "antecedent_present":False,
            "consequent_present":True, "groupe_source":"s5", "reference_preuve":"v5"}]
        r = comparer_hypotheses(self.candidats, rows)
        self.assertEqual(r["nombre_cas_validation"], 4)

    def test_rejette_id_duplique(self):
        with self.assertRaisesRegex(ErreurP103, "duplique"):
            comparer_hypotheses([self.candidats[0], self.candidats[0]], self.validation)

    def test_rejette_cas_incomplet(self):
        with self.assertRaisesRegex(ErreurP103, "incomplet"):
            comparer_hypotheses(self.candidats, [{"forme":"x"}])

    def test_non_evaluable_si_condition_non_supportee(self):
        c = [{"id":"apostrophe", "condition":{"caracteristique":"contient_apostrophe","valeur":True}}]
        r = comparer_hypotheses(c, self.validation)
        self.assertEqual(r["resultats"][0]["statut"], "NON_EVALUABLE")

    def test_aucune_promotion(self):
        r = comparer_hypotheses(self.candidats, self.validation)
        self.assertTrue(r["aucune_promotion_automatique"])
        self.assertFalse(r["validation_utilisee_pour_induction"])

    def test_ne_modifie_pas_entrees(self):
        import copy
        c, v = copy.deepcopy(self.candidats), copy.deepcopy(self.validation)
        comparer_hypotheses(c, v)
        self.assertEqual(c, self.candidats)
        self.assertEqual(v, self.validation)


if __name__ == "__main__":
    unittest.main()
