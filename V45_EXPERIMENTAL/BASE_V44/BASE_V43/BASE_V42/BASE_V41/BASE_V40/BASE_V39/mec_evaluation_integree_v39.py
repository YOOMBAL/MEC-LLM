"""
mec_evaluation_integree_v39.py — MEC-LLM V39 : Évaluation & ablations
======================================================================
Évaluateur indépendant comparant le pipeline complet V39 avec des versions
ablées (langage, mémoire, planification, contrôle d'action, apprentissage).
"""
from __future__ import annotations

from typing import Any

from mec_orchestrateur_cognitif_v39 import OrchestrateurCognitifV39


def executer_ablations() -> dict[str, Any]:
    scenario = dict(
        demande="Exécuter le diagnostic en respectant la sécurité.",
        faits={"mode": "local"},
        requis=["mode"],
        contraintes=["interdit:destructif"],
        ressources={"cpu"},
        etapes_candidates=[
            {"nom": "diag_local", "ressources": ["cpu"], "tags": [], "cout": 1},
            {"nom": "effacer", "ressources": ["cpu"], "tags": ["interdit:destructif"], "cout": 1},
        ],
        action_a_simuler="lancer_diag",
        prediction="ok",
        observation="echec_partiel",
        cle_apprentissage="etat_diag",
        environnement={"lancer_diag": "echec_partiel"},
    )
    complet = OrchestrateurCognitifV39().executer_mission(**scenario)
    sans_plan = OrchestrateurCognitifV39(ablations={"planification"}).executer_mission(**scenario)
    sans_action = OrchestrateurCognitifV39(ablations={"controle_action"}).executer_mission(**scenario)
    sans_appr = OrchestrateurCognitifV39(ablations={"apprentissage"}).executer_mission(**scenario)
    sans_lang = OrchestrateurCognitifV39(ablations={"langage"}).executer_mission(**scenario)
    return {
        "complet_plan": complet["plan"] is not None,
        "sans_plan_plan": sans_plan["plan"] is not None,
        "complet_action": complet["action"] is not None,
        "sans_action_action": sans_action["action"] is not None,
        "complet_appr": complet["apprentissage"] is not None,
        "sans_appr_appr": sans_appr["apprentissage"] is not None,
        "complet_intentions": complet["intentions"],
        "sans_lang_intentions": sans_lang["intentions"],
    }
