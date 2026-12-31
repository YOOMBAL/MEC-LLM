import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "d5_p02"))

from abstraction_d5_p02 import Atome, Fait, Regle, Variable
from transfert_interdomaines_d5_p03 import (
    CasCible, CorrespondanceRole, proposer_transfert_interdomaines,
)


def construire_regle(**changes):
    data = dict(
        identifiant="P03-R-001",
        variables=(Variable("x", "installation"), Variable("y", "fluide")),
        premisses=(Atome("CONTIENT", ("x", "y")),),
        conclusion=Atome("PEUT_CIRCULER", ("y", "x")),
        domaines_valides=("irrigation",),
        provenance=("regle-source-01",),
        preconditions=("vanne_ouverte",),
        exceptions=("fuite",),
        contre_exemples=(Atome("OBSTRUE", ("x", "y")),),
    )
    data.update(changes)
    return Regle(**data)


def faits_source(**changes):
    data = dict(
        atome=Atome("CONTIENT", ("cuve-source", "eau-source")),
        types_arguments={"cuve-source": "installation", "eau-source": "fluide"},
        source="doc-source-01",
        domaine="plomberie",
        statut="validee",
    )
    data.update(changes)
    return Fait(**data)


def mapping(**changes):
    data = dict(
        entite_source="cuve-source",
        entite_cible="pompe-cible",
        type_source="installation",
        type_cible="installation",
        justification="La pompe joue le rôle de contenant dans ce cas.",
        source_justification="etude-cible-01",
    )
    data.update(changes)
    return CorrespondanceRole(**data)


def mappings():
    return (
        mapping(),
        CorrespondanceRole(
            entite_source="eau-source",
            entite_cible="eau-cible",
            type_source="fluide",
            type_cible="fluide",
            justification="Le fluide est explicitement associé à la pompe.",
            source_justification="etude-cible-01",
        ),
    )


def cible(**changes):
    data = dict(
        domaine="irrigation",
        types_entites={"pompe-cible": "installation", "eau-cible": "fluide"},
        faits=(),
        conditions=("vanne_ouverte",),
        exceptions=(),
    )
    data.update(changes)
    return CasCible(**data)


class TestsTransfertInterdomainesD5P03(unittest.TestCase):
    def proposer(self, **kwargs):
        args = dict(
            regle=construire_regle(),
            domaine_source="plomberie",
            faits_source=(faits_source(),),
            cas_cible=cible(),
            correspondances=mappings(),
        )
        args.update(kwargs)
        return proposer_transfert_interdomaines(**args)

    def test_transfert_entre_deux_domaines_distincts(self):
        r = self.proposer()
        self.assertEqual(r.statut, "CANDIDAT_A_VERIFIER")
        self.assertEqual(r.conclusion_candidate["domaine"], "irrigation")
        self.assertEqual(r.conclusion_candidate["arguments"], ["eau-cible", "pompe-cible"])
        self.assertEqual(r.statut_epistemique, "hypothese")

    def test_domaines_identiques_refuses(self):
        r = self.proposer(domaine_source="irrigation")
        self.assertEqual(r.statut, "REFUS")
        self.assertIn("domaines_source_cible_invalides_ou_identiques", r.raisons)

    def test_domaine_cible_non_autorise_refuse(self):
        r = self.proposer(cas_cible=cible(domaine="agriculture"))
        self.assertEqual(r.statut, "REFUS")
        self.assertIn("domaine_cible_hors_validite", r.raisons)

    def test_fait_source_dans_mauvais_domaine_refuse(self):
        r = self.proposer(faits_source=(faits_source(domaine="transport"),))
        self.assertEqual(r.statut, "REFUS")
        self.assertIn("fait_hors_domaine_source", r.raisons)

    def test_premisse_source_absente_refuse(self):
        r = self.proposer(faits_source=())
        self.assertEqual(r.statut, "REFUS")
        self.assertIn("premisses_non_etablies_dans_exemple_source", r.raisons)

    def test_correspondance_absente_refuse(self):
        r = self.proposer(correspondances=(mappings()[0],))
        self.assertEqual(r.statut, "REFUS")
        self.assertTrue(any(x.startswith("correspondance_absente") for x in r.raisons))

    def test_type_source_incompatible_refuse(self):
        bad = (mapping(type_source="animal"), mappings()[1])
        r = self.proposer(correspondances=bad)
        self.assertEqual(r.statut, "REFUS")
        self.assertIn("type_source_incompatible:x", r.raisons)

    def test_type_cible_incompatible_refuse(self):
        bad = (mapping(type_cible="animal"), mappings()[1])
        r = self.proposer(correspondances=bad)
        self.assertEqual(r.statut, "REFUS")
        self.assertIn("type_cible_incompatible:x", r.raisons)

    def test_entite_cible_absente_refuse(self):
        r = self.proposer(cas_cible=cible(types_entites={"eau-cible": "fluide"}))
        self.assertEqual(r.statut, "REFUS")
        self.assertIn("entite_cible_absente_ou_type_incompatible:x", r.raisons)

    def test_justification_mapping_absente_refuse(self):
        bad = (mapping(justification=""), mappings()[1])
        r = self.proposer(correspondances=bad)
        self.assertEqual(r.statut, "REFUS")
        self.assertIn("justification_mapping_absente:x", r.raisons)

    def test_precondition_cible_absente_refuse(self):
        r = self.proposer(cas_cible=cible(conditions=()))
        self.assertEqual(r.statut, "REFUS")
        self.assertTrue(any(x.startswith("preconditions_cible_manquantes") for x in r.raisons))

    def test_exception_cible_active_refuse(self):
        r = self.proposer(cas_cible=cible(exceptions=("fuite",)))
        self.assertEqual(r.statut, "REFUS")
        self.assertIn("exception_cible_active:fuite", r.raisons)

    def test_contre_exemple_cible_bloque_meme_sans_metadonnees(self):
        facts = (
            Fait(
                Atome("OBSTRUE", ("pompe-cible", "eau-cible")),
                {"pompe-cible": "installation", "eau-cible": "fluide"},
                "", "irrigation", "refusee",
            ),
        )
        r = self.proposer(cas_cible=cible(faits=facts))
        self.assertEqual(r.statut, "REFUS")
        self.assertIn("contre_exemple_present_dans_cas_cible:OBSTRUE", r.raisons)

    def test_correspondance_source_dupliquee_refusee(self):
        duplicate = mappings() + (mapping(entite_cible="pompe-autre"),)
        r = self.proposer(correspondances=duplicate)
        self.assertEqual(r.statut, "REFUS")
        self.assertTrue(any(x.startswith("correspondance_source_dupliquee") for x in r.raisons))

    def test_fait_cible_dans_mauvais_domaine_refuse(self):
        fact = Fait(
            Atome("OBSERVE", ("pompe-cible",)),
            {"pompe-cible": "installation"}, "doc-x", "transport", "validee"
        )
        r = self.proposer(cas_cible=cible(faits=(fact,)))
        self.assertEqual(r.statut, "REFUS")
        self.assertIn("fait_hors_domaine_cible", r.raisons)

    def test_source_hypothese_reste_candidat_hypothetique(self):
        r = self.proposer(faits_source=(faits_source(statut="hypothese"),))
        self.assertEqual(r.statut, "CANDIDAT_A_VERIFIER")
        self.assertIn("au_moins_une_premisse_source_non_validee", r.raisons)
        self.assertEqual(r.statut_epistemique, "hypothese")


if __name__ == "__main__":
    unittest.main(verbosity=2)
