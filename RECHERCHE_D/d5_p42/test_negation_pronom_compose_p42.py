# -*- coding: utf-8 -*-
from pathlib import Path
import hashlib
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
for dossier in (
    "RECHERCHE_D/d5_p15", "RECHERCHE_D/d5_p22", "RECHERCHE_D/d5_p35",
    "RECHERCHE_D/d5_p36", "RECHERCHE_D/d5_p38", "RECHERCHE_D/d5_p40",
    "RECHERCHE_D/d5_p42",
):
    chemin = ROOT / dossier
    if str(chemin) not in sys.path:
        sys.path.insert(0, str(chemin))

from parseur_francais_prudent_d5_p22 import EntreeEntiteP22, EntreeVerbeP22
from resolution_pronom_objet_p35 import ContexteAnaphoriqueP35, MentionAntecedentP35
from pont_pronom_observation_p17_d5_p36 import (
    RequeteObservationP36, convertir_resolution_p35_en_observation_p17,
)
from resolution_pronom_compose_p40 import EntreeParticipePasseP40
from negation_pronom_compose_p42 import resoudre_pronom_objet_passe_compose_negatif_p42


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
        "vanne": EntreeEntiteP22("VANNE-01", "organe", "feminin", "singulier"),
        "vannes": EntreeEntiteP22("VANNES-01", "organe", "feminin", "pluriel"),
        "moteur": EntreeEntiteP22("MOTEUR-01", "machine", "masculin", "singulier"),
    }
    verbes = (
        EntreeVerbeP22(("mesure",), "mesurer", "MESURER"),
        EntreeVerbeP22(("contrôle",), "contrôler", "CONTROLER"),
    )
    participes = (
        EntreeParticipePasseP40("mesuré", "mesurer", "MESURER", "mesure", "masculin", "singulier"),
        EntreeParticipePasseP40("mesurée", "mesurer", "MESURER", "mesure", "feminin", "singulier"),
        EntreeParticipePasseP40("mesurées", "mesurer", "MESURER", "mesure", "feminin", "pluriel"),
        EntreeParticipePasseP40("contrôlées", "contrôler", "CONTROLER", "contrôle", "feminin", "pluriel"),
    )
    return entites, verbes, participes


