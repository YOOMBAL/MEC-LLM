# -*- coding: utf-8 -*-
"""D5-P108 — orchestrateur explicite du cycle expérimental MEC-LLM.

P108 coordonne P105 (diagnostic), P106 (priorisation) et P107 (intégration).
Il prépare et réévalue : il ne collecte aucune source, n'exécute aucun
protocole externe et ne fabrique aucune observation.
"""
from __future__ import annotations

from copy import deepcopy
from pathlib import Path
import sys

_BASE = Path(__file__).resolve().parent.parent
for _nom in ("d5_p105", "d5_p106", "d5_p107"):
    _chemin = str(_BASE / _nom)
    if _chemin not in sys.path:
        sys.path.insert(0, _chemin)

from diagnostiquer_hypothese import diagnostiquer_hypothese
from prioriser_experiences import prioriser_experiences
from appliquer_resultats import appliquer_resultats

SCHEMA = "MEC-LLM-D5-P108-v1"


class ErreurP108(ValueError):
    """Entrée ou transition de cycle P108 invalide."""


def _texte(valeur, champ):
    if not isinstance(valeur, str) or not valeur.strip():
        raise ErreurP108(f"{champ}_requis")
    return valeur.strip()


def preparer_cycle(hypotheses: list[dict],
                   observations_par_hypothese: dict[str, list[dict]],
                   experiences: list[dict]) -> dict:
    """Diagnostique toutes les hypothèses et classe les plans proposés.

    Les hypothèses et observations sont des entrées déclarées par l'appelant.
    Une expérience proposée n'est pas exécutée par cette fonction.
    """
    if not isinstance(hypotheses, list) or not hypotheses:
        raise ErreurP108("hypotheses_liste_non_vide_requise")
    if not isinstance(observations_par_hypothese, dict):
        raise ErreurP108("observations_par_hypothese_objet_requis")
    ids = set()
    diagnostics_complets = {}
    diagnostics_priorisation = []
    for hypothese in hypotheses:
        if not isinstance(hypothese, dict):
            raise ErreurP108("hypothese_invalide")
        hid = _texte(hypothese.get("id"), "hypothese_id")
        if hid in ids:
            raise ErreurP108("hypothese_dupliquee")
        ids.add(hid)
        observations = observations_par_hypothese.get(hid, [])
        diagnostic = diagnostiquer_hypothese(hypothese, deepcopy(observations))
        diagnostics_complets[hid] = diagnostic
        for partition in ("VALIDATION", "TEST"):
            d = diagnostic["diagnostics_separes"][partition]
            diagnostics_priorisation.append({
                "hypothese_id": hid,
                "partition": partition,
                "statut": d["diagnostic"],
                "groupes_pour_deja_utilises": d["groupes_pour_declares"],
                "groupes_contre_deja_utilises": d["groupes_contre_declares"],
                "references_deja_utilisees": [p["reference"] for p in d["preuves"]],
            })

    classement = prioriser_experiences(
        diagnostics_priorisation, deepcopy(experiences)
    )
    return {
        "schema": SCHEMA,
        "diagnostics_par_hypothese": diagnostics_complets,
        "priorisation": classement,
        "nombre_hypotheses": len(ids),
        "nombre_plans_classes": len(classement["experiences_classees"]),
        "plans_experimentaux_executes": False,
        "observations_fabriquees": False,
        "sources_externes_authentifiees": False,
        "test_utilise_pour_induction": False,
        "promotion_automatique": False,
        "decision_automatique": None,
        "qualification": "ORCHESTRATION_DE_DIAGNOSTICS_ET_DE_PLANS_NON_EXECUTION_EXPERIMENTALE",
    }


def integrer_resultat_cycle(plan: dict, hypothese: dict,
                            observations_existantes: list[dict],
                            nouvelles_observations: list[dict],
                            historique: list[dict] | None = None) -> dict:
    """Passe un résultat explicitement fourni à P107, puis restitue le cycle.

    La partition TEST reste isolée conformément à P107. La fonction ne
    convertit pas le diagnostic en décision ni en promotion de connaissance.
    """
    if not isinstance(plan, dict):
        raise ErreurP108("plan_objet_requis")
    _texte(plan.get("id"), "plan_id")
    resultat = appliquer_resultats(
        deepcopy(plan), deepcopy(hypothese),
        deepcopy(observations_existantes),
        deepcopy(nouvelles_observations),
        deepcopy(historique if historique is not None else []),
    )
    return {
        "schema": SCHEMA,
        "resultat_integration": resultat,
        "cycle_reouvert": resultat["mode"] == "MISE_A_JOUR_VALIDATION",
        "evaluation_test_isolee": resultat["mode"] == "EVALUATION_TEST_ISOLEE",
        "prochaine_etape": (
            "REPREPARER_UN_CYCLE_AVEC_LES_OBSERVATIONS_VALIDATION_MISES_A_JOUR"
            if resultat["mode"] == "MISE_A_JOUR_VALIDATION"
            else "CONSERVER_TEST_COMME_EVALUATION_ISOLEE"
        ),
        "promotion_automatique": False,
        "decision_automatique": None,
        "verite_objective_etablie": False,
    }
