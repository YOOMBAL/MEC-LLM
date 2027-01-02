# -*- coding: utf-8 -*-
import unittest

from paquet_annotation_independante import (
    ErreurAnnotationIndependante,
    construire_paquet_annotation,
    creer_gabarit_evaluateur,
    scorer_accord_inter_evaluateurs,
    verifier_paquet_annotation,
)


class TestPaquetAnnotationIndependante(unittest.TestCase):
    def setUp(self):
        self.classes = [
            {"formes": ["chat", "chien"], "statut": "NE_PAS_EXPORTER"},
        ]
        self.test = [
            "Le chat mange ici.",
            "Le chat dort dehors.",
            "Le chien mange dehors.",
            "Le chien dort ici.",
        ]
        self.paquet = construire_paquet_annotation(
            self.classes,
            self.test,
            empreinte_train="a" * 64,
        )

    def _annotations(self, nom, labels):
        gabarit = creer_gabarit_evaluateur(self.paquet, nom)
        for entree, item in zip(gabarit["annotations"], self.paquet["items"]):
            entree["jugement"] = labels[item["item_id"]]
        return gabarit

    def test_paquet_est_verifiable_et_anonymise(self):
        self.assertTrue(verifier_paquet_annotation(self.paquet))
        self.assertIs(self.paquet["scores_modele_inclus"], False)
        self.assertIs(self.paquet["classes_modele_incluses"], False)
        self.assertIs(self.paquet["texte_integral_test_inclus"], False)
        self.assertEqual(self.paquet["nombre_items_evaluables"], 1)

    def test_contextes_sont_extraits_de_test(self):
        item = self.paquet["items"][0]
        self.assertEqual({item["forme_A"], item["forme_B"]}, {"chat", "chien"})
        self.assertIn("GAUCHE:le | DROITE:mange", item["contextes_A"] + item["contextes_B"])
        self.assertTrue(
            any(
                "DROITE:dort" in contexte
                for contexte in item["contextes_A"] + item["contextes_B"]
            )
        )

    def test_scores_et_statuts_modele_absents(self):
        item = self.paquet["items"][0]
        for cle_interdite in (
            "similarite", "score", "prediction", "statut_classe",
            "statut_modele", "categorie_grammaticale",
        ):
            self.assertNotIn(cle_interdite, item)

    def test_gabarit_est_vide_et_lie_au_paquet(self):
        gabarit = creer_gabarit_evaluateur(self.paquet, "eval-01")
        self.assertEqual(gabarit["empreinte_paquet_sha256"], self.paquet["empreinte_paquet_sha256"])
        self.assertEqual(len(gabarit["annotations"]), len(self.paquet["items"]))
        self.assertIsNone(gabarit["annotations"][0]["jugement"])

    def test_paquet_deterministe(self):
        autre = construire_paquet_annotation(
            self.classes, self.test, empreinte_train="a" * 64
        )
        self.assertEqual(self.paquet, autre)

    def test_empreinte_paquet_detecte_alteration(self):
        modifie = dict(self.paquet)
        modifie["instructions"] = "instructions modifiées"
        with self.assertRaises(ErreurAnnotationIndependante):
            verifier_paquet_annotation(modifie)

    def test_refuse_empreinte_train_invalide(self):
        with self.assertRaises(ErreurAnnotationIndependante):
            construire_paquet_annotation(
                self.classes, self.test, empreinte_train="invalide"
            )

    def test_refuse_contextes_insuffisants(self):
        phrases = ["Le chat mange ici.", "Le chien dort dehors."]
        paquet = construire_paquet_annotation(
            self.classes,
            phrases,
            empreinte_train="a" * 64,
            contextes_minimaux_par_forme=3,
        )
        self.assertEqual(paquet["nombre_items_evaluables"], 0)
        self.assertEqual(
            paquet["non_evaluables"][0]["raison"],
            "CONTEXTES_TEST_INSUFFISANTS",
        )

    def test_graine_vide_refusee(self):
        with self.assertRaises(ErreurAnnotationIndependante):
            construire_paquet_annotation(
                self.classes, self.test, empreinte_train="a" * 64, graine=" "
            )

    def test_deux_evaluateurs_et_kappa(self):
        item_id = self.paquet["items"][0]["item_id"]
        # Deux items sont nécessaires pour rendre kappa informatif :
        # construire un paquet avec deux paires dans les classes candidates.
        classes = [{"formes": ["chat", "chien", "loup"]}]
        test = [
            "Le chat mange ici.", "Le chat dort dehors.",
            "Le chien mange dehors.", "Le chien dort ici.",
            "Le loup mange ici.", "Le loup dort dehors.",
        ]
        paquet = construire_paquet_annotation(
            classes, test, empreinte_train="b" * 64
        )
        ids = [item["item_id"] for item in paquet["items"]]
        self.assertGreaterEqual(len(ids), 2)
        labels_a = {ids[0]: "OUI", ids[1]: "NON"}
        labels_b = {ids[0]: "OUI", ids[1]: "NON"}
        for item_id in ids[2:]:
            labels_a[item_id] = "INDETERMINE"
            labels_b[item_id] = "INDETERMINE"
        a = self._annotations_for(paquet, "eval-a", labels_a)
        b = self._annotations_for(paquet, "eval-b", labels_b)
        resultat = scorer_accord_inter_evaluateurs(paquet, [a, b])
        self.assertEqual(resultat.accord_brut_moyen, 1.0)
        self.assertEqual(resultat.kappa_moyen, 1.0)
        self.assertEqual(resultat.nombre_desaccords, 0)

    @staticmethod
    def _annotations_for(paquet, nom, labels):
        gabarit = creer_gabarit_evaluateur(paquet, nom)
        for entree in gabarit["annotations"]:
            entree["jugement"] = labels[entree["item_id"]]
        return gabarit

    def test_scorer_refuse_un_seul_evaluateur(self):
        gabarit = creer_gabarit_evaluateur(self.paquet, "eval-01")
        gabarit["annotations"][0]["jugement"] = "OUI"
        with self.assertRaises(ErreurAnnotationIndependante):
            scorer_accord_inter_evaluateurs(self.paquet, [gabarit])

    def test_scorer_refuse_identifiant_evaluateur_duplique(self):
        a = creer_gabarit_evaluateur(self.paquet, "eval-01")
        b = creer_gabarit_evaluateur(self.paquet, "eval-01")
        for entree in a["annotations"] + b["annotations"]:
            entree["jugement"] = "OUI"
        with self.assertRaises(ErreurAnnotationIndependante):
            scorer_accord_inter_evaluateurs(self.paquet, [a, b])

    def test_scorer_refuse_annotation_incomplete(self):
        a = creer_gabarit_evaluateur(self.paquet, "eval-a")
        b = creer_gabarit_evaluateur(self.paquet, "eval-b")
        a["annotations"][0]["jugement"] = "OUI"
        with self.assertRaises(ErreurAnnotationIndependante):
            scorer_accord_inter_evaluateurs(self.paquet, [a, b])

    def test_scorer_refuse_label_invalide(self):
        a = creer_gabarit_evaluateur(self.paquet, "eval-a")
        b = creer_gabarit_evaluateur(self.paquet, "eval-b")
        a["annotations"][0]["jugement"] = "PEUT_ETRE"
        b["annotations"][0]["jugement"] = "OUI"
        with self.assertRaises(ErreurAnnotationIndependante):
            scorer_accord_inter_evaluateurs(self.paquet, [a, b])

    def test_scorer_refuse_paquet_different(self):
        a = creer_gabarit_evaluateur(self.paquet, "eval-a")
        b = creer_gabarit_evaluateur(self.paquet, "eval-b")
        a["annotations"][0]["jugement"] = "OUI"
        b["annotations"][0]["jugement"] = "NON"
        b["empreinte_paquet_sha256"] = "f" * 64
        with self.assertRaises(ErreurAnnotationIndependante):
            scorer_accord_inter_evaluateurs(self.paquet, [a, b])

    def test_desaccord_majoritaire_est_signale(self):
        classes = [{"formes": ["chat", "chien", "loup"]}]
        test = [
            "Le chat mange ici.", "Le chat dort dehors.",
            "Le chien mange dehors.", "Le chien dort ici.",
            "Le loup mange ici.", "Le loup dort dehors.",
        ]
        paquet = construire_paquet_annotation(
            classes, test, empreinte_train="b" * 64
        )
        ids = [item["item_id"] for item in paquet["items"]]
        a = self._annotations_for(
            paquet, "eval-a", {item_id: "OUI" for item_id in ids}
        )
        b = self._annotations_for(
            paquet, "eval-b", {item_id: "NON" for item_id in ids}
        )
        c = self._annotations_for(
            paquet, "eval-c", {item_id: "INDETERMINE" for item_id in ids}
        )
        resultat = scorer_accord_inter_evaluateurs(paquet, [a, b, c])
        self.assertEqual(resultat.nombre_desaccords, len(ids))
        self.assertTrue(
            all(d["jugement_majoritaire"] is None for d in resultat.decisions_majoritaires)
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
