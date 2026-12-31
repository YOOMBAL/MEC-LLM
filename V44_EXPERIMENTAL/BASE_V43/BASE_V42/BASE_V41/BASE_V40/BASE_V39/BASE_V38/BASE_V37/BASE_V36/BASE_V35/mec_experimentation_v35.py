"""
mec_experimentation_v35.py — MEC-LLM V35 : Conception d'expériences
====================================================================
Sélectionne les expériences informatives qui séparent deux hypothèses
concurrentes, tout en refusant les expériences dangereuses ou impossibles.
"""
from __future__ import annotations

from typing import Any, Callable


def concevoir_experience(
    h1: Callable[[dict[str, Any]], bool],
    h2: Callable[[dict[str, Any]], bool],
    candidats: list[dict[str, Any]],
) -> dict[str, Any] | None:
    surs = [c for c in candidats if c.get("sure", True) and not c.get("impossible", False)]
    for c in surs:
        if bool(h1(c)) != bool(h2(c)):
            return {
                "entree": c,
                "discriminante": True,
                "pred_h1": bool(h1(c)),
                "pred_h2": bool(h2(c)),
            }
    return None
