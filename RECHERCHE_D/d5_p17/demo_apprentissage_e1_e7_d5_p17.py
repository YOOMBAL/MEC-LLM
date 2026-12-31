# -*- coding: utf-8 -*-
"""Démonstrateur reproductible D5-P17 : apprentissage, correction, redémarrage.

Toutes les étiquettes de cet exemple sont synthétiques et déclarées par le
démonstrateur. Il s'agit d'une vérification d'ingénierie, pas d'une évaluation
indépendante ni d'une preuve de compréhension générale.
"""
from __future__ import annotations

import hashlib
import json
import sys
from tempfile import TemporaryDirectory
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for dossier in (
    ROOT / "ESPACE_EXP_E",
    ROOT / "RECHERCHE_D" / "d5_p15",
    ROOT / "RECHERCHE_D" / "d5_p16",
    ROOT / "RECHERCHE_D" / "d5_p17",
):
    sys.path.insert(0, str(dossier))

from memoire_connaissances_e1 import MemoireConnaissances
from memoire_longue_e7 import MemoireLongue
from apprentissage_contrastif_d5_p15 import JugementContrastif, ObservationRelation
from adaptateur_memoire_e1_e7_d5_p17 import (
    charger_depuis_e1_e7,
    enregistrer_jugement_humain,
    proposer_depuis_e1_e7,
)


def observation(identifiant, domaine, predicat, definition, contexte,
                type_agent="instrument", type_patient="grandeur"):
    extrait = "Extrait synthétique de démonstration : " + identifiant
    return ObservationRelation(
        identifiant=identifiant,
        domaine=domaine,
        predicat=predicat,
        definition_fr=definition,
        roles=("agent", "patient"),
        types_par_role=(("agent", type_agent), ("patient", type_patient)),
        polarite="positive",
        contexte=tuple(contexte),
        preuve_id="PREUVE-SYNTHETIQUE-" + identifiant,
        extrait_preuve=extrait,
        localisateur="demo://" + identifiant,
        sha256_extrait=hashlib.sha256(extrait.encode("utf-8")).hexdigest(),
    )


def creer_jugement(identifiant, decision, remplace=None):
    gauche = observation(
        "REL-CAPTEUR", "mesure", "MESURER",
        "le capteur mesure la pression",
        ("instrument de mesure", "grandeur physique"),
    )
    droite = observation(
        "REL-DETECTEUR", "controle", "EVALUER",
        "le détecteur évalue la pression",
        ("instrument de mesure", "grandeur physique"),
        type_agent="detecteur",
    )
    return JugementContrastif(
        identifiant=identifiant,
        gauche=gauche,
        droite=droite,
        decision=decision,
        decideur="DEMO-HUMAIN",
        justification="Étiquette synthétique inscrite pour vérifier le cycle de correction.",
        reference_jugement="DEMO-D5-P17-" + identifiant,
        remplace=remplace,
    )


