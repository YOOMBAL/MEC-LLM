# -*- coding: utf-8 -*-
"""Tests D5-P61 : invalidation prudente et traçabilité."""
import sys
from pathlib import Path
import unittest

DOSSIER = Path(__file__).resolve().parent
P57 = DOSSIER.parent / "d5_p57"
if str(P57) not in sys.path:
    sys.path.insert(0, str(P57))

from inducteur_regles import induire_regles
from audit_contre_exemples import (
    ErreurAudit, auditer_contre_exemples, apprendre_puis_auditer,
)


class TestAuditContreExemples(unittest.TestCase):
    def setUp(self):
        self.train = [
            {"features": {"couleur": "rouge", "forme": "cercle"}, "label": "A"},
            {"features": {"couleur": "rouge", "forme": "carre"}, "label": "A"},
            {"features": {"couleur": "bleu", "forme": "cercle"}, "label": "B"},
            {"features": {"couleur": "bleu", "forme": "carre"}, "label": "B"},
        ]
        self.regles = induire_regles(
            self.train, support_minimal=2, precision_minimale=1.0, max_conditions=1
        )

    def test_contre_exemple_invalide_regle_concernee(self):
        resultat = auditer_contre_exemples(
            self.regles,
            [{"features": {"couleur": "rouge", "forme": "triangle"}, "label": "B"}],
        )
        rejetees = [x for x in resultat["journal"] if x["statut"] == "REJETEE_CONTRE_EXEMPLE"]
        self.assertTrue(any(x["label"] == "A" for x in rejetees))
        self.assertGreaterEqual(resultat["nombre_regles_rejetees"], 1)

    def test_regle_non_concernee_reste_non_validee(self):
        resultat = auditer_contre_exemples(
            self.regles,
            [{"features": {"couleur": "vert", "forme": "triangle"}, "label": "C"}],
        )
        self.assertEqual(resultat["nombre_regles_rejetees"], 0)
        self.assertTrue(all(
            x["statut"] == "NON_CONTREDITE_NON_VALIDEE"
            for x in resultat["journal"]
        ))

    def test_aucune_recriture_ni_reapprentissage(self):
        avant = [r.vers_dict() for r in self.regles]
        apprendre_puis_auditer(
            self.train,
            [{"features": {"couleur": "rouge"}, "label": "B"}],
            max_conditions=1,
        )
        apres = [r.vers_dict() for r in self.regles]
        self.assertEqual(avant, apres)

    def test_predictions_s_abstiennent_apres_invalidation(self):
        resultat = apprendre_puis_auditer(
            self.train,
            [{"features": {"couleur": "rouge"}, "label": "B"}],
            max_conditions=1,
        )
        self.assertFalse(resultat["reapprentissage_effectue"])
        self.assertTrue(all(
            p["status"] != "predicted" or p["label"] != "A"
            for p in resultat["predictions_apres_audit"]
        ))

    def test_empreintes_stables_stables(self):
        a = auditer_contre_exemples(self.regles, [
            {"features": {"couleur": "vert"}, "label": "C"}
        ])
        b = auditer_contre_exemples(self.regles, [
            {"features": {"couleur": "vert"}, "label": "C"}
        ])
        self.assertEqual(
            [x["empreinte"] for x in a["journal"]],
            [x["empreinte"] for x in b["journal"]],
        )

    def test_entree_mal_formee_refusee(self):
        with self.assertRaises(ErreurAudit):
            auditer_contre_exemples(self.regles, [{"features": {}, "label": "A"}])

    def test_aucune_regle_ne_peut_etre_declaree_validee(self):
        resultat = auditer_contre_exemples(
            self.regles, [{"features": {"couleur": "vert"}, "label": "C"}]
        )
        self.assertTrue(all(
            x["statut"] != "VALIDEE" for x in resultat["journal"]
        ))


if __name__ == "__main__":
    unittest.main()
