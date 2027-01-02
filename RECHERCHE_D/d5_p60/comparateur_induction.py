# -*- coding: utf-8 -*-
"""D5-P60 — comparaison TRAIN/TEST explicite de l'induction symbolique.

Les partitions sont fournies séparément par l'appelant. Le module n'effectue
aucun découpage aléatoire, ne lit aucun fichier et ne persiste aucun résultat.
TEST n'est jamais transmis à l'inducteur.
"""
from __future__ import annotations

from pathlib import Path
import sys
from typing import Any, Sequence

_ROOT = Path(__file__).resolve().parents[1]
for _dossier in ("d5_p57", "d5_p59"):
    _chemin = str(_ROOT / _dossier)
    if _chemin not in sys.path:
        sys.path.insert(0, _chemin)

from inducteur_regles import induire_regles, appliquer_regles
from controles_experimentaux import (
    baseline_majoritaire,
    mesurer_predictions,
    permuter_labels_controle,
)


class ErreurComparaison(ValueError):
    """Partitions ou observations incompatibles."""


def _valider_partition(exemples: Sequence[dict[str, Any]], nom: str) -> list[dict[str, Any]]:
    resultat = list(exemples)
    if not resultat:
        raise ErreurComparaison(f"{nom} ne peut pas être vide.")
    for i, exemple in enumerate(resultat, 1):
        if not isinstance(exemple, dict) or set(exemple) != {"features", "label"}:
            raise ErreurComparaison(f"{nom}[{i}] doit contenir features et label.")
        if not isinstance(exemple["features"], dict) or not exemple["features"]:
            raise ErreurComparaison(f"{nom}[{i}] : features non vide requis.")
        if not isinstance(exemple["label"], str) or not exemple["label"].strip():
            raise ErreurComparaison(f"{nom}[{i}] : label non vide requis.")
    return resultat


def _predire_regles(regles, test: list[dict[str, Any]]) -> list[str | None]:
    predictions = []
    for exemple in test:
        resultat = appliquer_regles(regles, exemple["features"])
        predictions.append(
            resultat["label"] if resultat["status"] == "predicted" else None
        )
    return predictions


def comparer_train_test(
    train: Sequence[dict[str, Any]],
    test: Sequence[dict[str, Any]],
    *,
    seed_permutation: int = 23,
    support_minimal: int = 2,
    precision_minimale: float = 0.8,
    max_conditions: int = 2,
) -> dict[str, Any]:
    """Compare majorité, induction et contrôle permuté sur un TEST tenu à part."""
    apprentissage = _valider_partition(train, "TRAIN")
    evaluation = _valider_partition(test, "TEST")
    if type(seed_permutation) is not int:
        raise ErreurComparaison("seed_permutation doit être un entier.")

    attendus = [x["label"] for x in evaluation]

    # Baseline : seule la distribution de TRAIN est consultée.
    classe_majoritaire = baseline_majoritaire(x["label"] for x in apprentissage)
    pred_majorite = [classe_majoritaire] * len(evaluation)

    # Induction : seules les observations TRAIN entrent dans l'inducteur.
    regles = induire_regles(
        apprentissage,
        support_minimal=support_minimal,
        precision_minimale=precision_minimale,
        max_conditions=max_conditions,
    )
    pred_induction = _predire_regles(regles, evaluation)

    # Contrôle négatif : mêmes features TRAIN, labels permutés et seed publié.
    labels_permutes = permuter_labels_controle(
        [x["label"] for x in apprentissage], seed=seed_permutation
    )
    train_permutes = [
        {"features": x["features"], "label": label}
        for x, label in zip(apprentissage, labels_permutes)
    ]
    regles_permutes = induire_regles(
        train_permutes,
        support_minimal=support_minimal,
        precision_minimale=precision_minimale,
        max_conditions=max_conditions,
    )
    pred_permutation = _predire_regles(regles_permutes, evaluation)

    return {
        "protocole": "TRAIN_TEST_EXPLICITES_SANS_REAPPRENTISSAGE_SUR_TEST",
        "taille_train": len(apprentissage),
        "taille_test": len(evaluation),
        "seed_permutation": seed_permutation,
        "baseline_majoritaire": {
            "classe": classe_majoritaire,
            "mesures": mesurer_predictions(attendus, pred_majorite),
        },
        "induction": {
            "nombre_regles": len(regles),
            "mesures": mesurer_predictions(attendus, pred_induction),
            "predictions": pred_induction,
        },
        "controle_labels_permutes": {
            "nombre_regles": len(regles_permutes),
            "mesures": mesurer_predictions(attendus, pred_permutation),
            "predictions": pred_permutation,
        },
        "limites": [
            "Expérience sur données structurées synthétiques ; pas d'extraction depuis du texte brut.",
            "TEST est distinct de TRAIN dans cet appel, mais n'est pas un VAL indépendant ni aveugle.",
            "Une seule permutation ne constitue pas un test statistique.",
            "Une réussite montre un transfert dans ce jeu construit, pas une capacité générale.",
        ],
    }
