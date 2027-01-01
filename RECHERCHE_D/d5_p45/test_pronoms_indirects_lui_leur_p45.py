# -*- coding: utf-8 -*-
from pathlib import Path
import hashlib
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
for dossier in (
    "RECHERCHE_D/d5_p15", "RECHERCHE_D/d5_p22", "RECHERCHE_D/d5_p35",
    "RECHERCHE_D/d5_p36", "RECHERCHE_D/d5_p45",
):
    chemin = ROOT / dossier
    if str(chemin) not in sys.path:
        sys.path.insert(0, str(chemin))

from parseur_francais_prudent_d5_p22 import EntreeEntiteP22
from resolution_pronom_objet_p35 import ContexteAnaphoriqueP35, MentionAntecedentP35
from pont_pronom_observation_p17_d5_p36 import (
    RequeteObservationP36, convertir_resolution_p35_en_observation_p17,
)
from pronoms_indirects_lui_leur_p45 import (
    EntreeVerbeDativeP45, ErreurResolutionP45, resoudre_pronom_indirect_lui_leur_p45,
)


def mention(texte, surface, ident, genre, nombre, type_="personne"):
    debut = texte.index(surface)
    return MentionAntecedentP35(
        ident, type_, genre, nombre, surface, debut, debut + len(surface),
        "DOC-" + ident, "doc:antecedent:" + ident,
    )


def lexiques():
    entites = {
        "technicien": EntreeEntiteP22("TECH-01", "personne", "masculin", "singulier"),
        "capteur": EntreeEntiteP22("CAPTEUR-01", "instrument", "masculin", "singulier"),
        "client": EntreeEntiteP22("CLIENT-01", "personne", "masculin", "singulier"),
        "conductrice": EntreeEntiteP22("CONDUCTRICE-01", "personne", "feminin", "singulier"),
        "opérateurs": EntreeEntiteP22("OPERATEURS-01", "personne", "masculin", "pluriel"),
        "techniciens": EntreeEntiteP22("TECHS-01", "personne", "masculin", "pluriel"),
    }
    verbes = (
        EntreeVerbeDativeP45(("parle",), "parler", "PARLER", "present", "singulier"),
        EntreeVerbeDativeP45(("répond",), "répondre", "REPONDRE", "present", "singulier"),
        EntreeVerbeDativeP45(("répondent",), "répondre", "REPONDRE", "present", "pluriel"),
        EntreeVerbeDativeP45(("parlait",), "parler", "PARLER", "imparfait", "singulier"),
    )
    return entites, verbes


