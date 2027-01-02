# -*- coding: utf-8 -*-
"""D5-P65 — apprentissage segmenté pour corpus de longueurs hétérogènes.

Chaque groupe de longueur est traité par un modèle P63 distinct. Aucun
remplissage artificiel, aucune troncature et aucun mélange de positions
entre longueurs différentes ne sont autorisés.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
import sys
from typing import Iterable, Sequence

_D5_DIR = Path(__file__).resolve().parent.parent
_P63_DIR = _D5_DIR / "d5_p63"
if str(_P63_DIR) not in sys.path:
    sys.path.insert(0, str(_P63_DIR))

from induction_cadre_surface import (
    ErreurInductionSurface,
    induire_cadre_surface,
    tokeniser_phrase,
    verifier_phrase,
)


@dataclass(frozen=True)
class GroupeLongueur:
    longueur: int
    nombre_train: int
    statut: str
    groupes_ancrage: tuple[tuple[int, ...], ...]
    vocabulaires_ancrage: tuple[tuple[str, ...], ...]


@dataclass(frozen=True)
class RapportMultiLongueur:
    groupes: tuple[GroupeLongueur, ...]
    nombre_train_total: int
    controles: tuple[dict, ...]

    def vers_dict(self) -> dict:
        return {
            "nombre_train_total": self.nombre_train_total,
            "groupes": [
                {
                    "longueur": g.longueur,
                    "nombre_train": g.nombre_train,
                    "statut": g.statut,
                    "groupes_ancrage": [list(x) for x in g.groupes_ancrage],
                    "vocabulaires_ancrage": [list(x) for x in g.vocabulaires_ancrage],
                }
                for g in self.groupes
            ],
            "controles": list(self.controles),
            "interpretation": (
                "Modèles de surface indépendants par longueur ; aucune "
                "grammaticalité ni signification n'est déterminée."
            ),
        }


def analyser_corpus_multilongueur(
    phrases_train: Iterable[str],
    controles: Sequence[dict] = (),
) -> RapportMultiLongueur:
    train = list(phrases_train)
    if not train:
        raise ValueError("train_vide")

    partitions = defaultdict(list)
    for phrase in train:
        partitions[len(tokeniser_phrase(phrase))].append(phrase)

    modeles = {}
    groupes = []
    for longueur in sorted(partitions):
        phrases = partitions[longueur]
        if len(phrases) < 2:
            groupes.append(GroupeLongueur(
                longueur=longueur,
                nombre_train=len(phrases),
                statut="DONNEES_INSUFFISANTES",
                groupes_ancrage=(),
                vocabulaires_ancrage=(),
            ))
            continue
        cadre = induire_cadre_surface(phrases)
        modeles[longueur] = cadre
        groupes.append(GroupeLongueur(
            longueur=longueur,
            nombre_train=len(phrases),
            statut="MODELE_INDUIT",
            groupes_ancrage=cadre.groupes_ancrage,
            vocabulaires_ancrage=cadre.vocabulaires_ancrage,
        ))

    details = []
    ids = set()
    for controle in controles:
        if not isinstance(controle, dict):
            raise ValueError("controle_invalide")
        identifiant = controle.get("id")
        phrase = controle.get("phrase")
        if not isinstance(identifiant, str) or not identifiant.strip():
            raise ValueError("id_controle_invalide")
        if identifiant in ids:
            raise ValueError("id_controle_duplique")
        ids.add(identifiant)
        if not isinstance(phrase, str) or not phrase.strip():
            raise ValueError("phrase_controle_invalide")
        longueur = len(tokeniser_phrase(phrase))
        cadre = modeles.get(longueur)
        if cadre is None:
            details.append({
                "id": identifiant,
                "longueur": longueur,
                "statut": "LONGUEUR_NON_APPRISE",
                "raisons": ["aucun_modele_avec_au_moins_deux_phrases_train"],
            })
        else:
            resultat = verifier_phrase(cadre, phrase)
            details.append({
                "id": identifiant,
                "longueur": longueur,
                "statut": resultat["statut"],
                "raisons": resultat.get("raisons", []),
                "positions_ouvertes": resultat.get("positions_ouvertes", []),
            })

    return RapportMultiLongueur(
        groupes=tuple(groupes),
        nombre_train_total=len(train),
        controles=tuple(details),
    )