def executer_demo():
    e1 = MemoireConnaissances()
    e7 = MemoireLongue(e1)

    # 1) L'humain donne un premier label positif.
    enregistrement_initial = enregistrer_jugement_humain(
        e1, e7, creer_jugement("J-DEMO-001", "EQUIVALENT")
    )

    nouvelle_gauche = observation(
        "THERMOMETRE", "thermique", "INDIQUER",
        "thermometre indique temperature",
        ("instrument de mesure", "grandeur physique"),
    )
    nouvelle_droite = observation(
        "APPAREIL", "climat", "RELEVER",
        "appareil releve chaleur",
        ("instrument de mesure", "grandeur physique"),
        type_agent="detecteur",
    )

    avant_correction = proposer_depuis_e1_e7(
        e1, e7, nouvelle_gauche, nouvelle_droite,
        seuil=0.50, marge_minimale=0.12,
    )

    # 2) Le décideur corrige explicitement le label d'origine.
    enregistrement_correction = enregistrer_jugement_humain(
        e1, e7, creer_jugement(
            "J-DEMO-002", "DISTINCT", remplace="J-DEMO-001"
        )
    )

    # 3) On exporte la mémoire native E1, puis on simule un redémarrage.
    with TemporaryDirectory() as dossier:
        chemin = Path(dossier) / "memoire_e1_demo.json"
        empreinte_export = e1.exporter(str(chemin))
        e1_recharge = MemoireConnaissances.charger(str(chemin))
        e7_recharge = MemoireLongue(e1_recharge)

        snapshot = charger_depuis_e1_e7(e1_recharge, e7_recharge)
        apres_redemarrage = proposer_depuis_e1_e7(
            e1_recharge, e7_recharge, nouvelle_gauche, nouvelle_droite,
            seuil=0.50, marge_minimale=0.12,
        )
        ordre_inverse = proposer_depuis_e1_e7(
            e1_recharge, e7_recharge, nouvelle_droite, nouvelle_gauche,
            seuil=0.50, marge_minimale=0.12,
        )

        inconnue_gauche = observation(
            "PLANTE", "botanique", "CROITRE",
            "la plante développe une racine",
            ("sol", "végétal"),
            type_agent="plante", type_patient="organe",
        )
        inconnue_droite = observation(
            "FISC", "fiscalite", "IMPOSER",
            "le fisc applique un impôt",
            ("taxe", "administration"),
            type_agent="organisation", type_patient="montant",
        )
        cas_inconnu = proposer_depuis_e1_e7(
            e1_recharge, e7_recharge, inconnue_gauche, inconnue_droite,
            seuil=0.50, marge_minimale=0.12,
        )

        resultat = {
            "demo": "D5-P17-REPRISE-E1-E7",
            "qualification": "SYNTHETIQUE_INTERNE_NON_INDEPENDANT",
            "e1_id_initial": enregistrement_initial.entree_e1,
            "e1_id_correction": enregistrement_correction.entree_e1,
            "empreinte_export_e1": empreinte_export,
            "empreinte_apprentissage_apres_reprise": snapshot.empreinte_memoire,
            "nombre_entrees_p17_e1": snapshot.nombre_entrees_e1,
            "nombre_jugements_actifs": snapshot.nombre_jugements_utilisables,
            "avant_correction": {
                "statut": avant_correction.resultat.statut,
                "decision": avant_correction.resultat.decision_candidate,
            },
            "apres_correction_et_redemarrage": {
                "statut": apres_redemarrage.resultat.statut,
                "decision": apres_redemarrage.resultat.decision_candidate,
            },
            "ordre_inverse": {
                "statut": ordre_inverse.resultat.statut,
                "decision": ordre_inverse.resultat.decision_candidate,
            },
            "cas_eloigne": {
                "statut": cas_inconnu.resultat.statut,
                "decision": cas_inconnu.resultat.decision_candidate,
            },
        }
        checks = {
            "premier_label_applique": resultat["avant_correction"]["decision"] == "EQUIVALENT",
            "correction_persistante": resultat["apres_correction_et_redemarrage"]["decision"] == "DISTINCT",
            "ordre_invariant": (
                resultat["ordre_inverse"]["decision"]
                == resultat["apres_correction_et_redemarrage"]["decision"]
            ),
            "abstention_cas_eloigne": resultat["cas_eloigne"]["statut"] == "INDETERMINE",
            "original_conserve": e1_recharge.consulter(enregistrement_initial.entree_e1)["statut"] == "validee",
        }
        resultat["controles"] = checks
        resultat["tous_les_controles_reussis"] = all(checks.values())
        return resultat


if __name__ == "__main__":
    rapport = executer_demo()
    print(json.dumps(rapport, ensure_ascii=False, indent=2, sort_keys=True))
    if not rapport["tous_les_controles_reussis"]:
        raise SystemExit(1)
