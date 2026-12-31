import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
for d in ("d5_p02", "d5_p03", "d5_p06", "d5_p07", "d5_p09", "d5_p10", "d5_p11"):
    sys.path.insert(0, str(ROOT / d))

from abstraction_d5_p02 import Atome, Fait, Regle, Variable
from transfert_interdomaines_d5_p03 import CasCible
from ontologie_types_d5_p06 import OntologieTypes
from proposition_relations_fr_d5_p11 import (
    DescriptionRelation, proposer_transfert_depuis_definitions_francaises,
)


def ontology():
    return OntologieTypes({
        "entite": (), "objet": ("entite",), "installation": ("objet",),
        "pompe": ("installation",), "fluide": ("entite",), "eau": ("fluide",),
        "capteur": ("objet",), "pression": ("entite",),
    })


def rule():
    return Regle(
        "P11-R1",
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


def descriptions_source(**kw):
    d = dict(predicat="CONTIENT", domaine="plomberie",
             definition_fr="transfert du fluide vers la pompe",
             roles=("source", "destination"), polarite="positive",
             extrait_source="Le fluide est transféré vers la pompe.",
             localisateur_source="manuel-source:p12")
    d.update(kw)
    return (DescriptionRelation(**d),)


def descriptions_target(**kw):
    d = dict(predicat="ALIMENTE", domaine="irrigation",
             definition_fr="transfert de l'eau vers la pompe",
             roles=("source", "destination"), polarite="positive",
             extrait_source="L'eau est transférée vers la pompe.",
             localisateur_source="guide-cible:p4")
    d.update(kw)
    return (DescriptionRelation(**d),)


class TestsD5P11(unittest.TestCase):
    def call(self, **kw):
        d = dict(regle=rule(), domaine_source="plomberie", faits_source=source(),
                 cas_cible=target(), ontologie=ontology(),
                 descriptions_source=descriptions_source(),
                 descriptions_cible=descriptions_target())
        d.update(kw)
        return proposer_transfert_depuis_definitions_francaises(**d)

    def test_proposition_francaise_puis_ancrage_p10(self):
        r = self.call()
        self.assertEqual(r.statut, "CANDIDAT_A_VERIFIER")
        self.assertEqual(r.correspondances[0].predicat_cible, "ALIMENTE")
        self.assertEqual(r.correspondances[0].permutation_arguments, (0, 1))

    def test_permutation_inferree_depuis_roles(self):
        target_desc = descriptions_target(roles=("destination", "source"))
        r = self.call(descriptions_cible=target_desc)
        self.assertEqual(r.correspondances[0].permutation_arguments, (1, 0))
        # Le fait cible n'est pas inversé : P10 doit donc s'abstenir.
        self.assertEqual(r.statut, "INDETERMINE")

    def test_negation_contradictoire_refuse(self):
        target_desc = descriptions_target(
            definition_fr="absence de transfert de l'eau vers la pompe",
            polarite="negative",
        )
        r = self.call(descriptions_cible=target_desc)
        self.assertEqual(r.statut, "REFUS")
        self.assertIn("contradiction_de_negation:CONTIENT", r.raisons)

    def test_roles_differents_ne_sont_pas_alignes(self):
        target_desc = descriptions_target(roles=("instrument", "destination"))
        self.assertEqual(self.call(descriptions_cible=target_desc).statut, "INDETERMINE")

    def test_egalite_de_candidats_ambigue(self):
        extra = descriptions_target(predicat="NOURRIT")
        r = self.call(descriptions_cible=descriptions_target() + extra)
        self.assertEqual(r.statut, "AMBIGUE")

    def test_absence_de_recouvrement_indetermine(self):
        target_desc = descriptions_target(definition_fr="mesure de la pression atmospherique")
        self.assertEqual(self.call(descriptions_cible=target_desc).statut, "INDETERMINE")

    def test_description_source_absente_indetermine(self):
        self.assertEqual(self.call(descriptions_source=()).statut, "INDETERMINE")

    def test_description_source_dupliquee_ambigue(self):
        self.assertEqual(self.call(descriptions_source=descriptions_source() * 2).statut, "AMBIGUE")

    def test_negation_non_declaree_refuse(self):
        source_desc = descriptions_source(definition_fr="ne transfere pas le fluide vers la pompe")
        self.assertEqual(self.call(descriptions_source=source_desc).statut, "REFUS")

    def test_preuve_cible_absente_indetermine(self):
        target_desc = descriptions_target(extrait_source="", localisateur_source="")
        self.assertEqual(self.call(descriptions_cible=target_desc).statut, "INDETERMINE")

    def test_fait_relationnel_cible_absent_indetermine(self):
        t = target(faits=target().faits[1:])
        self.assertEqual(self.call(cas_cible=t).statut, "INDETERMINE")


if __name__ == "__main__":
    unittest.main(verbosity=2)
