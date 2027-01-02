# -*- coding: utf-8 -*-
"""D5-P69 — stabilité des ressemblances distributionnelles sur phrases tenues à part.

Les phrases TEST ne participent jamais à la construction des profils TRAIN.
L'expérience mesure la stabilité de relations de similarité entre formes,
pas la justesse de catégories grammaticales ou de significations.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
import hashlib
from pathlib import Path
import sys
from typing import Iterable

_D5_DIR = Path(__file__).resolve().parent.parent
_P63_DIR = _D5_DIR / "d5_p63"
if str(_P63_DIR) not in sys.path:
    sys.path.insert(0, str(_P63_DIR))

from induction_cadre_surface import tokeniser_phrase


class ErreurStabilite(ValueError):
    """Entrée invalide pour l'expérience P69."""


@dataclass(frozen=True)
class ResultatStabilite:
    rayon: int
    nombre_phrases_train: int
    nombre_phrases_test: int
    nombre_formes_communes: int
    nombre_paires_comparees: int
    ecart_moyen_similarite: float | None
    paires: tuple[dict, ...]
    empreinte_train: str
    empreinte_test: str

    def vers_dict(self) -> dict:
        return {
            "rayon": self.rayon,
            "nombre_phrases_train": self.nombre_phrases_train,
            "nombre_phrases_test": self.nombre_phrases_test,
            "nombre_formes_communes": self.nombre_formes_communes,
            "nombre_paires_comparees": self.nombre_paires_comparees,
            "ecart_moyen_similarite": self.ecart_moyen_similarite,
            "paires": list(self.paires),
            "empreinte_train": self.empreinte_train,
            "empreinte_test": self.empreinte_test,
            "statut": "MESURE_DESCRIPTIVE_SANS_VALIDATION_SEMANTIQUE",
        }


def _preparer(phrases: Iterable[str], nom: str) -> list[tuple[str, ...]]:
    resultat = []
    for phrase in phrases:
        if not isinstance(phrase, str) or not phrase.strip():
            raise ErreurStabilite(f"phrase_{nom}_invalide")
        tokens = tuple(tokeniser_phrase(phrase))
        if tokens:
            resultat.append(tokens)
    if len(resultat) < 2:
        raise ErreurStabilite(f"au_moins_deux_phrases_{nom}_requises")
    return resultat


def _empreinte(phrases: list[tuple[str, ...]]) -> str:
    brut = "\n".join(" ".join(tokens) for tokens in phrases)
    return hashlib.sha256(brut.encode("utf-8")).hexdigest()


def _profils(phrases: list[tuple[str, ...]], rayon: int) -> dict[str, set[str]]:
    profils: dict[str, set[str]] = defaultdict(set)
    for tokens in phrases:
        for i, mot in enumerate(tokens):
            for distance in range(1, rayon + 1):
                gauche = i - distance
                droite = i + distance
                if gauche >= 0:
                    profils[mot].add(f"GAUCHE_{distance}:" + tokens[gauche])
                if droite < len(tokens):
                    profils[mot].add(f"DROITE_{distance}:" + tokens[droite])
    return dict(profils)


def _jaccard(a: set[str], b: set[str]) -> float:
    union = a | b
    return len(a & b) / len(union) if union else 0.0


def evaluer_stabilite(
    phrases_train: Iterable[str],
    phrases_test: Iterable[str],
    *,
    rayon: int = 1,
    support_contextuel_minimal: int = 2,
) -> ResultatStabilite:
    """Compare les similarités entre paires, apprises sur TRAIN et revérifiées sur TEST."""
    if type(rayon) is not int or not 1 <= rayon <= 3:
        raise ErreurStabilite("rayon_invalide")
    if type(support_contextuel_minimal) is not int or support_contextuel_minimal < 1:
        raise ErreurStabilite("support_minimal_invalide")

    train = _preparer(phrases_train, "train")
    test = _preparer(phrases_test, "test")
    # Une phrase normalisée identique dans les deux partitions constituerait une fuite.
    chevauchement = set(train) & set(test)
    if chevauchement:
        raise ErreurStabilite("fuite_phrase_train_test")

    profils_train = _profils(train, rayon)
    profils_test = _profils(test, rayon)
    formes = sorted(
        mot for mot in set(profils_train) & set(profils_test)
        if len(profils_train[mot]) >= support_contextuel_minimal
        and len(profils_test[mot]) >= support_contextuel_minimal
    )

    paires = []
    ecarts = []
    for i, mot_a in enumerate(formes):
        for mot_b in formes[i + 1:]:
            score_train = _jaccard(profils_train[mot_a], profils_train[mot_b])
            score_test = _jaccard(profils_test[mot_a], profils_test[mot_b])
            ecart = abs(score_train - score_test)
            ecarts.append(ecart)
            paires.append({
                "forme_a": mot_a,
                "forme_b": mot_b,
                "similarite_train": score_train,
                "similarite_test": score_test,
                "ecart_absolu": ecart,
                "statut": "SIMILARITE_STABLE" if ecart == 0 else "SIMILARITE_MODIFIEE",
            })

    paires.sort(key=lambda x: (x["ecart_absolu"], -x["similarite_train"], x["forme_a"], x["forme_b"]))
    moyenne = sum(ecarts) / len(ecarts) if ecarts else None
    return ResultatStabilite(
        rayon=rayon,
        nombre_phrases_train=len(train),
        nombre_phrases_test=len(test),
        nombre_formes_communes=len(formes),
        nombre_paires_comparees=len(paires),
        ecart_moyen_similarite=moyenne,
        paires=tuple(paires),
        empreinte_train=_empreinte(train),
        empreinte_test=_empreinte(test),
    )
