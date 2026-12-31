"""
mec_tests_aveugles_v55.py — 5 JEUX AVEUGLES INDÉPENDANTS (5 x 30 = 150 cas)
"""
from __future__ import annotations

import hashlib
import json
import os
import random
import sys

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

from mec_auditeur_v55 import sceller_v55  # noqa: E402
from mec_classification_epistemique_v55 import classifier_phrase  # noqa: E402
from mec_contradictions_documentaires_v55 import detecter_contradictions  # noqa: E402
from mec_provenance_v55 import creer_connaissance  # noqa: E402

SEEDS = [1101, 2202, 3303, 4404, 5505]


def executer_aveugles_150() -> dict:
    bilan_jeux = []
    tot_ok, tot_all = 0, 0
    for seed in SEEDS:
        rng = random.Random(seed)
        cas = []
        verites = {}
        for i in range(1, 31):
            cid = f"J{seed}_{i:02d}"
            t = i % 3
            if t == 0:
                v1, v2 = rng.randint(10, 50), rng.randint(60, 99)
                cas.append({"id": cid, "type": "CONTRADICTION", "v1": v1, "v2": v2, "d1": "", "d2": ""})
                verites[cid] = "CONTRADICTION_REELLE"
            elif t == 1:
                v1, v2 = rng.randint(10, 50), rng.randint(60, 99)
                cas.append({"id": cid, "type": "TEMPOREL", "v1": v1, "v2": v2, "d1": "2024", "d2": "2025"})
                verites[cid] = "DIFFERENCE_TEMPORELLE"
            else:
                txt = rng.choice(["Je pense que c'est mieux.", "Il se pourrait que ça change.", "Le rapport date de 2025."])
                att = "OPINION" if "pense" in txt else ("HYPOTHESE" if "pourrait" in txt else "FAIT_EXPLICITE")
                cas.append({"id": cid, "type": "EPIST", "texte": txt})
                verites[cid] = att

        emp = hashlib.sha256(json.dumps(cas, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
        preds = []
        for item in cas:
            if item["type"] == "EPIST":
                pred = classifier_phrase(item["texte"])
            else:
                k1 = creer_connaissance("D1", 0, 0, "A.", "FAIT_EXPLICITE", "val", item["v1"], item["d1"])
                k2 = creer_connaissance("D2", 0, 0, "B.", "FAIT_EXPLICITE", "val", item["v2"], item["d2"])
                pred = detecter_contradictions([k1, k2])[0]["type"]
            preds.append({"id": item["id"], "pred": pred, "sceau": sceller_v55({"id": item["id"], "pred": pred})})

        ok = sum(1 for p in preds if p["pred"] == verites[p["id"]])
        tot_ok += ok
        tot_all += len(cas)
        bilan_jeux.append({"seed": seed, "ok": ok, "total": len(cas), "empreinte_sha256": emp[:16]})

    out = {"ok": tot_ok, "total": tot_all, "jeux": bilan_jeux}
    with open(os.path.join(DOSSIER, "RESULTATS_AVEUGLES_V55.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"BILAN AVEUGLE V55 : {tot_ok}/{tot_all} sur {len(SEEDS)} jeux")
    return out


if __name__ == "__main__":
    executer_aveugles_150()
