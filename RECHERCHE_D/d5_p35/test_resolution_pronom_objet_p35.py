# -*- coding: utf-8 -*-
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
for dossier in ("d5_p15", "d5_p22", "d5_p26", "d5_p35"):
    chemin = str(ROOT / "RECHERCHE_D" / dossier)
    if chemin not in sys.path:
        sys.path.insert(0, chemin)

from parseur_francais_prudent_d5_p22 import EntreeEntiteP22, EntreeVerbeP22
from resolution_pronom_objet_p35 import (
    ContexteAnaphoriqueP35, ErreurResolutionP35,
    MentionAntecedentP35, resoudre_pronom_objet_p35,
)


def lexiques():
    entites = {
        "capteur": EntreeEntiteP22("CAPTEUR-01", "instrument", "masculin", "singulier"),
        "pression": EntreeEntiteP22("PRESSION-01", "grandeur", "feminin", "singulier"),
        "niveau": EntreeEntiteP22("NIVEAU-01", "grandeur", "masculin", "singulier"),
        "pressions": EntreeEntiteP22("PRESSIONS-01", "grandeur", "feminin", "pluriel"),
        "capteurs": EntreeEntiteP22("CAPTEURS-01", "instrument", "masculin", "pluriel"),
    }
    verbes = (
        EntreeVerbeP22(("mesure",), "mesurer", "MESURER"),
        EntreeVerbeP22(("mesurait",), "mesurer", "MESURER",
                       temps_grammatical="imparfait"),
        EntreeVerbeP22(("mesurera",), "mesurer", "MESURER",
                       temps_grammatical="futur_simple",
                       accord_sujet_nombre="singulier"),
    )
    return entites, verbes


def mention(ident, type_, genre, nombre, surface, texte):
    debut = texte.index(surface)
    return MentionAntecedentP35(
        ident, type_, genre, nombre, surface, debut, debut + len(surface),
        "PREUVE-" + ident, "document:antecedent:1",
    )


def contexte(*mentions):
    texte = "La pression est stable. Le niveau reste normal. Les pressions augmentent."
    # Les offsets des mentions sont calculés à partir du texte exact fourni.
    corrigees = []
    for m in mentions:
        debut = texte.index(m.surface)
        corrigees.append(MentionAntecedentP35(
            m.identifiant_entite, m.type_entite, m.genre, m.nombre, m.surface,
            debut, debut + len(m.surface), m.preuve_id, m.localisateur,
        ))
    return ContexteAnaphoriqueP35(texte, tuple(corrigees))


