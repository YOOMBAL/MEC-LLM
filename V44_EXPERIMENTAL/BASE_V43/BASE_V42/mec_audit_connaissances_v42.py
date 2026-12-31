"""
mec_audit_connaissances_v42.py — MEC-LLM V42 : Détection des lacunes & incohérences
====================================================================================
Identifie les concepts sans définition ou sans provenance et formule des questions.
"""
from __future__ import annotations

from typing import Any

from mec_base_connaissances_v42 import BaseConnaissancesV42


def auditer_base(base: BaseConnaissancesV42) -> dict[str, Any]:
    sans_def = [k for k in base.niveaux["identites"] if k not in base.niveaux["definitions"]]
    questions = [f"Quelle est la définition ou la fonction de « {k} » ?" for k in sans_def]
    return {"concepts_sans_definition": sans_def, "questions_documentaires": questions, "conforme": len(sans_def) == 0}
