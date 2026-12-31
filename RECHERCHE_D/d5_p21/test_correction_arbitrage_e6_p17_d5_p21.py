# -*- coding: utf-8 -*-
import hashlib
import json
import sys
import tempfile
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
    ROOT / "RECHERCHE_D" / "d5_p20",
    ROOT / "RECHERCHE_D" / "d5_p21",
):
    sys.path.insert(0, str(dossier))

from memoire_connaissances_e1 import MemoireConnaissances
from relations_typees_e2 import MemoireRelations
from decisions_e6 import RegistreDecisions
from memoire_longue_e7 import MemoireLongue
from integration_cognitive_c12 import MoteurCognitif, ComprehensionSituation
from apprentissage_contrastif_d5_p15 import ObservationRelation
from ancrage_c12_relations_d5_p19 import orchestrer_avec_ancrage_C12
from retour_arbitrage_e6_p17_d5_p20 import importer_arbitrage_humain_e6_vers_p17
from correction_arbitrage_e6_p17_d5_p21 import (
    ErreurCorrectionE6P21, corriger_arbitrage_e6_dans_p17,
)
from adaptateur_memoire_e1_e7_d5_p17 import charger_depuis_e1_e7


def obs(ident, predicat, definition, type_agent="instrument"):
    extrait = "Extrait source " + ident
    return ObservationRelation(
        ident, "domaine-" + ident, predicat, definition,
        ("agent", "patient"),
        (("agent", type_agent), ("patient", "grandeur")),
        "positive", ("mesure", "grandeur physique"), "PREUVE-" + ident,
        extrait, "doc:" + ident,
        hashlib.sha256(extrait.encode("utf-8")).hexdigest(),
    )


def env():
    e1 = MemoireConnaissances()
    e2 = MemoireRelations(e1)
    e6 = RegistreDecisions(e1)
    e7 = MemoireLongue(e1, relations=e2, decisions=e6)
    c12 = MoteurCognitif(e1, e2, decisions=e6, memoire_longue=e7)
    situation = ComprehensionSituation(
        "S-P21",
        "OBJET: pompe\n"
        "FAIT: MESURER(capteur,pression)\n"
        "FAIT: EVALUER(detecteur,pression)\n"
        "QUESTION: CIRCULE(eau,pompe)",
    )
    a = obs("REL-A", "MESURER", "le capteur mesure la pression")
    b = obs("REL-B", "EVALUER", "le détecteur évalue la pression",
            type_agent="detecteur")
    ancrage = {
        "fragment_source": "FAIT: MESURER(capteur,pression)",
        "fragment_cible": "FAIT: EVALUER(detecteur,pression)",
        "justification": "Deux faits source/cible présents dans la situation C12.",
    }
    p19 = orchestrer_avec_ancrage_C12(
        e1, e6, e7, c12, situation, a, b, ancrage
    )
    return e1, e2, e6, e7, c12, situation, a, b, p19


def creer_decision(e6, p19, a, b, dossier, option, source, liens,
                   statut="appliquee"):
    proposal = p19.orchestration_p18.proposition_e6_id
    manifeste = {
        "a": {"id": a.identifiant, "extrait": a.extrait_preuve,
              "sha256": a.sha256_extrait},
        "b": {"id": b.identifiant, "extrait": b.extrait_preuve,
              "sha256": b.sha256_extrait},
        "p19": p19.empreinte_ancrage,
    }
    path = Path(dossier) / ("preuve-" + source.replace("/", "_") + ".json")
    brut = json.dumps(manifeste, ensure_ascii=False, sort_keys=True).encode("utf-8")
    path.write_bytes(brut)
    contexte = (
        "D5-P19-ANCRAGE=" + p19.empreinte_ancrage + "; "
        + "D5-P20-PROOF-HASH=" + a.identifiant + ":" + a.sha256_extrait + "; "
        + "D5-P20-PROOF-HASH=" + b.identifiant + ":" + b.sha256_extrait
    )
    preuves = [
        {"description": a.extrait_preuve, "source": a.localisateur,
         "empreinte": a.sha256_extrait, "confiance": 1.0},
        {"description": b.extrait_preuve, "source": b.localisateur,
         "empreinte": b.sha256_extrait, "confiance": 1.0},
    ]
    return e6.enregistrer_decision(
        description="Arbitrage/correction humaine P21",
        composant="D5-P21",
        type_decision="correctif",
        motif="Le décideur humain confirme ou corrige explicitement le label.",
        empreintes_fichiers={
            str(path): hashlib.sha256(brut).hexdigest()
        } if statut == "appliquee" else {},
        source=source,
        confiance=0.95,
        statut=statut,
        contexte=contexte,
        probleme="Correction supervisée E6 vers P17.",
        options=["EQUIVALENT", "DISTINCT", "ABSTENTION"],
        option_retenue=option,
        preuves=preuves,
        liens=list(liens),
        cycle="D5-P21-TEST",
    )


