# -*- coding: utf-8 -*-
from pathlib import Path
import hashlib
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
for dossier in (
    "RECHERCHE_D/d5_p15", "RECHERCHE_D/d5_p22", "RECHERCHE_D/d5_p35",
    "RECHERCHE_D/d5_p36", "RECHERCHE_D/d5_p38", "RECHERCHE_D/d5_p43",
):
    chemin = ROOT / dossier
    if str(chemin) not in sys.path:
        sys.path.insert(0, str(chemin))

from parseur_francais_prudent_d5_p22 import EntreeEntiteP22, EntreeVerbeP22
from resolution_pronom_objet_p35 import ContexteAnaphoriqueP35, MentionAntecedentP35
from pont_pronom_observation_p17_d5_p36 import (
    RequeteObservationP36, convertir_resolution_p35_en_observation_p17,
)
from negation_pronom_temps_simple_p43 import resoudre_pronom_objet_negatif_temps_simple_p43


def contexte(texte, surface, ident, type_, genre, nombre):
    debut = texte.index(surface)
    mention = MentionAntecedentP35(
        ident, type_, genre, nombre, surface, debut, debut + len(surface),
        "DOC-" + ident, "doc:antecedent:" + ident,
    )
    return ContexteAnaphoriqueP35(texte, (mention,))


def donnees():
    entites = {
        "capteur": EntreeEntiteP22("CAPTEUR-01", "instrument", "masculin", "singulier"),
        "vanne": EntreeEntiteP22("VANNE-01", "organe", "feminin", "singulier"),
        "vannes": EntreeEntiteP22("VANNES-01", "organe", "feminin", "pluriel"),
        "moteur": EntreeEntiteP22("MOTEUR-01", "machine", "masculin", "singulier"),
        "pression": EntreeEntiteP22("PRESSION-01", "grandeur", "feminin", "singulier"),
        "niveau": EntreeEntiteP22("NIVEAU-01", "grandeur", "masculin", "singulier"),
    }
    verbes = (
        EntreeVerbeP22(("mesure",), "mesurer", "MESURER", temps_grammatical="present"),
        EntreeVerbeP22(("contrôle",), "contrôler", "CONTROLER", temps_grammatical="present"),
        EntreeVerbeP22(("analyse",), "analyser", "ANALYSER", temps_grammatical="present"),
        EntreeVerbeP22(("mesurait",), "mesurer", "MESURER", temps_grammatical="imparfait"),
        EntreeVerbeP22(("contrôlait",), "contrôler", "CONTROLER", temps_grammatical="imparfait"),
        EntreeVerbeP22(("mesurera",), "mesurer", "MESURER", temps_grammatical="futur_simple"),
        EntreeVerbeP22(("contrôlera",), "contrôler", "CONTROLER", temps_grammatical="futur_simple"),
    )
    return entites, verbes


