# -*- coding: utf-8 -*-
import unittest

from parseur_francais_prudent_d5_p22 import (
    EntreeEntiteP22, EntreeVerbeP22, analyser_phrase_francaise,
)


def lexiques():
    entites = {
        "capteur": EntreeEntiteP22("capteur-01", "instrument"),
        "détecteur": EntreeEntiteP22("detecteur-01", "instrument"),
        "pompe": EntreeEntiteP22("pompe-01", "installation"),
        "pression": EntreeEntiteP22("pression-01", "grandeur"),
        "eau": EntreeEntiteP22("eau-01", "fluide"),
        "courant électrique": EntreeEntiteP22("courant-electrique", "flux"),
        "charge financière": EntreeEntiteP22("charge-financiere", "montant"),
    }
    verbes = (
        EntreeVerbeP22(("mesure", "mesurent"), "mesurer", "MESURER"),
        EntreeVerbeP22(("détecte", "détectent"), "détecter", "DETECTER"),
        EntreeVerbeP22(("alimente", "alimentent"), "alimenter", "ALIMENTER"),
        EntreeVerbeP22(("contient", "contiennent"), "contenir", "CONTENIR"),
    )
    return entites, verbes


class TestsD5P22(unittest.TestCase):
    def test_phrase_active_simple(self):
        e, v = lexiques()
        r = analyser_phrase_francaise("Le capteur mesure la pression.", e, v)
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.predicat, "MESURER")
        self.assertEqual([a.role for a in r.proposition.arguments], ["agent", "patient"])
        self.assertEqual([a.identifiant for a in r.proposition.arguments],
                         ["capteur-01", "pression-01"])
        self.assertEqual(r.proposition.polarite, "positive")

    def test_negation_preservee(self):
        e, v = lexiques()
        r = analyser_phrase_francaise("Le capteur ne mesure pas la pression.", e, v)
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.polarite, "negative")
        self.assertEqual(r.proposition.predicat, "MESURER")

    def test_conjugaison_explicitement_listee(self):
        e, v = lexiques()
        r = analyser_phrase_francaise("Les capteurs mesurent la pression.", e, v)
        self.assertEqual(r.statut, "INDETERMINE")
        # La forme verbale est connue, mais l'entité plurielle "capteurs"
        # n'est pas dans le lexique : aucune normalisation implicite.

    def test_lexique_inconnu_ne_fabrique_pas_entite(self):
        e, v = lexiques()
        r = analyser_phrase_francaise("Le moteur mesure la pression.", e, v)
        self.assertEqual(r.statut, "INDETERMINE")
        self.assertIn("entite_absente", " ".join(r.raisons))

    def test_verbe_inconnu_ne_devient_pas_synonyme(self):
        e, v = lexiques()
        r = analyser_phrase_francaise("Le capteur évalue la pression.", e, v)
        self.assertEqual(r.statut, "INDETERMINE")
        self.assertIn("verbe_absent", " ".join(r.raisons))

    def test_deux_verbes_reconnus_declenchent_ambiguite(self):
        e, v = lexiques()
        r = analyser_phrase_francaise("Le capteur mesure et détecte la pression.", e, v)
        self.assertEqual(r.statut, "AMBIGU")

    def test_deux_phrases_non_reduites_arbitrairement(self):
        e, v = lexiques()
        r = analyser_phrase_francaise(
            "Le capteur mesure la pression. La pompe contient l'eau.", e, v
        )
        self.assertEqual(r.statut, "AMBIGU")

    def test_entite_polysemique_non_resolue_reste_ambigue(self):
        e, v = lexiques()
        e["charge"] = (
            EntreeEntiteP22("charge-electrique", "grandeur"),
            EntreeEntiteP22("charge-financiere-2", "montant"),
        )
        v = v + (EntreeVerbeP22(("contient",), "contenir", "CONTENIR"),)
        r = analyser_phrase_francaise("La pompe contient la charge.", e, v)
        self.assertEqual(r.statut, "AMBIGU")

    def test_offsets_pointent_les_surfaces_exactes(self):
        e, v = lexiques()
        texte = "  Le capteur mesure la pression. "
        r = analyser_phrase_francaise(texte, e, v)
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        for arg in r.proposition.arguments:
            self.assertEqual(texte[arg.debut:arg.fin], arg.surface)

    def test_accentuation_et_casse_ne_changent_pas_lexique(self):
        e, v = lexiques()
        r = analyser_phrase_francaise("LE DÉTECTEUR DÉTECTE LA PRESSION.", e, v)
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.predicat, "DETECTER")

    def test_types_ne_sont_pas_inventes(self):
        e, v = lexiques()
        e["pression"] = EntreeEntiteP22("pression-01", "")
        with self.assertRaises(ValueError):
            analyser_phrase_francaise("Le capteur mesure la pression.", e, v)

    def test_identite_meme_agent_patient_refusee(self):
        e, v = lexiques()
        e["pression"] = EntreeEntiteP22("capteur-01", "instrument")
        r = analyser_phrase_francaise("Le capteur mesure la pression.", e, v)
        self.assertEqual(r.statut, "REFUS")


if __name__ == "__main__":
    unittest.main(verbosity=2)
