"""
mec_orchestration_v47.py — MEC-LLM V47 : M04 Orchestration & composition V46
=============================================================================
"""
from __future__ import annotations

import os
import sys
from typing import Any

DOSSIER = os.path.dirname(os.path.abspath(__file__))
BASE_V46 = os.path.join(DOSSIER, "BASE_V46")
if BASE_V46 not in sys.path:
    sys.path.insert(0, BASE_V46)

from mec_composition_methodes_v46 import composer_methodes  # noqa: E402
from mec_representation_methodes_v46 import creer_methode  # noqa: E402


def composer_nouvelle_procedure(id1: str, e1: list[str], p1: list[str], id2: str, e2: list[str], p2: list[str]) -> dict[str, Any]:
    m1 = creer_methode(id1, id1, e1, p1)
    m2 = creer_methode(id2, id2, e2, p2)
    return composer_methodes(m1, m2)
