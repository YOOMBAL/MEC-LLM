"""
mec_interpretation_nouvelle_v40.py — MEC-LLM V40 : Formulations inédites
=========================================================================
Analyse une phrase nouvelle au regard d'un réseau conceptuel sans jamais
sur-généraliser (ex: tout animal ailé n'est PAS automatiquement un oiseau).
"""
from __future__ import annotations

from typing import Any

from mec_representation_conceptuelle_v40 import ReseauConceptuelV40


def interpreter_phrase_nouvelle(reseau: ReseauConceptuelV40, phrase: str) -> dict[str, Any]:
    mots = {m.strip(".,!?;:").lower() for m in phrase.split()}
    concepts_reconnus = [c for c in reseau.concepts if c in mots]
    inconnus = sorted(m for m in mots if len(m) > 4 and m not in reseau.concepts)
    # Ne jamais conclure automatiquement l'appartenance à une sous-classe (ex: oiseau)
    return {
        "phrase": phrase,
        "concepts_reconnus": concepts_reconnus,
        "elements_inconnus": inconnus,
        "conclusion_automatique_sous_classe": False,
        "statut": "COMPATIBLE_PARTIEL" if concepts_reconnus else "INCONNU",
    }
