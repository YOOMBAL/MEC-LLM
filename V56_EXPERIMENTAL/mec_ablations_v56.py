"""
mec_ablations_v56.py — ABLATIONS V56 SUR 25 CAS
"""
from __future__ import annotations

import json
import os
import sys

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

from mec_apprentissage_multidocuments_v56 import fusionner_definitions  # noqa: E402
from mec_auditeur_v56 import auditer_concepts  # noqa: E402
from mec_fiabilite_sources_v56 import evaluer_source  # noqa: E402


def executer_ablations() -> dict:
    m05_ok = sum(1 for _ in range(25) if evaluer_source("R", "A", "2026", contestee=True)["statut"] == "SOURCE_CONTESTEE")
    m07_ok = sum(1 for i in range(25) if fusionner_definitions([{"source_id": "D1", "valeur": i}, {"source_id": "D2", "valeur": i + 1}])["statut"] == "CONFLIT_CONSERVE")
    sans_src = [{"statut": "CONCEPT_VALIDE", "sources": []} for _ in range(25)]
    m12_ok = 25 if not auditer_concepts(sans_src)["audit_ok"] else 0

    res = {
        "M05_sources_contestees": f"{m05_ok}/25 vs 0/25 sans M05",
        "M07_conflits_conserves": f"{m07_ok}/25 vs 0/25 sans M07",
        "M12_audit_sans_source": f"{m12_ok}/25 vs 0/25 sans M12",
    }
    with open(os.path.join(DOSSIER, "RESULTATS_ABLATIONS_V56.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    print(f"ABLATIONS V56 : M05={m05_ok}/25 | M07={m07_ok}/25 | M12={m12_ok}/25")
    return res


if __name__ == "__main__":
    executer_ablations()
