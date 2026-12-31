"""
mec_generation_compositionnelle_v40.py — MEC-LLM V40 : Formulation compositionnelle
====================================================================================
Reconstruit une phrase française vérifiable à partir d'une structure sémantique
(agent, action, patient, négation, modalité, destinataire).
"""
from __future__ import annotations

from typing import Any


def realiser_phrase(sens: dict[str, Any]) -> str:
    if sens.get("statut") != "COMPOSE":
        return "Je ne dispose pas d'une structure sémantique suffisante pour formuler une réponse."
    agent = sens["agent"]
    action = sens["action"]
    patient = sens["patient"]
    if sens.get("negation"):
        corps = f"{agent} ne {action} pas {patient}"
    elif sens.get("modalite") == "POSSIBLE":
        corps = f"{agent} pourrait {action} {patient}"
    else:
        corps = f"{agent} {action} {patient}"
    if sens.get("destinataire"):
        corps += f" à {sens['destinataire']}"
    if sens.get("cause"):
        corps += f" parce qu'{sens['cause']}" if sens["cause"].startswith(("il", "elle", "on")) else f" parce que {sens['cause']}"
    return corps + "."
