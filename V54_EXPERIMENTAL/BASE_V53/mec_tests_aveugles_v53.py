"""
mec_tests_aveugles_v53.py — 150 CAS AVEUGLES INDÉPENDANTS (A, B, C)
==================================================================
Générés avec une graine fixe (seed=20261228). Les vérités de référence
sont séparées du moteur et évaluées uniquement après scellement SHA-256.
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

from mec_auditeur_v53 import sceller_v53  # noqa: E402
from mec_normalisation_v53 import normaliser_enonce  # noqa: E402
from mec_resolution_v53 import verifier_valeur_contre_texte  # noqa: E402


def executer_aveugles_150(seed: int = 20261228) -> dict:
    rng = random.Random(seed)
    cas: list[dict] = []
    verites: dict[str, dict] = {}

    # A : 50 cas quantitatifs & bornes
    gabs_le = ["maximum de {v} euros", "au plus {v} euros", "plafond de dépenses de {v} euros", "ne peut excéder {v} euros"]
    gabs_lt = ["strictement inférieur à {v} euros", "moins de {v} euros"]
    gabs_ge = ["minimum de {v} euros", "au moins {v} euros", "seuil minimal de {v} euros", "doit atteindre au moins {v} euros"]
    for i in range(1, 51):
        v = rng.randint(10, 100)
        t = i % 3
        if t == 0:
            txt = rng.choice(gabs_le).format(v=v)
            op = "<="
        elif t == 1:
            txt = rng.choice(gabs_lt).format(v=v)
            op = "<"
        else:
            txt = rng.choice(gabs_ge).format(v=v)
            op = ">="
        cid = f"A{i:02d}"
        cas.append({"id": cid, "domaine": "A", "texte": txt, "valeur_test": v})
        verites[cid] = {"operateur": op, "valeur": v, "respecte_egal": op in ("<=", ">=")}

    # B : 50 cas formulations linguistiques, négations, exceptions
    for i in range(1, 51):
        v = rng.randint(15, 80)
        cid = f"B{i:02d}"
        if i % 2 == 0:
            txt = f"Le budget est plafonné à {v} euros par personne."
            portee = "PAR_PERSONNE"
            op = "<="
        else:
            txt = f"Sauf exception, montant minimal requis de {v} euros au total."
            portee = "TOTAL"
            op = ">="
        cas.append({"id": cid, "domaine": "B", "texte": txt, "valeur_test": v})
        verites[cid] = {"operateur": op, "valeur": v, "portee": portee}

    # C : 50 cas vérification multidomaines
    for i in range(1, 51):
        v = rng.randint(20, 60)
        delta = rng.choice([-5, 0, 5])
        x = v + delta
        cid = f"C{i:02d}"
        txt = f"La limite de {v} kg doit être respectée."
        cas.append({"id": cid, "domaine": "C", "texte": txt, "valeur_test": x, "unite": "kg"})
        verites[cid] = {"respecte": x <= v}

    empreinte_jeux = hashlib.sha256(
        json.dumps(cas, sort_keys=True, ensure_ascii=False).encode("utf-8")
    ).hexdigest()

    # Traitement aveugle et scellement
    sorties = []
    for item in cas:
        rep = normaliser_enonce(item["texte"], source_id=item["id"])
        res = verifier_valeur_contre_texte(item["valeur_test"], item.get("unite", "EUR"), item["texte"])
        sorties.append({
            "id": item["id"],
            "domaine": item["domaine"],
            "rep_contraintes": rep["contraintes"],
            "respecte": res["respecte"],
            "sceau": sceller_v53({"id": item["id"], "rep": rep["contraintes"], "respecte": res["respecte"]}),
        })

    # Évaluation post-scellement
    scores = {"A": [0, 0], "B": [0, 0], "C": [0, 0]}
    echecs = []
    for s in sorties:
        dom = s["domaine"]
        scores[dom][1] += 1
        v = verites[s["id"]]
        ok = False
        if dom == "A" and s["rep_contraintes"]:
            c0 = s["rep_contraintes"][0]
            ok = c0["operateur"] == v["operateur"] and c0["valeur"] == v["valeur"] and s["respecte"] == v["respecte_egal"]
        elif dom == "B" and s["rep_contraintes"]:
            c0 = s["rep_contraintes"][0]
            ok = c0["operateur"] == v["operateur"] and c0["valeur"] == v["valeur"] and c0["portee"] == v["portee"]
        elif dom == "C":
            ok = s["respecte"] == v["respecte"]
        if ok:
            scores[dom][0] += 1
        else:
            echecs.append(s["id"])

    tot_ok = sum(x[0] for x in scores.values())
    tot = sum(x[1] for x in scores.values())
    bilan = {
        "seed": seed,
        "empreinte_jeux_sha256": empreinte_jeux,
        "ok": tot_ok,
        "total": tot,
        "par_domaine": {k: {"ok": v[0], "total": v[1]} for k, v in scores.items()},
        "nb_echecs": len(echecs),
        "echecs_ids": echecs[:20],
    }
    with open(os.path.join(DOSSIER, "RESULTATS_AVEUGLES_V53.json"), "w", encoding="utf-8") as f:
        json.dump(bilan, f, ensure_ascii=False, indent=2)
    print(f"BILAN AVEUGLE V53 : {tot_ok}/{tot} | A={scores['A'][0]}/{scores['A'][1]} B={scores['B'][0]}/{scores['B'][1]} C={scores['C'][0]}/{scores['C'][1]}")
    return bilan


if __name__ == "__main__":
    executer_aveugles_150()
