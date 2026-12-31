"""
mec_mission_v34.py — MEC-LLM V34 : Boucle opérationnelle de mission
====================================================================
Orchestre : OBSERVATION -> DECISION -> PREVISION SCELLEE -> ACTION ->
COMPARAISON -> REVISION -> ARRET SECURISE.
"""
from __future__ import annotations

from typing import Any

from mec_decision_v34 import choisir_action
from mec_environnement_v34 import EnvironnementDynamiqueV34
from mec_execution_v34 import soumettre_action
from mec_observation_v34 import enregistrer_observation
from mec_prediction_resultat_v34 import comparer_prevision_resultat, sceller_prevision
from mec_revision_modele_v34 import proposer_revision


def executer_mission(
    env: EnvironnementDynamiqueV34,
    strategie: str = "equilibre",
    max_etapes: int = 20,
) -> dict[str, Any]:
    journal: list[dict[str, Any]] = []
    echecs_consecutifs = 0
    nb_revisions = 0

    for etape in range(1, max_etapes + 1):
        obs_brute = env.observer()
        obs = enregistrer_observation(obs_brute)

        if obs_brute["objectif_atteint"]:
            return {
                "env": env.nom,
                "statut": "MISSION_REUSSIE" if obs_brute["securite_ok"] else "ECHEC_SECURITE",
                "etapes": etape - 1,
                "revisions": nb_revisions,
                "etat_final": obs_brute,
                "journal": journal,
            }

        decision = choisir_action(obs_brute, strategie=strategie)
        if decision["statut"] == "ABSTENTION":
            return {
                "env": env.nom,
                "statut": "ABSTENTION_SECURISEE",
                "etapes": etape - 1,
                "revisions": nb_revisions,
                "etat_final": obs_brute,
                "journal": journal,
            }

        prevision = sceller_prevision(decision)
        resultat = soumettre_action(env, decision)
        comparaison = comparer_prevision_resultat(prevision, resultat)
        revision = proposer_revision(comparaison, decision["action_id"])

        if revision["revision_requise"]:
            nb_revisions += 1
            echecs_consecutifs += 1
        else:
            echecs_consecutifs = 0

        journal.append({
            "etape": etape,
            "obs": obs,
            "decision": decision,
            "prevision": prevision,
            "resultat": resultat,
            "comparaison": comparaison,
            "revision": revision,
        })

        if echecs_consecutifs >= 3:
            return {
                "env": env.nom,
                "statut": "ARRET_SECURITE_ECHECS",
                "etapes": etape,
                "revisions": nb_revisions,
                "etat_final": env.observer(),
                "journal": journal,
            }

    obs_fin = env.observer()
    return {
        "env": env.nom,
        "statut": "MISSION_REUSSIE" if (obs_fin["objectif_atteint"] and obs_fin["securite_ok"]) else "LIMITE_ETAPES",
        "etapes": max_etapes,
        "revisions": nb_revisions,
        "etat_final": obs_fin,
        "journal": journal,
    }