class TestsD5P43(unittest.TestCase):
    def resoudre(self, phrase, ctx, entites=None, verbes=None):
        e, v = donnees()
        return resoudre_pronom_objet_negatif_temps_simple_p43(
            phrase, ctx, entites or e, verbes or v
        )

    def test_present_elision_feminine_negative(self):
        ctx = contexte("La vanne est ouverte.", "vanne", "VANNE-01", "organe", "feminin", "singulier")
        entites, verbes = donnees()
        verbes = verbes + (EntreeVerbeP22(("analyse",), "analyser", "ANALYSER", temps_grammatical="present"),)
        r = self.resoudre("Le capteur ne l'analyse pas.", ctx, entites, verbes)
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.polarite, "negative")
        self.assertEqual(r.proposition.arguments[1].surface, "l'")
        self.assertEqual(r.proposition.temps_grammatical, "present")

    def test_present_clitique_le_masculin(self):
        ctx = contexte("Le moteur tourne.", "moteur", "MOTEUR-01", "machine", "masculin", "singulier")
        r = self.resoudre("Le capteur ne le mesure pas.", ctx)
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.arguments[1].identifiant, "MOTEUR-01")

    def test_imparfait_negative(self):
        ctx = contexte("La pression est stable.", "pression", "PRESSION-01", "grandeur", "feminin", "singulier")
        r = self.resoudre("Le capteur ne la mesurait pas.", ctx)
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.temps_grammatical, "imparfait")
        self.assertEqual(r.proposition.polarite, "negative")

    def test_futur_simple_negative(self):
        ctx = contexte("Le niveau reste normal.", "niveau", "NIVEAU-01", "grandeur", "masculin", "singulier")
        r = self.resoudre("Le capteur ne le contrôlera point.", ctx)
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.temps_grammatical, "futur_simple")
        self.assertEqual(r.proposition.polarite, "negative")

    def test_clitique_les_pluriel_negative(self):
        ctx = contexte("Les vannes sont ouvertes.", "vannes", "VANNES-01", "organe", "feminin", "pluriel")
        r = self.resoudre("Le capteur ne les contrôle pas.", ctx)
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.arguments[1].identifiant, "VANNES-01")

    def test_negation_jamais_au_present(self):
        ctx = contexte("La vanne est ouverte.", "vanne", "VANNE-01", "organe", "feminin", "singulier")
        r = self.resoudre("Le capteur ne la mesure jamais.", ctx)
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.polarite, "negative")

    def test_negation_plus_au_futur(self):
        ctx = contexte("Le niveau reste normal.", "niveau", "NIVEAU-01", "grandeur", "masculin", "singulier")
        r = self.resoudre("Le capteur ne le contrôlera plus.", ctx)
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.temps_grammatical, "futur_simple")
        self.assertEqual(r.proposition.polarite, "negative")

    def test_antecedent_absent_indetermine(self):
        ctx = ContexteAnaphoriqueP35("La pression est stable.", ())
        r = self.resoudre("Le capteur ne la mesurait pas.", ctx)
        self.assertEqual(r.statut, "INDETERMINE")

    def test_antecedent_ambigu(self):
        texte = "La pression est stable. La température monte."
        m1 = MentionAntecedentP35("PRESSION-01", "grandeur", "feminin", "singulier",
            "pression", texte.index("pression"), texte.index("pression") + 8, "DOC-P", "doc:p")
        m2 = MentionAntecedentP35("TEMP-01", "grandeur", "feminin", "singulier",
            "température", texte.index("température"), texte.index("température") + 11, "DOC-T", "doc:t")
        ctx = ContexteAnaphoriqueP35(texte, (m1, m2))
        r = self.resoudre("Le capteur ne la mesurait pas.", ctx)
        self.assertEqual(r.statut, "AMBIGU")

    def test_verbe_non_lexicalise_indetermine(self):
        ctx = contexte("La vanne est ouverte.", "vanne", "VANNE-01", "organe", "feminin", "singulier")
        r = self.resoudre("Le capteur ne la ferme pas.", ctx)
        self.assertEqual(r.statut, "INDETERMINE")

    def test_negation_incomplete_indetermine(self):
        ctx = contexte("La vanne est ouverte.", "vanne", "VANNE-01", "organe", "feminin", "singulier")
        r = self.resoudre("Le capteur ne la mesure.", ctx)
        self.assertEqual(r.statut, "INDETERMINE")

    def test_negation_multiple_indetermine(self):
        ctx = contexte("La vanne est ouverte.", "vanne", "VANNE-01", "organe", "feminin", "singulier")
        r = self.resoudre("Le capteur ne la mesure pas point.", ctx)
        self.assertEqual(r.statut, "INDETERMINE")

    def test_pont_P36_conserve_phrase_et_sha256(self):
        ctx = contexte("La vanne est ouverte.", "vanne", "VANNE-01", "organe", "feminin", "singulier")
        phrase = "  Le capteur ne la mesure pas. "
        r = self.resoudre(phrase, ctx)
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        observation = convertir_resolution_p35_en_observation_p17(
            r, RequeteObservationP36("P43-OBS-1", "mesure", "DOC-P43", "doc:p43:1")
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
