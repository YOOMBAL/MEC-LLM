# -*- coding: utf-8 -*-
"""D5-P68 — similarité distributionnelle locale entre formes lexicales.

Les profils sont construits à partir des voisins immédiats observés dans
des phrases brutes. Les groupes produits sont des candidats de similarité
contextuelle, pas des catégories grammaticales ou sémantiques.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
import hashlib
import sys
from typing import Iterable

_D5_DIR = Path(__file__).resolve().parent.parent
_P63_DIR = _D5_DIR / "d5_p63"
if str(_P63_DIR) not in sys.path:
    sys.path.insert(0, str(_P63_DIR))

from induction_cadre_surface import tokeniser_phrase


class ErreurDistributionnelle(ValueError):
    pass


@dataclass(frozen=True)
class ProfilDistributionnel:
    profils: dict[str, tuple[str, ...]]
    nombre_phrases: int
    empreinte_train: str

    def vers_dict(self) -> dict:
        return {
            "profils": {mot: list(ctx) for mot, ctx in sorted(self.profils.items())},
            "nombre_phrases": self.nombre_phrases,
            "empreinte_train": self.empreinte_train,
        }


def apprendre_profils(phrases_train: Iterable[str]) -> ProfilDistributionnel:
    phrases = list(phrases_train)
    if len(phrases) < 2:
        raise ErreurDistributionnelle("au_moins_deux_phrases_requises")
    profils = defaultdict(set)
    for phrase in phrases:
        tokens = tokeniser_phrase(phrase)
        for i, mot in enumerate(tokens):
            if i > 0:
                profils[mot].add("GAUCHE:" + tokens[i - 1])
            if i + 1 < len(tokens):
                profils[mot].add("DROITE:" + tokens[i + 1])
    brut = "\n".join(" ".join(tokeniser_phrase(p)) for p in phrases)
    empreinte = hashlib.sha256(brut.encode("utf-8")).hexdigest()
    return ProfilDistributionnel(
        profils={mot: tuple(sorted(ctx)) for mot, ctx in sorted(profils.items())},
        nombre_phrases=len(phrases),
        empreinte_train=empreinte,
    )


def similarite_jaccard(a: set[str], b: set[str]) -> float:
    if not a and not b:
        return 1.0
    union = a | b
    return len(a & b) / len(union) if union else 0.0


def proposer_similaires(
    modele: ProfilDistributionnel,
    *,
    seuil: float = 0.5,
    support_contextuel_minimal: int = 2,
) -> list[dict]:
    if not isinstance(seuil, (int, float)) or not 0 <= seuil <= 1:
        raise ErreurDistributionnelle("seuil_invalide")
    if type(support_contextuel_minimal) is not int or support_contextuel_minimal < 1:
        raise ErreurDistributionnelle("support_minimal_invalide")
    mots = sorted(modele.profils)
    resultats = []
    for i, mot_a in enumerate(mots):
        a = set(modele.profils[mot_a])
        if len(a) < support_contextuel_minimal:
            continue
        for mot_b in mots[i + 1:]:
            b = set(modele.profils[mot_b])
            if len(b) < support_contextuel_minimal:
                continue
            score = similarite_jaccard(a, b)
            if score >= seuil:
                resultats.append({
                    "forme_a": mot_a,
                    "forme_b": mot_b,
                    "similarite": score,
                    "contextes_communs": sorted(a & b),
                    "contextes_a": sorted(a),
                    "contextes_b": sorted(b),
                    "statut": "CANDIDAT_SIMILARITE_CONTEXTUELLE",
                })
    resultats.sort(key=lambda x: (-x["similarite"], x["forme_a"], x["forme_b"]))
    return resultats
