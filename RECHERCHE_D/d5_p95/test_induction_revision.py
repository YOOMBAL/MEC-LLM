# -*- coding: utf-8 -*-
import copy, unittest
from induction_revision import (ErreurP95, induire_hypotheses, predire,
                                confronter_et_reviser, evaluer_sur_cas_caches)

def train():
    return [
      {"observation_id":"o1","features":{"couleur":"rouge","forme":"cercle"},"label":"A"},
      {"observation_id":"o2","features":{"couleur":"rouge","forme":"carre"},"label":"A"},
      {"observation_id":"o3","features":{"couleur":"bleu","forme":"cercle"},"label":"B"},
      {"observation_id":"o4","features":{"couleur":"bleu","forme":"carre"},"label":"B"},
    ]

class TestP95(unittest.TestCase):
    def test_induit_regle_et_transfere_a_forme_nouvelle(self):
        model=induire_hypotheses(train())
        result=predire(model,{"couleur":"rouge","forme":"triangle"})
        self.assertEqual(result["status"],"PREDICTION_CANDIDATE")
        self.assertEqual(result["label"],"A")
    def test_s_abstient_si_aucune_hypothese(self):
        self.assertEqual(predire(induire_hypotheses(train()),{"matiere":"bois"})["status"],"ABSTENTION")
    def test_conflit_sur_hypotheses_de_meme_simplicite(self):
        rows=train()+[
          {"observation_id":"o5","features":{"texture":"lisse","forme":"rond"},"label":"A"},
          {"observation_id":"o6","features":{"texture":"lisse","forme":"ovale"},"label":"A"},
          {"observation_id":"o7","features":{"texture":"rugueux","forme":"rond"},"label":"B"},
          {"observation_id":"o8","features":{"texture":"rugueux","forme":"ovale"},"label":"B"},
        ]
        model=induire_hypotheses(rows)
        self.assertEqual(predire(model,{"couleur":"rouge","texture":"lisse"})["status"],"PREDICTION_CANDIDATE")
    def test_contre_exemple_reduit_hypothese_generale(self):
        counter=[{"observation_id":"c1","features":{"couleur":"rouge","forme":"triangle"},"label":"B"}]
        report=confronter_et_reviser(train(),counter)
        self.assertNotEqual(report["empreinte_avant"],report["empreinte_apres"])
        self.assertFalse(report["promotion_automatique"])
    def test_evaluation_cachee_separee(self):
        model=induire_hypotheses(train())
        report=evaluer_sur_cas_caches(model,[
          {"case_id":"v1","features":{"couleur":"rouge","forme":"triangle"},"attendu":"A"},
          {"case_id":"v2","features":{"couleur":"bleu","forme":"triangle"},"attendu":"B"}])
        self.assertEqual(report["corrects"],2)
        self.assertTrue(report["attendus_non_integres_aux_hypotheses"])
    def test_refuse_identifiant_reutilise(self):
        with self.assertRaises(ErreurP95):
            confronter_et_reviser(train(),[train()[0]])
    def test_refuse_observation_mal_formee(self):
        with self.assertRaises(ErreurP95):
            induire_hypotheses([{"features":{"x":1},"label":"A"}])
    def test_refuse_espace_trop_grand(self):
        with self.assertRaises(ErreurP95):
            induire_hypotheses(train(),plafond=1)
    def test_ne_modifie_pas_observations(self):
        rows=copy.deepcopy(train()); before=copy.deepcopy(rows)
        induire_hypotheses(rows)
        self.assertEqual(rows,before)

if __name__=="__main__": unittest.main(verbosity=2)
