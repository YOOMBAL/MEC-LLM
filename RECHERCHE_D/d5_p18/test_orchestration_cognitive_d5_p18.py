# -*- coding: utf-8 -*-
import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for dossier in (
    ROOT / "ESPACE_EXP_E",
    ROOT / "C12_EXPERIMENTAL",
    ROOT / "RECHERCHE_D" / "d5_p15",
    ROOT / "RECHERCHE_D" / "d5_p16",
    ROOT / "RECHERCHE_D" / "d5_p17",
    ROOT / "RECHERCHE_D" / "d5_p18",
):
    sys.path.insert(0, str(dossier))

from memoire_connaissances_e1 import MemoireConnaissances
from relations_typees_e2 import MemoireRelations
from decisions_e6 import RegistreDecisions
from memoire_longue_e7 import MemoireLongue
from integration_cognitive_c12 import MoteurCognitif, ComprehensionSituation
from apprentissage_contrastif_d5_p15 import JugementContrastif, ObservationRelation
from adaptateur_memoire_e1_e7_d5_p17 import enregistrer_jugement_humain
from orchestration_cognitive_d5_p18 import (
    ErreurOrchestrationP18, orchestrer_situation_relationnelle,
)


def obs(ident, domaine, predicat, definition, contexte,
        type_agent="instrument", type_patient="grandeur",
        roles=("agent", "patient")):
    extrait = "Extrait de démonstration " + ident
    return ObservationRelation(
        ident, domaine, predicat, definition, roles,
        tuple((role, type_) for role, type_ in zip(
            roles, (type_agent, type_patient)
        )),
        "positive", tuple(contexte), "PREUVE-" + ident, extrait,
        "doc:" + ident, hashlib.sha256(extrait.encode("utf-8")).hexdigest(),
    )


def paire():
    a = obs("REL-CAPTEUR", "mesure", "MESURER",
            "le capteur mesure la pression",
            ("instrument de mesure", "grandeur physique"))
    b = obs("REL-DETECTEUR", "controle", "EVALUER",
            "le détecteur évalue la pression",
            ("instrument de mesure", "grandeur physique"),
            type_agent="detecteur")
    return a, b


def label():
    a, b = paire()
    return JugementContrastif(
        "J-P18-001", a, b, "EQUIVALENT",
        "evaluateur-humain", "Étiquette de test explicitement humaine.",
        "registre-P18-test",
    )


def creer_environnement():
    e1 = MemoireConnaissances()
    e2 = MemoireRelations(e1)
    e6 = RegistreDecisions(e1)
    e7 = MemoireLongue(e1, relations=e2, decisions=e6)
    c12 = MoteurCognitif(
        e1, e2, decisions=e6, memoire_longue=e7,
        mode_recuperation="normale", identifiant="C12-P18-test",
    )
    situation = ComprehensionSituation(
        "SITUATION-P18",
        "OBJET: pompe\n"
        "FAIT: CONTIENT(eau,pompe)\n"
        "QUESTION: CIRCULE(eau,pompe)",
    )
    a, b = paire()
    return e1, e2, e6, e7, c12, situation, a, b


