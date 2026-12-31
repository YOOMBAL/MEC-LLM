import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
for d in ("d5_p02", "d5_p03", "d5_p06", "d5_p07", "d5_p09", "d5_p10"):
    sys.path.insert(0, str(ROOT / d))

from abstraction_d5_p02 import Atome, Fait, Regle, Variable
from transfert_interdomaines_d5_p03 import CasCible
from ontologie_types_d5_p06 import OntologieTypes
from ancrage_relations_d5_p10 import (
    CorrespondancePredicat, proposer_transfert_avec_ancrage_relations,
    _verifier_contrat_relations,
)


def ontology():
    return OntologieTypes({
        "entite": (), "objet": ("entite",), "installation": ("objet",),
        "pompe": ("installation",), "fluide": ("entite",), "eau": ("fluide",),
        "capteur": ("objet",), "pression": ("entite",),
    })


def rule():
    return Regle(
        "P10-R1",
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


def contract(**kw):
    d = dict(predicat_source="CONTIENT", predicat_cible="ALIMENTE",
             permutation_arguments=(0, 1), justification="même relation fonctionnelle",
             extrait_source="Le fluide est contenu dans la pompe.",
             localisateur_source="manuel:p.12",
             extrait_cible="L eau est alimentée par la pompe.",
             localisateur_cible="guide-cible:p.4")
    d.update(kw)
    return CorrespondancePredicat(**d)


class TestsD5P10(unittest.TestCase):
    def call(self, **kw):
        d = dict(regle=rule(), domaine_source="plomberie", faits_source=source(),
                 cas_cible=target(), ontologie=ontology(), contrats_relations=(contract(),))
        d.update(kw)
        return proposer_transfert_avec_ancrage_relations(**d)

    def test_relation_cible_ancree(self):
        r = self.call()
        self.assertEqual(r.statut, "CANDIDAT_A_VERIFIER")
        self.assertIn("relation_ancree:CONTIENT->ALIMENTE", r.raisons)

    def test_contrat_absent_indetermine(self):
        self.assertEqual(self.call(contrats_relations=()).statut, "INDETERMINE")

    def test_predicat_cible_absent_indetermine(self):
        self.assertEqual(self.call(contrats_relations=(contract(predicat_cible="INEXISTANT"),)).statut,
                         "INDETERMINE")

    def test_relation_inverse_exige_permutation_explicite(self):
        t = target(faits=(
            Fait(Atome("ALIMENTE", ("eau-t", "pompe-t")),
                 {"pompe-t": "pompe", "eau-t": "eau"}, "t-inv", "irrigation", "validee"),
            *target().faits[1:],
        ))
        liaison = {"x": "pompe-t", "y": "eau-t"}
        statut, _ = _verifier_contrat_relations(
            rule(), liaison, t, (contract(permutation_arguments=(0, 1)),)
        )
        self.assertEqual(statut, "INDETERMINE")
        statut, raisons = _verifier_contrat_relations(
            rule(), liaison, t, (contract(permutation_arguments=(1, 0)),)
        )
        self.assertEqual(statut, "OK")
        self.assertIn("relation_ancree:CONTIENT->ALIMENTE", raisons)

    def test_p09_n_aligne_pas_encore_les_roles_inverses(self):
        t = target(faits=(
            Fait(Atome("ALIMENTE", ("eau-t", "pompe-t")),
                 {"pompe-t": "pompe", "eau-t": "eau"}, "t-inv", "irrigation", "validee"),
            *target().faits[1:],
        ))
        self.assertEqual(self.call(cas_cible=t).statut, "INDETERMINE")

    def test_permutation_invalide_refuse(self):
        self.assertEqual(self.call(contrats_relations=(
            contract(permutation_arguments=(0, 0)),
        )).statut, "REFUS")

    def test_preuve_cible_incomplete_indetermine(self):
        self.assertEqual(self.call(contrats_relations=(
            contract(extrait_cible="", localisateur_cible=""),
        )).statut, "INDETERMINE")

    def test_preuve_source_incomplete_indetermine(self):
        self.assertEqual(self.call(contrats_relations=(
            contract(extrait_source="", localisateur_source=""),
        )).statut, "INDETERMINE")

    def test_contrat_predicat_duplique_refuse(self):
        self.assertEqual(self.call(contrats_relations=(contract(), contract())).statut,
                         "REFUS")

    def test_relation_non_observee_ne_passe_pas(self):
        t = target(faits=target().faits[1:])
        self.assertEqual(self.call(cas_cible=t).statut, "INDETERMINE")

    def test_pas_de_candidat_si_alignement_p09_indetermine(self):
        t = target(faits=target().faits[:1])
        self.assertEqual(self.call(cas_cible=t).statut, "INDETERMINE")
