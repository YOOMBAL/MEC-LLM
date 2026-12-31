"""
mec_tests_aveugles_v56.py — 5 JEUX AVEUGLES INDÉPENDANTS (5 x 40 = 200 cas)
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

from mec_apprentissage_multidocuments_v56 import fusionner_definitions  # noqa: E402
from mec_auditeur_v56 import sceller_v56  # noqa: E402
from mec_fiabilite_sources_v56 import evaluer_source  # noqa: E402
from mec_transfert_connaissances_v56 import evaluer_transfert  # noqa: E402

SEEDS = [601, 602, 603, 604, 605]


def executer_aveugles_200() -> dict:
    bilan_jeux = []
    tot_ok, tot_all = 0, 0
    for seed in SEEDS:
        rng = random.Random(seed)
        cas = []
        verites = {}
        for i in range(1, 41):
            cid = f"V56_{seed}_{i:02d}"
            t = i % 4
            if t == 0:
                cor = rng.choice([True, False])
                cas.append({"id": cid, "type": "SRC", "cor": cor})
                verites[cid] = "SOURCE_CORROBOREE" if cor else "SOURCE_IDENTIFIEE"
            elif t == 1:
                eq = rng.choice([True, False])
                v1 = rng.randint(10, 50)
                v2 = v1 if eq else v1 + 5
                cas.append({"id": cid, "type": "FUSION", "v1": v1, "v2": v2})
                verites[cid] = "CONSOLIDE" if eq else "CONFLIT_CONSERVE"
            elif t == 2:
                cond = rng.choice([True, False])
                cas.append({"id": cid, "type": "TRANS", "cond": cond})
                verites[cid] = "TRANSFER_JUSTIFIE" if cond else "TRANSFERT_INCOMPATIBLE"
            else:
                cas.append({"id": cid, "type": "SRC_CONTESTEE"})
                verites[cid] = "SOURCE_CONTESTEE"

        emp = hashlib.sha256(json.dumps(cas, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
        ok = 0
        for item in cas:
            if item["type"] == "SRC":
                pred = evaluer_source("Rev", "Aut", "2026", corroboree=item["cor"])["statut"]
            elif item["type"] == "FUSION":
                pred = fusionner_definitions([{"source_id": "D1", "valeur": item["v1"]}, {"source_id": "D2", "valeur": item["v2"]}])["statut"]
            elif item["type"] == "TRANS":
                pred = evaluer_transfert("Mathématiques", "Physique", item["cond"])["statut"]
            else:
                pred = evaluer_source("Rev", "Aut", "2026", contestee=True)["statut"]
            sceller_v56({"id": item["id"], "pred": pred})
            if pred == verites[item["id"]]:
                ok += 1

        tot_ok += ok
        tot_all += len(cas)
        bilan_jeux.append({"seed": seed, "ok": ok, "total": len(cas), "empreinte_sha256": emp[:16]})

    out = {"ok": tot_ok, "total": tot_all, "jeux": bilan_jeux}
    with open(os.path.join(DOSSIER, "RESULTATS_AVEUGLES_V56.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"BILAN AVEUGLE V56 : {tot_ok}/{tot_all} sur {len(SEEDS)} jeux")
    return out


if __name__ == "__main__":
    executer_aveugles_200()
