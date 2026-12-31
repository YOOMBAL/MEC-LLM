# -*- coding: utf-8 -*-
import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for dossier in (
    ROOT / "ESPACE_EXP_E",
    ROOT / "RECHERCHE_D" / "d5_p15",
    ROOT / "RECHERCHE_D" / "d5_p16",
):
    sys.path.insert(0, str(dossier))

from memoire_connaissances_e1 import MemoireConnaissances
from memoire_longue_e7 import MemoireLongue
from apprentissage_contrastif_d5_p15 import JugementContrastif, ObservationRelation
from memoire_persistante_d5_p16 import PaireCandidate
from adaptateur_memoire_e1_e7_d5_p17 import (
    ErreurAdaptateurP17, charger_depuis_e1_e7, enregistrer_jugement_humain,
    proposer_depuis_e1_e7, selectionner_questions_depuis_e1_e7,
)


def observation(identifiant, domaine, predicat, definition, contexte):
    extrait = "Extrait de preuve pour " + identifiant
    return ObservationRelation(
        identifiant, domaine, predicat, definition,
        ("agent", "patient"),
        (("agent", "instrument"), ("patient", "grandeur")),
        "positive", tuple(contexte), "PREUVE-" + identifiant, extrait,
        "document:" + identifiant,
        hashlib.sha256(extrait.encode("utf-8")).hexdigest(),
    )


def jugement(identifiant="J-001", decision="EQUIVALENT", remplace=None):
    gauche = observation("REL-CAPTEUR", "mesure", "MESURER",
        "le capteur mesure la pression",
        ("instrument de mesure", "grandeur physique"))
    droite = observation("REL-DETECTEUR", "controle", "EVALUER",
        "le détecteur évalue la pression",
        ("instrument de mesure", "grandeur physique"))
    return JugementContrastif(
        identifiant, gauche, droite, decision, "evaluateur-humain-01",
        "Jugement humain motivé.", "registre-externe-0001", remplace,
    )


