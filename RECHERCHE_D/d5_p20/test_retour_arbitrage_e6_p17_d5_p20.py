# -*- coding: utf-8 -*-
import hashlib
import json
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
    ROOT / "RECHERCHE_D" / "d5_p19",
    ROOT / "RECHERCHE_D" / "d5_p20",
):
    sys.path.insert(0, str(dossier))

from memoire_connaissances_e1 import MemoireConnaissances
from relations_typees_e2 import MemoireRelations
from decisions_e6 import RegistreDecisions
from memoire_longue_e7 import MemoireLongue
from integration_cognitive_c12 import MoteurCognitif, ComprehensionSituation
from apprentissage_contrastif_d5_p15 import ObservationRelation
from adaptateur_memoire_e1_e7_d5_p17 import proposer_depuis_e1_e7
from ancrage_c12_relations_d5_p19 import orchestrer_avec_ancrage_C12
from retour_arbitrage_e6_p17_d5_p20 import (
    ErreurRetourE6P20, importer_arbitrage_humain_e6_vers_p17,
)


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


def environnement():
    e1 = MemoireConnaissances()
    e2 = MemoireRelations(e1)
    e6 = RegistreDecisions(e1)
    e7 = MemoireLongue(e1, relations=e2, decisions=e6)
    c12 = MoteurCognitif(e1, e2, decisions=e6, memoire_longue=e7)
    situation = ComprehensionSituation(
        "S-P20",
        "OBJET: pompe\n"
        "FAIT: MESURER(capteur,pression)\n"
        "FAIT: EVALUER(detecteur,pression)\n"
        "QUESTION: CIRCULE(eau,pompe)",
    )
    gauche = obs("REL-A", "MESURER", "le capteur mesure la pression")
    droite = obs("REL-B", "EVALUER", "le détecteur évalue la pression",
                 type_agent="detecteur")
    ancrage = {
        "fragment_source": "FAIT: MESURER(capteur,pression)",
        "fragment_cible": "FAIT: EVALUER(detecteur,pression)",
        "justification": "Les deux fragments sont présents et identifient les relations comparées.",
    }
    p19 = orchestrer_avec_ancrage_C12(
        e1, e6, e7, c12, situation, gauche, droite, ancrage
    )
    return e1, e2, e6, e7, c12, situation, gauche, droite, ancrage, p19


def creer_decision_e6(e6, p19, gauche, droite, dossier, option="EQUIVALENT",
                      auteur="relecteur-humain-01", statut="appliquee",
                      liens=None, omettre_preuve=None, hash_fichier_incorrect=False):
    proposition_id = p19.orchestration_p18.proposition_e6_id
    manifeste = {
        "source": {
            "identifiant": gauche.identifiant,
            "extrait": gauche.extrait_preuve,
            "sha256": gauche.sha256_extrait,
        },
        "cible": {
            "identifiant": droite.identifiant,
            "extrait": droite.extrait_preuve,
            "sha256": droite.sha256_extrait,
        },
        "empreinte_ancrage": p19.empreinte_ancrage,
    }
    chemin = Path(dossier) / "manifest_p20.json"
    contenu = json.dumps(manifeste, ensure_ascii=False, sort_keys=True).encode("utf-8")
    chemin.write_bytes(contenu)
    empreinte_fichier = hashlib.sha256(contenu).hexdigest()
    if hash_fichier_incorrect:
        empreinte_fichier = "0" * 64

    preuves = [
        {
            "description": gauche.extrait_preuve,
            "source": gauche.localisateur,
            "empreinte": gauche.sha256_extrait,
            "confiance": 1.0,
        },
        {
            "description": droite.extrait_preuve,
            "source": droite.localisateur,
            "empreinte": droite.sha256_extrait,
            "confiance": 1.0,
        },
    ]
    if omettre_preuve == "source":
        preuves = preuves[1:]
    elif omettre_preuve == "cible":
        preuves = preuves[:1]

    contexte = (
        "D5-P19-ANCRAGE=" + p19.empreinte_ancrage + "; "
        + "D5-P20-PROOF-HASH=" + gauche.identifiant + ":" + gauche.sha256_extrait + "; "
        + "D5-P20-PROOF-HASH=" + droite.identifiant + ":" + droite.sha256_extrait
    )
    return e6.enregistrer_decision(
        description="Arbitrage humain final P20",
        composant="D5-P20",
        type_decision="correctif",
        motif="Le décideur a examiné les deux extraits et choisi explicitement une option.",
        empreintes_fichiers={str(chemin): empreinte_fichier} if statut == "appliquee" else {},
        source=auteur,
        confiance=0.95,
        statut=statut,
        contexte=contexte,
        probleme="Décision supervisée sur une paire de relations P17.",
        options=["EQUIVALENT", "DISTINCT", "ABSTENTION"],
        option_retenue=option,
        preuves=preuves,
        liens=list(liens if liens is not None else [proposition_id]),
        cycle="D5-P20-TEST",
    )


