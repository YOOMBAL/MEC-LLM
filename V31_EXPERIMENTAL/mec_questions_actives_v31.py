"""
mec_questions_actives_v31.py — MEC-LLM V31 : Formulation de questions actives
==============================================================================
Identifie une entrée discriminante qui départage deux hypothèses concurrentes
h1(entree) -> bool et h2(entree) -> bool.
"""
from __future__ import annotations

from typing import Any, Callable


def choisir_experience_discriminante(
    h1: Callable[[dict[str, Any]], bool],
    h2: Callable[[dict[str, Any]], bool],
    candidats: list[dict[str, Any]],
) -> dict[str, Any] | None:
    """Retourne le premier candidat pour lequel h1 et h2 divergent."""
    for cand in candidats:
        if bool(h1(cand)) != bool(h2(cand)):
            return {
                "entree": cand,
                "pred_h1": bool(h1(cand)),
                "pred_h2": bool(h2(cand)),
                "discriminante": True,
            }
    return None
