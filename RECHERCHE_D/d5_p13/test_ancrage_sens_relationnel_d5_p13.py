import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
for d in ("d5_p02", "d5_p03", "d5_p06", "d5_p07", "d5_p09", "d5_p10", "d5_p11", "d5_p13"):
    sys.path.insert(0, str(ROOT / d))

from abstraction_d5_p02 import Atome, Fait, Regle, Variable
from transfert_interdomaines_d5_p03 import CasCible
from ontologie_types_d5_p06 import OntologieTypes
from proposition_relations_fr_d5_p11 import DescriptionRelation
from ancrage_sens_relationnel_d5_p13 import (
    AncrageSensRelation, proposer_transfert_par_sens_relationnel,
)


def ontology():
    return OntologieTypes({
        "entite": (), "objet": ("entite",), "installation": ("objet",),
        "pompe": ("installation",), "fluide": ("entite",), "eau": ("fluide",),
        "capteur": ("objet",), "pression": ("entite",),
    })


def rule():
    return Regle(
        "P13-R1",
        (Variable("x", "installation"), Variable("y", "fluide")),
        (Atome("CONTIENT", ("x", "y")),),
        Atome("CIRCULE", ("y", "x")),
        ("irrigation",), ("doc-regle",),
    )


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


def descriptions(**kw):
    s = DescriptionRelation("CONTIENT", "plomberie",
        "achemine le liquide jusqu'au réservoir", ("source", "destination"),
        "positive", "Le fluide est acheminé vers la pompe.", "src:p1")
    t = DescriptionRelation("ALIMENTE", "irrigation",
        "conduit l'eau vers la cuve", ("source", "destination"),
        "positive", "L'eau est conduite vers la pompe.", "cible:p2")
    return kw.get("source", (s,)), kw.get("target", (t,))


def anchors(**kw):
    s = AncrageSensRelation("CONTIENT", "plomberie", "SENS:TRANSFERT_FLUIDE",
                            ("source", "destination"), "positive",
                            "Définition source du transfert", "src:p1")
    t = AncrageSensRelation("ALIMENTE", "irrigation", "SENS:TRANSFERT_FLUIDE",
                            ("source", "destination"), "positive",
                            "Définition cible du transfert", "cible:p2")
    return kw.get("source", (s,)), kw.get("target", (t,))


class TestsD5P13(unittest.TestCase):
    def call(self, **kw):
        ds, dt = descriptions()
        ass, ast = anchors()
        d = dict(regle=rule(), domaine_source="plomberie", faits_source=source(),
                 cas_cible=target(), ontologie=ontology(),
                 descriptions_source=ds, descriptions_cible=dt,
                 ancrages_source=ass, ancrages_cible=ast)
        d.update(kw)
        return proposer_transfert_par_sens_relationnel(**d)

    def test_synonymie_a_faible_recouvrement_lexical_par_identite_de_sens(self):
        r = self.call()
        self.assertEqual(r.statut, "CANDIDAT_A_VERIFIER")
        self.assertEqual(r.correspondances[0].predicat_cible, "ALIMENTE")

    def test_meme_lexique_mais_sens_different_refuse(self):
        ass, ast = anchors()
        ast = (AncrageSensRelation("ALIMENTE", "irrigation", "SENS:CHARGE_FINANCIERE",
             ("source", "destination"), "positive", "Autre sens", "cible:p9"),)
        ds, dt = descriptions()
        dt = (DescriptionRelation("ALIMENTE", "irrigation",\n             "achemine le liquide jusqu au reservoir", ("source", "destination"),\n             "positive", "Même texte, autre sens.", "cible:p2"),)\n        r = self.call(ancrages_source=ass, ancrages_cible=ast, descriptions_cible=dt)\n        self.assertEqual(r.statut, "REFUS")

    def test_ancrage_source_absent_indetermine(self):
        self.assertEqual(self.call(ancrages_source=()).statut, "INDETERMINE")

    def test_ancrage_cible_absent_indetermine(self):
        self.assertEqual(self.call(ancrages_cible=()).statut, "INDETERMINE")

    def test_ancrages_cibles_multiples_ambigus(self):
        ass, ast = anchors()
        ast = ast + (AncrageSensRelation("NOURRIT", "irrigation", "SENS:TRANSFERT_FLUIDE",
              ("source", "destination"), "positive", "Même sens", "cible:p3"),)
        ds, dt = descriptions()
        dt = dt + (DescriptionRelation("NOURRIT", "irrigation",
              "conduit l'eau vers la cuve", ("source", "destination"),
              "positive", "L'eau nourrit le système.", "cible:p3"),)
        self.assertEqual(self.call(descriptions_cible=dt, ancrages_cible=ast).statut, "AMBIGUE")

    def test_roles_ancrage_incoherents_refuses(self):
        ass, ast = anchors()
        ast = (AncrageSensRelation("ALIMENTE", "irrigation", "SENS:TRANSFERT_FLUIDE",
             ("destination", "source"), "positive", "Autre ordre", "cible:p2"),)
        self.assertEqual(self.call(ancrages_cible=ast).statut, "REFUS")

    def test_preuve_ancrage_incomplete_indetermine(self):
        ass, ast = anchors()
        ast = (AncrageSensRelation("ALIMENTE", "irrigation", "SENS:TRANSFERT_FLUIDE",
             ("source", "destination"), "positive", "", ""),)
        self.assertEqual(self.call(ancrages_cible=ast).statut, "INDETERMINE")

    def test_relation_cible_absente_indetermine(self):
        t = target(faits=target().faits[1:])
        self.assertEqual(self.call(cas_cible=t).statut, "INDETERMINE")

    def test_description_source_multiple_ambigue(self):
        ds, dt = descriptions()
        self.assertEqual(self.call(descriptions_source=ds * 2).statut, "AMBIGUE")

    def test_polarite_differente_refuse(self):
        ass, ast = anchors()
        ast = (AncrageSensRelation("ALIMENTE", "irrigation", "SENS:TRANSFERT_FLUIDE",
             ("source", "destination"), "negative", "Définition négative", "cible:p2"),)
        self.assertEqual(self.call(ancrages_cible=ast).statut, "REFUS")


if __name__ == "__main__":
    unittest.main(verbosity=2)
