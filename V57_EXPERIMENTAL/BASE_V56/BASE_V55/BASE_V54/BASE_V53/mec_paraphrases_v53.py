"""
M07 — mec_paraphrases_v53.py
Comparaison sémantique de paraphrases et rejet des fausses équivalences.
"""
from __future__ import annotations

from mec_normalisation_v53 import normaliser_enonce, sont_equivalentes


def comparer_paraphrases(texte_a: str, texte_b: str) -> dict:
    ra = normaliser_enonce(texte_a, source_id="A")
    rb = normaliser_enonce(texte_b, source_id="B")
    eq = sont_equivalentes(ra, rb)
    return {
        "equivalentes": eq,
        "rep_a": ra["contraintes"],
        "rep_b": rb["contraintes"],
    }
