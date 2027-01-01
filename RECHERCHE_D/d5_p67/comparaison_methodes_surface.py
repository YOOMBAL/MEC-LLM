# -*- coding: utf-8 -*-
"""D5-P67 — comparaison contrôlée de signatures de surface.

P63 et P66 apprennent exclusivement à partir du TRAIN brut.
Les contrôles et leurs étiquettes de protocole ne sont consultés qu'après
l'induction. Les étiquettes signifient seulement « signature de surface
présente/absente selon le protocole », jamais grammaticalité.
"""
from __future__ import annotations

from pathlib import Path
import hashlib
import json
import sys
from typing import Sequence

_D5_DIR = Path(__file__).resolve().parent.parent
for _module_dir in (_D5_DIR / "d5_p63", _D5_DIR / "d5_p66"):
    if str(_module_dir) not in sys.path:
        sys.path.insert(0, str(_module_dir))

from induction_cadre_surface import induire_cadre_surface, verifier_phrase
from motifs_locaux import induire_motifs_locaux, rechercher_motifs


ETIQUETTES = {"signature_presente", "signature_absente"}


def _mesures(attendus: list[str], predictions: list[str]) -> dict:
    if len(attendus) != len(predictions) or not attendus:
        raise ValueError("serie_de_mesures_invalide")
    tp = sum(a == "signature_presente" and p == "signature_presente"
             for a, p in zip(attendus, predictions))
    tn = sum(a == "signature_absente" and p == "signature_absente"
             for a, p in zip(attendus, predictions))
    fp = sum(a == "signature_absente" and p == "signature_presente"
             for a, p in zip(attendus, predictions))
    fn = sum(a == "signature_presente" and p == "signature_absente"
             for a, p in zip(attendus, predictions))
    precision = tp / (tp + fp) if tp + fp else 0.0
    rappel = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * rappel / (precision + rappel) if precision + rappel else 0.0
    return {
        "exactitude": (tp + tn) / len(attendus),
        "precision": precision,
        "rappel": rappel,
        "f1": f1,
        "vrais_positifs": tp,
        "vrais_negatifs": tn,
        "faux_positifs": fp,
        "faux_negatifs": fn,
        "nombre": len(attendus),
    }


def comparer_methodes_surface(
    phrases_train: Sequence[str],
    controles: Sequence[dict],
) -> dict:
    train = list(phrases_train)
    tests = list(controles)
    if len(train) < 2:
        raise ValueError("train_insuffisant")
    if not tests:
        raise ValueError("controles_absents")
    ids = set()
    for c in tests:
        if not isinstance(c, dict):
            raise ValueError("controle_invalide")
        identifiant, phrase, attendu = c.get("id"), c.get("phrase"), c.get("attendu")
        if not isinstance(identifiant, str) or not identifiant.strip() or identifiant in ids:
            raise ValueError("id_controle_invalide_ou_duplique")
        ids.add(identifiant)
        if not isinstance(phrase, str) or not phrase.strip():
            raise ValueError("phrase_controle_invalide")
        if attendu not in ETIQUETTES:
            raise ValueError("etiquette_protocole_invalide")

    # Apprentissage terminé avant toute consultation des contrôles.
    cadre = induire_cadre_surface(train)
    motifs = induire_motifs_locaux(
        train, longueur_minimale=1, longueur_maximale=2, support_minimal=2
    )

    attendus = [c["attendu"] for c in tests]
    pred_cadre = []
    pred_motifs = []
    details = []
    for c in tests:
        rc = verifier_phrase(cadre, c["phrase"])
        rm = rechercher_motifs(motifs, c["phrase"])
        pred_cadre.append(
            "signature_presente"
            if rc["statut"] == "COMPATIBLE_CADRE_SURFACE"
            else "signature_absente"
        )
        pred_motifs.append(
            "signature_presente"
            if rm["motifs_presents"]
            else "signature_absente"
        )
        details.append({
            "id": c["id"],
            "attendu_protocole": c["attendu"],
            "prediction_cadre_P63": pred_cadre[-1],
            "prediction_motifs_P66": pred_motifs[-1],
            "statut_brut_P63": rc["statut"],
            "motifs_retrouves_P66": rm["motifs_presents"],
        })

    # Baselines transparentes : prédire toujours une classe.
    # La classe majoritaire est calculée sur les étiquettes des contrôles
    # uniquement pour un diagnostic descriptif, pas comme modèle entraîné.
    n_pos = attendus.count("signature_presente")
    n_neg = attendus.count("signature_absente")
    classe_majoritaire = (
        "signature_presente" if n_pos > n_neg else "signature_absente"
    )
    pred_majoritaire = [classe_majoritaire] * len(tests)
    pred_toujours_pos = ["signature_presente"] * len(tests)
    pred_toujours_neg = ["signature_absente"] * len(tests)

    resultats = {
        "cadre_P63": _mesures(attendus, pred_cadre),
        "motifs_P66": _mesures(attendus, pred_motifs),
        "baseline_majoritaire_oracle_diagnostic": _mesures(attendus, pred_majoritaire),
        "baseline_toujours_positive": _mesures(attendus, pred_toujours_pos),
        "baseline_toujours_negative": _mesures(attendus, pred_toujours_neg),
    }
    brut = "\n".join(train)
    return {
        "nombre_train": len(train),
        "nombre_controles": len(tests),
        "empreinte_train_sha256": hashlib.sha256(brut.encode("utf-8")).hexdigest(),
        "resultats": resultats,
        "details": details,
        "limites": [
            "Les contrôles sont construits manuellement et restent synthétiques.",
            "Les étiquettes décrivent une signature de surface définie par le protocole, pas la grammaticalité.",
            "La baseline majoritaire utilise les étiquettes de contrôle : c'est un oracle diagnostique, pas une baseline déployable.",
            "P63 et P66 n'apprennent ni sens, ni rôles sémantiques, ni catégories grammaticales.",
        ],
    }
