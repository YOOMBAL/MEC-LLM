import unittest
from pathlib import Path
import sys

_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_ROOT / "d5_p02"))
sys.path.insert(0, str(_ROOT / "d5_p03"))
sys.path.insert(0, str(_ROOT / "d5_p04"))

from abstraction_d5_p02 import Atome, Fait, Regle, Variable
from transfert_interdomaines_d5_p03 import CasCible, CorrespondanceRole
from controle_preuves_d5_p05 import PiecePreuve, proposer_transfert_avec_preuves, sha256_extrait


def regle():
    return Regle(
        identifiant="P05-R-001",
        variables=(Variable("x", "installation"), Variable("y", "fluide")),
        premisses=(Atome("CONTIENT", ("x", "y")),),
        conclusion=Atome("PEUT_CIRCULER", ("y", "x")),
        domaines_valides=("irrigation",),
        provenance=("regle-source-01",),
        preconditions=("vanne_ouverte",), exceptions=(), contre_exemples=(),
    )


def fait(source="doc-source-01"):
    return Fait(
        Atome("CONTIENT", ("cuve-source", "eau-source")),
        {"cuve-source": "installation", "eau-source": "fluide"},
        source, "plomberie", "validee",
    )


def mappings():
    return (
        CorrespondanceRole("cuve-source", "pompe-cible", "installation", "installation",
                           "rôle de contenant", "etude-cible-01"),
        CorrespondanceRole("eau-source", "eau-cible", "fluide", "fluide",
                           "rôle du fluide", "etude-cible-01"),
    )


def cible():
    return CasCible("irrigation", {"pompe-cible": "installation", "eau-cible": "fluide"},
                    (), ("vanne_ouverte",), ())


def piece(identifiant, nature, domaine, extrait, localisateur="p. 4, §2"):
    return PiecePreuve(identifiant, nature, domaine, extrait,
                       sha256_extrait(extrait), localisateur)


def preuves():
    return (
        piece("regle-source-01", "regle", "plomberie", "La règle décrit le transfert."),
        piece("doc-source-01", "fait", "plomberie", "La cuve contient de l'eau."),
        piece("etude-cible-01", "correspondance", "irrigation",
              "L'étude associe la pompe et l'eau."),
    )


class TestsControlePreuvesD5P05(unittest.TestCase):
    def run_engine(self, pieces=None, **kwargs):
        args = dict(
            regle=regle(), domaine_source="plomberie", faits_source=(fait(),),
            cas_cible=cible(), correspondances=mappings(), pieces_preuves=preuves(),
        )
        if pieces is not None:
            args["pieces_preuves"] = pieces
        args.update(kwargs)
        return proposer_transfert_avec_preuves(**args)

    def test_pieces_integrites_produisent_candidat_non_valide(self):
        r = self.run_engine()
        self.assertEqual(r.statut, "CANDIDAT_A_VERIFIER")
        self.assertIn("integrite_sha256_des_extraits_verifiee", r.raisons)
        self.assertIn("pertinence_semantique_des_extraits_non_verifiee", r.raisons)
        self.assertEqual(r.statut_epistemique, "hypothese")

    def test_piece_manquante_produit_indetermine(self):
        r = self.run_engine((preuves()[0],))
        self.assertEqual(r.statut, "INDETERMINE")
        self.assertEqual(r.raisons, [
            "pieces_preuves_manquantes:doc-source-01,etude-cible-01"
        ])

    def test_extrait_modifie_apres_hash_est_refuse(self):
        bad = (preuves()[0], PiecePreuve("doc-source-01", "fait", "plomberie",
                                         "Texte falsifié", preuves()[1].sha256_declare,
                                         "p. 4"), preuves()[2])
        r = self.run_engine(bad)
        self.assertEqual(r.statut, "REFUS")
        self.assertIn("empreinte_sha256_incorrecte:doc-source-01", r.raisons)

    def test_hash_mal_forme_est_refuse(self):
        bad = (PiecePreuve("regle-source-01", "regle", "plomberie", "Texte", "xyz", "p. 1"),
               preuves()[1], preuves()[2])
        r = self.run_engine(bad)
        self.assertEqual(r.statut, "REFUS")
        self.assertIn("format_sha256_invalide:regle-source-01", r.raisons)

    def test_localisateur_absent_est_refuse(self):
        bad = (PiecePreuve("regle-source-01", "regle", "plomberie", "Texte",
                           sha256_extrait("Texte"), ""), preuves()[1], preuves()[2])
        r = self.run_engine(bad)
        self.assertEqual(r.statut, "REFUS")
        self.assertIn("localisateur_absent:regle-source-01", r.raisons)

    def test_domaine_incompatible_est_refuse(self):
        bad = (preuves()[0], piece("doc-source-01", "fait", "transport",
                                   "La cuve contient de l'eau."), preuves()[2])
        r = self.run_engine(bad)
        self.assertEqual(r.statut, "REFUS")
        self.assertIn("domaine_piece_incompatible:doc-source-01", r.raisons)

    def test_nature_incompatible_est_refusee(self):
        bad = (piece("regle-source-01", "fait", "plomberie", "La règle."),
               preuves()[1], preuves()[2])
        r = self.run_engine(bad)
        self.assertEqual(r.statut, "REFUS")
        self.assertIn("nature_piece_incompatible:regle-source-01", r.raisons)

    def test_identifiant_de_piece_duplique_est_refuse(self):
        r = self.run_engine(preuves() + (preuves()[0],))
        self.assertEqual(r.statut, "REFUS")
        self.assertIn("piece_preuve_dupliquee:regle-source-01", r.raisons)

    def test_source_de_fait_absente_est_indeterminee(self):
        r = self.run_engine(faits_source=(fait(source=""),))
        self.assertEqual(r.statut, "INDETERMINE")
        self.assertIn("source_fait_utilise_absente", r.raisons)

    def test_source_de_correspondance_absente_est_indeterminee(self):
        bad = (
            mappings()[0],
            CorrespondanceRole("eau-source", "eau-cible", "fluide", "fluide",
                               "rôle du fluide", ""),
        )
        r = self.run_engine(correspondances=bad)
        self.assertEqual(r.statut, "INDETERMINE")
        self.assertIn("source_justification_correspondance_absente:eau-source",
                      r.raisons)

    def test_piece_de_correspondance_manquante_est_indeterminee(self):
        r = self.run_engine(tuple(preuves()[:2]))
        self.assertEqual(r.statut, "INDETERMINE")
        self.assertIn("pieces_preuves_manquantes:etude-cible-01", r.raisons)

    def test_identifiant_source_reutilise_avec_natures_differentes_est_refuse(self):
        regle_collision = regle()
        regle_collision = Regle(
            identifiant=regle_collision.identifiant,
            variables=regle_collision.variables,
            premisses=regle_collision.premisses,
            conclusion=regle_collision.conclusion,
            domaines_valides=regle_collision.domaines_valides,
            provenance=("doc-source-01",),
            preconditions=regle_collision.preconditions,
            exceptions=regle_collision.exceptions,
            contre_exemples=regle_collision.contre_exemples,
        )
        r = self.run_engine(preuves(), regle=regle_collision)
        self.assertEqual(r.statut, "REFUS")
        self.assertTrue(any(x.startswith("identifiant_source_reutilise")
                            for x in r.raisons))


if __name__ == "__main__":
    unittest.main(verbosity=2)
