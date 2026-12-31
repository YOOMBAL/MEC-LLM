"""
mec_dialogue_v38.py — MEC-LLM V38 : Moteur de dialogue multi-tours
===================================================================
Orchestre intentions, contexte conversationnel, mémorisation et réponses.
"""
from __future__ import annotations

from typing import Any

from mec_contexte_conversationnel_v38 import ContexteConversationnelV38
from mec_generation_reponse_v38 import formuler_reponse
from mec_intentions_v38 import detecter_intentions
from mec_questions_reponses_v38 import repondre_question_contexte
from mec_reparation_dialogue_v38 import appliquer_correction


class DialogueV38:
    def __init__(self) -> None:
        self.ctx = ContexteConversationnelV38()

    def dire(self, message: str, faits: dict[str, Any] | None = None,
             question_cle: str | None = None, correction: tuple[str, Any] | None = None,
             sujet: str | None = None) -> dict[str, Any]:
        tour = self.ctx.ajouter_tour("utilisateur", message, sujet=sujet)
        intent = detecter_intentions(message)

        if correction is not None:
            rep_corr = appliquer_correction(self.ctx, correction[0], correction[1], tour["tour_id"])
            texte = f"Compris, j'ai corrigé « {correction[0]} » en « {correction[1]} » (tour {tour['tour_id']})."
            return {"tour": tour["tour_id"], "intentions": intent["intentions"], "action": rep_corr, "reponse": texte}

        if faits:
            for k, v in faits.items():
                self.ctx.memoriser_fait(k, v, tour["tour_id"])

        if question_cle is not None:
            qr = repondre_question_contexte(self.ctx, question_cle)
            texte = formuler_reponse(qr)
            return {"tour": tour["tour_id"], "intentions": intent["intentions"], "qr": qr, "reponse": texte}

        return {"tour": tour["tour_id"], "intentions": intent["intentions"], "reponse": "Information enregistrée dans le contexte."}