def preparer_label_initial(e1, e6, e7, p19, a, b, dossier):
    proposal = p19.orchestration_p18.proposition_e6_id
    did = creer_decision(
        e6, p19, a, b, dossier, "EQUIVALENT", "relecteur-initial",
        [proposal],
    )
    ingere = importer_arbitrage_humain_e6_vers_p17(
        e1, e6, e7, did, proposal, p19, a, b
    )
    return did, ingere.jugement_p17_id


class TestsD5P21(unittest.TestCase):
    def test_distinct_remplace_equivalent_sans_effacer_historique(self):
        e1, e2, e6, e7, c12, s, a, b, p19 = env()
        with tempfile.TemporaryDirectory() as tmp:
            did_initial, jid_initial = preparer_label_initial(
                e1, e6, e7, p19, a, b, tmp
            )
            proposal = p19.orchestration_p18.proposition_e6_id
            did_correction = creer_decision(
                e6, p19, a, b, tmp, "DISTINCT", "relecteur-correctif",
                [proposal, did_initial],
            )
            result = corriger_arbitrage_e6_dans_p17(
                e1, e6, e7, did_correction, did_initial, proposal,
                p19, a, b,
            )
        self.assertEqual(result.statut, "CORRIGEE")
        self.assertEqual(result.jugement_p17_precedent_id, jid_initial)
        self.assertEqual(result.jugement_p17_nouveau_id, "J-E6-" + did_correction)
        snapshot = charger_depuis_e1_e7(e1, e7)
        self.assertEqual(len(snapshot.memoire.jugements), 1)
        self.assertEqual(snapshot.memoire.jugements[0].identifiant,
                         "J-E6-" + did_correction)
        self.assertEqual(snapshot.memoire.jugements[0].decision, "DISTINCT")
        original = e1.chercher(type_entree="decision")
        old = next(x for x in original
                   if (x.get("contenu") or {}).get("schema", "").endswith("JUGEMENT_CONTRASTIF/1")
                   and (x["contenu"]["jugement"]["identifiant"] == jid_initial))
        self.assertEqual(old["contenu"]["jugement"]["decision"], "EQUIVALENT")

    def test_abstention_refute_l_ancien_label_sans_creer_un_nouveau(self):
        e1, e2, e6, e7, c12, s, a, b, p19 = env()
        with tempfile.TemporaryDirectory() as tmp:
            did_initial, jid_initial = preparer_label_initial(
                e1, e6, e7, p19, a, b, tmp
            )
            proposal = p19.orchestration_p18.proposition_e6_id
            did_abstention = creer_decision(
                e6, p19, a, b, tmp, "ABSTENTION", "relecteur-abstention",
                [proposal, did_initial],
            )
            result = corriger_arbitrage_e6_dans_p17(
                e1, e6, e7, did_abstention, did_initial, proposal,
                p19, a, b,
            )
        self.assertEqual(result.statut, "ANCIEN_LABEL_REFUTE")
        entree = e1.consulter(result.entree_e1_p17)
        self.assertEqual(entree["statut"], "refutee")
        self.assertEqual(charger_depuis_e1_e7(e1, e7).nombre_jugements_utilisables, 0)
        self.assertIsNone(result.jugement_p17_nouveau_id)

    def test_correction_repetee_est_idempotente(self):
        e1, e2, e6, e7, c12, s, a, b, p19 = env()
        with tempfile.TemporaryDirectory() as tmp:
            did_initial, jid_initial = preparer_label_initial(
                e1, e6, e7, p19, a, b, tmp
            )
            proposal = p19.orchestration_p18.proposition_e6_id
            did_correction = creer_decision(
                e6, p19, a, b, tmp, "DISTINCT", "relecteur-correctif",
                [proposal, did_initial],
            )
            first = corriger_arbitrage_e6_dans_p17(
                e1, e6, e7, did_correction, did_initial, proposal, p19, a, b
            )
            count = e1.nb()
            second = corriger_arbitrage_e6_dans_p17(
                e1, e6, e7, did_correction, did_initial, proposal, p19, a, b
            )
        self.assertEqual(first.statut, "CORRIGEE")
        self.assertEqual(second.statut, "DEJA_CORRIGEE")
        self.assertEqual(e1.nb(), count)

    def test_lien_vers_ancienne_decision_obligatoire(self):
        e1, e2, e6, e7, c12, s, a, b, p19 = env()
        with tempfile.TemporaryDirectory() as tmp:
            did_initial, jid_initial = preparer_label_initial(
                e1, e6, e7, p19, a, b, tmp
            )
            proposal = p19.orchestration_p18.proposition_e6_id
            did_correction = creer_decision(
                e6, p19, a, b, tmp, "DISTINCT", "relecteur-correctif",
                [proposal],
            )
            with self.assertRaises(ErreurCorrectionE6P21):
                corriger_arbitrage_e6_dans_p17(
                    e1, e6, e7, did_correction, did_initial, proposal, p19, a, b
                )

    def test_correction_sur_une_autre_paire_refusee(self):
        e1, e2, e6, e7, c12, s, a, b, p19 = env()
        with tempfile.TemporaryDirectory() as tmp:
            did_initial, jid_initial = preparer_label_initial(
                e1, e6, e7, p19, a, b, tmp
            )
            proposal = p19.orchestration_p18.proposition_e6_id
            did_correction = creer_decision(
                e6, p19, a, b, tmp, "DISTINCT", "relecteur-correctif",
                [proposal, did_initial],
            )
            autre = obs("AUTRE", "CALCULER", "le moteur calcule une énergie",
                        type_agent="moteur")
            with self.assertRaises(ErreurCorrectionE6P21):
                corriger_arbitrage_e6_dans_p17(
                    e1, e6, e7, did_correction, did_initial, proposal,
                    p19, a, autre
                )

    def test_meme_identifiant_mais_definition_modifiee_refusee(self):
        e1, e2, e6, e7, c12, s, a, b, p19 = env()
        with tempfile.TemporaryDirectory() as tmp:
            did_initial, jid_initial = preparer_label_initial(
                e1, e6, e7, p19, a, b, tmp
            )
            proposal = p19.orchestration_p18.proposition_e6_id
            did_correction = creer_decision(
                e6, p19, a, b, tmp, "DISTINCT", "relecteur-correctif",
                [proposal, did_initial],
            )
            observation_modifiee = replace(
                a, definition_fr="le capteur vérifie une autre grandeur"
            )
            with self.assertRaises(ErreurCorrectionE6P21):
                corriger_arbitrage_e6_dans_p17(
                    e1, e6, e7, did_correction, did_initial, proposal,
                    p19, observation_modifiee, b
                )
        # Aucun nouveau label ni altération du jugement original.
        self.assertEqual(charger_depuis_e1_e7(e1, e7).nombre_jugements_utilisables, 1)

    def test_ancien_label_introuvable_refuse(self):
        e1, e2, e6, e7, c12, s, a, b, p19 = env()
        with tempfile.TemporaryDirectory() as tmp:
            proposal = p19.orchestration_p18.proposition_e6_id
            did_initial = creer_decision(
                e6, p19, a, b, tmp, "EQUIVALENT", "relecteur-initial",
                [proposal],
            )
            did_correction = creer_decision(
                e6, p19, a, b, tmp, "DISTINCT", "relecteur-correctif",
                [proposal, did_initial],
            )
            with self.assertRaises(ErreurCorrectionE6P21):
                corriger_arbitrage_e6_dans_p17(
                    e1, e6, e7, did_correction, did_initial, proposal, p19, a, b
                )

    def test_abstention_repetee_ne_refute_pas_deux_fois(self):
        e1, e2, e6, e7, c12, s, a, b, p19 = env()
        with tempfile.TemporaryDirectory() as tmp:
            did_initial, jid_initial = preparer_label_initial(
                e1, e6, e7, p19, a, b, tmp
            )
            proposal = p19.orchestration_p18.proposition_e6_id
            did_abstention = creer_decision(
                e6, p19, a, b, tmp, "ABSTENTION", "relecteur-abstention",
                [proposal, did_initial],
            )
            first = corriger_arbitrage_e6_dans_p17(
                e1, e6, e7, did_abstention, did_initial, proposal, p19, a, b
            )
            count = e1.nb()
            second = corriger_arbitrage_e6_dans_p17(
                e1, e6, e7, did_abstention, did_initial, proposal, p19, a, b
            )
        self.assertEqual(first.statut, "ANCIEN_LABEL_REFUTE")
        self.assertEqual(second.statut, "DEJA_REFUTEE")
        self.assertEqual(e1.nb(), count)


if __name__ == "__main__":
    unittest.main(verbosity=2)