class TestsD5P18(unittest.TestCase):
    def test_c12_p17_soumet_un_arbitrage_e6_sans_auto_validation(self):
        e1, e2, e6, e7, c12, situation, a, b = creer_environnement()
        result = orchestrer_situation_relationnelle(
            e1, e6, e7, c12, situation, a, b
        )
        self.assertIn("modalite", result.reponse_c12)
        self.assertEqual(result.statut_p17, "INDETERMINE")
        self.assertEqual(result.proposition_e6_statut, "proposee")
        decision = e6.consulter(result.proposition_e6_id)
        self.assertEqual(decision["statut"], "proposee")
        self.assertEqual(decision["options"], [
            "EQUIVALENT", "DISTINCT", "ABSTENTION"
        ])
        self.assertIsNone(decision["option_retenue"])
        entree = e1.consulter(decision["id_entree"])
        self.assertEqual(entree["statut"], "hypothese")
        self.assertEqual(entree["contenu"]["statut"], "proposee")
        self.assertEqual(len(e7.recuperer(identifiant=decision["id_entree"])), 1)

    def test_label_humain_p17_donne_un_candidat_mais_e6_reste_proposee(self):
        e1, e2, e6, e7, c12, situation, a, b = creer_environnement()
        enregistrer_jugement_humain(e1, e7, label())
        result = orchestrer_situation_relationnelle(
            e1, e6, e7, c12, situation, a, b, seuil=0.50
        )
        self.assertEqual(result.statut_p17, "CANDIDAT_A_VERIFIER")
        self.assertEqual(result.decision_candidate_p17, "EQUIVALENT")
        self.assertEqual(e6.consulter(result.proposition_e6_id)["statut"], "proposee")
        # Une proposition E6 ne devient jamais un label actif P17.
        self.assertEqual(len(e1.chercher(type_entree="decision")), 2)

    def test_meme_situation_reutilise_la_proposition_ouverte(self):
        e1, e2, e6, e7, c12, situation, a, b = creer_environnement()
        first = orchestrer_situation_relationnelle(e1, e6, e7, c12, situation, a, b)
        second = orchestrer_situation_relationnelle(e1, e6, e7, c12, situation, a, b)
        self.assertEqual(first.proposition_e6_id, second.proposition_e6_id)
        self.assertTrue(second.deja_proposee)
        self.assertEqual(e6.nb(), 1)

    def test_refus_structurel_p17_ne_cree_pas_de_proposition_e6(self):
        e1, e2, e6, e7, c12, situation, a, b = creer_environnement()
        incompatible = obs(
            "INCOMPATIBLE", "finance", "IMPOSER",
            "le fisc impose un montant", ("administration fiscale",),
            type_agent="organisation", type_patient="montant",
            roles=("agent",),
        )
        result = orchestrer_situation_relationnelle(
            e1, e6, e7, c12, situation, a, incompatible
        )
        self.assertEqual(result.statut_p17, "REFUS")
        self.assertIsNone(result.proposition_e6_id)
        self.assertEqual(e6.nb(), 0)

    def test_composants_e1_non_partages_sont_refuses(self):
        e1, e2, e6, e7, c12, situation, a, b = creer_environnement()
        autre_e1 = MemoireConnaissances()
        autre_e2 = MemoireRelations(autre_e1)
        autre_e6 = RegistreDecisions(autre_e1)
        autre_e7 = MemoireLongue(
            autre_e1, relations=autre_e2, decisions=autre_e6
        )
        autre_c12 = MoteurCognitif(
            autre_e1, autre_e2, decisions=autre_e6,
            memoire_longue=autre_e7,
        )
        with self.assertRaises(ErreurOrchestrationP18):
            orchestrer_situation_relationnelle(
                e1, e6, e7, autre_c12, situation, a, b
            )

    def test_e1_e6_recharges_reconservent_l_arbitrage_et_l_idempotence(self):
        e1, e2, e6, e7, c12, situation, a, b = creer_environnement()
        first = orchestrer_situation_relationnelle(
            e1, e6, e7, c12, situation, a, b
        )
        with tempfile.TemporaryDirectory() as tmp:
            chemin_e1 = Path(tmp) / "e1.json"
            chemin_e6 = Path(tmp) / "e6.json"
            e1.exporter(str(chemin_e1))
            e6.exporter(str(chemin_e6))
            e1r = MemoireConnaissances.charger(str(chemin_e1))
            e2r = MemoireRelations(e1r)
            e6r = RegistreDecisions.charger(str(chemin_e6), e1r)
            e7r = MemoireLongue(e1r, relations=e2r, decisions=e6r)
            c12r = MoteurCognitif(
                e1r, e2r, decisions=e6r, memoire_longue=e7r
            )
            self.assertEqual(e6r.consulter(first.proposition_e6_id)["statut"],
                             "proposee")
            again = orchestrer_situation_relationnelle(
                e1r, e6r, e7r, c12r, situation, a, b
            )
            self.assertTrue(again.deja_proposee)
            self.assertEqual(again.proposition_e6_id, first.proposition_e6_id)


if __name__ == "__main__":
    unittest.main(verbosity=2)
