# -*- coding: utf-8 -*-
import unittest

from porte_admission_droits import (
    ErreurAdmissionDroits,
    qualifier_admission,
)


def doc(**overrides):
    base = {
        "document_id": "doc-1",
        "licence": "LICENCE-EXACTE-1",
        "droits_verifies": True,
        "attribution": "Auteur, source",
        "source_url": "https://example.org/source",
    }
    return {**base, **overrides}


class TestPorteAdmissionDroits(unittest.TestCase):
    def test_admet_uniquement_licence_exactement_autorisee(self):
        r = qualifier_admission(
            [doc()], usage_declare="commercial",
            licences_autorisees=["LICENCE-EXACTE-1"],
        )
        self.assertEqual(r.nombre_admis, 1)
        self.assertEqual(r.statut_global, "TOUS_ADMIS_PAR_POLITIQUE")

    def test_refuse_licence_non_autorisee(self):
        r = qualifier_admission(
            [doc()], usage_declare="commercial",
            licences_autorisees=["AUTRE-LICENCE"],
        )
        self.assertEqual(r.nombre_refuses, 1)
        self.assertIn("LICENCE_HORS_LISTE_BLANCHE", r.decisions[0].motifs)

    def test_refuse_attestation_absente(self):
        r = qualifier_admission(
            [doc(droits_verifies=False)], usage_declare="recherche_interne",
            licences_autorisees=["LICENCE-EXACTE-1"],
        )
        self.assertIn("ATTESTATION_DROITS_ABSENTE", r.decisions[0].motifs)

    def test_refuse_attribution_et_url_invalides(self):
        r = qualifier_admission(
            [doc(attribution=" ", source_url="file:///secret")],
            usage_declare="non_commercial",
            licences_autorisees=["LICENCE-EXACTE-1"],
        )
        self.assertIn("ATTRIBUTION_ABSENTE", r.decisions[0].motifs)
        self.assertIn("URL_SOURCE_INVALIDE", r.decisions[0].motifs)

    def test_refuse_politique_vide(self):
        with self.assertRaises(ErreurAdmissionDroits):
            qualifier_admission(
                [doc()], usage_declare="commercial", licences_autorisees=[]
            )

    def test_refuse_usage_non_defini(self):
        with self.assertRaises(ErreurAdmissionDroits):
            qualifier_admission(
                [doc()], usage_declare="non_defini",
                licences_autorisees=["LICENCE-EXACTE-1"],
            )

    def test_refuse_identifiants_dupliques(self):
        with self.assertRaises(ErreurAdmissionDroits):
            qualifier_admission(
                [doc(), doc()], usage_declare="commercial",
                licences_autorisees=["LICENCE-EXACTE-1"],
            )

    def test_rapport_ne_presente_pas_une_validation_juridique(self):
        r = qualifier_admission(
            [doc()], usage_declare="commercial",
            licences_autorisees=["LICENCE-EXACTE-1"],
        ).vers_dict()
        self.assertIn("ne constitue pas un avis juridique", r["avertissement"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
