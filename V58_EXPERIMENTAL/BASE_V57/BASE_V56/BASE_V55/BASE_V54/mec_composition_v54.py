"""
M01 — mec_composition_v54.py
Composition sémantique : assemble les éléments extraits par V53 (bornes,
portées, négations, conditions, quantificateurs) sans règle spéciale par combinaison.
"""
from __future__ import annotations

import os
import sys

DOSSIER = os.path.dirname(os.path.abspath(__file__))
BASE_V53 = os.path.join(DOSSIER, "BASE_V53")
if BASE_V53 not in sys.path:
    sys.path.insert(0, BASE_V53)

from mec_normalisation_v53 import normaliser_enonce  # noqa: E402
from mec_portees_v54 import analyser_portees_emboitees  # noqa: E402
from mec_quantificateurs_v54 import analyser_quantificateurs  # noqa: E402


def composer_enonce(texte: str, source_id: str = "enonce") -> dict:
    base = normaliser_enonce(texte, source_id=source_id)
    portees = analyser_portees_emboitees(texte)
    quantificateurs = analyser_quantificateurs(texte)
    return {
        "source_id": source_id,
        "texte_original": texte,
        "contraintes": base["contraintes"],
        "negations": base["negations"],
        "conditions": base["conditions"],
        "portees_emboitees": portees,
        "quantificateurs": quantificateurs,
        "provenance": base["provenance"],
    }
