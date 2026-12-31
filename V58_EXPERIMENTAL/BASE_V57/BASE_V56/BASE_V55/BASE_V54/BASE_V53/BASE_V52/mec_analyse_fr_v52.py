"""
M01 — mec_analyse_fr_v52.py
Analyse linguistique déterministe d'énoncés en français brut.
Ne prétend pas couvrir tout le français : reconnaît des constructions
déterministes documentées (quantités, unités, négations, conditions,
exceptions, interrogations, comparaisons, connecteurs, pronoms).
"""
from __future__ import annotations

import re

UNITES = (
    "euros", "euro", "€", "kg", "g", "mg", "km", "m", "cm", "mm",
    "heures", "heure", "h", "minutes", "minute", "min", "secondes", "seconde", "s",
    "jours", "jour", "litres", "litre", "l", "unités", "unité", "points", "point",
    "pommes", "livres", "boîtes", "boites", "pièces", "pieces", "billets",
)

NEGATIONS = ("ne ", "n'", "pas ", "aucun", "aucune", "sans ", "jamais", "interdit", "interdiction", "ne pas", "hors")
EXCEPTIONS = ("sauf", "excepté", "hormis", "à l'exception de", "a l'exception de", "mais pas")
CONDITIONS = ("si ", "à condition", "a condition", "lorsque", "quand ", "uniquement si", "seulement si")
COMPARAISONS = ("au moins", "au plus", "plus de", "moins de", "supérieur à", "inférieur à", "égal à", "egal a", "entre ")
CONNECTEURS = ("et", "ou", "donc", "mais", "car", "puis", "ensuite", "alors", "cependant", "toutefois")
PRONOMS = ("il", "elle", "ils", "elles", "ce", "cet", "cette", "ces", "celui", "celle", "lui", "leur")


def normaliser_texte(texte: str) -> str:
    return re.sub(r"\s+", " ", (texte or "").strip())


def decouper_phrases(texte: str) -> list[str]:
    t = normaliser_texte(texte)
    if not t:
        return []
    parts = re.split(r"(?<=[.!?])\s+|\s*;\s*", t)
    return [p.strip() for p in parts if p.strip()]


def extraire_quantites_unites(texte: str) -> list[dict]:
    motif = re.compile(
        r"(?P<val>-?\d+(?:[.,]\d+)?)\s*(?P<unite>"
        + "|".join(re.escape(u) for u in sorted(UNITES, key=len, reverse=True))
        + r")\b",
        re.IGNORECASE,
    )
    res = []
    for m in motif.finditer(texte):
        val_s = m.group("val").replace(",", ".")
        val = float(val_s) if "." in val_s else int(val_s)
        res.append({
            "valeur": val,
            "unite": m.group("unite").lower().replace("€", "euro"),
            "position": [m.start(), m.end()],
            "extrait": m.group(0),
        })
    return res


def analyser_texte(texte: str) -> dict:
    t = normaliser_texte(texte)
    tl = t.lower()
    phrases = decouper_phrases(t)
    type_phrase = "INTERROGATIVE" if "?" in t else "DECLARATIVE"
    mots = re.findall(r"[A-Za-zÀ-ÖØ-öø-ÿ']+", tl)

    negations = [k.strip() for k in NEGATIONS if k in tl]
    exceptions = [k for k in EXCEPTIONS if k in tl]
    conditions = [k.strip() for k in CONDITIONS if k in tl]
    comparaisons = [k.strip() for k in COMPARAISONS if k in tl]
    connecteurs = [m for m in mots if m in CONNECTEURS]
    pronoms = [m for m in mots if m in PRONOMS]
    quantites = extraire_quantites_unites(t)

    return {
        "texte_normalise": t,
        "phrases": phrases,
        "nb_phrases": len(phrases),
        "type_phrase": type_phrase,
        "quantites_unites": quantites,
        "negations": negations,
        "exceptions": exceptions,
        "conditions": conditions,
        "comparaisons": comparaisons,
        "connecteurs": connecteurs,
        "pronoms": pronoms,
        "nb_mots": len(mots),
        "couverture": "DETERMINISTE_FR_RESTREINTE",
    }
