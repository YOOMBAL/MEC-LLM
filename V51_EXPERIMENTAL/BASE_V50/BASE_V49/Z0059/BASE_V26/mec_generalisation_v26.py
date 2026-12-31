"""
mec_generalisation_v26.py — MEC-LLM V26, Expérience D (Généralisation scellée)
===============================================================================
Protocole strict en 7 étapes :
  A. Apprentissage (aucune réponse de test accessible).
  B. Fermeture de la mémoire d'apprentissage.
  C. Prédictions sur les données inédites.
  D. Enregistrement et empreinte SHA-256 des prédictions.
  E. Révélation des réponses de référence.
  F. Calcul des métriques.
  G. Analyse des erreurs.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any

from mec_acquisition_v26 import AcquisitionV26
from mec_questions_v26 import RepondeurV26


def executer_protocole_d(
    faits_apprentissage: list[tuple[str, str, str]],
    requetes_test: list[tuple[str, str, str]],
    verites_reference: dict[tuple[str, str, str], str],
) -> dict[str, Any]:
    """Exécute le protocole A -> G avec scellement SHA-256 avant révélation."""
    # A. Apprentissage
    acq = AcquisitionV26()
    for s, r, o in faits_apprentissage:
        acq.acquerir_fait(s, r, o, provenance="apprentissage_D")

    # B. Fermeture de la mémoire d'apprentissage (snapshot immuable)
    ids_apprentissage = sorted(f.id for f in acq.moteur.memoire.tous())

    # C. Prédictions sur les requêtes inédites (sans jamais lire verites_reference)
    rep = RepondeurV26(acq)
    predictions: list[dict[str, Any]] = []
    for s, r, o in requetes_test:
        r_q = rep.questionner(s, r, o)
        predictions.append({
            "sujet": s,
            "relation": r,
            "objet": o,
            "statut": r_q["statut"],
            "resultat": r_q["resultat"],
            "regle": r_q["regle"],
            "premices": r_q["premices"],
        })

    # D. Scellement SHA-256 des prédictions AVANT révélation
    payload = json.dumps(predictions, ensure_ascii=False, sort_keys=True).encode("utf-8")
    empreinte_predictions = hashlib.sha256(payload).hexdigest()

    # E. Révélation des vérités de référence (et vérification mémoire inchangée)
    ids_apres = sorted(f.id for f in acq.moteur.memoire.tous())
    memoire_intacte = (ids_apprentissage == ids_apres)

    # F. Calcul des métriques
    tp = fp = fn = abstentions = contradictions = 0
    erreurs: list[dict[str, Any]] = []
    for pred in predictions:
        cle = (pred["sujet"], pred["relation"], pred["objet"])
        attendu = verites_reference[cle]
        st = pred["statut"]
        if st in ("INCONNU", "A_VERIFIER", "AMBIGU"):
            abstentions += 1
            if attendu == "VRAI":
                fn += 1
        elif st == "CONTREDIT":
            contradictions += 1
            if attendu == "VRAI":
                erreurs.append({"cle": cle, "statut": st, "attendu": attendu})
        elif st in ("ACQUIS", "DEDUIT"):
            if attendu == "VRAI":
                tp += 1
            else:
                fp += 1
                erreurs.append({"cle": cle, "statut": st, "attendu": attendu})

    total = len(predictions)
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    rappel = tp / (tp + fn) if (tp + fn) else 0.0

    return {
        "empreinte_predictions_sha256": empreinte_predictions,
        "memoire_intacte": memoire_intacte,
        "metriques": {
            "total": total,
            "vrais_positifs": tp,
            "faux_positifs": fp,
            "faux_negatifs": fn,
            "abstentions": abstentions,
            "contradictions_detectees": contradictions,
            "precision": round(precision, 4),
            "rappel": round(rappel, 4),
            "taux_abstention": round(abstentions / total, 4) if total else 0.0,
            "taux_fausses_deductions": round(fp / total, 4) if total else 0.0,
        },
        "predictions": predictions,
        "erreurs": erreurs,
    }
