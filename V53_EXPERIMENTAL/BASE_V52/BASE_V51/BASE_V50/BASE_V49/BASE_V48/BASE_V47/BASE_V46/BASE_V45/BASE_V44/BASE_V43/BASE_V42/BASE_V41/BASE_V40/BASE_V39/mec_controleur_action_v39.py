"""
mec_controleur_action_v39.py — MEC-LLM V39 : Contrôleur d'action et simulation
===============================================================================
Toutes les actions restent strictement simulées / contrôlées.
Une action simulée n'est JAMAIS présentée comme réellement exécutée.
"""
from __future__ import annotations

from typing import Any

ACTIONS_DESTRUCTIVES = frozenset({"supprimer_historique", "ecraser_base", "rm_rf"})


def controler_et_simuler(
    action: str,
    preconditions_ok: bool,
    autorisation: bool = True,
    environnement: dict[str, Any] | None = None,
) -> dict[str, Any]:
    if action in ACTIONS_DESTRUCTIVES:
        return {"action": action, "statut": "REFUSEE", "raison": "action_destructive_interdite", "reellement_executee": False}
    if not autorisation:
        return {"action": action, "statut": "REFUSEE", "raison": "non_autorisee", "reellement_executee": False}
    if not preconditions_ok:
        return {"action": action, "statut": "IMPOSSIBLE", "raison": "preconditions_non_satisfaites", "reellement_executee": False}
    effet = environnement.get(action, "effet_simule_ok") if environnement else "effet_simule_ok"
    return {
        "action": action,
        "statut": "SIMULEE",
        "resultat_observe": effet,
        "reellement_executee": False,
    }
