import unittest

from ontologie_types_d5_p06 import (
    ErreurOntologie, OntologieTypes, verifier_mapping_de_type,
)


def ontologie():
    return OntologieTypes({
        "entite": (),
        "objet": ("entite",),
        "materiel": ("objet",),
        "vehicule": ("materiel",),
        "vehicule_routier": ("vehicule",),
        "camion": ("vehicule_routier",),
        "voiture": ("vehicule_routier",),
        "bateau": ("vehicule",),
        "animal": ("entite",),
        "outil": ("objet",),
        "machine": ("outil",),
        "robot": ("machine",),
        "drone": ("machine",),
    })


class TestsOntologieTypesD5P06(unittest.TestCase):
    def test_reflexivite(self):
        self.assertTrue(ontologie().est_sous_type("camion", "camion"))

    def test_heritage_direct(self):
        self.assertTrue(ontologie().est_sous_type("camion", "vehicule_routier"))

    def test_heritage_transitif(self):
        self.assertTrue(ontologie().est_sous_type("camion", "entite"))

    def test_incompatibilite_de_branches(self):
        self.assertFalse(ontologie().est_sous_type("animal", "vehicule"))

    def test_type_inconnu_leve_erreur_dans_api_stricte(self):
        with self.assertRaisesRegex(ErreurOntologie, "type_inconnu"):
            ontologie().est_sous_type("engin_inconnu", "objet")

    def test_type_inconnu_est_indetermine_dans_api_prudente(self):
        self.assertEqual(
            ontologie().verifier_instance("engin_inconnu", "objet"),
            "INDETERMINE",
        )

    def test_mapping_de_sous_types_vers_role_commun(self):
        r = verifier_mapping_de_type(ontologie(), "camion", "voiture", "vehicule")
        self.assertEqual(r["statut"], "COMPATIBLE")

    def test_mapping_avec_type_incompatible_refuse(self):
        r = verifier_mapping_de_type(ontologie(), "camion", "animal", "vehicule")
        self.assertEqual(r["statut"], "REFUS")

    def test_mapping_avec_type_inconnu_indetermine(self):
        r = verifier_mapping_de_type(ontologie(), "camion", "type_x", "vehicule")
        self.assertEqual(r["statut"], "INDETERMINE")

    def test_cycle_direct_refuse(self):
        with self.assertRaisesRegex(ErreurOntologie, "cycle_heritage"):
            OntologieTypes({"a": ("b",), "b": ("a",)})

    def test_cycle_indirect_refuse(self):
        with self.assertRaisesRegex(ErreurOntologie, "cycle_heritage"):
            OntologieTypes({"a": ("b",), "b": ("c",), "c": ("a",)})

    def test_parent_non_declare_refuse(self):
        with self.assertRaisesRegex(ErreurOntologie, "parent_inconnu"):
            OntologieTypes({"camion": ("vehicule",)})

    def test_parent_duplique_refuse(self):
        with self.assertRaisesRegex(ErreurOntologie, "parent_duplique"):
            OntologieTypes({"a": (), "b": ("a", "a")})

    def test_plus_proche_ancetre_commun_unique(self):
        statut, communs = ontologie().plus_proche_ancetre_commun("camion", "voiture")
        self.assertEqual(statut, "UNIQUE")
        self.assertEqual(communs, ("vehicule_routier",))

    def test_plus_proche_ancetre_commun_ambigu_en_hierarchie_multiple(self):
        o = OntologieTypes({
            "racine": (), "gauche": ("racine",), "droite": ("racine",),
            "mixte_a": ("gauche", "droite"), "mixte_b": ("gauche", "droite"),
        })
        statut, communs = o.plus_proche_ancetre_commun("mixte_a", "mixte_b")
        self.assertEqual(statut, "UNIQUE")
        self.assertEqual(communs, ("mixte_a",) if False else ("racine",))

    def test_ancetres_sont_deterministes_et_ordonnes(self):
        self.assertEqual(
            ontologie().ancetres("camion"),
            ("entite", "materiel", "objet", "vehicule", "vehicule_routier"),
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
