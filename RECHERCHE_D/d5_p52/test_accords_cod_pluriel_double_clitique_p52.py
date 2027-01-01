# -*- coding: utf-8 -*-
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[2]
for dossier in (
    "RECHERCHE_D/d5_p15","RECHERCHE_D/d5_p22","RECHERCHE_D/d5_p35",
    "RECHERCHE_D/d5_p38","RECHERCHE_D/d5_p40","RECHERCHE_D/d5_p45",
    "RECHERCHE_D/d5_p47","RECHERCHE_D/d5_p52",
):
    chemin=ROOT/dossier
    if str(chemin) not in sys.path:
        sys.path.insert(0,str(chemin))

from parseur_francais_prudent_d5_p22 import EntreeVerbeP22
from pronoms_indirects_lui_leur_p45 import EntreeVerbeDativeP45
from accords_cod_pluriel_double_clitique_p52 import (
    EntreeAccordDoubleP52,ErreurLexiqueAccordP52,
    compiler_lexiques_accord_double_p52,
)


def lexiques_verbes():
    cod=(EntreeVerbeP22(("donne",),"donner","DONNER"),)
    datifs=(
        EntreeVerbeDativeP45(("donne",),"donner","DONNER","present","singulier"),
        EntreeVerbeDativeP45(("donnent",),"donner","DONNER","present","pluriel"),
    )
    return cod,datifs


def declarations():
    return (
        EntreeAccordDoubleP52("donné","donner","DONNER","masculin","singulier",
                              "donne","donne","donnent"),
        EntreeAccordDoubleP52("donnée","donner","DONNER","feminin","singulier",
                              "donne","donne","donnent"),
        EntreeAccordDoubleP52("donnés","donner","DONNER","masculin","pluriel",
                              "donne","donne","donnent"),
        EntreeAccordDoubleP52("données","donner","DONNER","feminin","pluriel",
                              "donne","donne","donnent"),
    )


class TestsD5P52(unittest.TestCase):
    def test_compile_quatre_accords_COD_et_deux_nombres_sujet(self):
        cod,datifs=lexiques_verbes()
        r=compiler_lexiques_accord_double_p52(declarations(),cod,datifs)
        self.assertEqual(r.nombre_formes_cod,4)
        self.assertEqual(r.nombre_formes_support_datifs,8)
        self.assertEqual(
            {(x.accord_genre,x.accord_nombre,x.forme)
             for x in r.participes_cod_p40},
            {
                ("masculin","singulier","donné"),
                ("feminin","singulier","donnée"),
                ("masculin","pluriel","donnés"),
                ("feminin","pluriel","données"),
            },
        )
        self.assertEqual(
            {x.nombre_sujet for x in r.participes_datifs_p47},
            {"singulier","pluriel"},
        )
        self.assertEqual(
            {x.forme_support_p45 for x in r.participes_datifs_p47},
            {"donne","donnent"},
        )

    def test_cod_pluriel_masculin_explicitement_declare(self):
        cod,datifs=lexiques_verbes()
        r=compiler_lexiques_accord_double_p52(declarations(),cod,datifs)
        entree=next(x for x in r.participes_cod_p40 if x.forme=="donnés")
        self.assertEqual((entree.accord_genre,entree.accord_nombre),("masculin","pluriel"))

    def test_cod_pluriel_feminin_explicitement_declare(self):
        cod,datifs=lexiques_verbes()
        r=compiler_lexiques_accord_double_p52(declarations(),cod,datifs)
        entree=next(x for x in r.participes_cod_p40 if x.forme=="données")
        self.assertEqual((entree.accord_genre,entree.accord_nombre),("feminin","pluriel"))

    def test_support_datif_pluriel_manquant_rejete(self):
        cod,_=lexiques_verbes()
        datifs=(EntreeVerbeDativeP45(("donne",),"donner","DONNER","present","singulier"),)
        with self.assertRaises(ErreurLexiqueAccordP52):
            compiler_lexiques_accord_double_p52(declarations(),cod,datifs)

    def test_support_COD_manquant_rejete(self):
        _,datifs=lexiques_verbes()
        cod=(EntreeVerbeP22(("parle",),"parler","PARLER"),)
        with self.assertRaises(ErreurLexiqueAccordP52):
            compiler_lexiques_accord_double_p52(declarations(),cod,datifs)

    def test_forme_participe_dupliquee_rejetee(self):
        cod,datifs=lexiques_verbes()
        avec_doublon=declarations()+(declarations()[0],)
        with self.assertRaises(ErreurLexiqueAccordP52):
            compiler_lexiques_accord_double_p52(avec_doublon,cod,datifs)

    def test_aucune_forme_absente_n_est_generee(self):
        cod,datifs=lexiques_verbes()
        r=compiler_lexiques_accord_double_p52(declarations()[:3],cod,datifs)
        self.assertEqual(r.nombre_formes_cod,3)
        self.assertNotIn("données",{x.forme for x in r.participes_cod_p40})

    def test_traits_COD_invalides_rejetes(self):
        with self.assertRaises(ErreurLexiqueAccordP52):
            EntreeAccordDoubleP52("données","donner","DONNER","neutre","pluriel",
                                  "donne","donne","donnent")


if __name__=="__main__":
    unittest.main(verbosity=2)
