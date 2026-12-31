import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
for d in ("d5_p02", "d5_p03", "d5_p06", "d5_p07"):
    sys.path.insert(0, str(ROOT / d))

from abstraction_d5_p02 import Atome, Fait, Regle, Variable
from transfert_interdomaines_d5_p03 import CasCible
from ontologie_types_d5_p06 import OntologieTypes
from alignement_structurel_d5_p08 import proposer_transfert_structurel


def ontology():
    return OntologieTypes({
        "entite": (), "objet": ("entite",), "installation": ("objet",),
        "pompe": ("installation",), "fluide": ("entite",), "eau": ("fluide",),
        "animal": ("entite",),
    })


def rule():
    return Regle(
        identifiant="P08-R1",
        variables=(Variable("x", "installation"), Variable("y", "fluide")),
        premisses=(Atome("CONTIENT", ("x", "y")),),
        conclusion=Atome("CIRCULE", ("y", "x")),
        domaines_valides=("irrigation",), provenance=("regle-doc",),
    )


def source():
    return (Fait(Atome("CONTIENT", ("pompe-source", "eau-source")),
                 {"pompe-source": "pompe", "eau-source": "eau"},
                 "doc-source", "plomberie", "validee"),)


def target(**kw):
    facts = (
        Fait(Atome("ALIMENTE", ("pompe-cible", "eau-cible")),
             {"pompe-cible": "pompe", "eau-cible": "eau"},
             "doc-cible", "irrigation", "validee"),
    )
    types = {"pompe-cible": "pompe", "eau-cible": "eau"}
    d = dict(faits=facts, types_entites=types, domaine="irrigation",
             conditions=(), exceptions=())
    d.update(kw)
    return CasCible(**d)


class TestsD5P08(unittest.TestCase):
    def call(self, **kw):
        d = dict(regle=rule(), domaine_source="plomberie", faits_source=source(),
                 cas_cible=target(), ontologie=ontology())
        d.update(kw)
        return proposer_transfert_structurel(**d)

    def test_predicats_differents_mappings_proposes_et_transfert_candidat(self):
        r = self.call()
        self.assertEqual(r.statut, "CANDIDAT_A_VERIFIER")
        self.assertEqual({c.entite_source: c.entite_cible for c in r.correspondances},
                         {"pompe-source": "pompe-cible", "eau-source": "eau-cible"})
        self.assertIn("noms_de_predicats_ignores_dans_le_score", r.raisons)

    def test_ambiguite_deux_cibles_de_meme_profil(self):
        facts = (
            Fait(Atome("ALIMENTE", ("pompe-cible", "eau-cible")),
                 {"pompe-cible": "pompe", "eau-cible": "eau"},
                 "doc-cible-1", "irrigation", "validee"),
            Fait(Atome("DISTRIBUE", ("pompe-autre", "eau-autre")),
                 {"pompe-autre": "pompe", "eau-autre": "eau"},
                 "doc-cible-2", "irrigation", "validee"),
        )
        t = target(
            faits=facts,
            types_entites={"pompe-cible": "pompe", "eau-cible": "eau",
                           "pompe-autre": "pompe", "eau-autre": "eau"},
        )
        r = self.call(cas_cible=t)
        self.assertEqual(r.statut, "AMBIGUE")

    def test_aucun_fait_cible_donne_indetermine(self):
        t = target(faits=())
        self.assertEqual(self.call(cas_cible=t).statut, "INDETERMINE")

    def test_declaration_type_cible_contradictoire_refusee(self):
        t = target(types_entites={"pompe-cible": "animal", "eau-cible": "eau"})
        r = self.call(cas_cible=t)
        self.assertEqual(r.statut, "REFUS")
        self.assertTrue(any(x.startswith("type_cible_declare_different") for x in r.raisons))

    def test_source_ambigue_refuse_choix_arbitraire(self):
        f = source() + (
            Fait(Atome("CONTIENT", ("pompe-autre", "eau-autre")),
                 {"pompe-autre": "pompe", "eau-autre": "eau"},
                 "doc-source-2", "plomberie", "validee"),
        )
        r = self.call(faits_source=f)
        self.assertEqual(r.statut, "AMBIGUE")

    def test_faits_cibles_non_valides_non_utilises_pour_positif(self):
        f = tuple(Fait(x.atome, x.types_arguments, x.source, x.domaine, "refusee")
                  for x in target().faits)
        self.assertEqual(self.call(cas_cible=target(faits=f)).statut, "INDETERMINE")

    def test_precondition_p03_conservee(self):
        reg = Regle(
            identifiant="P08-R2",
            variables=(Variable("x", "installation"), Variable("y", "fluide")),
            premisses=(Atome("CONTIENT", ("x", "y")),),
            conclusion=Atome("CIRCULE", ("y", "x")),
            domaines_valides=("irrigation",), provenance=("doc",),
            preconditions=("vanne_ouverte",),
        )
        r = self.call(regle=reg)
        self.assertEqual(r.statut, "REFUS")

    def test_seuil_invalide_refuse(self):
        self.assertEqual(self.call(seuil_minimal=0).statut, "REFUS")


if __name__ == "__main__":
    unittest.main(verbosity=2)
