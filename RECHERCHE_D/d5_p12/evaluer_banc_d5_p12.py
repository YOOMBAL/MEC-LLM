# -*- coding: utf-8 -*-
"""Évalue le comportement lexical P11 sur le banc contrastif D5-P12."""
from __future__ import annotations
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "d5_p11"))
from proposition_relations_fr_d5_p11 import _mots, _similarite, _negation_explicite


def evaluer(cas, seuil, min_communs):
    a, b = _mots(cas["source"]), _mots(cas["target"])
    score, communs = _similarite(a, b)
    neg_a = _negation_explicite(cas["source"])
    neg_b = _negation_explicite(cas["target"])
    roles_ok = set(cas["roles_source"]) == set(cas["roles_target"])
    polarites_ok = cas["polarity_source"] == cas["polarity_target"]
    if score >= seuil and communs >= min_communs and neg_a != neg_b:
        decision = "REFUS_NEGATION"
    elif (score >= seuil and communs >= min_communs and roles_ok
          and polarites_ok and neg_a == neg_b):
        decision = "PROPOSER"
    else:
        decision = "ABSTENTION"
    return decision, score, communs


def main():
    path = Path(__file__).with_name("banc_contrastif_fr_d5_p12.json")
    banc = json.loads(path.read_text(encoding="utf-8"))
    seuil, min_communs = banc["threshold"], banc["min_shared_tokens"]
    lignes = []
    correct = 0
    faux_positifs = []
    faux_abstentions = []
    for cas in banc["cases"]:
        decision, score, communs = evaluer(cas, seuil, min_communs)
        ok = decision == cas["expected_engine"]
        correct += int(ok)
        if decision == "PROPOSER" and cas["gold"] == "NON_EQUIVALENT":
            faux_positifs.append(cas["id"])
        if decision == "ABSTENTION" and cas["gold"] == "EQUIVALENT":
            faux_abstentions.append(cas["id"])
        lignes.append((cas["id"], cas["category"], decision, cas["gold"],
                       round(score, 3), communs, "OK" if ok else "ECART"))
    total = len(banc["cases"])
    print(f"Version: {banc['version']}")
    print(f"Qualification: {banc['qualification']}")
    print(f"Cas: {total}; conformité aux attendus moteur: {correct}/{total}")
    print("ID | catégorie | décision | vérité de référence | Jaccard | communs | test")
    for ligne in lignes:
        print(" | ".join(map(str, ligne)))
    print("Faux positifs sémantiques connus:", ",".join(faux_positifs) or "aucun")
    print("Abstentions sur équivalences connues:", ",".join(faux_abstentions) or "aucune")
    print("Ces étiquettes sont internes et ne constituent pas une évaluation indépendante.")
    return 0 if correct == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
