"""
mec_composition_regles_v50.py — MEC-LLM V50 : M09 Composition de règles
========================================================================
"""
from __future__ import annotations

from typing import Any, Callable


def composer(f: Callable[[Any], Any], g: Callable[[Any], Any]) -> Callable[[Any], Any]:
    return lambda x: g(f(x))
