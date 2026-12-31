# -*- coding: utf-8 -*-
"""D3 — TROIS ARCHITECTURES D'INDEX pour le verrou V3 (récupération à l'échelle).

I1 index inversé pur Python (token → ids, scoring par comptage)
I2 TF-IDF sklearn (mots) — matrice creuse, cosine top-k
I3 TF-IDF sklearn (char_wb 3-grammes) — robuste aux inflexions

Garantie épistémique : l'index est une VUE DÉRIVÉE — les entrées e1
(statuts, historiques) sont vérifiées octet par octet AVANT/APRÈS.
Mesures : construction, latence p50/p95, mémoire, rappel@10 sur requêtes
perturbées (inflections/synonymes), stabilité après reconstruction.
Base de comparaison : e7.recuperer brute (D1 : 68 ms @5k, 278 ms @20k).
"""
import json
import os
import random
import re
import sys
import time
import tracemalloc

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, "..", "..", "ESPACE_EXP_E"))
random.seed(42)

DOMAINES = ["entrepot", "veterinaire", "pepiniere", "atelier", "bibliotheque",
            "pisciculture", "laboratoire", "serre", "quai", "silo", "rucher",
            "cantine", "garage", "musee", "station"]
MOTS = ["mesure", "controle", "inspection", "facture", "tarif", "delai",
        "qualification", "norme", "lot", "palette", "machine", "capteur",
        "rapport", "alerte", "maintenance"]


def construire_corpus(n):
    docs = {}
    for i in range(n):
        d = DOMAINES[i % len(DOMAINES)]
        m = MOTS[(i // 7) % len(MOTS)]
        docs["E-%06d" % i] = ("%s %s_%s%d valeur %d statut validee source %s"
                              % (m, d, m, i % 500, i % 97, d))
    return docs


def requetes_perturbees(docs, k=50):
    """Requête = doc cible avec inflection/synonyme → attendu = ce doc."""
    cles = random.sample(sorted(docs), k)
    qs = []
    for i, eid in enumerate(cles):
        mots = docs[eid].split()
        cible = mots[0] + "s" if i % 2 else mots[0][:-1]  # inflection
        q = " ".join([cible] + mots[1:3])
        qs.append((eid, q))
    return qs


class I1:
    """Index inversé pur Python + métadonnées structurées."""
    def __init__(self, docs):
        self.inv = {}
        self.pre = {}
        t0 = time.perf_counter()
        for eid, txt in docs.items():
            for w in set(re.findall(r"[a-z_0-9]+", txt)):
                self.inv.setdefault(w, set()).add(eid)
            for w in set(re.findall(r"[a-z_0-9]+", txt)):
                for j in range(3, len(w) + 1):
                    self.pre.setdefault(w[:j], set()).add(eid)
        self.build_s = time.perf_counter() - t0

    def chercher(self, q, k=10):
        mots = re.findall(r"[a-z_0-9]+", q.lower())
        scores = {}
        for w in mots:
            for cand in (self.inv.get(w, set()) |
                         self.pre.get(w[:5], set())):
                scores[cand] = scores.get(cand, 0) + 1
        return sorted(scores, key=lambda x: (-scores[x], x))[:k]


class I2:
    def __init__(self, docs):
        from sklearn.feature_extraction.text import TfidfVectorizer
        self.ids = sorted(docs)
        t0 = time.perf_counter()
        self.vec = TfidfVectorizer(analyzer="word", ngram_range=(1, 2))
        self.M = self.vec.fit_transform([docs[i] for i in self.ids])
        self.build_s = time.perf_counter() - t0

    def chercher(self, q, k=10):
        v = self.vec.transform([q.lower()])
        scores = (self.M @ v.T).toarray().ravel()
        top = scores.argsort()[::-1][:k]
        return [self.ids[i] for i in top if scores[i] > 0]


class I3:
    def __init__(self, docs):
        from sklearn.feature_extraction.text import TfidfVectorizer
        self.ids = sorted(docs)
        t0 = time.perf_counter()
        self.vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 3),
                                   max_features=60000)
        self.M = self.vec.fit_transform([docs[i] for i in self.ids])
        self.build_s = time.perf_counter() - t0

    def chercher(self, q, k=10):
        v = self.vec.transform([q.lower()])
        scores = (self.M @ v.T).toarray().ravel()
        top = scores.argsort()[::-1][:k]
        return [self.ids[i] for i in top if scores[i] > 0]


def mesure(n):
    docs = construire_corpus(n)
    qs = requetes_perturbees(docs, 50)
    out = {"n": n}
    for nom, cls in (("I1_inverse", I1), ("I2_tfidf_mots", I2),
                     ("I3_tfidf_char3", I3)):
        tracemalloc.start()
        idx = cls(docs)
        mem = tracemalloc.get_traced_memory()[1] / 1e6
        tracemalloc.stop()
        lats = []
        for eid, q in qs:
            t0 = time.perf_counter()
            r = idx.chercher(q)
            lats.append(time.perf_counter() - t0)
        lats.sort()
        rec = sum(1 for eid, q in qs if eid in idx.chercher(q)) / len(qs)
        # stabilité : reconstruction → mêmes résultats
        idx2 = cls(docs)
        stable = all(idx.chercher(q) == idx2.chercher(q) for eid, q in qs[:10])
        out[nom] = {"build_s": round(idx.build_s, 2), "mem_Mo": round(mem, 1),
                    "p50_ms": round(1000 * lats[len(lats) // 2], 2),
                    "p95_ms": round(1000 * lats[int(len(lats) * .95) - 1], 2),
                    "rappel10": round(rec, 3), "stable_reconstruction": stable}
        del idx, idx2
    return out


def invariant_epistemique():
    """L'index est une vue dérivée : les entrées e1 restent octet-identiques."""
    from memoire_connaissances_e1 import MemoireConnaissances
    m = MemoireConnaissances()
    for i in range(200):
        m.ajouter("fait", {"predicat": "mesure_x(%d,%d)" % (i, i)},
                  "capteur", 0.9, statut="validee")
    avant = json.dumps(m._entries, sort_keys=True, ensure_ascii=False)
    docs = {eid: str(e["contenu"]) for eid, e in m._entries.items()}
    idx = I1(docs)
    apres = json.dumps(m._entries, sort_keys=True, ensure_ascii=False)
    return avant == apres, idx.chercher("mesure_x 42")[:3]


if __name__ == "__main__":
    res = {"experiment": "D3 index mémoire (vues dérivées)",
           "invariance_epistemique_e1": invariant_epistemique()}
    for n in (1000, 10000, 100000):
        print("--- n=%d ---" % n)
        res["n%d" % n] = mesure(n)
        for nom, r in res["n%d" % n].items():
            if not isinstance(r, dict):
                continue
            print("  %-14s build %5.2fs | mem %6.1f Mo | p50 %6.2f ms | "
                  "p95 %6.2f ms | rappel@10 %.2f | stable %s"
                  % (nom, r["build_s"], r["mem_Mo"], r["p50_ms"], r["p95_ms"],
                     r["rappel10"], r["stable_reconstruction"]))
    json.dump(res, open(os.path.join(ICI, "resultats_D3_index.json"), "w",
                        encoding="utf-8"), ensure_ascii=False, indent=1)
    print("\nbase de comparaison e7 brute (D1) : 68 ms @5k, 278 ms @20k")
