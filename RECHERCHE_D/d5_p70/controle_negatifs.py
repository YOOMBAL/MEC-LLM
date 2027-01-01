# -*- coding: utf-8 -*-
"""D5-P70 — contrôles négatifs et baseline de fréquence.

Les annotations de paires sont transmises uniquement au scorer, après calcul
des profils. Elles ne sont jamais fournies à l'inducteur distributionnel.
"""
from __future__ import annotations

from collections import Counter
from pathlib import Path
import sys
from typing import Iterable

_D5_DIR = Path(__file__).resolve().parent.parent
_P63_DIR = _D5_DIR / "d5_p63"
_P69_DIR = _D5_DIR / "d5_p69"
for _path in (_P63_DIR, _P69_DIR):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

from induction_cadre_surface import tokeniser_phrase
from stabilite_distributionnelle import evaluer_stabilite, ErreurStabilite


class ErreurControle(ValueError):
    pass


def _mesures(references: list[dict], predictions: dict[tuple[str, str], bool]) -> dict:
    tp = fp = tn = fn = 0
    for ref in references:
        cle = tuple(sorted((ref["forme_a"], ref["forme_b"])))
        attendu = ref["attendu"]
        obtenu = predictions[cle]
        if attendu and obtenu:
            tp += 1
        elif not attendu and obtenu:
            fp += 1
        elif not attendu and not obtenu:
            tn += 1
        else:
            fn += 1
    precision = tp / (tp + fp) if tp + fp else 0.0
    rappel = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * rappel / (precision + rappel) if precision + rappel else 0.0
    total = tp + fp + tn + fn
    return {
        "exactitude": (tp + tn) / total if total else 0.0,
        "precision": precision,
        "rappel": rappel,
        "f1": f1,
        "matrice_confusion": {"vp": tp, "fp": fp, "vn": tn, "fn": fn},
        "nombre_paires": total,
    }


def evaluer_controles_negatifs(
    phrases_train: Iterable[str],
    phrases_test: Iterable[str],
    paires_reference: Iterable[dict],
    *,
    seuil_contextuel: float = 0.5,
    seuil_frequence: float = 0.75,
) -> dict:
    """Compare le Jaccard contextuel TEST à une baseline fondée sur les fréquences TEST."""
    for nom, seuil in (("contextuel", seuil_contextuel), ("frequence", seuil_frequence)):
        if not isinstance(seuil, (int, float)) or not 0 <= seuil <= 1:
            raise ErreurControle(f"seuil_{nom}_invalide")

    references = list(paires_reference)
    if not references:
        raise ErreurControle("paires_reference_vides")
    vus = set()
    for ref in references:
        if not isinstance(ref, dict):
            raise ErreurControle("reference_invalide")
        a, b, attendu = ref.get("forme_a"), ref.get("forme_b"), ref.get("attendu")
        if not isinstance(a, str) or not a or not isinstance(b, str) or not b or a == b:
            raise ErreurControle("formes_reference_invalides")
        if type(attendu) is not bool:
            raise ErreurControle("attendu_doit_etre_booleen")
        cle = tuple(sorted((a, b)))
        if cle in vus:
            raise ErreurControle("paire_reference_dupliquee")
        vus.add(cle)

    train = list(phrases_train)
    test = list(phrases_test)
    try:
        stabilite = evaluer_stabilite(train, test)
    except ErreurStabilite as exc:
        raise ErreurControle(str(exc)) from exc

    scores_test = {
        tuple(sorted((p["forme_a"], p["forme_b"]))): p["similarite_test"]
        for p in stabilite.paires
    }
    tokens_test = [
        token
        for phrase in test
        for token in tokeniser_phrase(phrase)
    ]
    frequences = Counter(tokens_test)
    predictions_contextuelles = {}
    predictions_frequence = {}
    details = []

    for ref in references:
        a, b = ref["forme_a"], ref["forme_b"]
        cle = tuple(sorted((a, b)))
        if cle not in scores_test:
            raise ErreurControle(f"paire_non_evaluable:{a}:{b}")
        if frequences[a] == 0 or frequences[b] == 0:
            raise ErreurControle(f"forme_absente_test:{a}:{b}")
        score_ctx = scores_test[cle]
        score_freq = min(frequences[a], frequences[b]) / max(frequences[a], frequences[b])
        predictions_contextuelles[cle] = score_ctx >= seuil_contextuel
        predictions_frequence[cle] = score_freq >= seuil_frequence
        details.append({
            "forme_a": a,
            "forme_b": b,
            "attendu": ref["attendu"],
            "similarite_contextuelle_test": score_ctx,
            "similarite_frequence_test": score_freq,
            "prediction_contextuelle": predictions_contextuelles[cle],
            "prediction_frequence": predictions_frequence[cle],
        })

    return {
        "mesures_contextuelles": _mesures(references, predictions_contextuelles),
        "mesures_baseline_frequence": _mesures(references, predictions_frequence),
        "details": details,
        "seuil_contextuel": seuil_contextuel,
        "seuil_frequence": seuil_frequence,
        "empreinte_train": stabilite.empreinte_train,
        "empreinte_test": stabilite.empreinte_test,
        "statut": "CONTROLES_SYNTHETIQUES_ANNOTES_EXTERIEUREMENT",
        "limite": "Les paires de référence sont des annotations de protocole artificielles, pas une vérité linguistique indépendante.",
    }
