"""
mec_questions_v26.py — MEC-LLM V26, Expérience C (Questions inédites)
=====================================================================
Pose des questions au moteur V25.1 encapsulé dans AcquisitionV26.
Chaque réponse fournit obligatoirement :
  - resultat ;
  - statut (ACQUIS, DEDUIT, CONTREDIT, INCONNU, A_VERIFIER, AMBIGU) ;
  - premices (identifiants des faits réellement utilisés) ;
  - regle ;
  - chaine de justification.
"""
from __future__ import annotations

from typing import Any

from mec_acquisition_v26 import AcquisitionV26


class RepondeurV26:
    """Interface de questionnement traçable pour MEC-LLM V26."""

    def __init__(self, acq: AcquisitionV26) -> None:
        self.acq = acq

    def questionner(self, sujet: str, relation: str, objet: str) -> dict[str, Any]:
        """Répond à une question structurée en vérifiant polysémie et preuves."""
        # Détection d'ambiguïté lexicale si le sujet est un mot polysémique
        sens = self.acq.sens_par_mot.get(sujet, [])
        if len(sens) > 1 and relation != "designe_concept":
            return {
                "question": f"{sujet} {relation} {objet} ?",
                "resultat": None,
                "statut": "AMBIGU",
                "premices": [],
                "regle": "DETECTION_POLYSEMIE",
                "etapes": [
                    f"le mot '{sujet}' renvoie a plusieurs concepts distincts : {sens}",
                    "fusion interdite : preciser le concept vise",
                ],
            }

        p = self.acq.moteur.questionner(sujet, relation, objet)
        resultat: Any
        if p.statut in ("ACQUIS", "DEDUIT"):
            resultat = True
        elif p.statut == "CONTREDIT":
            resultat = False
        else:
            resultat = None

        return {
            "question": f"{sujet} {relation} {objet} ?",
            "resultat": resultat,
            "statut": p.statut,
            "premices": list(p.premices),
            "regle": p.regle,
            "etapes": list(p.etapes),
        }
