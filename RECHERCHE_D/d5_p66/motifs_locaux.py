# -*- coding: utf-8 -*-
"""D5-P66 — motifs contigus récurrents dans des phrases françaises brutes.

Le système ne reçoit ni catégories grammaticales, ni labels, ni lexique.
Il extrait des séquences exactes de tokens répétées dans plusieurs phrases
TRAIN et les recherche dans des phrases de contrôle.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from pathlib import Path
import hashlib
import json
import sys
from typing import Iterable, Sequence

_D5_DIR = Path(__file__).resolve().parent.parent
_P63_DIR = _D5_DIR / "d5_p63"
if str(_P63_DIR) not in sys.path:
    sys.path.insert(0, str(_P63_DIR))

from induction_cadre_surface import tokeniser_phrase


class ErreurMotifs(ValueError):
    pass


@dataclass(frozen=True)
class ModeleMotifs:
    motifs: tuple[tuple[str, ...], ...]
    supports: tuple[int, ...]
    empreinte_train: str
    nombre_phrases_train: int

    def vers_dict(self) -> dict:
        return {
            "motifs": [list(m) for m in self.motifs],
            "supports": list(self.supports),
            "empreinte_train": self.empreinte_train,
            "nombre_phrases_train": self.nombre_phrases_train,
        }


def induire_motifs_locaux(
    phrases_train: Iterable[str],
    *,
    longueur_minimale: int = 1,
    longueur_maximale: int = 3,
    support_minimal: int = 2,
) -> ModeleMotifs:
    phrases = list(phrases_train)
    if len(phrases) < 2:
        raise ErreurMotifs("au_moins_deux_phrases_train_requises")
    if type(longueur_minimale) is not int or longueur_minimale < 1:
        raise ErreurMotifs("longueur_minimale_invalide")
    if type(longueur_maximale) is not int or longueur_maximale < longueur_minimale:
        raise ErreurMotifs("longueur_maximale_invalide")
    if type(support_minimal) is not int or support_minimal < 2:
        raise ErreurMotifs("support_minimal_invalide")

    sequences = [tokeniser_phrase(p) for p in phrases]
    compte = Counter()
    for tokens in sequences:
        motifs_phrase = set()
        for taille in range(longueur_minimale, min(longueur_maximale, len(tokens)) + 1):
            for debut in range(len(tokens) - taille + 1):
                motifs_phrase.add(tokens[debut:debut + taille])
        compte.update(motifs_phrase)

    retenus = [
        (motif, support)
        for motif, support in compte.items()
        if support >= support_minimal
    ]
    retenus.sort(key=lambda x: (-len(x[0]), -x[1], x[0]))

    # Garder les motifs maximaux : un motif plus court est masqué seulement
    # s'il est inclus dans un motif plus long ayant le même support.
    maximaux = []
    for motif, support in retenus:
        inclus = any(
            len(motif) < len(long_motif)
            and support == long_support
            and any(
                long_motif[i:i + len(motif)] == motif
                for i in range(len(long_motif) - len(motif) + 1)
            )
            for long_motif, long_support in maximaux
        )
        if not inclus:
            maximaux.append((motif, support))

    brut = "\n".join(" ".join(tokens) for tokens in sequences)
    empreinte = hashlib.sha256(brut.encode("utf-8")).hexdigest()
    return ModeleMotifs(
        motifs=tuple(m for m, _ in maximaux),
        supports=tuple(s for _, s in maximaux),
        empreinte_train=empreinte,
        nombre_phrases_train=len(phrases),
    )


def rechercher_motifs(modele: ModeleMotifs, phrase: str) -> dict:
    tokens = tokeniser_phrase(phrase)
    presents = []
    for motif, support in zip(modele.motifs, modele.supports):
        positions = [
            i for i in range(len(tokens) - len(motif) + 1)
            if tokens[i:i + len(motif)] == motif
        ]
        if positions:
            presents.append({
                "motif": list(motif),
                "support_train": support,
                "positions": positions,
            })
    return {
        "statut": "MOTIF(S)_OBSERVE(S)" if presents else "AUCUN_MOTIF_APPRIS_RETROUVE",
        "motifs_presents": presents,
        "tokens": list(tokens),
        "avertissement": (
            "Correspondance exacte de séquences lexicales ; aucune catégorie "
            "grammaticale, fonction ou signification n'est inférée."
        ),
    }
