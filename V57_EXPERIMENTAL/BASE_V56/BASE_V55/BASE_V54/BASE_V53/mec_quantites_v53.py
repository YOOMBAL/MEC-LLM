"""
M01 — mec_quantites_v53.py
Analyse des expressions quantitatives et des bornes en français.
Distingue strictement bornes inclusives (<=, >=) et strictes (<, >).
"""
from __future__ import annotations

import re

UNITES_MAP = {
    "euros": "EUR", "euro": "EUR", "€": "EUR",
    "fcfa": "XOF", "xof": "XOF", "francs cfa": "XOF",
    "kg": "kg", "kilogrammes": "kg", "kilogramme": "kg",
    "g": "g", "grammes": "g", "gramme": "g",
    "km": "km", "kilomètres": "km", "kilometres": "km",
    "m": "m", "mètres": "m", "metres": "m", "mètre": "m", "metre": "m",
    "l": "L", "litres": "L", "litre": "L",
    "heures": "h", "heure": "h", "h": "h",
    "minutes": "min", "minute": "min", "min": "min",
    "jours": "j", "jour": "j",
    "%": "%", "pourcent": "%",
    "unités": "u", "unité": "u",
}
_UNITES_RE = "|".join(re.escape(k) for k in sorted(UNITES_MAP, key=len, reverse=True))


def _norm_num(s: str) -> int | float:
    s2 = s.replace(",", ".")
    return float(s2) if "." in s2 else int(s2)


def _norm_unite(u: str | None) -> str:
    if not u:
        return ""
    return UNITES_MAP.get(u.strip().lower(), u.strip().lower())


def extraire_bornes(texte: str) -> list[dict]:
    t = texte or ""
    res: list[dict] = []

    patrons = [
        # Bornes strictes d'abord pour ne pas être capturées par les motifs inclusifs
        ("<", rf"(?:strictement\s+inférieur(?:e)?\s+à|strictement\s+inferieur(?:e)?\s+a|moins\s+de|inférieur(?:e)?\s+à|inferieur(?:e)?\s+a|<)\s*(?P<val>-?\d+(?:[.,]\d+)?)\s*(?P<unite>{_UNITES_RE})?"),
        (">", rf"(?:strictement\s+supérieur(?:e)?\s+à|strictement\s+superieur(?:e)?\s+a|plus\s+de|supérieur(?:e)?\s+à|superieur(?:e)?\s+a|>)\s*(?P<val>-?\d+(?:[.,]\d+)?)\s*(?P<unite>{_UNITES_RE})?"),
        # Bornes inclusives <=
        ("<=", rf"(?:au\s+plus|au\s+maximum|maximum(?:\s+de)?|max\.?|maximal(?:e)?(?:\s+fixé(?:e)?\s+à|\s+de)?|plafond(?:\s+de\s+dépenses)?(?:\s+de)?|plafonné(?:e)?\s+à|limite(?:\s+de)?|ne\s+(?:peut|doit)\s+pas\s+dépasser|ne\s+(?:peut|doit)\s+pas\s+depasser|ne\s+pas\s+dépasser|ne\s+peut\s+excéder|ne\s+peut\s+exceder|budget(?:\s+de)?|<=)\s*(?P<val>-?\d+(?:[.,]\d+)?)\s*(?P<unite>{_UNITES_RE})?"),
        # Bornes inclusives >=
        (">=", rf"(?:au\s+moins|au\s+minimum|minimum(?:\s+de)?|min\.?|minimal(?:e)?(?:\s+requis(?:e)?\s+de|\s+de)?|seuil(?:\s+minimal)?(?:\s+de)?|plancher(?:\s+de)?|doit\s+atteindre(?:\s+au\s+moins)?|ne\s+doit\s+pas\s+être\s+inférieur(?:e)?\s+à|>=)\s*(?P<val>-?\d+(?:[.,]\d+)?)\s*(?P<unite>{_UNITES_RE})?"),
        # Égalité
        ("==", rf"(?:égal(?:e)?\s+à|egal(?:e)?\s+a|exactement|fixé(?:e)?\s+à)\s*(?P<val>-?\d+(?:[.,]\d+)?)\s*(?P<unite>{_UNITES_RE})?"),
    ]

    vus: list[tuple[int, int]] = []
    for op, pat in patrons:
        for m in re.finditer(pat, t, re.IGNORECASE):
            s, e = m.start(), m.end()
            # Éviter les chevauchements déjà capturés par un motif plus spécifique
            if any(not (e <= vs or s >= ve) for vs, ve in vus):
                continue
            vus.append((s, e))
            res.append({
                "operateur": op,
                "valeur": _norm_num(m.group("val")),
                "unite": _norm_unite(m.group("unite")),
                "position": [s, e],
                "extrait": m.group(0).strip(),
                "inclusive": op in ("<=", ">=", "=="),
            })

    # Intervalle "entre A et B [unite]"
    for m in re.finditer(
        rf"entre\s+(?P<v1>-?\d+(?:[.,]\d+)?)\s+et\s+(?P<v2>-?\d+(?:[.,]\d+)?)\s*(?P<unite>{_UNITES_RE})?",
        t,
        re.IGNORECASE,
    ):
        u = _norm_unite(m.group("unite"))
        res.append({
            "operateur": ">=",
            "valeur": _norm_num(m.group("v1")),
            "unite": u,
            "position": [m.start(), m.end()],
            "extrait": m.group(0).strip(),
            "inclusive": True,
        })
        res.append({
            "operateur": "<=",
            "valeur": _norm_num(m.group("v2")),
            "unite": u,
            "position": [m.start(), m.end()],
            "extrait": m.group(0).strip(),
            "inclusive": True,
        })

    return res
