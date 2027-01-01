# -*- coding: utf-8 -*-
import unittest

from audit_heterogeneite_contextuelle import (
    ErreurAuditHeterogeneite,
    auditer_heterogeneite_contextuelle,
)


class TestAuditHeterogeneiteContextuelle(unittest.TestCase):
    def setUp(self):
        self.train = [
            "Un avocat conseille le client.",
            "Le client consulte un avocat.",
            "Je coupe un avocat mur.",
            "Cet avocat est delicieux.",
            "Le chat mange ici.",
            "Le chat dort dehors.",
            "Le chien mange dehors.",
            "Le chien dort ici.",
        ]
        self.resultat = auditer_heterogeneite_contextuelle(self.train)

    def _forme(self, nom):
        return next(
            forme for forme in self.resultat.formes_auditees
            if forme["forme"] == nom
        )

    def test_audit_repere_une_forme_a_contextes_tres_divers(self):
        avocat = self._forme("avocat")
        self.assertEqual(
            avocat["statut_audit"],
            "DIVERSITE_CONTEXTUELLE_ELEVEE_A_REVOIR",
        )
        self.assertGreaterEqual(avocat["nombre_contextes_distincts"], 4)
        self.assertGreaterEqual(
            avocat["entropie_contextuelle_normalisee"], 0.75
        )

    def test_contextes_et_comptages_sont_tracables(self):
        avocat = self._forme("avocat")
        contextes = {c["contexte"] for c in avocat["contextes_ordonnes"]}
        self.assertIn("GAUCHE:un", contextes)
        self.assertIn("DROITE:conseille", contextes)
        self.assertEqual(avocat["support_phrases_distinctes"], 4)
        self.assertEqual(avocat["nombre_occurrences"], 4)

    def test_support_insuffisant_ne_declenche_pas_alerte(self):
        chat = self._forme("chat")
        self.assertEqual(
            chat["statut_audit"],
            "SUPPORT_INSUFFISANT_POUR_CONCLURE",
        )

    def test_classes_p74_ne_sont_pas_supprimees_ou_modifiees(self):
        for classe in self.resultat.classes_auditees:
            self.assertFalse(classe["classe_modifiee"])
            self.assertIn(
                classe["statut_audit"],
                {
                    "CLASSE_AVEC_FORME_A_REEXAMINER",
                    "AUCUNE_ALERTE_SELON_CES_SEUILS",
                },
            )
        self.assertEqual(
            [c["formes"] for c in self.resultat.classes_originales],
            [c["formes"] for c in self.resultat.classes_auditees],
        )

    def test_empreinte_et_audit_reproductibles(self):
        autre = auditer_heterogeneite_contextuelle(self.train)
        self.assertEqual(self.resultat.empreinte_train, autre.empreinte_train)
        self.assertEqual(self.resultat.formes_auditees, autre.formes_auditees)
        self.assertEqual(self.resultat.classes_auditees, autre.classes_auditees)

    def test_ordre_entree_n_influence_pas_audit(self):
        autre = auditer_heterogeneite_contextuelle(list(reversed(self.train)))
        self.assertEqual(self.resultat.formes_auditees, autre.formes_auditees)

    def test_phrase_dupliquee_ne_gonfle_pas_le_support_distinct(self):
        autre = auditer_heterogeneite_contextuelle(self.train + [self.train[0]])
        avocat = next(
            f for f in autre.formes_auditees if f["forme"] == "avocat"
        )
        self.assertEqual(avocat["support_phrases_distinctes"], 4)
        self.assertEqual(avocat["nombre_occurrences"], 4)

    def test_entropie_est_bornee(self):
        for forme in self.resultat.formes_auditees:
            score = forme["entropie_contextuelle_normalisee"]
            self.assertGreaterEqual(score, 0.0)
            self.assertLessEqual(score, 1.0)

    def test_resultat_ne_diagnostique_pas_un_sens(self):
        representation = self.resultat.vers_dict()
        self.assertEqual(
            representation["statut"],
            "AUDIT_DESCRIPTIF_DE_DIVERSITE_CONTEXTUELLE",
        )
        self.assertIn("ne prouve ni polysémie", representation["limite"])

    def test_les_textes_bruts_ne_sont_pas_exportes(self):
        representation = self.resultat.vers_dict()
        self.assertNotIn("texte", representation)
        for forme in representation["formes_auditees"]:
            self.assertNotIn("phrase", forme)

    def test_seuil_entropie_invalide_refuse(self):
        with self.assertRaises(ErreurAuditHeterogeneite):
            auditer_heterogeneite_contextuelle(self.train, seuil_entropie=1.5)

    def test_support_invalide_refuse(self):
        with self.assertRaises(ErreurAuditHeterogeneite):
            auditer_heterogeneite_contextuelle(
                self.train, support_phrases_minimal=0
            )

    def test_occurrences_invalides_refusees(self):
        with self.assertRaises(ErreurAuditHeterogeneite):
            auditer_heterogeneite_contextuelle(
                self.train, occurrences_minimales=0
            )

    def test_contextes_invalides_refuses(self):
        with self.assertRaises(ErreurAuditHeterogeneite):
            auditer_heterogeneite_contextuelle(
                self.train, contextes_minimaux=0
            )

    def test_train_insuffisant_refuse(self):
        with self.assertRaises(ErreurAuditHeterogeneite):
            auditer_heterogeneite_contextuelle(["Le chat dort."])

    def test_train_repetitif_seulement_refuse(self):
        with self.assertRaises(ErreurAuditHeterogeneite):
            auditer_heterogeneite_contextuelle(
                ["Le chat dort ici.", "Le chat dort ici."]
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
