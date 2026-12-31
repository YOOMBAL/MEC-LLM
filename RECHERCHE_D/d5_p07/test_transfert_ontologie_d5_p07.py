import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
for d in ("d5_p02", "d5_p03", "d5_p06"):
    sys.path.insert(0, str(ROOT / d))

from abstraction_d5_p02 import Atome, Fait, Regle, Variable
from transfert_interdomaines_d5_p03 import CasCible, CorrespondanceRole
from ontologie_types_d5_p06 import OntologieTypes
from transfert_ontologie_d5_p07 import proposer_transfert_avec_ontologie


def ontology():
    return OntologieTypes({
        "entite": (), "objet": ("entite",), "installation": ("objet",),
        "pompe": ("installation",), "fluide": ("entite",), "eau": ("fluide",),
        "animal": ("entite",),
    })


def rule(**kw):
    d = dict(
        identifiant="P07-R1",
        variables=(Variable("x", "installation"), Variable("y", "fluide")),
        premisses=(Atome("CONTIENT", ("x", "y")),),
        conclusion=Atome("CIRCULE", ("y", "x")),
        domaines_valides=("irrigation",), provenance=("regle-doc",),
        preconditions=("vanne_ouverte",), exceptions=("fuite",),
        contre_exemples=(Atome("OBSTRUE", ("x", "y")),),
    )
    d.update(kw)
    return Regle(**d)


def facts(**kw):
    d = dict(atome=Atome("CONTIENT", ("pompe-source", "eau-source")),
             types_arguments={"pompe-source": "pompe", "eau-source": "eau"},
             source="doc-source", domaine="plomberie", statut="validee")
    d.update(kw)
    return (Fait(**d),)


def mappings(**kw):
    a = CorrespondanceRole("pompe-source", "pompe-cible", "pompe", "pompe",
                           "rôle installation", "doc-map")
    b = CorrespondanceRole("eau-source", "eau-cible", "eau", "eau",
                           "rôle fluide", "doc-map")
    return kw.get("items", (a, b))


def target(**kw):
    d = dict(domaine="irrigation",
             types_entites={"pompe-cible": "pompe", "eau-cible": "eau"},
             faits=(), conditions=("vanne_ouverte",), exceptions=())
    d.update(kw)
    return CasCible(**d)


class TestsD5P07(unittest.TestCase):
    def call(self, **kw):
        d = dict(regle=rule(), domaine_source="plomberie", faits_source=facts(),
                 cas_cible=target(), correspondances=mappings(), ontologie=ontology())
        d.update(kw)
        return proposer_transfert_avec_ontologie(**d)

    def test_sous_types_compatibles_produisent_seulement_un_candidat(self):
        r = self.call()
        self.assertEqual(r.statut, "CANDIDAT_A_VERIFIER")
        self.assertEqual(r.conclusion_candidate["arguments"], ["eau-cible", "pompe-cible"])
        self.assertIn("compatibilite_de_sous_types_verifiee_par_ontologie_declaree", r.raisons)

    def test_types_exactement_egaux_restent_acceptes(self):
        f = facts(atome=Atome("CONTIENT", ("inst", "liq")),
                  types_arguments={"inst": "installation", "liq": "fluide"})
        m = mappings(items=(
            CorrespondanceRole("inst", "inst2", "installation", "installation", "ok", "doc"),
            CorrespondanceRole("liq", "liq2", "fluide", "fluide", "ok", "doc"),
        ))
        t = target(types_entites={"inst2": "installation", "liq2": "fluide"})
        self.assertEqual(self.call(faits_source=f, correspondances=m, cas_cible=t).statut,
                         "CANDIDAT_A_VERIFIER")

    def test_type_incompatible_refuse(self):
        f = facts(types_arguments={"pompe-source": "animal", "eau-source": "eau"})
        r = self.call(faits_source=f)
        self.assertEqual(r.statut, "REFUS")

    def test_type_inconnu_indetermine(self):
        f = facts(types_arguments={"pompe-source": "type_inconnu", "eau-source": "eau"})
        r = self.call(faits_source=f)
        self.assertEqual(r.statut, "REFUS" if "premisses_non_etablies_ou_types_incompatibles" in r.raisons else "INDETERMINE")

    def test_type_mapping_doit_correspondre_aux_types_concrets(self):
        bad = mappings(items=(
            CorrespondanceRole("pompe-source", "pompe-cible", "installation", "pompe", "ok", "doc"),
            mappings()[1],
        ))
        self.assertEqual(self.call(correspondances=bad).statut, "REFUS")

    def test_cible_incompatible_refuse(self):
        t = target(types_entites={"pompe-cible": "animal", "eau-cible": "eau"})
        self.assertEqual(self.call(cas_cible=t).statut, "REFUS")

    def test_correspondance_absente_indetermine(self):
        self.assertEqual(self.call(correspondances=(mappings()[0],)).statut, "INDETERMINE")

    def test_collision_de_cibles_ambigue(self):
        m = (mappings()[0], CorrespondanceRole("eau-source", "pompe-cible", "eau", "pompe",
                                                 "fusion", "doc"))
        self.assertEqual(self.call(correspondances=m).statut, "AMBIGUE")

    def test_precondition_et_exception_conservees(self):
        self.assertEqual(self.call(cas_cible=target(conditions=())).statut, "REFUS")
        self.assertEqual(self.call(cas_cible=target(exceptions=("fuite",))).statut, "REFUS")

    def test_contre_exemple_cible_bloque(self):
        bad = Fait(Atome("OBSTRUE", ("pompe-cible", "eau-cible")),
                   {"pompe-cible": "pompe", "eau-cible": "eau"},
                   "", "irrigation", "refusee")
        r = self.call(cas_cible=target(faits=(bad,)))
        self.assertEqual(r.statut, "REFUS")
        self.assertTrue(any(x.startswith("contre_exemple_present") for x in r.raisons))

    def test_faits_distincts_obligatoires(self):
        reg = rule(premisses=(Atome("CONTIENT", ("x", "y")),
                             Atome("CONTIENT", ("x", "y"))))
        r = self.call(regle=reg)
        self.assertEqual(r.statut, "REFUS")


if __name__ == "__main__":
    unittest.main(verbosity=2)
