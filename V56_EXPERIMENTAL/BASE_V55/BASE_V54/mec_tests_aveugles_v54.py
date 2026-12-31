"""
mec_tests_aveugles_v54.py — 5 JEUX AVEUGLES INDÉPENDANTS MULTI-GRAINES
=======================================================================
Génère 5 jeux indépendants (seeds distinctes), sépare les vérités de référence
du moteur, scelle les prédictions par SHA-256 avant révélation.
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

from mec_auditeur_v54 import sceller_v54  # noqa: E402
from mec_resolution_v54 import resoudre_v54  # noqa: E402

SEEDS = [101, 202, 303, 404, 505]


def executer_multi_graines() -> dict:
    bilan_jeux = []
    tot_ok, tot_all = 0, 0

    for seed in SEEDS:
        rng = random.Random(seed)
        cas = []
        verites = {}
        for i in range(1, 21):
            lim = rng.randint(40, 120)
            n = rng.randint(2, 5)
            u = rng.randint(10, 35)
            cid = f"S{seed}_{i:02d}"
            if i % 2 == 0:
                txt = f"Plafond de {lim} euros au total."
                verites[cid] = (u * n) <= lim
            else:
                txt = f"Maximum de {lim} euros par personne."
                verites[cid] = u <= lim
            cas.append({"id": cid, "texte": txt, "u": u, "n": n})

        emp = hashlib.sha256(json.dumps(cas, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()

        # Traitement aveugle + scellement
        preds = []
        for item in cas:
            r = resoudre_v54(item["texte"], item["u"], nb_entites=item["n"])
            preds.append({
                "id": item["id"],
                "respecte": r["respecte"],
                "sceau": sceller_v54({"id": item["id"], "respecte": r["respecte"]}),
            })

        ok = sum(1 for p in preds if p["respecte"] == verites[p["id"]])
        tot_ok += ok
        tot_all += len(cas)
        bilan_jeux.append({"seed": seed, "ok": ok, "total": len(cas), "empreinte_sha256": emp[:16]})

    out = {"ok": tot_ok, "total": tot_all, "jeux": bilan_jeux}
    with open(os.path.join(DOSSIER, "RESULTATS_AVEUGLES_V54.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"BILAN AVEUGLE MULTI-GRAINES V54 : {tot_ok}/{tot_all} sur {len(SEEDS)} jeux")
    return out


if __name__ == "__main__":
    executer_multi_graines()
