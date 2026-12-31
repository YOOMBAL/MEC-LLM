"""
mec_reutilisation_connaissances_v36.py — MEC-LLM V36 : Réutilisation contrôlée
===============================================================================
Réutilise une connaissance existante uniquement si elle n'est ni obsolète ni
archivée et si le périmètre demandé correspond.
"""
from __future__ import annotations

from typing import Any

from mec_memoire_cumulative_v36 import MemoireCumulativeV36


def reutiliser_connaissance(
    memoire: MemoireCumulativeV36,
    sujet: str,
    relation: str,
    perimetre_cible: str,
) -> dict[str, Any]:
    for k in memoire.retrouver(sujet, relation):
        if k["obsolete"]:
            continue
        if k["perimetre"] in (perimetre_cible, "general"):
            return {"statut": "REUTILISEE", "id": k["id"], "objet": k["objet"], "perimetre": k["perimetre"]}
        return {"statut": "PERIMETRE_INCOMPATIBLE", "id": k["id"], "perimetre_source": k["perimetre"]}
    return {"statut": "NON_TROUVEE", "id": None}
