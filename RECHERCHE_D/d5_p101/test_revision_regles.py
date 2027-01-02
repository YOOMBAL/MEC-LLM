# -*- coding: utf-8 -*-
import copy
import unittest

from revision_regles import (
    ErreurP101, creer_dossier, ajouter_observation,
    analyser_revision, enregistrer_decision_humaine,
)

REGLE = {
    "antecedent": ["le", "mange"],
    "consequent": ["un", "dort"],
    "statut": "HYPOTHESE_DE_REGLE_NON_VALIDEE",
    "temoins_train": ["chat", "chien"],
}


class TestP101(unittest.TestCase):
    def setUp(self):
        self.dossier = creer_dossier(REGLE)

    def test_dossier_initial_en_attente(self):
        resultat = analyser_revision(self.dossier)
        self.assertEqual(resultat["statut_revision"], "EN_ATTENTE_D_OBSERVATIONS")

    def test_ajout_contre_exemple_suspend_usage_predictif(self):
        nouveau = ajouter_observation(
            self.dossier, identifiant="obs-1", type_observation="CONTRE_EXEMPLE",
            reference_preuve="preuve:test:001", groupe_source="source-A",
        )
        resultat = analyser_revision(nouveau)
        self.assertEqual(resultat["nombre_contre_exemples"], 1)
        self.assertEqual(resultat["recommandation"],
                         "SUSPENDRE_USAGE_PREDICTIF_JUSQU_A_EXAMEN_HUMAIN")
        self.assertEqual(nouveau["regle_origine"], REGLE)

    def test_corroboration_seule_ne_valide_pas(self):
        nouveau = ajouter_observation(
            self.dossier, identifiant="obs-2", type_observation="TEMOIN",
            reference_preuve="preuve:test:002", groupe_source="source-B",
        )
        resultat = analyser_revision(nouveau)
        self.assertIn("NON_VALIDEE", resultat["statut_revision"])

    def test_journal_append_only_et_empreinte_chaine(self):
        un = ajouter_observation(
            self.dossier, identifiant="a", type_observation="TEMOIN",
            reference_preuve="p:a", groupe_source="g:a",
        )
        deux = ajouter_observation(
            un, identifiant="b", type_observation="CONTRE_EXEMPLE",
            reference_preuve="p:b", groupe_source="g:b",
        )
        self.assertEqual(len(un["evenements"]), 1)
        self.assertEqual(len(deux["evenements"]), 2)
        self.assertEqual(deux["evenements"][1]["empreinte_precedente"],
                         un["empreinte_journal"])

    def test_rejette_identifiant_duplique(self):
        un = ajouter_observation(
            self.dossier, identifiant="dup", type_observation="TEMOIN",
            reference_preuve="p:1", groupe_source="g:1",
        )
        with self.assertRaises(ErreurP101):
            ajouter_observation(
                un, identifiant="dup", type_observation="CONTRE_EXEMPLE",
                reference_preuve="p:2", groupe_source="g:2",
            )

    def test_detecte_alteration_du_journal(self):
        un = ajouter_observation(
            self.dossier, identifiant="x", type_observation="TEMOIN",
            reference_preuve="p:x", groupe_source="g:x",
        )
        altere = copy.deepcopy(un)
        altere["evenements"][0]["reference_preuve"] = "preuve-modifiee"
        with self.assertRaises(ErreurP101):
            analyser_revision(altere)

    def test_decision_humaine_explicite(self):
        avec_contre = ajouter_observation(
            self.dossier, identifiant="c", type_observation="CONTRE_EXEMPLE",
            reference_preuve="p:c", groupe_source="g:c",
        )
        decide = enregistrer_decision_humaine(
            avec_contre, decision="RESTREINDRE",
            justification="Le contre-exemple délimite le domaine de validité.",
            reference_decideur="decision-humaine-001",
        )
        self.assertEqual(decide["decision_humaine"]["decision"], "RESTREINDRE")
        self.assertEqual(decide["regle_origine"], REGLE)

    def test_rejette_decision_sans_justification(self):
        with self.assertRaises(ErreurP101):
            enregistrer_decision_humaine(
                self.dossier, decision="MAINTENIR",
                justification="", reference_decideur="d-1",
            )

    def test_rejette_type_inconnu(self):
        with self.assertRaises(ErreurP101):
            ajouter_observation(
                self.dossier, identifiant="bad", type_observation="PEUT_ETRE",
                reference_preuve="p", groupe_source="g",
            )


if __name__ == "__main__":
    unittest.main()
