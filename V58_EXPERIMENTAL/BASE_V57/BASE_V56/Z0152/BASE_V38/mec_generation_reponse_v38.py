"""
mec_generation_reponse_v38.py — MEC-LLM V38 : Génération de réponses
=====================================================================
Produit des réponses françaises claires à partir de structures vérifiées
sans masquer une absence de connaissance.
"""
from __future__ import annotations

from typing import Any


def formuler_reponse(qr: dict[str, Any]) -> str:
    if qr["statut"] == "TROUVE_CONTEXTE":
        return f"D'après le tour {qr['source_tour']}, {qr['cle']} est « {qr['valeur']} »."
    if qr["statut"] == "CLARIFICATION":
        return str(qr["question_clarification"])
    return f"Je ne dispose pas encore d'information sur « {qr.get('cle', 'ce point')} »."
