# -*- coding: utf-8 -*-
"""D5-P62 — comparaison de stratégies de révision face aux contradictions.

TRAIN construit les règles initiales. REVISION est un lot séparé et explicitement
utilisé par la stratégie de réapprentissage. TEST reste intact jusqu'à l'évaluation.
Les labels sont des annotations externes ; aucune extraction de texte n'est faite.
"""
from __future__ import annotations

from typing import Any, Iterable
from inducteur_regles import appliquer_regles, induire_regles
from audit_contre_exemples import auditer_contre_exemples, _valider_exemples


class ErreurComparaison(ValueError):
    """Partitions ou paramètres invalides."""


def _predire(regles, exemples):
    return [appliquer_regles(regles, ex["features"]) for ex in exemples]


def _mesurer(predictions, exemples, *, cout_fausse_affirmation=5.0,
             cout_abstention=1.0):
    if len(predictions) != len(exemples):
        raise ErreurComparaison("Le nombre de prédictions doit correspondre à TEST.")
    if cout_fausse_affirmation < 0 or cout_abstention < 0:
        raise ErreurComparaison("Les coûts doivent être positifs ou nuls.")
    corrects = erreurs = abstentions = conflits = 0
    details = []
    for pred, ex in zip(predictions, exemples):
        statut = pred["status"]
        if statut == "abstain":
            abstentions += 1
            issue = "ABSTENTION"
        elif statut == "conflict":
            conflits += 1
            erreurs += 1
            issue = "CONFLIT"
        elif pred["label"] == ex["label"]:
            corrects += 1
            issue = "CORRECT"
        else:
            erreurs += 1
            issue = "FAUSSE_AFFIRMATION"
        details.append({"attendu": ex["label"], "prediction": pred, "issue": issue})
    total = len(exemples)
    cout = erreurs * cout_fausse_affirmation + abstentions * cout_abstention
    return {
        "total": total,
        "corrects": corrects,
        "erreurs": erreurs,
        "fausses_affirmations_et_conflits": erreurs,
        "abstentions": abstentions,
        "couverture": (total - abstentions - conflits) / total if total else 0.0,
        "exactitude_sur_predictions": corrects / (total - abstentions - conflits)
            if total - abstentions - conflits else None,
        "cout_total": cout,
        "cout_moyen": cout / total if total else 0.0,
        "details": details,
    }


def comparer_strategies(train: Iterable[dict[str, Any]],
                        revision: Iterable[dict[str, Any]],
                        test: Iterable[dict[str, Any]], *,
                        support_minimal: int = 2,
                        precision_minimale: float = 1.0,
                        max_conditions: int = 2,
                        cout_fausse_affirmation: float = 5.0,
                        cout_abstention: float = 1.0) -> dict[str, Any]:
    """Compare trois politiques. TEST n'intervient jamais dans l'apprentissage."""
    train = _valider_exemples(train, "TRAIN")
    revision = _valider_exemples(revision, "REVISION")
    test = _valider_exemples(test, "TEST")
    ids_train, ids_revision, ids_test = map(
        lambda groupe: set(map(id, groupe)), (train, revision, test)
    )
    if ids_train & ids_revision or ids_train & ids_test or ids_revision & ids_test:
        raise ErreurComparaison("Une même instance ne peut appartenir à deux partitions.")

    regles_initiales = induire_regles(
        train, support_minimal=support_minimal,
        precision_minimale=precision_minimale, max_conditions=max_conditions,
    )
    audit = auditer_contre_exemples(regles_initiales, revision)
    regles_strictes = audit["regles_actives_non_validees"]

    # Politique 1 : invalider toute règle contredite, donc s'abstenir si nécessaire.
    pred_strict = _predire(regles_strictes, test)

    # Politique 2 : conserver les règles, mais signaler explicitement le risque.
    pred_signale = _predire(regles_initiales, test)

    # Politique 3 : réinduction sur TRAIN + REVISION, sans jamais utiliser TEST.
    regles_revisees = induire_regles(
        train + revision, support_minimal=support_minimal,
        precision_minimale=precision_minimale, max_conditions=max_conditions,
    )
    pred_revise = _predire(regles_revisees, test)

    return {
        "protocole": "COMPARAISON_REVISION_TRAIN_REVISION_TEST_SEPARES",
        "tailles": {"train": len(train), "revision": len(revision), "test": len(test)},
        "strategies": {
            "rejet_strict_et_abstention": _mesurer(
                pred_strict, test, cout_fausse_affirmation=cout_fausse_affirmation,
                cout_abstention=cout_abstention),
            "maintien_signale_non_recommande": _mesurer(
                pred_signale, test, cout_fausse_affirmation=cout_fausse_affirmation,
                cout_abstention=cout_abstention),
            "reinduction_train_plus_revision": _mesurer(
                pred_revise, test, cout_fausse_affirmation=cout_fausse_affirmation,
                cout_abstention=cout_abstention),
        },
        "audit_regles_initiales": audit["journal"],
        "nombre_regles_revisees": len(regles_revisees),
        "test_utilise_pour_apprentissage": False,
        "limites": [
            "Les caractéristiques et labels sont fournis sous forme structurée.",
            "La réinduction utilise explicitement les annotations de REVISION.",
            "TEST n'est utilisé que pour mesurer les stratégies après leur construction.",
            "Un meilleur score sur un petit TEST synthétique ne démontre pas une généralisation réelle.",
            "Le coût dépend des valeurs choisies et doit être fixé avant l'expérience.",
        ],
    }
