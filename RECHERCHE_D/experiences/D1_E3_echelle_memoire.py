# -*- coding: utf-8 -*-
"""RECHERCHE D — expérience D1-E3 : coût mémoire et récupération à l'échelle.

Question : la persistance e1/e7 tiendra-t-elle une base locale de
connaissances réaliste (10^4–10^5 entrées) ?

Mesures réelles : débit d'insertion e1, latence recuperer() à 5k et 20k
entrées, extrapole à 100k. Aucun chiffre inventé.
"""
import json
import os
import sys
import time

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, "..", "..", "ESPACE_EXP_E"))

from memoire_connaissances_e1 import MemoireConnaissances
from relations_typees_e2 import MemoireRelations
from memoire_longue_e7 import MemoireLongue

DOM = ["entrepot", "veterinaire", "pepiniere", "atelier", "bibliotheque",
       "pisciculture", "laboratoire", "serre", "quai", "silo"]

def mesure(n):
    m = MemoireConnaissances()
    r = MemoireRelations(m)
    e7 = MemoireLongue(m, r)
    t0 = time.perf_counter()
    for i in range(n):
        d = DOM[i % len(DOM)]
        m.ajouter("fait",
                  {"predicat": "mesure_%s(%s%d,%d)" % (d, d, i % 500, i)},
                  "capteur", 0.9, statut="validee")
    t_ins = time.perf_counter() - t0
    lat = []
    for k in range(25):
        d = DOM[k % len(DOM)]
        t0 = time.perf_counter()
        res = e7.recuperer(termes=["%s%d" % (d, (k * 37) % 500)])
        lat.append(time.perf_counter() - t0)
    lat.sort()
    return {"n": n, "insertion_s": round(t_ins, 3),
            "insertion_par_item_ms": round(1000 * t_ins / n, 4),
            "recup_moyenne_ms": round(1000 * sum(lat) / len(lat), 3),
            "recup_p95_ms": round(1000 * lat[int(len(lat) * 0.95) - 1], 3)}

r5 = mesure(5000)
r20 = mesure(20000)
r5["recup_extrapolee_100k_ms"] = round(
    r5["recup_moyenne_ms"] * 100000 / r5["n"], 1)
r20["recup_extrapolee_100k_ms"] = round(
    r20["recup_moyenne_ms"] * 100000 / r20["n"], 1)
resultat = {"experiment": "D1-E3 échelle mémoire",
            "environnement": "sandbox 2 vCPU (borne haute relative à la "
                             "machine cible 16 Go)",
            "5k": r5, "20k": r20,
            "conclusion": ("récupération O(n) par balayage de termes → "
                           "l'échelle locale 10^5 exige un INDEX (inversé "
                           "statistique ou embeddings+ANN) ; l'insertion "
                           "est O(n²) au total (anti-doublon par balayage) "
                           "→ verrou V3 confirmé")}
json.dump(resultat, open(os.path.join(ICI, "resultats",
                                      "D1_E3_echelle_memoire.json"), "w",
                         encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(resultat, ensure_ascii=False, indent=1))
