"""
mec_raisonnement_semantique_v37.py — MEC-LLM V37 : Raisonnement sémantique
===========================================================================
Répond aux questions avec distinction explicite : DIRECT, DEDUIT,
BLOQUE_EXCEPTION, INCONNU.
"""
from __future__ import annotations

from typing import Any

from mec_composition_v37 import evaluer_propriete_composee
from mec_concepts_v37 import RegistreConceptsV37


def repondre_concept(
    registre: RegistreConceptsV37,
    concept_id: str,
    propriete: str,
) -> dict[str, Any]:
    res = evaluer_propriete_composee(registre, concept_id, propriete)
    return {
        **res,
        "justification": f"statut={res['statut']} pour ({concept_id}, {propriete})",
    }
