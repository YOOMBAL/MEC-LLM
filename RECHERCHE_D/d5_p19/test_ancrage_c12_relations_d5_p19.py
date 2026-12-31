# -*- coding: utf-8 -*-
import hashlib
import sys
import unittest
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for dossier in (
    ROOT / "ESPACE_EXP_E",
    ROOT / "C12_EXPERIMENTAL",
    ROOT / "RECHERCHE_D" / "d5_p15",
    ROOT / "RECHERCHE_D" / "d5_p16",
    ROOT / "RECHERCHE_D" / "d5_p17",
    ROOT / "RECHERCHE_D" / "d5_p18",
    ROOT / "RECHERCHE_D" / "d5_p19",
):
    sys.path.insert(0, str(dossier))

from memoire_connaissances_e1 import MemoireConnaissances
from relations_typees_e2 import MemoireRelations
from decisions_e6 import RegistreDecisions
from memoire_longue_e7 import MemoireLongue
from integration_cognitive_c12 import MoteurCognitif, ComprehensionSituation
from apprentissage_contrastif_d5_p15 import ObservationRelation
from ancrage_c12_relations_d5_p19 import orchestrer_avec_ancrage_C12


def obs(ident, predicat, definition, type_agent="instrument",
        roles=("agent", "patient")):
    extrait = "Extrait P19 " + ident
    types = tuple((role, type_) for role, type_ in zip(
        roles, (type_agent, "grandeur")
    ))
    return ObservationRelation(
        ident, "domaine-" + ident, predicat, definition, roles, types,
        "positive", ("mesure", "grandeur physique"), "PREUVE-" + ident,
        extrait, "doc:" + ident,
        hashlib.sha256(extrait.encode("utf-8")).hexdigest(),
    )


def env(extra_fragment=False):
    e1 = MemoireConnaissances()
    e2 = MemoireRelations(e1)
    e6 = RegistreDecisions(e1)
    e7 = MemoireLongue(e1, relations=e2, decisions=e6)
    c12 = MoteurCognitif(e1, e2, decisions=e6, memoire_longue=e7)
    texte = (
        "OBJET: pompe\n"
        "FAIT: MESURER(capteur,pression)\n"
        "FAIT: EVALUER(detecteur,pression)\n"
        + ("FAIT: MESURER(capteur2,pression2)\n" if extra_fragment else "")
        + "QUESTION: CIRCULE(eau,pompe)"
    )
    situation = ComprehensionSituation("S-P19", texte)
    gauche = obs("A", "MESURER", "le capteur mesure la pression")
    droite = obs("B", "EVALUER", "le détecteur évalue la pression",
                 type_agent="detecteur")
    ancrage = {
        "fragment_source": "FAIT: MESURER(capteur,pression)",
        "fragment_cible": "FAIT: EVALUER(detecteur,pression)",
        "justification": "Les deux faits sont explicitement présents dans les fragments d'entrée.",
    }
    return e1, e2, e6, e7, c12, situation, gauche, droite, ancrage


