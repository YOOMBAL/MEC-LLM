"""
mec_acquisition_connaissances_v42.py — MEC-LLM V42 : Acquisition traçable
==========================================================================
Extrait des connaissances candidates à partir de textes/documents en conservant
la source, la localisation et le statut PROVISOIRE (jamais validé automatiquement).
"""
from __future__ import annotations

from typing import Any


def acquerir_connaissance(
    cid: str,
    formulation: str,
    type_k: str,
    source: str,
    localisation: str = "L1",
    concepts: list[str] | None = None,
    confiance: float = 0.6,
) -> dict[str, Any]:
    return {
        "id": cid,
        "formulation": formulation,
        "type": type_k,
        "source": source,
        "localisation": localisation,
        "statut": "PROVISOIRE",
        "confiance": confiance,
        "concepts": list(concepts or []),
    }
