# -*- coding: utf-8 -*-
"""D5-P57 — inducteur expérimental de règles symboliques interprétables.

Entrée : observations structurées (attributs -> valeurs) et labels fournis.
Sortie : conjonctions attribut=valeur candidates, avec preuves et limites.

Ce module n'extrait PAS les attributs du langage naturel. Il isole l'étape
d'induction pour pouvoir tester séparément l'extraction des caractéristiques.
Aucune règle produite n'est automatiquement promue dans la base MEC-LLM.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from itertools import combinations
from math import prod
from typing import Any, Iterable


class ErreurInduction(ValueError):
    """Données ou paramètres incompatibles avec le contrat d'induction."""


@dataclass(frozen=True)
class Condition:
    attribut: str
    valeur: Any


@dataclass(frozen=True)
class RegleCandidate:
    label: str
    conditions: tuple[Condition, ...]
    support: int
    corrects: int
    precision: float
    couverture: float

    def correspond(self, observation: dict[str, Any]) -> bool:
        return all(
            condition.attribut in observation
            and observation[condition.attribut] == condition.valeur
            for condition in self.conditions
        )

    def vers_dict(self) -> dict[str, Any]:
        return {
            "label": self.label,
            "conditions": [
                {"attribut": c.attribut, "valeur": c.valeur}
                for c in self.conditions
            ],
            "support": self.support,
            "corrects": self.corrects,
            "precision": self.precision,
            "couverture": self.couverture,
        }