class TestsD5P17(unittest.TestCase):
    def memoires(self):
        e1 = MemoireConnaissances()
        return e1, MemoireLongue(e1)

    def test_enregistrement_e1_et_recherche_e7(self):
        e1, e7 = self.memoires()
        resultat = enregistrer_jugement_humain(e1, e7, jugement())
        self.assertEqual(resultat.entree_e1, "E-0001")
        self.assertTrue(resultat.visible_dans_e7)
        self.assertEqual(e1.nb(), 1)
        self.assertEqual(
            [x["identifiant"] for x in e7.recuperer(identifiant="E-0001")],
            ["E-0001"],
        )

    def test_mismatch_e1_e7_refuse(self):
        e1, _ = self.memoires()
        _, autre_e7 = self.memoires()
        with self.assertRaises(ErreurAdaptateurP17):
            charger_depuis_e1_e7(e1, autre_e7)
        with self.assertRaises(ErreurAdaptateurP17):
            enregistrer_jugement_humain(e1, autre_e7, jugement())
        self.assertEqual(e1.nb(), 0)

    def test_export_rechargement_reconstruit_la_memoire(self):
        e1, e7 = self.memoires()
        enregistrer_jugement_humain(e1, e7, jugement())
        with tempfile.TemporaryDirectory() as tmp:
            chemin = Path(tmp) / "memoire_e1.json"
            self.assertEqual(len(e1.exporter(str(chemin))), 64)
            e1_recharge = MemoireConnaissances.charger(str(chemin))
            e7_recharge = MemoireLongue(e1_recharge)
            snapshot = charger_depuis_e1_e7(e1_recharge, e7_recharge)
            self.assertEqual(len(snapshot.memoire.jugements), 1)
            self.assertEqual(snapshot.references[0].entree_e1, "E-0001")

    def test_correction_append_only(self):
        e1, e7 = self.memoires()
        enregistrer_jugement_humain(e1, e7, jugement("J-001", "EQUIVALENT"))
        resultat = enregistrer_jugement_humain(
            e1, e7, jugement("J-002", "DISTINCT", "J-001")
        )
        snapshot = charger_depuis_e1_e7(e1, e7)
        self.assertEqual(e1.nb(), 2)
        self.assertEqual([j.identifiant for j in snapshot.memoire.jugements], ["J-002"])
        self.assertEqual(e1.chercher(type_entree="decision")[0]["contenu"]
                         ["jugement"]["identifiant"], "J-001")
        self.assertEqual(resultat.nombre_jugements_actifs, 1)

    def test_correction_autre_paire_refusee_sans_ecriture(self):
        e1, e7 = self.memoires()
        enregistrer_jugement_humain(e1, e7, jugement())
        base = jugement("J-002", "DISTINCT", "J-001")
        autre = observation("REL-AUTRE", "finance", "EVALUER",
            "la banque évalue une dette", ("analyse crédit", "risque financier"))
        mauvais = JugementContrastif(
            base.identifiant, base.gauche, autre, base.decision,
            base.decideur, base.justification, base.reference_jugement, base.remplace,
        )
        with self.assertRaises(ErreurAdaptateurP17):
            enregistrer_jugement_humain(e1, e7, mauvais)
        self.assertEqual(e1.nb(), 1)

    def test_correction_sans_original_refusee(self):
        e1, e7 = self.memoires()
        with self.assertRaises(ErreurAdaptateurP17):
            enregistrer_jugement_humain(
                e1, e7, jugement("J-002", "DISTINCT", "J-ABSENT")
            )
        self.assertEqual(e1.nb(), 0)

    def test_hypothese_e1_non_utilisee(self):
        e1, e7 = self.memoires()
        enregistrer_jugement_humain(e1, e7, jugement(), statut_e1="hypothese")
        snapshot = charger_depuis_e1_e7(e1, e7)
        self.assertEqual(snapshot.nombre_entrees_e1, 1)
        self.assertEqual(snapshot.nombre_jugements_utilisables, 0)

    def test_refutation_conservee_mais_exclue_de_p15(self):
        e1, e7 = self.memoires()
        resultat = enregistrer_jugement_humain(e1, e7, jugement())
        e1.refuter(resultat.entree_e1, "étiquette contestée", "auditeur-02")
        snapshot = charger_depuis_e1_e7(e1, e7)
        self.assertEqual(snapshot.nombre_jugements_utilisables, 0)
        self.assertEqual(e1.consulter(resultat.entree_e1)["statut"], "refutee")
        self.assertEqual(len(e7.recuperer(identifiant=resultat.entree_e1)), 1)

    def test_ordre_inverse_normalise_et_doublon_refuse(self):
        e1, e7 = self.memoires()
        original = jugement()
        enregistrer_jugement_humain(e1, e7, original)
        inverse = JugementContrastif(
            "J-002", original.droite, original.gauche, "EQUIVALENT",
            original.decideur, original.justification, original.reference_jugement,
        )
        with self.assertRaises(ErreurAdaptateurP17):
            enregistrer_jugement_humain(e1, e7, inverse)
        self.assertEqual(e1.nb(), 1)

    def test_prediction_retourne_la_reference_e1_utilisee(self):
        e1, e7 = self.memoires()
        ajout = enregistrer_jugement_humain(e1, e7, jugement())
        gauche = observation("THERMOMETRE", "thermique", "INDIQUER",
            "thermometre indique temperature",
            ("instrument de mesure", "grandeur physique"))
        droite = observation("APPAREIL", "climat", "RELEVER",
            "appareil releve chaleur",
            ("instrument de mesure", "grandeur physique"))
        evaluation = proposer_depuis_e1_e7(e1, e7, gauche, droite, seuil=0.50)
        self.assertEqual(evaluation.references_e1, (ajout.entree_e1,))
        self.assertEqual(evaluation.resultat.statut, "CANDIDAT_A_VERIFIER")
        self.assertEqual(evaluation.resultat.decision_candidate, "EQUIVALENT")
        inverse = proposer_depuis_e1_e7(e1, e7, droite, gauche, seuil=0.50)
        self.assertEqual(inverse.resultat.statut, evaluation.resultat.statut)
        self.assertEqual(inverse.resultat.decision_candidate,
                         evaluation.resultat.decision_candidate)
        self.assertEqual(inverse.resultat.score_equivalent,
                         evaluation.resultat.score_equivalent)

    def test_selection_active_priorise_un_cas_proche_et_inedit(self):
        e1, e7 = self.memoires()
        enregistrer_jugement_humain(e1, e7, jugement())
        x = observation("X", "nouveau", "A", "le capteur mesure la pression",
            ("instrument de mesure", "grandeur physique"))
        y = observation("Y", "nouveau", "B", "le détecteur évalue la pression",
            ("instrument de mesure", "grandeur physique"))
        questions = selectionner_questions_depuis_e1_e7(
            e1, e7, (PaireCandidate("Q-001", x, y),)
        )
        self.assertEqual(len(questions), 1)
        self.assertEqual(questions[0].identifiant, "Q-001")
        self.assertEqual(e1.nb(), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
