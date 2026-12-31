import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
for d in ("d5_p02", "d5_p03", "d5_p05", "d5_p06", "d5_p07",
          "d5_p09", "d5_p10", "d5_p11", "d5_p13", "d5_p14"):
    sys.path.insert(0, str(ROOT / d))

from abstraction_d5_p02 import Atome, Fait, Regle, Variable
from transfert_interdomaines_d5_p03 import CasCible
from controle_preuves_d5_p05 import PiecePreuve, sha256_extrait
from ontologie_types_d5_p06 import OntologieTypes
from proposition_relations_fr_d5_p11 import DescriptionRelation
from ancrage_sens_relationnel_d5_p13 import AncrageSensRelation
from preuves_sens_d5_p14 import (
    verifier_pieces_ancrages_sens, proposer_transfert_avec_preuves_de_sens,
)


def ontology():
    return OntologieTypes({
        "entite": (), "objet": ("entite",), "installation": ("objet",),
        "pompe": ("installation",), "fluide": ("entite",), "eau": ("fluide",),
        "capteur": ("objet",), "pression": ("entite",),
    })


def rule():
    return Regle("P14-R1",
        (Variable("x", "installation"), Variable("y", "fluide")),
        (Atome("CONTIENT", ("x", "y")),), Atome("CIRCULE", ("y", "x")),
        ("irrigation",), ("doc-regle",))


def source():
    return (
        Fait(Atome("CONTIENT", ("pompe-s", "eau-s")),
             {"pompe-s": "pompe", "eau-s": "eau"}, "s1", "plomberie", "validee"),
        Fait(Atome("MESURE", ("pompe-s", "capteur-s")),
             {"pompe-s": "pompe", "capteur-s": "capteur"}, "s2", "plomberie", "validee"),
        Fait(Atome("INDIQUE", ("capteur-s", "pression-s")),
             {"capteur-s": "capteur", "pression-s": "pression"}, "s3", "plomberie", "validee"),
        Fait(Atome("QUALIFIE", ("eau-s", "pression-s")),
             {"eau-s": "eau", "pression-s": "pression"}, "s4", "plomberie", "validee"),
    )


def target(**kw):
    facts = (
        Fait(Atome("ALIMENTE", ("pompe-t", "eau-t")),
             {"pompe-t": "pompe", "eau-t": "eau"}, "t1", "irrigation", "validee"),
        Fait(Atome("DETECTE", ("pompe-t", "capteur-t")),
             {"pompe-t": "pompe", "capteur-t": "capteur"}, "t2", "irrigation", "validee"),
        Fait(Atome("SIGNALE", ("capteur-t", "pression-t")),
             {"capteur-t": "capteur", "pression-t": "pression"}, "t3", "irrigation", "validee"),
        Fait(Atome("MESURE", ("eau-t", "pression-t")),
             {"eau-t": "eau", "pression-t": "pression"}, "t4", "irrigation", "validee"),
    )
    d = dict(domaine="irrigation",
             types_entites={"pompe-t": "pompe", "eau-t": "eau",
                            "capteur-t": "capteur", "pression-t": "pression"},
             faits=facts, conditions=(), exceptions=())
    d.update(kw)
    return CasCible(**d)


def descriptions():
    return (
        (DescriptionRelation("CONTIENT", "plomberie",
          "achemine le liquide jusqu au reservoir", ("source", "destination"),
          "positive", "Le fluide est acheminé vers la pompe.", "src:p1"),),
        (DescriptionRelation("ALIMENTE", "irrigation",
          "conduit l eau vers la cuve", ("source", "destination"),
          "positive", "L eau est conduite vers la pompe.", "cible:p2"),),
    )


def anchors():
    return (
        (AncrageSensRelation("CONTIENT", "plomberie", "SENS:FLUIDE",
          ("source", "destination"), "positive", "Le fluide est acheminé.", "src:p1", "sens-src"),
         ),
        (AncrageSensRelation("ALIMENTE", "irrigation", "SENS:FLUIDE",
          ("source", "destination"), "positive", "L eau est conduite.", "cible:p2", "sens-cible"),
         ),
    )


def piece(identifier, domain, excerpt, locator):
    return PiecePreuve(identifier, "correspondance", domain, excerpt,
                       sha256_extrait(excerpt), locator)


def proofs():
    return (
        piece("sens-src", "plomberie", "Le fluide est acheminé.", "src:p1"),
        piece("sens-cible", "irrigation", "L eau est conduite.", "cible:p2"),
    )


class TestsD5P14(unittest.TestCase):
    def call(self, **kw):
        ds, dt = descriptions()
        ass, ast = anchors()
        d = dict(regle=rule(), domaine_source="plomberie", faits_source=source(),
                 cas_cible=target(), ontologie=ontology(),
                 descriptions_source=ds, descriptions_cible=dt,
                 ancrages_source=ass, ancrages_cible=ast, pieces_preuves=proofs())
        d.update(kw)
        return proposer_transfert_avec_preuves_de_sens(**d)

    def test_preuves_sha_valides_autorisent_candidat_prudent(self):
        r = self.call()
        self.assertEqual(r.statut, "CANDIDAT_A_VERIFIER")
        self.assertIn("preuves_des_ancrages_de_sens_controlees_par_sha256", r.raisons)

    def test_piece_manquante_indetermine(self):
        self.assertEqual(self.call(pieces_preuves=proofs()[:1]).statut, "INDETERMINE")

    def test_hash_incorrect_refuse(self):
        bad = (PiecePreuve("sens-src", "correspondance", "plomberie",
              "texte modifié", "0"*64, "src:p1"), proofs()[1])
        self.assertEqual(self.call(pieces_preuves=bad).statut, "REFUS")

    def test_domaine_incorrect_refuse(self):
        bad = (piece("sens-src", "transport", "Le fluide est acheminé.", "src:p1"),
               proofs()[1])
        self.assertEqual(self.call(pieces_preuves=bad).statut, "REFUS")

    def test_nature_incorrecte_refuse(self):
        bad = (PiecePreuve("sens-src", "fait", "plomberie",
              "Le fluide est acheminé.", sha256_extrait("Le fluide est acheminé."), "src:p1"),
               proofs()[1])
        self.assertEqual(self.call(pieces_preuves=bad).statut, "REFUS")

    def test_extrait_ou_localisateur_different_refuse(self):
        bad = (piece("sens-src", "plomberie", "Autre extrait", "src:p1"), proofs()[1])
        self.assertEqual(self.call(pieces_preuves=bad).statut, "REFUS")

    def test_identifiant_piece_duplique_refuse(self):
        self.assertEqual(self.call(pieces_preuves=proofs() + (proofs()[0],)).statut, "REFUS")

    def test_identifiant_preuve_absent_indetermine(self):
        ass, ast = anchors()
        ass = (AncrageSensRelation("CONTIENT", "plomberie", "SENS:FLUIDE",
              ("source", "destination"), "positive", "Le fluide est acheminé.", "src:p1"),)
        self.assertEqual(self.call(ancrages_source=ass).statut, "INDETERMINE")

    def test_pieces_sans_ancrages_indetermine(self):
        statut, _ = verifier_pieces_ancrages_sens((), (), ())
        self.assertEqual(statut, "INDETERMINE")


if __name__ == "__main__":
    unittest.main(verbosity=2)
