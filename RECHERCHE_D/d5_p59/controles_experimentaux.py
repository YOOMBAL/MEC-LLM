# -*- coding: utf-8 -*-
"""D5-P59 — contrôles négatifs et baselines minimales.

Outils génériques pour comparer des prédictions à une référence sans
confondre couverture, abstention et exactitude. Aucun accès au réseau,
aucune persistance et aucune promotion automatique de règles.
"""
from __future__ import annotations

from collections import Counter
import random
from typing import Any, Iterable, Sequence


class ErreurControle(ValueError):
    """Entrée incompatible avec le contrat des contrôles."""


def _valider_labels(labels: Iterable[str]) -> list[str]:
    resultat = list(labels)
    if not resultat:
        raise ErreurControle("Au moins un label est requis.")
    if any(not isinstance(x, str) or not x.strip() for x in resultat):
        raise ErreurControle("Chaque label doit être un texte non vide.")
    return resultat


def baseline_majoritaire(labels_train: Iterable[str]) -> str:
    """Retourne la classe majoritaire de TRAIN ; égalités résolues par ordre lexical."""
    labels = _valider_labels(labels_train)
    comptes = Counter(labels)
    maximum = max(comptes.values())
    return sorted(label for label, n in comptes.items() if n == maximum)[0]


def permuter_labels_controle(labels: Sequence[str], *, seed: int) -> list[str]:
    """Produit un contrôle négatif reproductible en conservant les fréquences."""
    valeurs = _valider_labels(labels)
    if type(seed) is not int:
        raise ErreurControle("seed doit être un entier.")
    resultat = valeurs.copy()
    random.Random(seed).shuffle(resultat)
    return resultat


def mesurer_predictions(attendus: Iterable[str],
                         predictions: Iterable[str | None]) -> dict[str, Any]:
    """Mesure exactitude globale, couverture et exactitude sélective.

    None signifie abstention. Les prédictions doivent être alignées par index.
    """
    refs = _valider_labels(attendus)
    preds = list(predictions)
    if len(refs) != len(preds):
        raise ErreurControle("Le nombre de prédictions doit égaler celui des références.")
    if any(x is not None and (not isinstance(x, str) or not x.strip()) for x in preds):
        raise ErreurControle("Une prédiction doit être un texte non vide ou None.")

    couverts = [(r, p) for r, p in zip(refs, preds) if p is not None]
    corrects = sum(r == p for r, p in couverts)
    abstentions = len(refs) - len(couverts)
    return {
        "total": len(refs),
        "corrects": corrects,
        "erreurs": len(couverts) - corrects,
        "abstentions": abstentions,
        "couverture": len(couverts) / len(refs),
        "exactitude_globale": corrects / len(refs),
        "exactitude_selective": corrects / len(couverts) if couverts else None,
    }
