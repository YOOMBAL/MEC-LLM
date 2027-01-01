# -*- coding: utf-8 -*-
from pathlib import Path
import hashlib
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
for dossier in (
    "RECHERCHE_D/d5_p15", "RECHERCHE_D/d5_p22", "RECHERCHE_D/d5_p35",
    "RECHERCHE_D/d5_p36", "RECHERCHE_D/d5_p38", "RECHERCHE_D/d5_p40",
):
    chemin = ROOT / dossier
    if str(chemin) not in sys.path:
        sys.path.insert(0, str(chemin))

from parseur_francais_prudent_d5_p22 import EntreeEntiteP22, EntreeVerbeP22
from resolution_pronom_objet_p35 import ContexteAnaphoriqueP35, MentionAntecedentP35
from pont_pronom_observation_p17_d5_p36 import (
    RequeteObservationP36, convertir_resolution_p35_en_observation_p17,
)
from resolution_pronom_compose_p40 import (
    EntreeParticipePasseP40, ErreurResolutionP40,
    resoudre_pronom_objet_passe_compose_p40,
)


def contexte(texte, surface, ident, type_, genre, nombre):
    debut = texte.index(surface)
    mention = MentionAntecedentP35(
        ident, type_, genre, nombre, surface, debut, debut + len(surface),
        "DOC-" + ident, "doc:antecedent:" + ident,
    )
    return ContexteAnaphoriqueP35(texte, (mention,))


def lexiques():
    entites = {
        "capteur": EntreeEntiteP22("CAPTEUR-01", "instrument", "masculin", "singulier"),
        "technicien": EntreeEntiteP22("TECH-01", "personne", "masculin", "singulier"),
        "techniciens": EntreeEntiteP22("TECHS-01", "personne", "masculin", "pluriel"),
        "vanne": EntreeEntiteP22("VANNE-01", "organe", "feminin", "singulier"),
        "vannes": EntreeEntiteP22("VANNES-01", "organe", "feminin", "pluriel"),
        "moteur": EntreeEntiteP22("MOTEUR-01", "machine", "masculin", "singulier"),
        "moteurs": EntreeEntiteP22("MOTEURS-01", "machine", "masculin", "pluriel"),
        "pression": EntreeEntiteP22("PRESSION-01", "grandeur", "feminin", "singulier"),
        "pressions": EntreeEntiteP22("PRESSIONS-01", "grandeur", "feminin", "pluriel"),
        "température": EntreeEntiteP22("TEMP-01", "grandeur", "feminin", "singulier"),
    }
    verbes = (
        EntreeVerbeP22(("mesure",), "mesurer", "MESURER"),
        EntreeVerbeP22(("contrôle",), "contrôler", "CONTROLER"),
    )
    participes = (
        EntreeParticipePasseP40("mesuré", "mesurer", "MESURER", "mesure", "masculin", "singulier"),
        EntreeParticipePasseP40("mesurée", "mesurer", "MESURER", "mesure", "feminin", "singulier"),
        EntreeParticipePasseP40("mesurés", "mesurer", "MESURER", "mesure", "masculin", "pluriel"),
        EntreeParticipePasseP40("mesurées", "mesurer", "MESURER", "mesure", "feminin", "pluriel"),
        EntreeParticipePasseP40("contrôlées", "contrôler", "CONTROLER", "contrôle", "feminin", "pluriel"),
    )
    return entites, verbes, participes