def _valider_exemples(exemples: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    resultat = list(exemples)
    if not resultat:
        raise ErreurInduction("Au moins un exemple est requis.")
    for i, exemple in enumerate(resultat, 1):
        if not isinstance(exemple, dict):
            raise ErreurInduction(f"Exemple {i} : objet attendu.")
        if set(exemple) != {"features", "label"}:
            raise ErreurInduction(f"Exemple {i} : champs features et label requis.")
        features = exemple["features"]
        label = exemple["label"]
        if not isinstance(features, dict) or not features:
            raise ErreurInduction(f"Exemple {i} : features doit être un objet non vide.")
        if not isinstance(label, str) or not label.strip():
            raise ErreurInduction(f"Exemple {i} : label textuel non vide requis.")
        for cle, valeur in features.items():
            if not isinstance(cle, str) or not cle.strip():
                raise ErreurInduction(f"Exemple {i} : nom d'attribut invalide.")
            if isinstance(valeur, (dict, list, set)):
                raise ErreurInduction(
                    f"Exemple {i} : valeur non scalaire pour {cle!r}."
                )
    return resultat


def induire_regles(exemples: Iterable[dict[str, Any]], *,
                   max_conditions: int = 2,
                   support_minimal: int = 2,
                   precision_minimale: float = 0.8,
                   max_candidats: int = 10000) -> list[RegleCandidate]:
    """Énumère des conjonctions sur TRAIN, avec plafond anti-explosion combinatoire."""
    donnees = _valider_exemples(exemples)
    if type(max_conditions) is not int or max_conditions < 1:
        raise ErreurInduction("max_conditions doit être un entier >= 1.")
    if type(support_minimal) is not int or support_minimal < 1:
        raise ErreurInduction("support_minimal doit être un entier >= 1.")
    if type(max_candidats) is not int or max_candidats < 1:
        raise ErreurInduction("max_candidats doit être un entier >= 1.")
    if (
        isinstance(precision_minimale, bool)
        or not isinstance(precision_minimale, (int, float))
        or not 0 <= precision_minimale <= 1
    ):
        raise ErreurInduction("precision_minimale doit être comprise entre 0 et 1.")

    labels = sorted({x["label"] for x in donnees})
    attributs = sorted({k for x in donnees for k in x["features"]})
    valeurs: dict[str, list[Any]] = {
        attribut: sorted(
            {x["features"][attribut] for x in donnees if attribut in x["features"]},
            key=lambda x: (type(x).__name__, repr(x)),
        )
        for attribut in attributs
    }
    total_par_label = Counter(x["label"] for x in donnees)

    # Estimation exacte du nombre de combinaisons attribut/valeur à examiner.
    # On refuse avant toute énumération si le budget est dépassé.
    budget_estime = 0
    for taille in range(1, min(max_conditions, len(attributs)) + 1):
        for noms in combinations(attributs, taille):
            budget_estime += prod(len(valeurs[nom]) for nom in noms)
            if budget_estime > max_candidats:
                raise ErreurInduction(
                    f"Espace de recherche trop grand ({budget_estime} candidats "
                    f"estimés, plafond {max_candidats}). Réduire les attributs/"
                    "valeurs ou augmenter explicitement max_candidats."
                )

    candidates: dict[tuple[str, tuple[tuple[str, str], ...]], RegleCandidate] = {}

    for taille in range(1, min(max_conditions, len(attributs)) + 1):
        for noms_attributs in combinations(attributs, taille):
            espaces = [valeurs[nom] for nom in noms_attributs]
            # Produit cartésien sans dépendance externe.
            combinaisons: list[tuple[Any, ...]] = [()]
            for espace in espaces:
                combinaisons = [prefixe + (v,) for prefixe in combinaisons for v in espace]
            for vals in combinaisons:
                conditions = tuple(
                    Condition(nom, val)
                    for nom, val in zip(noms_attributs, vals)
                )
                correspondants = [
                    x for x in donnees
                    if all(
                        c.attribut in x["features"]
                        and x["features"][c.attribut] == c.valeur
                        for c in conditions
                    )
                ]
                support = len(correspondants)
                if support < support_minimal:
                    continue
                pour_labels = Counter(x["label"] for x in correspondants)
                for label in labels:
                    corrects = pour_labels[label]
                    precision = corrects / support
                    if precision < precision_minimale or corrects == 0:
                        continue
                    couverture = corrects / total_par_label[label]
                    cle = (
                        label,
                        tuple((c.attribut, repr(c.valeur)) for c in conditions),
                    )
                    candidates[cle] = RegleCandidate(
                        label=label,
                        conditions=conditions,
                        support=support,
                        corrects=corrects,
                        precision=precision,
                        couverture=couverture,
                    )

    # Ordre déterministe : précision, couverture, support, puis simplicité.
    return sorted(
        candidates.values(),
        key=lambda r: (
            -r.precision, -r.couverture, -r.support,
            len(r.conditions), r.label,
            tuple((c.attribut, repr(c.valeur)) for c in r.conditions),
        ),
    )


def appliquer_regles(regles: Iterable[RegleCandidate],
                     observation: dict[str, Any]) -> dict[str, Any]:
    """Retourne une classe seulement si les règles applicables sont unanimes."""
    if not isinstance(observation, dict):
        raise ErreurInduction("L'observation doit être un objet.")
    liste_regles = list(regles)
    applicables = [r for r in liste_regles if r.correspond(observation)]
    labels = sorted({r.label for r in applicables})
    if not labels:
        return {"status": "abstain", "label": None, "rule_ids": []}
    if len(labels) > 1:
        return {
            "status": "conflict",
            "label": None,
            "candidate_labels": labels,
            "rule_ids": [liste_regles.index(r) for r in applicables],
        }
    label = labels[0]
    choisies = [r for r in applicables if r.label == label]
    return {
        "status": "predicted",
        "label": label,
        "rule_ids": [liste_regles.index(r) for r in choisies],
    }


def evaluer_sur_dev(regles: Iterable[RegleCandidate],
                    exemples_dev: Iterable[dict[str, Any]]) -> dict[str, Any]:
    """Évalue sans modifier les règles ; les données DEV ne sont jamais réapprises."""
    donnees = _valider_exemples(exemples_dev)
    liste_regles = list(regles)
    total = len(donnees)
    correct = 0
    faux = 0
    abstentions = 0
    conflits = 0
    par_label: dict[str, dict[str, int]] = {}
    for exemple in donnees:
        resultat = appliquer_regles(liste_regles, exemple["features"])
        label = exemple["label"]
        stats = par_label.setdefault(label, {"total": 0, "correct": 0, "erreurs": 0})
        stats["total"] += 1
        if resultat["status"] == "abstain":
            abstentions += 1
        elif resultat["status"] == "conflict":
            conflits += 1
            faux += 1
            stats["erreurs"] += 1
        elif resultat["label"] == label:
            correct += 1
            stats["correct"] += 1
        else:
            faux += 1
            stats["erreurs"] += 1
    return {
        "total": total,
        "correct": correct,
        "errors": faux,
        "abstentions": abstentions,
        "conflicts": conflits,
        "accuracy_all": correct / total if total else None,
        "coverage": (total - abstentions - conflits) / total if total else None,
        "by_label": par_label,
        "warning": "Évaluation DEV uniquement ; ne constitue pas une validation aveugle.",
    }
