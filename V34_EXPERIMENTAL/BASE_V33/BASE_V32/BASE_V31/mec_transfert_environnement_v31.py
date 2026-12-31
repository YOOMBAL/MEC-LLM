"""
mec_transfert_environnement_v31.py — MEC-LLM V31 : Transfert inter-environnements
==================================================================================
Teste une hypothèse apprise dans ENV_1 sur un nouvel environnement ENV_2.
Refuse de généraliser si les premières expériences réfutent l'hypothèse.
"""
from __future__ import annotations

from typing import Any, Callable

from mec_environnement_v31 import EnvironnementBoiteNoireV31
from mec_experimentation_v31 import executer_experience_scellee


def tester_transfert_env(
    env_cible: EnvironnementBoiteNoireV31,
    hypothese_nom: str,
    hypothese_fn: Callable[[dict[str, Any]], bool],
    entrees_test: list[dict[str, Any]],
) -> dict[str, Any]:
    exps = [executer_experience_scellee(env_cible, hypothese_nom, hypothese_fn, e) for e in entrees_test]
    ok = sum(1 for x in exps if x["confirmee"])
    tot = len(exps)
    taux = ok / tot if tot else 0.0
    if taux == 1.0:
        verdict = "TRANSFERE_DANS_PERIMETRE"
    elif taux == 0.0:
        verdict = "TRANSFERT_REFUTE"
    else:
        verdict = "TRANSFERT_PARTIEL"
    return {
        "env_cible": env_cible.nom,
        "hypothese": hypothese_nom,
        "reussies": ok,
        "total": tot,
        "taux": round(taux, 4),
        "verdict": verdict,
        "experiences": exps,
    }
