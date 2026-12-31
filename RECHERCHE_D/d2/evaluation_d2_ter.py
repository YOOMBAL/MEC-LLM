# -*- coding: utf-8 -*-
"""Évaluation D2-TER — banc scellé 75e9f409…, moteur JAMAIS modifié entre
scellement et mesure. Sorties brutes + échecs par catégorie conservés."""
import json, hashlib, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prototypes_d2 import H1, H2, H3, H4, evaluer

D = os.path.dirname(os.path.abspath(__file__))
banc = json.load(open(os.path.join(D, "banc_fr_d2_ter.json"), encoding="utf-8"))
sceau = hashlib.sha256(open(os.path.join(D, "banc_fr_d2_ter.json"), "rb").read()).hexdigest()
moteur = hashlib.sha256(open(os.path.join(D, "prototypes_d2.py"), "rb").read()).hexdigest()
assert moteur == open(os.path.join(D, "SCELLEMENT_banc_fr_d2_ter.txt")).read().split("prototypes_d2.py     : ")[1].split(" ")[0], "MOTEUR MODIFIÉ — mesure invalide"

ARCHS = [("H1_grammaire", H1), ("H2_recuperation", H2), ("H3_hybride", H3), ("H4_statistique", H4)]
res = {"sceau_banc": sceau, "empreinte_moteur": moteur, "n_items": len(banc), "architectures": {}}

for nom, fn in ARCHS:
    par_cat, bruts = {}, []
    for it in banc:
        p = fn(it["phrase"])
        pr, rc, f1, exact = evaluer(p, it["attendu"])
        c = it["cat"]
        par_cat.setdefault(c, []).append({"id": it["id"], "p": pr, "r": rc, "f1": f1, "exact": exact})
        bruts.append({"id": it["id"], "cat": c, "phrase": it["phrase"],
                      "attendu": it["attendu"], "sortie": p["fragments"],
                      "justification": p.get("justif", {}), "f1": round(f1, 3), "exact": exact})
    glob_f1 = sum(b["f1"] for b in bruts) / len(bruts)
    glob_ex = sum(1 for b in bruts if b["exact"]) / len(bruts)
    cats_resume = {}
    for c, lst in sorted(par_cat.items()):
        cats_resume[c] = {"f1": round(sum(x["f1"] for x in lst) / len(lst), 3),
                          "exact": round(sum(1 for x in lst if x["exact"]) / len(lst), 2),
                          "echecs": [x["id"] for x in lst if not x["exact"]]}
    res["architectures"][nom] = {"f1_global": round(glob_f1, 3), "exact_global": round(glob_ex, 3),
                                 "par_categorie": cats_resume, "sorties_brutes": bruts}
    print("%-18s F1 %.3f | exact %.2f (%d/%d)" % (nom, glob_f1, glob_ex,
          round(glob_ex * len(banc)), len(banc)))

json.dump(res, open(os.path.join(D, "resultats_D2_ter.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("→ resultats_D2_ter.json")
