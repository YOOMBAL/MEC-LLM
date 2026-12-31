"""
mec_boucle_cognitive_active_v43.py — MEC-LLM V43 : Boucle intégrée active
==========================================================================
Orchestre détection de lacunes -> génération de questions -> acquisition -> mise à jour.
"""
from __future__ import annotations

from typing import Any

from mec_acquisition_active_v43 import acquerir_depuis_environnement
from mec_apprentissage_actif_v43 import MemoireActiveV43
from mec_detection_lacunes_v43 import detecter_lacunes
from mec_questionnement_actif_v43 import generer_questions


def executer_boucle_active(
    necessaires: list[str],
    env: dict[str, Any],
    mem: MemoireActiveV43,
    budget: int = 5,
) -> dict[str, Any]:
    lac = detecter_lacunes(necessaires, mem.faits)
    qs = generer_questions(lac["manquantes"])[:budget]
    acquis = []
    for q in qs:
        rep = acquerir_depuis_environnement(env, q["cible"], q["id"])
        if rep["statut"] == "ACQUIS_PROVISOIRE":
            mem.mettre_a_jour(rep["cle"], rep["valeur"], rep["source"])
            acquis.append(rep)
    lac_apres = detecter_lacunes(necessaires, mem.faits)
    return {
        "lacunes_avant": lac["manquantes"],
        "questions_posees": len(qs),
        "acquisitions": acquis,
        "lacunes_apres": lac_apres["manquantes"],
        "resolu": lac_apres["complet"],
    }