class TestsD5P35(unittest.TestCase):
    def test_pronom_la_resolu_vers_antecedent_feminin_unique(self):
        entites, verbes = lexiques()
        ctx = contexte(mention(
            "PRESSION-01", "grandeur", "feminin", "singulier",
            "pression", "La pression",
        ))
        r = resoudre_pronom_objet_p35(
            "Le capteur la mesure.", ctx, entites, verbes
        )
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.pronom, "la")
        self.assertEqual(r.antecedent.identifiant_entite, "PRESSION-01")
        self.assertEqual(r.proposition.arguments[1].identifiant, "PRESSION-01")
        self.assertEqual(r.proposition.arguments[1].surface, "la")
        self.assertEqual(r.proposition.texte_source, "Le capteur la mesure.")

    def test_pronom_le_resolu_vers_antecedent_masculin(self):
        entites, verbes = lexiques()
        ctx = contexte(mention(
            "NIVEAU-01", "grandeur", "masculin", "singulier",
            "niveau", "Le niveau",
        ))
        r = resoudre_pronom_objet_p35(
            "Le capteur le mesure.", ctx, entites, verbes
        )
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.arguments[1].identifiant, "NIVEAU-01")

    def test_pronom_les_resolu_vers_antecedent_pluriel(self):
        entites, verbes = lexiques()
        ctx = contexte(mention(
            "PRESSIONS-01", "grandeur", "feminin", "pluriel",
            "pressions", "Les pressions",
        ))
        r = resoudre_pronom_objet_p35(
            "Le capteur les mesure.", ctx, entites, verbes
        )
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.arguments[1].identifiant, "PRESSIONS-01")

    def test_antecedent_absent_ne_devine_pas(self):
        entites, verbes = lexiques()
        ctx = ContexteAnaphoriqueP35("La pression est stable.", ())
        r = resoudre_pronom_objet_p35(
            "Le capteur la mesure.", ctx, entites, verbes
        )
        self.assertEqual(r.statut, "INDETERMINE")
        self.assertIsNone(r.proposition)

    def test_deux_antecedents_compatibles_restent_ambigus(self):
        entites, verbes = lexiques()
        texte = "La pression est stable. La force reste stable."
        m1 = MentionAntecedentP35(
            "PRESSION-01", "grandeur", "feminin", "singulier",
            "pression", texte.index("pression"), texte.index("pression")+8,
            "DOC-1", "doc:1",
        )
        m2 = MentionAntecedentP35(
            "FORCE-01", "grandeur", "feminin", "singulier",
            "force", texte.index("force"), texte.index("force")+5,
            "DOC-2", "doc:2",
        )
        r = resoudre_pronom_objet_p35(
            "Le capteur la mesure.",
            ContexteAnaphoriqueP35(texte, (m1, m2)),
            entites, verbes,
        )
        self.assertEqual(r.statut, "AMBIGU")
        self.assertIsNone(r.proposition)

    def test_mauvais_genre_ou_nombre_ne_correspond_pas_au_pronom(self):
        entites, verbes = lexiques()
        ctx = contexte(mention(
            "NIVEAU-01", "grandeur", "masculin", "singulier",
            "niveau", "Le niveau",
        ))
        r = resoudre_pronom_objet_p35(
            "Le capteur la mesure.", ctx, entites, verbes
        )
        self.assertEqual(r.statut, "INDETERMINE")

    def test_mention_antecedente_absente_du_lexique_ne_devient_pas_identite(self):
        entites, verbes = lexiques()
        ctx = contexte(mention(
            "FORCE-01", "grandeur", "feminin", "singulier",
            "pression", "La pression",
        ))
        r = resoudre_pronom_objet_p35(
            "Le capteur la mesure.", ctx, entites, verbes
        )
        self.assertEqual(r.statut, "INDETERMINE")

    def test_offsets_de_la_sortie_pointent_sur_phrase_originale(self):
        entites, verbes = lexiques()
        ctx = contexte(mention(
            "PRESSION-01", "grandeur", "feminin", "singulier",
            "pression", "La pression",
        ))
        phrase = "  Le capteur la mesure. "
        r = resoudre_pronom_objet_p35(phrase, ctx, entites, verbes)
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        for arg in r.proposition.arguments:
            self.assertEqual(phrase[arg.debut:arg.fin], arg.surface)

    def test_imparfait_avec_pronom_conserve_le_temps(self):
        entites, verbes = lexiques()
        ctx = contexte(mention(
            "PRESSION-01", "grandeur", "feminin", "singulier",
            "pression", "La pression",
        ))
        r = resoudre_pronom_objet_p35(
            "Le capteur la mesurait.", ctx, entites, verbes
        )
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.temps_grammatical, "imparfait")

    def test_futur_avec_pronom_conserve_le_temps(self):
        entites, verbes = lexiques()
        ctx = contexte(mention(
            "PRESSION-01", "grandeur", "feminin", "singulier",
            "pression", "La pression",
        ))
        r = resoudre_pronom_objet_p35(
            "Le capteur la mesurera.", ctx, entites, verbes
        )
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.temps_grammatical, "futur_simple")

    def test_negation_et_temps_compose_hors_perimetre_s_abstiennent(self):
        entites, verbes = lexiques()
        ctx = contexte(mention(
            "PRESSION-01", "grandeur", "feminin", "singulier",
            "pression", "La pression",
        ))
        neg = resoudre_pronom_objet_p35(
            "Le capteur ne la mesure pas.", ctx, entites, verbes
        )
        comp = resoudre_pronom_objet_p35(
            "Le capteur l'a mesurée.", ctx, entites, verbes
        )
        self.assertEqual(neg.statut, "INDETERMINE")
        self.assertEqual(comp.statut, "INDETERMINE")

    def test_mentions_mal_localisees_sont_refusees(self):
        entites, verbes = lexiques()
        m = MentionAntecedentP35(
            "PRESSION-01", "grandeur", "feminin", "singulier",
            "pression", 0, 8, "DOC", "doc:1",
        )
        ctx = ContexteAnaphoriqueP35("La pression", (m,))
        with self.assertRaises(ErreurResolutionP35):
            resoudre_pronom_objet_p35(
                "Le capteur la mesure.", ctx, entites, verbes
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
