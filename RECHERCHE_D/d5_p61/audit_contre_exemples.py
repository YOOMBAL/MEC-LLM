# -*- coding: utf-8 -*-
"""D5-P61 — audit des règles induites face aux contre-exemples.

Le module ne réapprend pas automatiquement sur les contre-exemples.
Il conserve les règles d'origine, invalide celles qui prédisent une classe
contraire à une annotation contradictoire, et produit un journal explicite.
Les annotations restent des labels externes : ce n'est pas une découverte
autonome depuis du texte brut.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable
import hashlib
import json

from inducteur_regles import RegleCandidate, appliquer_regles, induire_regles


class ErreurAudit(ValueError):
    """Entrées incompatibles avec le contrat d'audit."""


@dataclass(frozen=True)
class DecisionRegle:
    empreinte: str
    label: str
    statut: str
    raison: str
    contre_exemples: tuple[str, ...]


def _valider_exemples(exemples: Iterable[dict[str, Any]], nom: str):
    donnees = list(exemples)
    if not donnees:
        raise ErreurAudit(f"{nom} ne peut pas être vide.")
    for i, ex in enumerate(donnees, 1):
        if not isinstance(ex, dict) or set(ex) != {"features", "label"}:
            raise ErreurAudit(f"{nom}[{i}] doit contenir exactement features et label.")
        if not isinstance(ex["features"], dict) or not ex["features"]:
            raise ErreurAudit(f"{nom}[{i}] : features non vides requises.")
        if not isinstance(ex["label"], str) or not ex["label"].strip():
            raise ErreurAudit(f"{nom}[{i}] : label textuel non vide requis.")
        for cle, valeur in ex["features"].items():
            if not isinstance(cle, str) or not cle.strip():
                raise ErreurAudit(f"{nom}[{i}] : attribut invalide.")
            if isinstance(valeur, (dict, list, set)):
                raise ErreurAudit(f"{nom}[{i}] : valeur non scalaire.")
    return donnees


def empreinte_regle(regle: RegleCandidate) -> str:
    """Empreinte stable du contenu logique d'une règle."""
    contenu = {
        "label": regle.label,
        "conditions": [
            {"attribut": c.attribut, "valeur": c.valeur}
            for c in regle.conditions
        ],
    }
    brut = json.dumps(contenu, ensure_ascii=False, sort_keys=True, default=repr)
    return hashlib.sha256(brut.encode("utf-8")).hexdigest()


def auditer_contre_exemples(
    regles: Iterable[RegleCandidate],
    contre_exemples: Iterable[dict[str, Any]],
) -> dict[str, Any]:
    """Invalide toute règle contredite ; aucune règle n'est réécrite ni apprise."""
    liste_regles = list(regles)
    exemples = _valider_exemples(contre_exemples, "CONTRE_EXEMPLES")
    decisions: list[DecisionRegle] = []

    for regle in liste_regles:
        contradicteurs = [
            str(i)
            for i, ex in enumerate(exemples, 1)
            if regle.correspond(ex["features"]) and ex["label"] != regle.label
        ]
        if contradicteurs:
            statut = "REJETEE_CONTRE_EXEMPLE"
            raison = "Au moins une observation applicable porte un label contraire."
        else:
            statut = "NON_CONTREDITE_NON_VALIDEE"
            raison = (
                "Aucun contre-exemple fourni ne contredit cette règle ; "
                "cela ne constitue pas une validation."
            )
        decisions.append(DecisionRegle(
            empreinte=empreinte_regle(regle),
            label=regle.label,
            statut=statut,
            raison=raison,
            contre_exemples=tuple(contradicteurs),
        ))

    actives = [
        r for r, d in zip(liste_regles, decisions)
        if d.statut == "NON_CONTREDITE_NON_VALIDEE"
    ]
    return {
        "protocole": "AUDIT_CONTRE_EXEMPLES_SANS_REAPPRENTISSAGE",
        "nombre_regles_initiales": len(liste_regles),
        "nombre_regles_non_contredites": len(actives),
        "nombre_regles_rejetees": len(liste_regles) - len(actives),
        "regles_actives_non_validees": actives,
        "journal": [
            {
                "empreinte": d.empreinte,
                "label": d.label,
                "statut": d.statut,
                "raison": d.raison,
                "indices_contre_exemples": list(d.contre_exemples),
            }
            for d in decisions
        ],
        "limites": [
            "Les contre-exemples sont des annotations externes structurées.",
            "Le module invalide mais ne découvre pas automatiquement une règle de remplacement.",
            "Une règle non contredite n'est pas pour autant validée.",
            "Aucune extraction de caractéristiques depuis le français brut n'est réalisée.",
        ],
    }


def apprendre_puis_auditer(
    train: Iterable[dict[str, Any]],
    contre_exemples: Iterable[dict[str, Any]],
    *,
    support_minimal: int = 2,
    precision_minimale: float = 1.0,
    max_conditions: int = 2,
) -> dict[str, Any]:
    """Apprend uniquement sur TRAIN puis audite sur un lot distinct."""
    apprentissage = _valider_exemples(train, "TRAIN")
    contradictoires = _valider_exemples(contre_exemples, "CONTRE_EXEMPLES")
    regles = induire_regles(
        apprentissage,
        support_minimal=support_minimal,
        precision_minimale=precision_minimale,
        max_conditions=max_conditions,
    )
    audit = auditer_contre_exemples(regles, contradictoires)
    return {
        **audit,
        "taille_train": len(apprentissage),
        "taille_contre_exemples": len(contradictoires),
        "reapprentissage_effectue": False,
        "predictions_apres_audit": [
            appliquer_regles(audit["regles_actives_non_validees"], ex["features"])
            for ex in contradictoires
        ],
    }
