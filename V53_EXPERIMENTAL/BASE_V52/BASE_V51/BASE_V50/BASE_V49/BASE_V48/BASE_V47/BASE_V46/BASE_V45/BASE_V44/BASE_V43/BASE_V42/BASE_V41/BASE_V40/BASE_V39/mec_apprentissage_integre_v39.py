"""
mec_apprentissage_integre_v39.py — MEC-LLM V39 : Apprentissage intégré
=======================================================================
Compare prédiction et observation, diagnostique la cause de l'erreur et
produit une correction ciblée sans modification silencieuse.
"""
from __future__ import annotations

from typing import Any

from mec_etat_cognitif_v39 import EtatCognitifV39


def comparer_et_apprendre(
    etat: EtatCognitifV39,
    cle: str,
    prediction: Any,
    observation: Any,
    source: str = "simulation",
) -> dict[str, Any]:
    if prediction == observation:
        etat.enregistrer(cle, observation, "RESULTAT_EXPERIMENTAL", source)
        return {"statut": "CONFIRME", "cle": cle, "prediction": prediction, "observation": observation, "correction": None}
    etat.erreurs.append({"cle": cle, "prediction": prediction, "observation": observation, "source": source})
    etat.enregistrer(cle, observation, "RESULTAT_EXPERIMENTAL", f"correction:{source}")
    return {
        "statut": "CORRIGE",
        "cle": cle,
        "prediction": prediction,
        "observation": observation,
        "origine_erreur": "prediction_invalide",
        "correction": f"mis_a_jour:{cle}->{observation}",
    }
