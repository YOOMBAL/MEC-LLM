"""
mec_tests_aveugles_v57.py — 5 JEUX AVEUGLES INDÉPENDANTS (5 x 40 = 200 cas)
"""
from __future__ import annotations

import json
import os
import random
import sys

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

from mec_auditeur_v57 import verifier_sceau_prediction  # noqa: E402
from mec_dependances_v57 import classifier_relation  # noqa: E402
from mec_modeles_v57 import construire_modele  # noqa: E402
from mec_observations_v57 import confronter  # noqa: E402
from mec_prediction_v57 import produire_prediction_scellee  # noqa: E402

SEEDS = [701, 702, 703, 704, 705]


def executer_aveugles_200() -> dict:
    bilan_jeux = []
    tot_ok, tot_all = 0, 0
    for seed in SEEDS:
        rng = random.Random(seed)
        ok = 0
        for i in range(1, 41):
            t = i % 2
            if t == 0:
                a = rng.randint(1, 5)
                b = rng.randint(0, 10)
                x = rng.randint(1, 20)
                m = construire_modele(f"M_{seed}_{i}", "Physique", ["x", "y"], float(a), float(b))
                p = produire_prediction_scellee(m, float(x))
                c = confronter(p, float(a * x + b))
                if verifier_sceau_prediction(p) and c["verdict"] == "PREDICTION_CORRECTE":
                    ok += 1
            else:
                conf = rng.choice([True, False])
                rel = classifier_relation(True, False, conf)
                att = "CORRELATION_CONFONDUE" if conf else "CORRELATION_NON_CAUSALE"
                if rel == att:
                    ok += 1
        tot_ok += ok
        tot_all += 40
        bilan_jeux.append({"seed": seed, "ok": ok, "total": 40})

    out = {"ok": tot_ok, "total": tot_all, "jeux": bilan_jeux}
    with open(os.path.join(DOSSIER, "RESULTATS_AVEUGLES_V57.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"BILAN AVEUGLE V57 : {tot_ok}/{tot_all} sur {len(SEEDS)} jeux")
    return out


if __name__ == "__main__":
    executer_aveugles_200()
