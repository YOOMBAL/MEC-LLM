# -*- coding: utf-8 -*-
from pathlib import Path
import hashlib
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
for dossier in ("RECHERCHE_D/d5_p15", "RECHERCHE_D/d5_p22", "RECHERCHE_D/d5_p35", "RECHERCHE_D/d5_p36", "RECHERCHE_D/d5_p38"):
    chemin = ROOT / dossier
    if str(chemin) not in sys.path:
        sys.path.insert(0, str(chemin))

from parseur_francais_prudent_d5_p22 import EntreeEntiteP22, EntreeVerbeP22
from resolution_pronom_objet_p35 import ContexteAnaphoriqueP35, MentionAntecedentP35
from pont_pronom_observation_p17_d5_p36 import RequeteObservationP36, convertir_resolution_p35_en_observation_p17
from resolution_pronom_elide_l_p38 import ErreurResolutionP38, resoudre_pronom_elide_l_p38


def mention(texte, surface, ident, genre, nombre="singulier"):
    debut = texte.index(surface)
    return MentionAntecedentP35(
        ident, {"VANNE-01": "organe", "MOTEUR-01": "machine", "DEBIT-01": "grandeur"}.get(ident, "objet"), genre, nombre, surface, debut, debut + len(surface),
        "DOC-" + ident, "doc:" + ident,
    )


def contexte(*mentions):
    texte = " ".join(m.surface for m in mentions)
    # Reconstituer un contexte dont les offsets correspondent aux surfaces.
    morceaux = []
    resultat = []
    position = 0
    for m in mentions:
        if morceaux:
            morceaux.append(" ; ")
            position += 3
        morceaux.append(m.surface)
        resultat.append(MentionAntecedentP35(
            m.identifiant_entite, m.type_entite, m.genre, m.nombre,
            m.surface, position, position + len(m.surface),
            m.preuve_id, m.localisateur,
        ))
        position += len(m.surface)
    return ContexteAnaphoriqueP35("".join(morceaux), tuple(resultat))


def donnees():
    entites = {
        "capteur": EntreeEntiteP22("CAPTEUR-01", "instrument", "masculin", "singulier"),
        "vanne": EntreeEntiteP22("VANNE-01", "organe", "feminin", "singulier"),
        "moteur": EntreeEntiteP22("MOTEUR-01", "machine", "masculin", "singulier"),
        "débit": EntreeEntiteP22("DEBIT-01", "grandeur", "masculin", "singulier"),
    }
    verbes = (EntreeVerbeP22(("analyse",), "analyser", "ANALYSER"),)
    return entites, verbes


