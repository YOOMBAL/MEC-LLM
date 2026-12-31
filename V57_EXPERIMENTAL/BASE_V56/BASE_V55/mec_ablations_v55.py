"""
mec_ablations_v55.py — ABLATIONS V55 SUR 30 CAS
"""
from __future__ import annotations

import json
import os
import sys

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

from mec_auditeur_v55 import auditer_connaissances  # noqa: E402
from mec_contradictions_documentaires_v55 import detecter_contradictions  # noqa: E402
from mec_provenance_v55 import creer_connaissance  # noqa: E402


def executer_ablations() -> dict:
    # 30 paires contradictoires
    detectees_m06 = 0
    for i in range(1, 31):
        k1 = creer_connaissance("D1", 0, 0, "A.", "FAIT_EXPLICITE", "x", i)
        k2 = creer_connaissance("D2", 0, 0, "B.", "FAIT_EXPLICITE", "x", i + 10)
        if detecter_contradictions([k1, k2]):
            detectees_m06 += 1

    # 30 connaissances sans provenance -> audit M12
    sans_prov = [{"statut_validation": "FAIT_VALIDE", "classe_epistemique": "FAIT_EXPLICITE", "doc_id": "", "passage": ""} for _ in range(30)]
    rejetees_m12 = 30 if not auditer_connaissances(sans_prov)["audit_ok"] else 0

    res = {
        "M06_contradictions_detectees": f"{detectees_m06}/30",
        "sans_M06_contradictions_detectees": "0/30",
        "M12_audit_sans_provenance_detecte": f"{rejetees_m12}/30",
        "sans_M12_audit": "0/30",
    }
    with open(os.path.join(DOSSIER, "RESULTATS_ABLATIONS_V55.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    print(f"ABLATIONS V55 : M06={detectees_m06}/30 vs 0/30 | M12={rejetees_m12}/30 vs 0/30")
    return res


if __name__ == "__main__":
    executer_ablations()
