# -*- coding: utf-8 -*-
import unittest
from copy import deepcopy

from adaptateurs_baselines import (
    ErreurP109, SCHEMA, construire_lexique_train, predire, valider_cas
)


def cas(cid, features):
    return {"case_id": cid, "input": {"surface": "forme test", "features": features}}


class TestP109(unittest.TestCase):
    def setUp(self):
        self.cases = [
            cas("C1", {"lexical_key": "chat", "genre": "m"}),
            cas("C2", {"lexical_key": "chien", "genre": "m"}),
            cas("C3", {"lexical_key": "inconnu", "genre": "f"}),
        ]

    def test_b0_abstient_toujours(self):
        sorties = predire(self.cases, "B0")
        self.assertEqual(len(sorties), 3)
        self.assertTrue(all(x["abstain"] for x in sorties))

    def test_b1_lexique_exact(self):
        modele = construire_lexique_train([
            {"features": {"lexical_key": "chat"}, "label": "NOM"},
            {"features": {"lexical_key": "chien"}, "label": "NOM"},
        ])
        sorties = predire(self.cases, "B1", modele)
        self.assertFalse(sorties[0]["abstain"])
        self.assertEqual(sorties[0]["prediction"], "NOM")
        self.assertTrue(sorties[2]["abstain"])

    def test_collision_lexicale_entraine_abstention(self):
        modele = construire_lexique_train([
            {"features": {"lexical_key": "chat"}, "label": "NOM"},
            {"features": {"lexical_key": "chat"}, "label": "VERBE"},
        ])
        sortie = predire([self.cases[0]], "B1", modele)[0]
        self.assertTrue(sortie["abstain"])

    def test_b2_motif_concordant(self):
        modele = {"schema": SCHEMA, "type": "MOTIFS_GELES", "patterns": [
            {"id": "R1", "label": "NOM", "conditions": {"genre": "m"}}
        ]}
        sortie = predire([self.cases[0]], "B2", modele)[0]
        self.assertEqual(sortie["prediction"], "NOM")
        self.assertFalse(sortie["abstain"])

    def test_b2_motifs_en_conflit_abstention(self):
        modele = {"schema": SCHEMA, "type": "MOTIFS_GELES", "patterns": [
            {"id": "R1", "label": "NOM", "conditions": {"genre": "m"}},
            {"id": "R2", "label": "VERBE", "conditions": {"lexical_key": "chat"}},
        ]}
        self.assertTrue(predire([self.cases[0]], "B2", modele)[0]["abstain"])

    def test_b2_motifs_unanimes_conservent_toutes_traces(self):
        modele = {"schema": SCHEMA, "type": "MOTIFS_GELES", "patterns": [
            {"id": "R1", "label": "NOM", "conditions": {"genre": "m"}},
            {"id": "R2", "label": "NOM", "conditions": {"lexical_key": "chat"}},
        ]}
        sortie = predire([self.cases[0]], "B2", modele)[0]
        self.assertEqual(len(sortie["rule_ids"]), 2)

    def test_entrees_non_modifiees(self):
        original = deepcopy(self.cases)
        predire(self.cases, "B0")
        self.assertEqual(self.cases, original)

    def test_case_id_duplique_refuse(self):
        with self.assertRaises(ErreurP109):
            valider_cas([self.cases[0], self.cases[0]])

    def test_input_interdit_label_fuite(self):
        mauvais = {"case_id": "C", "input": {"features": {"x": "a"}, "label": "NOM"}}
        with self.assertRaises(ErreurP109):
            valider_cas([mauvais])

    def test_features_non_scalaires_refusees(self):
        with self.assertRaises(ErreurP109):
            valider_cas([cas("C", {"liste": ["a", "b"]})])

    def test_features_vides_refusees(self):
        with self.assertRaises(ErreurP109):
            valider_cas([cas("C", {})])

    def test_lexique_train_vide_refuse(self):
        with self.assertRaises(ErreurP109):
            construire_lexique_train([])

    def test_lexical_key_absente_refuse(self):
        with self.assertRaises(ErreurP109):
            construire_lexique_train([{"features": {"x": "a"}, "label": "NOM"}])

    def test_systeme_inconnu_refuse(self):
        with self.assertRaises(ErreurP109):
            predire(self.cases, "MEC")

    def test_modele_b1_absent_refuse(self):
        with self.assertRaises(ErreurP109):
            predire(self.cases, "B1")

    def test_modele_b2_invalide_refuse(self):
        with self.assertRaises(ErreurP109):
            predire(self.cases, "B2", {"patterns": []})

    def test_pattern_id_duplique_refuse(self):
        modele = {"schema": SCHEMA, "type": "MOTIFS_GELES", "patterns": [
            {"id": "R", "label": "NOM", "conditions": {"x": "a"}},
            {"id": "R", "label": "NOM", "conditions": {"x": "b"}},
        ]}
        with self.assertRaises(ErreurP109):
            predire([cas("C", {"x": "a"})], "B2", modele)

    def test_pattern_vide_refuse(self):
        modele = {"schema": SCHEMA, "type": "MOTIFS_GELES", "patterns": [
            {"id": "R", "label": "NOM", "conditions": {}}
        ]}
        with self.assertRaises(ErreurP109):
            predire([cas("C", {"x": "a"})], "B2", modele)

    def test_lexique_marque_train_uniquement(self):
        modele = construire_lexique_train([
            {"features": {"lexical_key": "chat"}, "label": "NOM"}
        ])
        self.assertFalse(modele["utilise_validation"])
        self.assertFalse(modele["utilise_test"])
        self.assertFalse(modele["extraction_lexicale_effectuee"])

    def test_predictions_contrat_d5_p56(self):
        modele = construire_lexique_train([
            {"features": {"lexical_key": "chat"}, "label": "NOM"}
        ])
        sortie = predire([self.cases[0]], "B1", modele)[0]
        self.assertEqual(set(sortie), {
            "case_id", "prediction", "abstain", "rule_ids", "evidence_ids"
        })

    def test_lexical_key_inconnue_abstention(self):
        modele = construire_lexique_train([
            {"features": {"lexical_key": "chat"}, "label": "NOM"}
        ])
        self.assertTrue(predire([self.cases[2]], "B1", modele)[0]["abstain"])


if __name__ == "__main__":
    unittest.main()