class TestsD5P40(unittest.TestCase):
    def resoudre(self, phrase, ctx, *, participes=None, entites=None, verbes=None):
        e, v, p = lexiques()
        return resoudre_pronom_objet_passe_compose_p40(
            phrase, ctx, entites or e, verbes or v, p if participes is None else participes
        )

    def test_elision_feminine_singuliere_accordee(self):
        ctx = contexte("La vanne est ouverte.", "vanne", "VANNE-01", "organe", "feminin", "singulier")
        r = self.resoudre("Le capteur l'a mesurée.", ctx)
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.temps_grammatical, "passe_compose")
        self.assertEqual(r.proposition.arguments[1].identifiant, "VANNE-01")
        self.assertEqual(r.proposition.arguments[1].surface, "l'")
        self.assertIn("accord_genre_nombre_participe_verifie_sur_antecedent_sourcé", r.proposition.justification)

    def test_elision_masculine_singuliere_accordee(self):
        ctx = contexte("Le moteur tourne.", "moteur", "MOTEUR-01", "machine", "masculin", "singulier")
        r = self.resoudre("Le capteur l'a mesuré.", ctx)
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.arguments[1].identifiant, "MOTEUR-01")

    def test_clitique_les_feminin_pluriel_accorde(self):
        ctx = contexte("Les vannes sont ouvertes.", "vannes", "VANNES-01", "organe", "feminin", "pluriel")
        r = self.resoudre("Le technicien les a contrôlées.", ctx)
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.arguments[1].identifiant, "VANNES-01")
        self.assertEqual(r.proposition.arguments[1].surface, "les")

    def test_clitique_les_masculin_pluriel_accorde(self):
        ctx = contexte("Les moteurs tournent.", "moteurs", "MOTEURS-01", "machine", "masculin", "pluriel")
        r = self.resoudre("Les techniciens les ont mesurés.", ctx)
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.arguments[0].identifiant, "TECHS-01")
        self.assertEqual(r.proposition.arguments[1].identifiant, "MOTEURS-01")

    def test_mauvais_accord_genre_refuse(self):
        ctx = contexte("La vanne est ouverte.", "vanne", "VANNE-01", "organe", "feminin", "singulier")
        r = self.resoudre("Le capteur l'a mesuré.", ctx)
        self.assertEqual(r.statut, "REFUS")
        self.assertIn("accord_participe_passe_incompatible_avec_COD_antepose", r.raisons)

    def test_mauvais_accord_nombre_refuse(self):
        ctx = contexte("Les vannes sont ouvertes.", "vannes", "VANNES-01", "organe", "feminin", "pluriel")
        r = self.resoudre("Le technicien les a mesurée.", ctx)
        self.assertEqual(r.statut, "REFUS")

    def test_mauvais_auxiliaire_a_ont_refuse(self):
        ctx = contexte("Les vannes sont ouvertes.", "vannes", "VANNES-01", "organe", "feminin", "pluriel")
        r = self.resoudre("Le technicien les ont mesurées.", ctx)
        self.assertEqual(r.statut, "REFUS")
        self.assertIn("accord_nombre_sujet_auxiliaire_avoir_incompatible", r.raisons)

    def test_accord_sujet_pluriel_avec_ont_accepte(self):
        ctx = contexte("La pression est connue.", "pression", "PRESSION-01", "grandeur", "feminin", "singulier")
        r = self.resoudre("Les techniciens la ont mesurée.", ctx)
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")

    def test_participe_non_lexicalise_indetermine(self):
        ctx = contexte("La température monte.", "température", "TEMP-01", "grandeur", "feminin", "singulier")
        r = self.resoudre("Le capteur l'a contrôlée.", ctx)
        self.assertEqual(r.statut, "INDETERMINE")
        self.assertIn("participe_passe_absent_du_lexique_P40", r.raisons)

    def test_antecedent_ambigu_bloque(self):
        texte = "La pression est stable. La température monte."
        m1 = MentionAntecedentP35("PRESSION-01", "grandeur", "feminin", "singulier", "pression", texte.index("pression"), texte.index("pression") + 8, "DOC-P", "doc:p")
        m2 = MentionAntecedentP35("TEMP-01", "grandeur", "feminin", "singulier", "température", texte.index("température"), texte.index("température") + 11, "DOC-T", "doc:t")
        ctx = ContexteAnaphoriqueP35(texte, (m1, m2))
        r = self.resoudre("Le capteur l'a mesurée.", ctx)
        self.assertEqual(r.statut, "AMBIGU")

    def test_traits_grammaticaux_manquants_bloquent_accord_les(self):
        ctx = contexte("Les données sont présentes.", "données", "DATA-01", "information", None, "pluriel")
        entites, verbes, participes = lexiques()
        entites["données"] = EntreeEntiteP22("DATA-01", "information", None, "pluriel")
        r = self.resoudre("Le capteur les a mesurées.", ctx, entites=entites)
        self.assertEqual(r.statut, "INDETERMINE")
        self.assertIn("traits_grammaticaux_antecedent_insuffisants", r.raisons[0])

    def test_négation_hors_perimetre(self):
        ctx = contexte("La vanne est ouverte.", "vanne", "VANNE-01", "organe", "feminin", "singulier")
        r = self.resoudre("Le capteur ne l'a pas mesurée.", ctx)
        self.assertEqual(r.statut, "INDETERMINE")
        self.assertIn("negation_non_prise", r.raisons[0])

    def test_auxiliaire_etre_hors_perimetre(self):
        ctx = contexte("La vanne est ouverte.", "vanne", "VANNE-01", "organe", "feminin", "singulier")
        r = self.resoudre("Le capteur l'est mesurée.", ctx)
        self.assertEqual(r.statut, "INDETERMINE")

    def test_plusieurs_phrases_refusees(self):
        ctx = contexte("La vanne est ouverte.", "vanne", "VANNE-01", "organe", "feminin", "singulier")
        r = self.resoudre("Le capteur l'a mesurée. Le moteur tourne.", ctx)
        self.assertEqual(r.statut, "AMBIGU")

    def test_pont_P36_conserve_phrase_et_sha256(self):
        ctx = contexte("La vanne est ouverte.", "vanne", "VANNE-01", "organe", "feminin", "singulier")
        phrase = "  Le capteur l'a mesurée. "
        r = self.resoudre(phrase, ctx)
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        observation = convertir_resolution_p35_en_observation_p17(
            r, RequeteObservationP36("P40-OBS-1", "mesure", "DOC-P40", "doc:p40:1")
        )
        self.assertEqual(observation.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(observation.observation.extrait_preuve, phrase)
        self.assertEqual(
            observation.observation.sha256_extrait,
            hashlib.sha256(phrase.encode("utf-8")).hexdigest(),
        )

    def test_entree_participe_sans_accord_est_rejetee(self):
        with self.assertRaises(ErreurResolutionP40):
            EntreeParticipePasseP40("mesuré", "mesurer", "MESURER", "mesure", None, "singulier")


if __name__ == "__main__":
    unittest.main(verbosity=2)
