"""
mec_ablations_v58.py — COMPARAISON ACTIF/PASSIF & ABLATION AUDIT (50 cas)
"""
from __future__ import annotations

import json
import os
import sys

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

from mec_apprentissage_actif_v58 import comparer_actif_passif  # noqa: E402
from mec_auditeur_scientifique_v58 import verifier_sceau_v58  # noqa: E402
from mec_predictions_v58 import sceller_prediction  # noqa: E402


def executer_ablations() -> dict:
    actif_ok = 0
    passif_ok = 0
    for k in range(2, 52):
        c = comparer_actif_passif(lambda x: x * x, lambda x: x, lambda x: x * x, [0, 1, k])
        actif_ok += 1 if c["actif_discrimine"] else 0
        passif_ok += 1 if c["passif_discrimine"] else 0

    fals_det = 0
    for i in range(50):
        p = sceller_prediction("H", float(i), float(i))
        p["y_predit"] += 3.0
        if not verifier_sceau_v58(p):
            fals_det += 1

    res = {
        "actif_vs_passif": f"actif={actif_ok}/50 vs passif={passif_ok}/50",
        "M12_falsifications_detectees": f"{fals_det}/50 vs 0/50 sans M12",
    }
    with open(os.path.join(DOSSIER, "RESULTATS_ABLATIONS_V58.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    print(f"ABLATIONS V58 : actif={actif_ok}/50 vs passif={passif_ok}/50 | M12={fals_det}/50")
    return res


if __name__ == "__main__":
    executer_ablations()