class TestsD5P38(unittest.TestCase):
    def test_elision_feminine_resolue_et_texte_original_preserve(self):
        entites, verbes = donnees()
        ctx = contexte(mention("vanne", "vanne", "VANNE-01", "feminin"))
        texte = "Le capteur l'analyse."
        r = resoudre_pronom_elide_l_p38(texte, ctx, entites, verbes)
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.pronom, "l'")
        self.assertEqual(r.proposition.arguments[1].identifiant, "VANNE-01")
        self.assertEqual(r.proposition.arguments[1].surface, "l'")
        self.assertEqual(
            texte[r.proposition.arguments[1].debut:r.proposition.arguments[1].fin],
            "l'",
        )
        self.assertEqual(r.proposition.texte_source, texte)
        self.assertEqual(r.proposition.fragment_source, texte)

    def test_elision_masculine_resolue(self):
        entites, verbes = donnees()
        ctx = contexte(mention("moteur", "moteur", "MOTEUR-01", "masculin"))
        r = resoudre_pronom_elide_l_p38(
            "Le capteur l'analyse.", ctx, entites, verbes
        )
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.arguments[1].identifiant, "MOTEUR-01")

    def test_plusieurs_identites_singulieres_ambigues_meme_si_genres_distincts(self):
        entites, verbes = donnees()
        ctx = contexte(
            mention("vanne", "vanne", "VANNE-01", "feminin"),
            mention("moteur", "moteur", "MOTEUR-01", "masculin"),
        )
        r = resoudre_pronom_elide_l_p38(
            "Le capteur l'analyse.", ctx, entites, verbes
        )
        self.assertEqual(r.statut, "AMBIGU")
        self.assertIsNone(r.proposition)
        self.assertIn("plusieurs_antecedents_singuliers_possibles", r.raisons[0])

    def test_nombre_inconnu_bloque_la_certitude(self):
        entites, verbes = donnees()
        ctx = contexte(
            mention("vanne", "vanne", "VANNE-01", "feminin"),
            mention("débit", "débit", "DEBIT-01", "masculin", nombre=None),
        )
        r = resoudre_pronom_elide_l_p38(
            "Le capteur l'analyse.", ctx, entites, verbes
        )
        self.assertEqual(r.statut, "INDETERMINE")
        self.assertIn("nombre_inconnu", r.raisons[0])

    def test_genre_inconnu_bloque_expansion(self):
        entites, verbes = donnees()
        ctx = contexte(mention("vanne", "vanne", "VANNE-01", genre=None))
        r = resoudre_pronom_elide_l_p38(
            "Le capteur l'analyse.", ctx, entites, verbes
        )
        self.assertEqual(r.statut, "INDETERMINE")
        self.assertIn("genre_antecedent_inconnu", r.raisons[0])

    def test_antecedent_pluriel_seul_incompatible(self):
        entites, verbes = donnees()
        ctx = contexte(mention("débit", "débit", "DEBIT-01", "masculin", "pluriel"))
        r = resoudre_pronom_elide_l_p38(
            "Le capteur l'analyse.", ctx, entites, verbes
        )
        self.assertEqual(r.statut, "INDETERMINE")
        self.assertIn("aucun_antecedent_singulier", r.raisons[0])

    def test_apostrophe_typographique_et_majuscule_preservees(self):
        entites, verbes = donnees()
        ctx = contexte(mention("vanne", "vanne", "VANNE-01", "feminin"))
        texte = "Le capteur L’analyse."
        r = resoudre_pronom_elide_l_p38(texte, ctx, entites, verbes)
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.pronom, "L’")
        self.assertEqual(r.proposition.arguments[1].surface, "L’")
        self.assertEqual(r.proposition.texte_source, texte)

    def test_phrase_avec_espaces_et_pont_p36_conserve_empreinte_source(self):
        entites, verbes = donnees()
        ctx = contexte(mention("vanne", "vanne", "VANNE-01", "feminin"))
        texte = "  Le capteur l'analyse. "
        r = resoudre_pronom_elide_l_p38(texte, ctx, entites, verbes)
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        observation = convertir_resolution_p35_en_observation_p17(
            r,
            RequeteObservationP36(
                "P38-OBS-1", "analyse", "DOC-P38", "doc:phrase:P38",
            ),
        )
        self.assertEqual(observation.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(observation.observation.extrait_preuve, texte)
        self.assertEqual(
            observation.observation.sha256_extrait,
            hashlib.sha256(texte.encode("utf-8")).hexdigest(),
        )

    def test_plusieurs_elisions_refusees(self):
        entites, verbes = donnees()
        ctx = contexte(mention("vanne", "vanne", "VANNE-01", "feminin"))
        r = resoudre_pronom_elide_l_p38(
            "Le capteur l'analyse et l'observe.", ctx, entites, verbes
        )
        self.assertEqual(r.statut, "AMBIGU")
        self.assertIsNone(r.proposition)

    def test_absence_elision_ne_declenche_pas_de_resolution(self):
        entites, verbes = donnees()
        ctx = contexte(mention("vanne", "vanne", "VANNE-01", "feminin"))
        r = resoudre_pronom_elide_l_p38(
            "Le capteur la mesure.", ctx, entites, verbes
        )
        self.assertEqual(r.statut, "INDETERMINE")
        self.assertIsNone(r.proposition)

    def test_offsets_de_contexte_invalides_sont_rejetes(self):
        entites, verbes = donnees()
        invalide = ContexteAnaphoriqueP35(
            "La vanne est stable.",
            (MentionAntecedentP35(
                "VANNE-01", "organe", "feminin", "singulier",
                "vanne", 0, 5, "DOC-V", "doc:v",
            ),),
        )
        with self.assertRaises(ErreurResolutionP38):
            resoudre_pronom_elide_l_p38(
                "Le capteur l'analyse.", invalide, entites, verbes
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
