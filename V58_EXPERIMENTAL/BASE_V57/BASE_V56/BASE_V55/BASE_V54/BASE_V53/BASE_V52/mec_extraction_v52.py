"""
M03 — mec_extraction_v52.py
Extraction des entités, contraintes et emplacements textuels.
"""
from __future__ import annotations

import re

from mec_analyse_fr_v52 import UNITES

_UNITES_RE = "|".join(re.escape(u) for u in sorted(UNITES, key=len, reverse=True))


def extraire_entites(texte: str) -> list[str]:
    entites: list[str] = []
    # Noms propres (majuscule hors début absolu ou répétés)
    for m in re.finditer(r"\b([A-ZÀ-ÖØ-Þ][a-zà-öø-ÿ]+)\b", texte or ""):
        mot = m.group(1)
        if mot.lower() not in {"si", "le", "la", "les", "un", "une", "des", "au", "aux", "en", "il", "elle", "on", "chaque", "dans", "pour", "sans", "avec", "sauf"}:
            if mot not in entites:
                entites.append(mot)
    return entites


def extraire_contraintes(texte: str) -> list[dict]:
    t = texte or ""
    contraintes: list[dict] = []

    patrons = [
        ("MIN", rf"(?:au moins|minimum|min\.?|>=)\s*(?P<val>-?\d+(?:[.,]\d+)?)\s*(?P<unite>{_UNITES_RE})?"),
        ("MAX", rf"(?:au plus|maximum|max\.?|<=|ne\s+dépasse\s+pas|ne\s+depasse\s+pas|budget(?:\s+de)?)\s*(?P<val>-?\d+(?:[.,]\d+)?)\s*(?P<unite>{_UNITES_RE})?"),
        ("STRICT_SUP", rf"(?:plus de|supérieur à|superieur a|>)\s*(?P<val>-?\d+(?:[.,]\d+)?)\s*(?P<unite>{_UNITES_RE})?"),
        ("STRICT_INF", rf"(?:moins de|inférieur à|inferieur a|<)\s*(?P<val>-?\d+(?:[.,]\d+)?)\s*(?P<unite>{_UNITES_RE})?"),
    ]
    for type_c, pat in patrons:
        for m in re.finditer(pat, t, re.IGNORECASE):
            val_s = m.group("val").replace(",", ".")
            val = float(val_s) if "." in val_s else int(val_s)
            unite = (m.group("unite") or "").lower().replace("€", "euro")
            contraintes.append({
                "type": type_c,
                "valeur": val,
                "unite": unite,
                "position": [m.start(), m.end()],
                "extrait": m.group(0),
            })

    for m in re.finditer(r"(?:interdit de|ne doit pas|sans|sauf|excepté)\s+[^.;,]+", t, re.IGNORECASE):
        ext = m.group(0).strip()
        type_c = "EXCEPTION" if ext.lower().startswith(("sauf", "excepté")) else "INTERDICTION"
        contraintes.append({
            "type": type_c,
            "valeur": ext,
            "unite": "",
            "position": [m.start(), m.end()],
            "extrait": ext,
        })

    for m in re.finditer(r"(\b[A-Za-zÀ-ÖØ-öø-ÿ]+\b)\s+(avant|après|apres)\s+(\b[A-Za-zÀ-ÖØ-öø-ÿ]+\b)", t, re.IGNORECASE):
        contraintes.append({
            "type": "ORDRE",
            "valeur": f"{m.group(1)} {m.group(2).lower()} {m.group(3)}",
            "unite": "",
            "position": [m.start(), m.end()],
            "extrait": m.group(0),
        })

    return contraintes
