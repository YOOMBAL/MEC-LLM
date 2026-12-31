"""
mec_ablations_v54.py — COMPARAISONS ET ABLATIONS V54
"""
from __future__ import annotations

import json
import os
import sys

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

from mec_generalisation_v54 import evaluer_structure_inedite  # noqa: E402
from mec_interpretations_v54 import detecter_interpretations  # noqa: E402


def executer_ablations() -> dict:
    # Test de portée TOTAL vs INDIVIDUEL
    cas = [
        ("Plafond de 50 euros au total.", 15, 4, False),
        ("Plafond de 50 euros au total.", 10, 4, True),
        ("Maximum de 20 euros par personne.", 15, 4, True),
        ("Maximum de 20 euros par personne.", 25, 4, False),
    ]
    avec_portee = sum(1 for t, u, n, att in cas if evaluer_structure_inedite(t, u, n)["respecte"] == att)
    sans_portee = sum(1 for t, u, n, att in cas if (u <= (50 if "50" in t else 20)) == att)

    amb_detectees = sum(1 for t in ["Maximum de 20 euros.", "Maximum de 30 euros."] if detecter_interpretations(t)["ambigue"])

    res = {
        "A_complete_portee": f"{avec_portee}/{len(cas)}",
        "C_sans_portee": f"{sans_portee}/{len(cas)}",
        "E_detection_interpretations_concurrentes": f"{amb_detectees}/2",
        "E_sans_detection": "0/2",
    }
    with open(os.path.join(DOSSIER, "RESULTATS_ABLATIONS_V54.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    print(f"ABLATIONS V54 : avec portée={avec_portee}/{len(cas)} vs sans portée={sans_portee}/{len(cas)}")
    return res


if __name__ == "__main__":
    executer_ablations()
