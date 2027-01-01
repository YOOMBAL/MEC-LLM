# -*- coding: utf-8 -*-
"""D5-P96 — induction distributionnelle pondérée depuis du français brut.

Entrée : phrases TRAIN brutes uniquement.
Sortie : rapprochements lexicaux candidats fondés sur des fenêtres contextuelles
directionnelles et une similarité cosinus TF-IDF binaire.
Aucun POS, lexique, parseur, label, attendu ou texte TEST n'est accepté.
Les candidats ne sont ni des catégories grammaticales ni des significations.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
import hashlib
import json
import math
from pathlib import Path
import sys
from typing import Iterable

_DOSSIER = Path(__file__).resolve().parent.parent
_P63 = _DOSSIER / "d5_p63"
if str(_P63) not in sys.path:
    sys.path.insert(0, str(_P63))

from induction_cadre_surface import tokeniser_phrase


SCHEMA = "MEC-LLM-D5-P96-1"


class ErreurP96(ValueError):
    """Entrée ou paramètres invalides pour P96."""


def _empreinte(phrases: tuple[tuple[str, ...], ...]) -> str:
    brut = json.dumps(phrases, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(brut.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class ModeleContextuel:
    profils: dict[str, tuple[str, ...]]
    supports: dict[str, int]
    idf: dict[str, float]
    nombre_phrases: int
    empreinte_train: str
    rayon: int
    support_minimal: int

    def vers_dict(self) -> dict:
        return {
            "schema": SCHEMA,
            "profils": {mot: list(ctx) for mot, ctx in sorted(self.profils.items())},
            "supports": dict(sorted(self.supports.items())),
            "idf": dict(sorted(self.idf.items())),
            "nombre_phrases": self.nombre_phrases,
            "empreinte_train": self.empreinte_train,
            "rayon": self.rayon,
            "support_minimal": self.support_minimal,
            "statut": "CANDIDATS_DISTRIBUTIONNELS_NON_VALIDES",
            "qualification": "INDUCTION_NON_SUPERVISEE_SUR_TEXTE_BRUT",
        }


def apprendre_contextes(
    phrases_train: Iterable[str], *, rayon: int = 2, support_minimal: int = 2
) -> ModeleContextuel:
    """Apprend des profils de fenêtres sans annotation ni vocabulaire préalable."""
    if type(rayon) is not int or not 1 <= rayon <= 5:
        raise ErreurP96("rayon_doit_etre_compris_entre_1_et_5")
    if type(support_minimal) is not int or support_minimal < 2:
        raise ErreurP96("support_minimal_doit_etre_superieur_ou_egal_a_2")

    brutes = list(phrases_train)
    if len(brutes) < 2 or any(not isinstance(p, str) or not p.strip() for p in brutes):
        raise ErreurP96("au_moins_deux_phrases_non_vides_requises")

    tokenisees = tuple(tokeniser_phrase(p) for p in brutes)
    if any(not tokens for tokens in tokenisees):
        raise ErreurP96("phrase_sans_token")
    # Un doublon exact ne doit pas gonfler le support.
    uniques = tuple(sorted(set(tokenisees)))
    if len(uniques) < 2:
        raise ErreurP96("au_moins_deux_phrases_distinctes_requises")

    contextes_par_forme: dict[str, set[str]] = defaultdict(set)
    phrases_par_forme: dict[str, set[int]] = defaultdict(set)
    for no_phrase, tokens in enumerate(uniques):
        for i, forme in enumerate(tokens):
            phrases_par_forme[forme].add(no_phrase)
            for distance in range(1, rayon + 1):
                gauche = i - distance
                droite = i + distance
                if gauche >= 0:
                    contextes_par_forme[forme].add(f"G{distance}:{tokens[gauche]}")
                else:
                    contextes_par_forme[forme].add(f"G{distance}:<DEBUT>")
                if droite < len(tokens):
                    contextes_par_forme[forme].add(f"D{distance}:{tokens[droite]}")
                else:
                    contextes_par_forme[forme].add(f"D{distance}:<FIN>")

    formes = sorted(m for m, support in phrases_par_forme.items()
                    if len(support) >= support_minimal)
    profils = {m: tuple(sorted(contextes_par_forme[m])) for m in formes}
    # IDF calculé sur les formes admissibles, sans corpus externe ni liste d'arrêt.
    df: dict[str, int] = defaultdict(int)
    for ctxs in profils.values():
        for ctx in set(ctxs):
            df[ctx] += 1
    n_formes = max(1, len(profils))
    idf = {ctx: math.log((1 + n_formes) / (1 + freq)) + 1.0
           for ctx, freq in sorted(df.items())}
    return ModeleContextuel(
        profils=profils,
        supports={m: len(phrases_par_forme[m]) for m in formes},
        idf=idf,
        nombre_phrases=len(uniques),
        empreinte_train=_empreinte(uniques),
        rayon=rayon,
        support_minimal=support_minimal,
    )


def _cosinus_pondere(a: tuple[str, ...], b: tuple[str, ...],
                     idf: dict[str, float]) -> float:
    sa, sb = set(a), set(b)
    if not sa or not sb:
        return 0.0
    commun = sa & sb
    produit = sum(idf.get(c, 1.0) ** 2 for c in commun)
    norme_a = math.sqrt(sum(idf.get(c, 1.0) ** 2 for c in sa))
    norme_b = math.sqrt(sum(idf.get(c, 1.0) ** 2 for c in sb))
    return produit / (norme_a * norme_b)


def proposer_paires(
    modele: ModeleContextuel, *, seuil_cosinus: float = 0.55,
    contextes_communs_minimaux: int = 2,
) -> list[dict]:
    """Retourne des paires candidates, sans les convertir en classes ou règles."""
    if not isinstance(modele, ModeleContextuel):
        raise ErreurP96("modele_p96_invalide")
    if (not isinstance(seuil_cosinus, (int, float))
            or isinstance(seuil_cosinus, bool)
            or not math.isfinite(seuil_cosinus)
            or not 0 <= seuil_cosinus <= 1):
        raise ErreurP96("seuil_cosinus_invalide")
    if type(contextes_communs_minimaux) is not int or contextes_communs_minimaux < 1:
        raise ErreurP96("contextes_communs_minimaux_invalide")

    formes = sorted(modele.profils)
    resultats = []
    for i, a in enumerate(formes):
        for b in formes[i + 1:]:
            communs = sorted(set(modele.profils[a]) & set(modele.profils[b]))
            if len(communs) < contextes_communs_minimaux:
                continue
            score = _cosinus_pondere(modele.profils[a], modele.profils[b], modele.idf)
            if score >= seuil_cosinus:
                resultats.append({
                    "forme_a": a,
                    "forme_b": b,
                    "similarite_cosinus_ponderee": round(score, 6),
                    "nombre_contextes_communs": len(communs),
                    "contextes_communs": communs,
                    "support_a": modele.supports[a],
                    "support_b": modele.supports[b],
                    "statut": "CANDIDAT_SIMILARITE_CONTEXTUELLE_NON_VALIDE",
                })
    return sorted(resultats, key=lambda x: (
        -x["similarite_cosinus_ponderee"], x["forme_a"], x["forme_b"]
    ))
