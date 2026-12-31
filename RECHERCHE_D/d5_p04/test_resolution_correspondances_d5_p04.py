import unittest
from pathlib import Path
import sys

_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_ROOT / "d5_p02"))
sys.path.insert(0, str(_ROOT / "d5_p03"))

from abstraction_d5_p02 import Atome, Fait, Regle, Variable
from transfert_interdomaines_d5_p03 import CasCible, CorrespondanceRole
from resolution_correspondances_d5_p04 import proposer_transfert_avec_resolution


def regle():
    return Regle(
        identifiant="P04-R-001",
        variables=(Variable("x", "installation"), Variable("y", "fluide")),
        premisses=(Atome("CONTIENT", ("x", "y")),),
        conclusion=Atome("PEUT_CIRCULER", ("y", "x")),
        domaines_valides=("irrigation",),
        provenance=("regle-source-01",),
        preconditions=("vanne_ouverte",),
        exceptions=("fuite",),
        contre_exemples=(),
    )


def fait():
    return Fait(
        Atome("CONTIENT", ("cuve-source", "eau-source")),
        {"cuve-source": "installation", "eau-source": "fluide"},
        "doc-source-01", "plomberie", "validee",
    )


def m(source, cible, ts, tc):
    return CorrespondanceRole(
        source, cible, ts, tc, "justification documentée",
        "source-preuve-01",
    )


def cas():
    return CasCible(
        "irrigation",
        {"pompe-cible": "installation", "eau-cible": "fluide",
         "reservoir-cible": "installation"},
        (), ("vanne_ouverte",), (),
    )


class TestsResolutionCorrespondancesD5P04(unittest.TestCase):
    def setUp(self):
        self.mappings = (
            m("cuve-source", "pompe-cible", "installation", "installation"),
            m("eau-source", "eau-cible", "fluide", "fluide"),
        )

    def run_engine(self, mappings=None, **kwargs):
        args = dict(
            regle=regle(), domaine_source="plomberie", faits_source=(fait(),),
            cas_cible=cas(), candidats_correspondances=self.mappings,
        )
        if mappings is not None:
            args["candidats_correspondances"] = mappings
        args.update(kwargs)
        return proposer_transfert_avec_resolution(**args)

    def test_mapping_unique_produit_un_candidat_hypothetique(self):
        r = self.run_engine()
        self.assertEqual(r.statut, "CANDIDAT_A_VERIFIER")
        self.assertEqual(r.statut_epistemique, "hypothese")

    def test_deux_cibles_possibles_sont_ambigues(self):
        r = self.run_engine(self.mappings + (
            m("cuve-source", "reservoir-cible", "installation", "installation"),
        ))
        self.assertEqual(r.statut, "AMBIGUE")
        self.assertIn("plusieurs_cibles_possibles:cuve-source", r.raisons)

    def test_mapping_absent_est_indetermine_et_non_invente(self):
        r = self.run_engine((self.mappings[0],))
        self.assertEqual(r.statut, "INDETERMINE")
        self.assertIn("correspondance_non_documentee:eau-source", r.raisons)

    def test_roles_distincts_fusionnes_vers_meme_cible_sont_ambigus(self):
        same = (
            self.mappings[0],
            m("eau-source", "pompe-cible", "fluide", "fluide"),
        )
        r = self.run_engine(same)
        self.assertEqual(r.statut, "AMBIGUE")
        self.assertTrue(any(x.startswith("collision_roles_vers_meme_cible")
                            for x in r.raisons))

    def test_proposition_dupliquee_est_refusee(self):
        r = self.run_engine(self.mappings + (self.mappings[0],))
        self.assertEqual(r.statut, "REFUS")
        self.assertIn("propositions_correspondance_dupliquees:cuve-source", r.raisons)

    def test_roles_inverses_ne_passent_pas_le_controle_de_type(self):
        inverse = (
            m("cuve-source", "eau-cible", "installation", "installation"),
            m("eau-source", "pompe-cible", "fluide", "fluide"),
        )
        r = self.run_engine(inverse)
        self.assertEqual(r.statut, "REFUS")
        self.assertTrue(any("entite_cible_absente_ou_type_incompatible" in x
                            for x in r.raisons))

    def test_type_source_incompatible_est_refuse(self):
        bad = (
            m("cuve-source", "pompe-cible", "animal", "installation"),
            self.mappings[1],
        )
        r = self.run_engine(bad)
        self.assertEqual(r.statut, "REFUS")
        self.assertIn("type_source_incompatible:x", r.raisons)

    def test_cible_hors_domaine_reste_refusee(self):
        r = self.run_engine(cas_cible=CasCible("agriculture", cas().types_entites))
        self.assertEqual(r.statut, "REFUS")
        self.assertIn("domaine_cible_hors_validite", r.raisons)

    def test_preuve_de_justification_vide_est_refusee(self):
        bad = (
            CorrespondanceRole("cuve-source", "pompe-cible", "installation",
                               "installation", "", ""),
            self.mappings[1],
        )
        r = self.run_engine(bad)
        self.assertEqual(r.statut, "REFUS")
        self.assertIn("justification_mapping_absente:x", r.raisons)


if __name__ == "__main__":
    unittest.main(verbosity=2)