class TestsD5P42(unittest.TestCase):
    def resoudre(self, phrase, ctx, *, entites=None, verbes=None, participes=None):
        e, v, p = lexiques()
        return resoudre_pronom_objet_passe_compose_negatif_p42(
            phrase, ctx, entites or e, verbes or v, p if participes is None else participes
        )

    def test_elision_feminine_negative_conservee(self):
        ctx = contexte("La vanne est ouverte.", "vanne", "VANNE-01", "organe", "feminin", "singulier")
        r = self.resoudre("Le capteur ne l'a pas mesurée.", ctx)
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.polarite, "negative")
        self.assertEqual(r.proposition.arguments[1].surface, "l'")
        self.assertIn("negation_ne_ou_n_pas_ou_point_explicitement_reconnue",
                      r.proposition.justification)

    def test_clitique_les_feminin_pluriel_negative(self):
        ctx = contexte("Les vannes sont ouvertes.", "vannes", "VANNES-01", "organe", "feminin", "pluriel")
        r = self.resoudre("Le technicien ne les a pas contrôlées.", ctx)
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.polarite, "negative")
        self.assertEqual(r.proposition.arguments[1].identifiant, "VANNES-01")

    def test_marqueur_point_negative(self):
        ctx = contexte("Le moteur tourne.", "moteur", "MOTEUR-01", "machine", "masculin", "singulier")
        r = self.resoudre("Le capteur ne l'a point mesuré.", ctx)
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.polarite, "negative")

    def test_marqueur_jamais_negative(self):
        ctx = contexte("La vanne est ouverte.", "vanne", "VANNE-01", "organe", "feminin", "singulier")
        r = self.resoudre("Le capteur ne l'a jamais mesurée.", ctx)
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.polarite, "negative")

    def test_marqueur_plus_negative(self):
        ctx = contexte("La vanne est ouverte.", "vanne", "VANNE-01", "organe", "feminin", "singulier")
        r = self.resoudre("Le capteur ne l'a plus mesurée.", ctx)
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.polarite, "negative")

    def test_mauvais_accord_refuse(self):
        ctx = contexte("La vanne est ouverte.", "vanne", "VANNE-01", "organe", "feminin", "singulier")
        r = self.resoudre("Le capteur ne l'a pas mesuré.", ctx)
        self.assertEqual(r.statut, "REFUS")

    def test_mauvais_auxiliaire_refuse(self):
        entites, verbes, participes = lexiques()
        entites["techniciens"] = EntreeEntiteP22("TECHS", "personne", "masculin", "pluriel")
        ctx = contexte("La vanne est ouverte.", "vanne", "VANNE-01", "organe", "feminin", "singulier")
        r = self.resoudre(
            "Le technicien ne l'ont pas mesurée.", ctx, entites=entites
        )
        self.assertEqual(r.statut, "REFUS")

    def test_antecedent_absent_indetermine(self):
        ctx = ContexteAnaphoriqueP35("La vanne est ouverte.", ())
        r = self.resoudre("Le capteur ne l'a pas mesurée.", ctx)
        self.assertEqual(r.statut, "INDETERMINE")

    def test_antecedents_singuliers_ambigus(self):
        texte = "La vanne est ouverte. Le moteur tourne."
        m1 = MentionAntecedentP35("VANNE-01", "organe", "feminin", "singulier",
            "vanne", texte.index("vanne"), texte.index("vanne") + 5, "DOC-V", "doc:v")
        m2 = MentionAntecedentP35("MOTEUR-01", "machine", "masculin", "singulier",
            "moteur", texte.index("moteur"), texte.index("moteur") + 6, "DOC-M", "doc:m")
        ctx = ContexteAnaphoriqueP35(texte, (m1, m2))
        r = self.resoudre("Le capteur ne l'a pas mesurée.", ctx)
        self.assertEqual(r.statut, "AMBIGU")

    def test_negation_sans_ne_reste_hors_perimetre(self):
        ctx = contexte("La vanne est ouverte.", "vanne", "VANNE-01", "organe", "feminin", "singulier")
        r = self.resoudre("Le capteur l'a pas mesurée.", ctx)
        self.assertEqual(r.statut, "INDETERMINE")

    def test_negation_mal_placee_reste_hors_perimetre(self):
        ctx = contexte("La vanne est ouverte.", "vanne", "VANNE-01", "organe", "feminin", "singulier")
        r = self.resoudre("Le capteur ne l'a mesurée pas.", ctx)
        self.assertEqual(r.statut, "INDETERMINE")

    def test_espace_apres_ne_requis(self):
        ctx = contexte("La vanne est ouverte.", "vanne", "VANNE-01", "organe", "feminin", "singulier")
        r = self.resoudre("Le capteur nel'a pas mesurée.", ctx)
        self.assertEqual(r.statut, "INDETERMINE")

    def test_pont_P36_conserve_phrase_negative_et_sha256(self):
        ctx = contexte("La vanne est ouverte.", "vanne", "VANNE-01", "organe", "feminin", "singulier")
        phrase = "  Le capteur ne l'a pas mesurée. "
        r = self.resoudre(phrase, ctx)
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        observation = convertir_resolution_p35_en_observation_p17(
            r, RequeteObservationP36("P42-OBS-1", "mesure", "DOC-P42", "doc:p42:1")
        )
        self.assertEqual(observation.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(observation.observation.polarite, "negative")
        self.assertEqual(observation.observation.extrait_preuve, phrase)
        self.assertEqual(
            observation.observation.sha256_extrait,
            hashlib.sha256(phrase.encode("utf-8")).hexdigest(),
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