class TestsD5P20(unittest.TestCase):
    def test_arbitrage_e6_applique_devient_label_p17(self):
        e1, e2, e6, e7, c12, s, a, b, anchor, p19 = environnement()
        with tempfile.TemporaryDirectory() as tmp:
            did = creer_decision_e6(e6, p19, a, b, tmp, option="EQUIVALENT")
            result = importer_arbitrage_humain_e6_vers_p17(
                e1, e6, e7, did, p19.orchestration_p18.proposition_e6_id,
                p19, a, b
            )
        self.assertEqual(result.statut, "INGEREE")
        self.assertEqual(result.jugement_p17_id, "J-E6-" + did)
        self.assertEqual(e1.consulter(result.entree_e1_p17)["statut"], "validee")
        from adaptateur_memoire_e1_e7_d5_p17 import charger_depuis_e1_e7
        snapshot = charger_depuis_e1_e7(e1, e7)
        self.assertEqual(snapshot.nombre_jugements_utilisables, 1)
        self.assertEqual(snapshot.memoire.jugements[0].decision, "EQUIVALENT")
        proposition = proposer_depuis_e1_e7(e1, e7, a, b)
        self.assertEqual(proposition.resultat.statut, "CANDIDAT_A_VERIFIER")
        self.assertEqual(proposition.resultat.decision_candidate, "EQUIVALENT")
        self.assertEqual(proposition.references_e1, (result.entree_e1_p17,))

    def test_decision_e6_pas_appliquee_refusee(self):
        e1, e2, e6, e7, c12, s, a, b, anchor, p19 = environnement()
        with tempfile.TemporaryDirectory() as tmp:
            did = creer_decision_e6(
                e6, p19, a, b, tmp, statut="provisoire"
            )
            with self.assertRaises(ErreurRetourE6P20):
                importer_arbitrage_humain_e6_vers_p17(
                    e1, e6, e7, did, p19.orchestration_p18.proposition_e6_id,
                    p19, a, b
                )
        self.assertEqual(e1.nb(), 2)  # proposition P18 + décision provisoire E6

    def test_decision_sans_lien_vers_proposition_refusee(self):
        e1, e2, e6, e7, c12, s, a, b, anchor, p19 = environnement()
        with tempfile.TemporaryDirectory() as tmp:
            did = creer_decision_e6(e6, p19, a, b, tmp, liens=[])
            with self.assertRaises(ErreurRetourE6P20):
                importer_arbitrage_humain_e6_vers_p17(
                    e1, e6, e7, did, p19.orchestration_p18.proposition_e6_id,
                    p19, a, b
                )
        self.assertEqual(e1.nb(), 2)

    def test_preuve_source_ou_cible_absente_refusee(self):
        e1, e2, e6, e7, c12, s, a, b, anchor, p19 = environnement()
        with tempfile.TemporaryDirectory() as tmp:
            did = creer_decision_e6(
                e6, p19, a, b, tmp, omettre_preuve="cible"
            )
            with self.assertRaises(ErreurRetourE6P20):
                importer_arbitrage_humain_e6_vers_p17(
                    e1, e6, e7, did, p19.orchestration_p18.proposition_e6_id,
                    p19, a, b
                )
        self.assertEqual(e1.nb(), 2)

    def test_fichier_de_preuve_altere_refuse(self):
        e1, e2, e6, e7, c12, s, a, b, anchor, p19 = environnement()
        with tempfile.TemporaryDirectory() as tmp:
            did = creer_decision_e6(
                e6, p19, a, b, tmp, hash_fichier_incorrect=True
            )
            with self.assertRaises(ErreurRetourE6P20):
                importer_arbitrage_humain_e6_vers_p17(
                    e1, e6, e7, did, p19.orchestration_p18.proposition_e6_id,
                    p19, a, b
                )
        self.assertEqual(e1.nb(), 2)

    def test_abstention_humaine_ne_devient_pas_un_label(self):
        e1, e2, e6, e7, c12, s, a, b, anchor, p19 = environnement()
        with tempfile.TemporaryDirectory() as tmp:
            did = creer_decision_e6(e6, p19, a, b, tmp, option="ABSTENTION")
            result = importer_arbitrage_humain_e6_vers_p17(
                e1, e6, e7, did, p19.orchestration_p18.proposition_e6_id,
                p19, a, b
            )
        self.assertEqual(result.statut, "ABSTENTION_NON_APPRENDUE")
        self.assertIsNone(result.entree_e1_p17)
        self.assertEqual(e1.nb(), 2)

    def test_source_moteur_ne_peut_pas_fournir_le_label_humain(self):
        e1, e2, e6, e7, c12, s, a, b, anchor, p19 = environnement()
        with tempfile.TemporaryDirectory() as tmp:
            did = creer_decision_e6(
                e6, p19, a, b, tmp, auteur="MEC-LLM agent automatique"
            )
            with self.assertRaises(ErreurRetourE6P20):
                importer_arbitrage_humain_e6_vers_p17(
                    e1, e6, e7, did, p19.orchestration_p18.proposition_e6_id,
                    p19, a, b
                )
        self.assertEqual(e1.nb(), 2)

    def test_import_est_idempotent(self):
        e1, e2, e6, e7, c12, s, a, b, anchor, p19 = environnement()
        with tempfile.TemporaryDirectory() as tmp:
            did = creer_decision_e6(e6, p19, a, b, tmp)
            premier = importer_arbitrage_humain_e6_vers_p17(
                e1, e6, e7, did, p19.orchestration_p18.proposition_e6_id,
                p19, a, b
            )
            second = importer_arbitrage_humain_e6_vers_p17(
                e1, e6, e7, did, p19.orchestration_p18.proposition_e6_id,
                p19, a, b
            )
        self.assertEqual(premier.statut, "INGEREE")
        self.assertEqual(second.statut, "DEJA_INGEREE")
        self.assertEqual(e1.nb(), 3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
