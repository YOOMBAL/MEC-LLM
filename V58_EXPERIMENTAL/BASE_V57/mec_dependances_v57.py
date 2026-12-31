"""
M04 — mec_dependances_v57.py
Réseaux de relations distinguant corrélation et causalité étayée.
"""
from __future__ import annotations


def classifier_relation(correlation_observee: bool, intervention_testee: bool, facteur_confondant: bool = False) -> str:
    if facteur_confondant:
        return "CORRELATION_CONFONDUE"
    if intervention_testee and correlation_observee:
        return "CAUSALITE_ETAYEE_SIMULEE"
    if correlation_observee:
        return "CORRELATION_NON_CAUSALE"
    return "RELATION_INCONNUE"
