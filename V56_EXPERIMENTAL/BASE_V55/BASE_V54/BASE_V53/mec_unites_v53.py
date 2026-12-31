"""
M06 — mec_unites_v53.py
Compatibilité dimensionnelle et conversions explicites traçables.
"""
from __future__ import annotations

DIMENSIONS = {
    "EUR": "MONNAIE",
    "XOF": "MONNAIE",
    "kg": "MASSE",
    "g": "MASSE",
    "km": "LONGUEUR",
    "m": "LONGUEUR",
    "L": "VOLUME",
    "h": "TEMPS",
    "min": "TEMPS",
    "j": "TEMPS",
    "%": "RATIO",
    "u": "COMPTAGE",
}

FACTEURS_CONVERSION = {
    ("kg", "g"): 1000,
    ("g", "kg"): 0.001,
    ("km", "m"): 1000,
    ("m", "km"): 0.001,
    ("h", "min"): 60,
    ("min", "h"): 1 / 60,
    ("j", "h"): 24,
    ("h", "j"): 1 / 24,
}


def sont_compatibles(u1: str, u2: str) -> bool:
    if u1 == u2:
        return True
    if not u1 or not u2:
        return False
    return DIMENSIONS.get(u1) == DIMENSIONS.get(u2) and DIMENSIONS.get(u1) is not None


def convertir(valeur: int | float, u_src: str, u_dst: str) -> dict:
    if u_src == u_dst:
        return {"ok": True, "valeur": valeur, "unite": u_dst, "facteur": 1}
    if (u_src, u_dst) not in FACTEURS_CONVERSION:
        return {"ok": False, "motif": f"Facteur inconnu entre {u_src} et {u_dst}", "valeur": None, "unite": u_dst}
    f = FACTEURS_CONVERSION[(u_src, u_dst)]
    return {"ok": True, "valeur": valeur * f, "unite": u_dst, "facteur": f}
