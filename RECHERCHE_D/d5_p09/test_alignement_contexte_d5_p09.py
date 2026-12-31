import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
for d in ("d5_p02", "d5_p03", "d5_p06", "d5_p07", "d5_p08"):
    sys.path.insert(0, str(ROOT / d))

from abstraction_d5_p02 import Atome, Fait, Regle, Variable
from transfert_interdomaines_d5_p03 import CasCible
from ontologie_types_d5_p06 import OntologieTypes
from alignement_contexte_d5_p09 import proposer_transfert_contexte


def ontology():
    return OntologieTypes({
        "entite": (), "objet": ("entite",), "installation": ("objet",),
        "pompe": ("installation",), "fluide": ("entite",), "eau": ("fluide",),
        "capteur": ("objet",), "pression": ("entite",), "animal": ("entite",),
    })


def rule():
    return Regle(
        "P09-R1",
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


class TestsD5P09(unittest.TestCase):
    def call(self, **kw):
        d = dict(regle=rule(), domaine_source="plomberie", faits_source=source(),
                 cas_cible=target(), ontologie=ontology())
        d.update(kw)
        return proposer_transfert_contexte(**d)

    def test_voisinages_types_correspondants(self):
        r = self.call()
        self.assertEqual(r.statut, "CANDIDAT_A_VERIFIER")
        self.assertEqual({c.entite_source: c.entite_cible for c in r.correspondances},
                         {"pompe-s": "pompe-t", "eau-s": "eau-t"})

    def test_un_seul_fait_source_insuffisant(self):
        r = self.call(faits_source=source()[:1])
        self.assertEqual(r.statut, "INDETERMINE")

    def test_un_seul_fait_cible_insuffisant(self):
        r = self.call(cas_cible=target(faits=target().faits[:1]))
        self.assertEqual(r.statut, "INDETERMINE")

    def test_voisinage_type_different_ne_matche_pas(self):
        fs = source() + (
            Fait(Atome("LIE", ("pompe-s", "animal-s")),
                 {"pompe-s": "pompe", "animal-s": "animal"}, "s5", "plomberie", "validee"),
        )
        ft = target().faits + (
            Fait(Atome("LIE", ("pompe-t", "capteur-t")),
                 {"pompe-t": "pompe", "capteur-t": "capteur"}, "t5", "irrigation", "validee"),
        )
        r = self.call(faits_source=fs, cas_cible=target(faits=ft), seuil_minimal=0.75)
        self.assertNotEqual(r.statut, "CANDIDAT_A_VERIFIER")

    def test_egalite_de_voisinages_ambigue(self):
        extra = (
            Fait(Atome("ALIMENTE2", ("pompe-t2", "eau-t2")),
                 {"pompe-t2": "pompe", "eau-t2": "eau"}, "t5", "irrigation", "validee"),
            Fait(Atome("DETECTE2", ("pompe-t2", "capteur-t2")),
                 {"pompe-t2": "pompe", "capteur-t2": "capteur"}, "t6", "irrigation", "validee"),
            Fait(Atome("SIGNALE2", ("capteur-t2", "pression-t2")),
                 {"capteur-t2": "capteur", "pression-t2": "pression"}, "t7", "irrigation", "validee"),
            Fait(Atome("MESURE2", ("eau-t2", "pression-t2")),
                 {"eau-t2": "eau", "pression-t2": "pression"}, "t8", "irrigation", "validee"),
        )
        types = dict(target().types_entites)
        types.update({"pompe-t2": "pompe", "eau-t2": "eau",
                      "capteur-t2": "capteur", "pression-t2": "pression"})
        r = self.call(cas_cible=target(faits=target().faits + extra, types_entites=types))
        self.assertEqual(r.statut, "AMBIGUE")

    def test_relation_inversee_ne_produit_pas_de_transfert(self):
        base = target().faits
        reversed_fact = Fait(Atome("ALIMENTE", ("eau-t", "pompe-t")),
                             {"pompe-t": "pompe", "eau-t": "eau"},
                             "t-inverse", "irrigation", "validee")
        r = self.call(cas_cible=target(faits=(reversed_fact,) + base[1:]), seuil_minimal=0.75)
        self.assertNotEqual(r.statut, "CANDIDAT_A_VERIFIER")

    def test_types_cible_incoherents_refuses(self):
        t = target(types_entites={"pompe-t": "animal", "eau-t": "eau",
                                  "capteur-t": "capteur", "pression-t": "pression"})
        self.assertEqual(self.call(cas_cible=t).statut, "REFUS")

    def test_statuts_non_admissibles_ignores(self):
        fs = tuple(Fait(f.atome, f.types_arguments, f.source, f.domaine, "refusee")
                   for f in source())
        self.assertEqual(self.call(faits_source=fs).statut, "REFUS")

    def test_seuil_invalide_refuse(self):
        self.assertEqual(self.call(seuil_minimal=1.5).statut, "REFUS")


if __name__ == "__main__":
    unittest.main(verbosity=2)
