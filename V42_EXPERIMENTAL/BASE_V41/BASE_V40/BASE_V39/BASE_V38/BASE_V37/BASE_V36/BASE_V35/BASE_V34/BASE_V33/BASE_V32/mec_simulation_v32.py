"""
mec_simulation_v32.py — MEC-LLM V32 : Simulation isolée de scénarios
=====================================================================
Exécute une séquence d'actions sur une COPIE du modèle interne.
Ne modifie JAMAIS le modèle réel.
"""
from __future__ import annotations

from typing import Any

from mec_modele_monde_v32 import ModeleMondeV32


def simuler_scenario(
    modele_reel: ModeleMondeV32,
    actions: list[dict[str, Any]],
) -> dict[str, Any]:
    copie = modele_reel.copier()
    trace: list[str] = []
    for act in actions:
        eid = act["entite"]
        if eid not in copie.entites:
            return {
                "statut": "SCENARIO_IMPOSSIBLE",
                "raison": f"entite absente: {eid}",
                "trace": trace,
                "etat_simule": copie.etat_snapshot(),
            }
        if act.get("verrouille") is True or copie.entites[eid]["proprietes"].get("verrouille") is True:
            return {
                "statut": "SCENARIO_IMPOSSIBLE",
                "raison": f"entite verrouillee: {eid}",
                "trace": trace,
                "etat_simule": copie.etat_snapshot(),
            }
        copie.entites[eid]["proprietes"][act["cle"]] = act["valeur"]
        copie.instant += 1
        trace.append(f"t={copie.instant}: {eid}.{act['cle']}={act['valeur']}")
    return {
        "statut": "SIMULE",
        "trace": trace,
        "etat_simule": copie.etat_snapshot(),
    }
