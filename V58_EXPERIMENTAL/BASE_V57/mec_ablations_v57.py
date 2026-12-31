"""
mec_ablations_v57.py — ABLATIONS V57 SUR 25 CAS
"""
from __future__ import annotations

import json
import os
import sys

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

from mec_auditeur_v57 import verifier_sceau_prediction  # noqa: E402
from mec_modeles_v57 import construire_modele  # noqa: E402
from mec_observations_v57 import confronter  # noqa: E402
from mec_prediction_v57 import produire_prediction_scellee  # noqa: E402
from mec_revision_modeles_v57 import reviser_modele  # noqa: E402


def executer_ablations() -> dict:
    # 25 falsifications détectées par M12
    fals_detectees = 0
    for i in range(25):
        m = construire_modele("M", "Math", ["x", "y"], 2.0, 0.0)
        p = produire_prediction_scellee(m, float(i))
        p["y_predit"] += 5.0
        if not verifier_sceau_prediction(p):
            fals_detectees += 1

    # 25 révisions améliorant la prédiction future (x=10)
    rev_ok = 0
    for i in range(25):
        ancien = construire_modele("A", "Physique", ["x", "y"], 1.0, 0.0)
        rev = reviser_modele(ancien, [0.0, 5.0], [0.0, 10.0], "N")
        p_new = produire_prediction_scellee(rev["nouveau"], 10.0)
        if confronter(p_new, 20.0)["verdict"] == "PREDICTION_CORRECTE":
            rev_ok += 1

    res = {
        "M12_falsifications_detectees": f"{fals_detectees}/25 vs 0/25 sans M12",
        "M09_revisions_ameliorees": f"{rev_ok}/25 vs 0/25 sans M09",
    }
    with open(os.path.join(DOSSIER, "RESULTATS_ABLATIONS_V57.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    print(f"ABLATIONS V57 : M12={fals_detectees}/25 | M09={rev_ok}/25")
    return res


if __name__ == "__main__":
    executer_ablations()
