"""
mec_tests_aveugles_v58.py — 5 JEUX AVEUGLES INDÉPENDANTS (5 x 50 = 250 cas)
"""
from __future__ import annotations

import json
import os
import random
import sys

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

from mec_apprentissage_actif_v58 import comparer_actif_passif  # noqa: E402
from mec_decouverte_regles_v58 import decouvrir_regle  # noqa: E402

SEEDS = [801, 802, 803, 804, 805]


def executer_aveugles_250() -> dict:
    bilan_jeux = []
    tot_ok, tot_all = 0, 0
    for seed in SEEDS:
        rng = random.Random(seed)
        ok = 0
        for i in range(1, 51):
            if i % 2 == 0:
                a = rng.randint(1, 5)
                b = rng.randint(0, 10)
                pts = [(x, a * x + b) for x in range(4)]
                if decouvrir_regle(pts)["type"] == "LINEAIRE":
                    ok += 1
            else:
                k = rng.randint(2, 8)
                cmp_ = comparer_actif_passif(lambda x: x * x, lambda x: x, lambda x: x * x, [0, 1, k])
                if cmp_["actif_discrimine"] and not cmp_["passif_discrimine"]:
                    ok += 1
        tot_ok += ok
        tot_all += 50
        bilan_jeux.append({"seed": seed, "ok": ok, "total": 50})

    out = {"ok": tot_ok, "total": tot_all, "jeux": bilan_jeux}
    with open(os.path.join(DOSSIER, "RESULTATS_AVEUGLES_V58.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"BILAN AVEUGLE V58 : {tot_ok}/{tot_all} sur {len(SEEDS)} jeux")
    return out


if __name__ == "__main__":
    executer_aveugles_250()
