"""
M03 — mec_conditions_v54.py
Composition logique des conditions (nécessaire, suffisante, cumulative, alternative, exclusive).
"""
from __future__ import annotations


def composer_conditions(p_satisfaite: bool, q_satisfaite: bool, type_relation: str) -> dict:
    t = type_relation.upper()
    if t == "CUMULATIVE_ET":
        ok = p_satisfaite and q_satisfaite
    elif t == "ALTERNATIVE_OU":
        ok = p_satisfaite or q_satisfaite
    elif t == "EXCLUSIVE_XOR":
        ok = p_satisfaite != q_satisfaite
    elif t == "NECESSAIRE":
        # P seulement si Q : si P vraie alors Q doit être vraie
        ok = (not p_satisfaite) or q_satisfaite
    elif t == "SUFFISANTE":
        # Si Q alors P : si Q vraie alors P doit être vraie
        ok = (not q_satisfaite) or p_satisfaite
    else:
        return {"type": t, "valide": None, "statut": "TYPE_INCONNU"}
    return {"type": t, "valide": ok, "statut": "EVALUE"}
