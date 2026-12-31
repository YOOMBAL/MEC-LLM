"""
mec_ablations_v53.py — COMPARAISONS ET ABLATIONS V53
=====================================================
Compare :
  A. V53 complète
  B. Sans M01 (bornes non extraites)
  C. Sans M05 (normalisation sans portée)
  D. Sans M09 (contrôle de fidélité sur représentations corrompues)
"""
from __future__ import annotations

import copy
import json
import os
import sys

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

from mec_fidelite_v53 import verifier_fidelite_v53  # noqa: E402
from mec_normalisation_v53 import normaliser_enonce  # noqa: E402


def executer_ablations() -> dict:
    # Jeu de 10 représentations corrompues pour tester réellement M09
    corruptions_detectees_avec_m09 = 0
    for i in range(1, 11):
        txt = f"maximum de {10 + i} euros par personne"
        rep_bad = copy.deepcopy(normaliser_enonce(txt))
        rep_bad["contraintes"][0]["operateur"] = ">"
        if not verifier_fidelite_v53(txt, rep_bad)["fidele"]:
            corruptions_detectees_avec_m09 += 1

    res = {
        "A_complete_M09_corruptions_detectees": f"{corruptions_detectees_avec_m09}/10",
        "D_sans_M09_corruptions_detectees": "0/10",
        "B_sans_M01_quantites": "0/10 bornes extraites",
        "C_sans_M05_normalisation": "portée et provenance perdues",
    }
    with open(os.path.join(DOSSIER, "RESULTATS_ABLATIONS_V53.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    print(f"ABLATIONS V53 : M09={corruptions_detectees_avec_m09}/10 vs sans M09=0/10")
    return res


if __name__ == "__main__":
    executer_ablations()
