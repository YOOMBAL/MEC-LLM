"""
M02 — mec_intentions_v52.py
Identification déterministe de l'intention principale et des alternatives.
"""
from __future__ import annotations

REGLES_INTENTIONS: list[tuple[str, tuple[str, ...]]] = [
    ("CALCULER", ("combien", "calcule", "calculer", "total", "somme", "différence", "difference", "coût total", "cout total", "prix total", "reste")),
    ("COMPARER", ("compare", "comparer", "plus cher", "moins cher", "meilleur", "lequel", "laquelle")),
    ("VERIFIER", ("est-ce que", "vérifie", "verifier", "vrai ou faux", "respecte", "compatible", "possible")),
    ("CONTRADICTION", ("contradiction", "contradictoire", "incompatible", "incohérent", "incoherent")),
    ("PLANIFIER", ("ordre", "ordonner", "planifier", "planning", "avant", "après", "apres", "étape", "etape")),
    ("PREDIRE", ("prédis", "predis", "prédire", "predire", "terme suivant", "suite", "prochain")),
    ("DEFINIR", ("définis", "definis", "définir", "qu'est-ce que")),
    ("EXPLIQUER", ("pourquoi", "explique", "expliquer", "comment se fait-il")),
    ("CLASSER", ("classe", "classer", "trie", "trier", "catégorie", "categorie")),
    ("RESOUDRE", ("trouve", "trouver", "résous", "resous", "résoudre", "resoudre", "quelle valeur")),
]


def identifier_intention(texte: str) -> dict:
    tl = (texte or "").lower()
    scores: list[tuple[str, int, list[str]]] = []
    for intention, mots_cles in REGLES_INTENTIONS:
        trouves = [m for m in mots_cles if m in tl]
        if trouves:
            scores.append((intention, len(trouves), trouves))
    scores.sort(key=lambda x: x[1], reverse=True)
    if not scores:
        return {
            "principale": "INCONNUE",
            "alternatives": [],
            "indices": [],
            "ambigue": True,
        }
    principale = scores[0][0]
    alternatives = [s[0] for s in scores[1:] if s[1] == scores[0][1]]
    return {
        "principale": principale,
        "alternatives": alternatives,
        "indices": scores[0][2],
        "ambigue": len(alternatives) > 0,
    }