class TestsD5P45(unittest.TestCase):
    def resoudre(self, phrase, ctx, entites=None, verbes=None):
        e, v = lexiques()
        return resoudre_pronom_indirect_lui_leur_p45(phrase, ctx, entites or e, verbes or v)

    def test_lui_singulier_masculin(self):
        ctx_text = "Le client arrive."
        ctx = ContexteAnaphoriqueP35(ctx_text, (
            mention(ctx_text, "client", "CLIENT-01", "masculin", "singulier"),
        ))
        r = self.resoudre("Le technicien lui parle.", ctx)
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(tuple(a.role for a in r.proposition.arguments), ("agent", "destinataire"))
        self.assertEqual(r.proposition.arguments[1].identifiant, "CLIENT-01")

    def test_lui_singulier_feminin_sans_filtre_de_genre(self):
        ctx_text = "La conductrice arrive."
        ctx = ContexteAnaphoriqueP35(ctx_text, (
            mention(ctx_text, "conductrice", "CONDUCTRICE-01", "feminin", "singulier"),
        ))
        r = self.resoudre("Le technicien lui parle.", ctx)
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.arguments[1].identifiant, "CONDUCTRICE-01")

    def test_leur_pluriel(self):
        ctx_text = "Les opérateurs attendent."
        ctx = ContexteAnaphoriqueP35(ctx_text, (
            mention(ctx_text, "opérateurs", "OPERATEURS-01", "masculin", "pluriel"),
        ))
        r = self.resoudre("Le capteur leur répond.", ctx)
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(r.proposition.arguments[1].identifiant, "OPERATEURS-01")
        self.assertEqual(r.proposition.arguments[1].role, "destinataire")

    def test_lui_avec_plusieurs_singuliers_ambigu(self):
        texte = "Le client arrive. La conductrice arrive."
        m1 = mention(texte, "client", "CLIENT-01", "masculin", "singulier")
        m2 = mention(texte, "conductrice", "CONDUCTRICE-01", "feminin", "singulier")
        ctx = ContexteAnaphoriqueP35(texte, (m1, m2))
        r = self.resoudre("Le technicien lui parle.", ctx)
        self.assertEqual(r.statut, "AMBIGU")

    def test_leur_avec_antecedent_singulier_indetermine(self):
        ctx_text = "Le client arrive."
        ctx = ContexteAnaphoriqueP35(ctx_text, (
            mention(ctx_text, "client", "CLIENT-01", "masculin", "singulier"),
        ))
        r = self.resoudre("Le capteur leur répond.", ctx)
        self.assertEqual(r.statut, "INDETERMINE")

    def test_nombre_inconnu_bloque(self):
        texte = "La personne arrive."
        ctx = ContexteAnaphoriqueP35(texte, (
            mention(texte, "personne", "PERSONNE-01", "feminin", None),
        ))
        r = self.resoudre("Le technicien lui parle.", ctx)
        self.assertEqual(r.statut, "INDETERMINE")

    def test_antecedent_absent_indetermine(self):
        ctx = ContexteAnaphoriqueP35("Le client arrive.", ())
        r = self.resoudre("Le technicien lui parle.", ctx)
        self.assertEqual(r.statut, "INDETERMINE")

    def test_verbe_absent_du_lexique_datif_indetermine(self):
        ctx_text = "Le client arrive."
        ctx = ContexteAnaphoriqueP35(ctx_text, (
            mention(ctx_text, "client", "CLIENT-01", "masculin", "singulier"),
        ))
        r = self.resoudre("Le technicien lui téléphone.", ctx)
        self.assertEqual(r.statut, "INDETERMINE")

    def test_accord_nombre_du_sujet_refuse(self):
        ctx_text = "Le client arrive."
        ctx = ContexteAnaphoriqueP35(ctx_text, (
            mention(ctx_text, "client", "CLIENT-01", "masculin", "singulier"),
        ))
        r = self.resoudre("Les techniciens lui parle.", ctx)
        self.assertEqual(r.statut, "REFUS")

    def test_agent_et_destinataire_identiques_refuses(self):
        ctx_text = "Le technicien arrive."
        ctx = ContexteAnaphoriqueP35(ctx_text, (
            mention(ctx_text, "technicien", "TECH-01", "masculin", "singulier"),
        ))
        r = self.resoudre("Le technicien lui parle.", ctx)
        self.assertEqual(r.statut, "REFUS")

    def test_p36_conserve_role_destinataire_et_preuve(self):
        ctx_text = "La conductrice arrive."
        ctx = ContexteAnaphoriqueP35(ctx_text, (
            mention(ctx_text, "conductrice", "CONDUCTRICE-01", "feminin", "singulier"),
        ))
        phrase = "  Le technicien lui parle. "
        r = self.resoudre(phrase, ctx)
        self.assertEqual(r.statut, "CANDIDAT_A_VALIDER")
        obs = convertir_resolution_p35_en_observation_p17(
            r, RequeteObservationP36("P45-OBS-1", "communication", "DOC-P45", "doc:p45:1")
        )
        self.assertEqual(obs.statut, "CANDIDAT_A_VALIDER")
        self.assertEqual(obs.observation.roles, ("agent", "destinataire"))
        self.assertEqual(obs.observation.types_par_role[1][0], "destinataire")
        self.assertEqual(obs.observation.extrait_preuve, phrase)
        self.assertEqual(obs.observation.sha256_extrait, hashlib.sha256(phrase.encode("utf-8")).hexdigest())


if __name__ == "__main__":
    unittest.main(verbosity=2)