class TestsD5P19(unittest.TestCase):
    def test_ancrage_exact_cree_proposition_e6_avec_fragments(self):
        e1, e2, e6, e7, c12, s, a, b, ancrage = env()
        r = orchestrer_avec_ancrage_C12(e1, e6, e7, c12, s, a, b, ancrage)
        self.assertEqual(r.statut_ancrage, "OK")
        self.assertIsNotNone(r.orchestration_p18)
        did = r.orchestration_p18.proposition_e6_id
        self.assertIsNotNone(did)
        decision = e6.consulter(did)
        self.assertEqual(decision["statut"], "proposee")
        self.assertIn("D5-P19-ANCRAGE=" + r.empreinte_ancrage,
                      decision["contexte"])
        self.assertIn(ancrage["fragment_source"], decision["contexte"])
        self.assertIn(ancrage["fragment_cible"], decision["contexte"])

    def test_fragment_absent_donne_indetermine_et_bloque_e6(self):
        e1, e2, e6, e7, c12, s, a, b, ancrage = env()
        ancrage["fragment_source"] = "FAIT: MESURER(absent,absent)"
        r = orchestrer_avec_ancrage_C12(e1, e6, e7, c12, s, a, b, ancrage)
        self.assertEqual(r.statut_ancrage, "INDETERMINE")
        self.assertIsNone(r.orchestration_p18)
        self.assertEqual(e6.nb(), 0)

    def test_predicat_source_different_refuse(self):
        e1, e2, e6, e7, c12, s, a, b, ancrage = env()
        mauvais = replace(a, predicat="CALCULER")
        r = orchestrer_avec_ancrage_C12(e1, e6, e7, c12, s, mauvais, b, ancrage)
        self.assertEqual(r.statut_ancrage, "REFUS")
        self.assertIn("predicat_source", " ".join(r.raisons))
        self.assertEqual(e6.nb(), 0)

    def test_un_meme_fragment_ne_peut_pas_etre_source_et_cible(self):
        e1, e2, e6, e7, c12, s, a, b, ancrage = env()
        ancrage["fragment_cible"] = ancrage["fragment_source"]
        r = orchestrer_avec_ancrage_C12(e1, e6, e7, c12, s, a, b, ancrage)
        self.assertEqual(r.statut_ancrage, "REFUS")
        self.assertEqual(e6.nb(), 0)

    def test_arite_differente_des_roles_refuse(self):
        e1, e2, e6, e7, c12, s, a, b, ancrage = env()
        une_variable = replace(
            a, roles=("agent",), types_par_role=(("agent", "instrument"),)
        )
        r = orchestrer_avec_ancrage_C12(
            e1, e6, e7, c12, s, une_variable, b, ancrage
        )
        self.assertEqual(r.statut_ancrage, "REFUS")
        self.assertIn("arite_source", " ".join(r.raisons))
        self.assertEqual(e6.nb(), 0)

    def test_justification_absente_reste_indetermine(self):
        e1, e2, e6, e7, c12, s, a, b, ancrage = env()
        ancrage["justification"] = " "
        r = orchestrer_avec_ancrage_C12(e1, e6, e7, c12, s, a, b, ancrage)
        self.assertEqual(r.statut_ancrage, "INDETERMINE")
        self.assertEqual(e6.nb(), 0)

    def test_repetition_conserve_le_meme_ancrage_sans_revision(self):
        e1, e2, e6, e7, c12, s, a, b, ancrage = env()
        first = orchestrer_avec_ancrage_C12(e1, e6, e7, c12, s, a, b, ancrage)
        did = first.orchestration_p18.proposition_e6_id
        before = len(e6.consulter(did)["historique"])
        again = orchestrer_avec_ancrage_C12(e1, e6, e7, c12, s, a, b, ancrage)
        after = len(e6.consulter(did)["historique"])
        self.assertEqual(again.statut_ancrage, "OK")
        self.assertEqual(after, before)

    def test_autre_ancrage_ne_reaffecte_pas_une_proposition_existante(self):
        e1, e2, e6, e7, c12, s, a, b, ancrage = env(extra_fragment=True)
        first = orchestrer_avec_ancrage_C12(e1, e6, e7, c12, s, a, b, ancrage)
        did = first.orchestration_p18.proposition_e6_id
        changed = dict(ancrage)
        changed["fragment_source"] = "FAIT: MESURER(capteur2,pression2)"
        changed["justification"] = "Autre fait source de la même situation."
        second = orchestrer_avec_ancrage_C12(e1, e6, e7, c12, s, a, b, changed)
        self.assertEqual(second.statut_ancrage, "REFUS")
        self.assertIsNone(second.orchestration_p18)
        self.assertEqual(e6.nb(), 1)
        self.assertIn("D5-P19-ANCRAGE=" + first.empreinte_ancrage,
                      e6.consulter(did)["contexte"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
