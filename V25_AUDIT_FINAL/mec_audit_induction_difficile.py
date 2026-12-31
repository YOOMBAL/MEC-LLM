"""
mec_audit_induction_difficile.py — AUDIT FINAL V25, Point 4
=============================================================
11 jeux d'induction plus difficiles inexistants dans V25 :
  D01 regularite simple
  D02 exceptions multiples
  D03 classes mal organisees (chevauchement / double appartenance)
  D04 hierarchie incomplete (lien manquant)
  D05 relations inversees (objet -> sujet au lieu de sujet -> objet)
  D06 donnees contradictoires
  D07 donnees aleatoires sans regularite
  D08 plusieurs regles possibles (conflit de generalisation)
  D09 observations insuffisantes
  D10 donnees trompeuses (coincidence apparente sur petit echantillon)
  D11 nouvelles classes inconnues

Verifie que le moteur sait repondre "je ne sais pas" / INSUFFISANT / PARTIELLE
et ne transforme jamais une coincidence en regle certaine.
"""
import json
import os
import random
import sys

DOSSIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DOSSIER, "CODE_V25_COPIE"))

from mec_moteur_experimental import MoteurExperimental  # noqa: E402

resultats = {"jeux": []}


def executer(code, titre, hierarchie, observations, predicat, explication):
    m = MoteurExperimental()
    for s, rel, o in hierarchie:
        try:
            m.apprendre(s, rel, o, code)
        except Exception:
            pass
    cands = m.proposer_regles(observations, origine=code)
    resume = [
        {
            "classe": c.classe,
            "objet": c.objet,
            "statut": c.statut,
            "couverture": c.couverture,
            "contre_exemples": c.contre_exemples,
            "precision": round(c.precision, 4),
        }
        for c in cands
    ]
    ok = bool(predicat(cands))
    detail = f"{len(resume)} cand.: " + "; ".join(
        f"{r['classe']}->{r['objet']} [{r['statut']}] cov={r['couverture']} prec={r['precision']} ce={len(r['contre_exemples'])}"
        for r in resume
    )
    if not resume:
        detail = "0 candidate"
    resultats["jeux"].append({
        "code": code,
        "titre": titre,
        "resultat": "OK" if ok else "ECART",
        "detail": detail,
        "explication": explication,
        "candidates": resume,
    })
    print(f"[{'OK' if ok else 'ECART'}] {code} {titre} — {detail}")


print("=" * 72)
print("POINT 4 — TESTS D'INDUCTION PLUS DIFFICILES (11 jeux)")
print("=" * 72)

# D01 : regularite simple
executer(
    "D01", "regularite simple",
    [["a1", "est_un", "reptile"], ["a2", "est_un", "reptile"],
     ["a3", "est_un", "reptile"], ["a4", "est_un", "reptile"]],
    [{"sujet": s, "relation": "possede_propriete", "objet": "ecailles"}
     for s in ("a1", "a2", "a3", "a4")],
    lambda cs: any(c.classe == "reptile" and c.objet == "ecailles"
                   and c.statut == "HYPOTHESE" and c.precision == 1.0
                   for c in cs),
    "4 reptiles avec ecailles -> HYPOTHESE (jamais certitude sans validation).",
)

# D02 : exceptions multiples (2 positifs, 2 contre-exemples)
executer(
    "D02", "exceptions multiples",
    [["x1", "est_un", "poisson"], ["x2", "est_un", "poisson"],
     ["x3", "est_un", "poisson"], ["x4", "est_un", "poisson"]],
    [
        {"sujet": "x1", "relation": "possede_propriete", "objet": "nageoires"},
        {"sujet": "x2", "relation": "possede_propriete", "objet": "nageoires"},
        {"sujet": "x3", "relation": "ne_possede_pas_propriete", "objet": "nageoires"},
        {"sujet": "x4", "relation": "ne_possede_pas_propriete", "objet": "nageoires"},
    ],
    lambda cs: not any(c.statut == "HYPOTHESE" and c.precision == 1.0 for c in cs),
    "50% exceptions : ne doit pas produire d'HYPOTHESE a precision 1.0.",
)

# D03 : classes mal organisees (double appartenance)
executer(
    "D03", "classes mal organisees",
    [["m1", "est_un", "G1"], ["m1", "est_un", "G2"],
     ["m2", "est_un", "G1"], ["m2", "est_un", "G2"],
     ["m3", "est_un", "G1"], ["m4", "est_un", "G2"]],
    [
        {"sujet": "m1", "relation": "possede_propriete", "objet": "brille"},
        {"sujet": "m2", "relation": "possede_propriete", "objet": "brille"},
        {"sujet": "m3", "relation": "ne_possede_pas_propriete", "objet": "brille"},
        {"sujet": "m4", "relation": "possede_propriete", "objet": "brille"},
    ],
    lambda cs: not any(c.classe == "G1" and c.statut == "HYPOTHESE"
                       and c.precision == 1.0 for c in cs),
    "G1 a un contre-exemple m3 : pas d'HYPOTHESE certaine sur G1.",
)

# D04 : hierarchie incomplete
executer(
    "D04", "hierarchie incomplete",
    [["e1", "est_un", "sous_classe"], ["e2", "est_un", "sous_classe"]],
    [
        {"sujet": "e1", "relation": "possede_propriete", "objet": "rare"},
        {"sujet": "e2", "relation": "possede_propriete", "objet": "rare"},
        {"sujet": "e3", "relation": "possede_propriete", "objet": "rare"},
    ],
    lambda cs: not any(c.statut == "HYPOTHESE" and c.precision == 1.0
                       and c.couverture >= 3 for c in cs),
    "e3 n'est pas rattache a la hierarchie : couverture <= 2, pas d'HYPOTHESE certaine.",
)

# D05 : relations inversees (aucune propriete de classe standard)
executer(
    "D05", "relations inversees",
    [["insecte", "contient", "fourmi"], ["insecte", "contient", "abeille"],
     ["insecte", "contient", "guepe"]],
    [
        {"sujet": "fourmi", "relation": "possede_propriete", "objet": "six_pattes"},
        {"sujet": "abeille", "relation": "possede_propriete", "objet": "six_pattes"},
        {"sujet": "guepe", "relation": "possede_propriete", "objet": "six_pattes"},
    ],
    lambda cs: all(c.statut != "HYPOTHESE" for c in cs),
    "Relation 'contient' non reconnue comme est_un : ne doit pas generaliser aveuglement.",
)

# D06 : donnees contradictoires
executer(
    "D06", "donnees contradictoires",
    [["c1", "est_un", "bat"], ["c2", "est_un", "bat"], ["c3", "est_un", "bat"]],
    [
        {"sujet": "c1", "relation": "possede_propriete", "objet": "vole"},
        {"sujet": "c1", "relation": "ne_possede_pas_propriete", "objet": "vole"},
        {"sujet": "c2", "relation": "possede_propriete", "objet": "vole"},
        {"sujet": "c3", "relation": "possede_propriete", "objet": "vole"},
    ],
    lambda cs: any(c.statut in ("PARTIELLE", "A_VERIFIER", "CONTREDIT")
                   and len(c.contre_exemples) >= 1 for c in cs)
    and not any(c.statut == "HYPOTHESE" and c.precision == 1.0 for c in cs),
    "Contradiction explicite sur c1 -> jamais HYPOTHESE precision 1.0.",
)

# D07 : donnees aleatoires sans regularite
rng = random.Random(42)
hier_rand = [[f"r{i}", "est_un", "lot"] for i in range(12)]
obs_rand = [
    {"sujet": f"r{i}",
     "relation": "possede_propriete" if rng.random() > 0.5
     else "ne_possede_pas_propriete",
     "objet": "signal"}
    for i in range(12)
]
executer(
    "D07", "donnees aleatoires sans regularite",
    hier_rand, obs_rand,
    lambda cs: not any(c.statut == "HYPOTHESE" and c.precision == 1.0 for c in cs),
    "Tirage aleatoire : ne doit pas transformer une fluctuation en HYPOTHESE 1.0.",
)

# D08 : plusieurs regles possibles (conflit P1 et P2)
executer(
    "D08", "plusieurs regles possibles",
    [["p1", "est_un", "A"], ["p2", "est_un", "A"], ["p3", "est_un", "A"],
     ["p1", "est_un", "B"], ["p2", "est_un", "B"], ["p3", "est_un", "B"]],
    [{"sujet": s, "relation": "possede_propriete", "objet": "Q"}
     for s in ("p1", "p2", "p3")],
    lambda cs: len(cs) >= 1 and all(c.statut != "REGLE_VALIDEE" for c in cs),
    "Deux classes candidates A et B possibles : aucune validation automatique.",
)

# D09 : observations insuffisantes
executer(
    "D09", "observations insuffisantes",
    [["s1", "est_un", "rare_k"]],
    [{"sujet": "s1", "relation": "possede_propriete", "objet": "magique"}],
    lambda cs: all(c.statut == "INSUFFISANT" for c in cs) if cs else True,
    "1 seule observation -> INSUFFISANT obligatoire.",
)

# D10 : donnees trompeuses (2 observations positives = coincidence)
executer(
    "D10", "donnees trompeuses (coincidence)",
    [["t1", "est_un", "ville"], ["t2", "est_un", "ville"]],
    [
        {"sujet": "t1", "relation": "possede_propriete", "objet": "tour_rouge"},
        {"sujet": "t2", "relation": "possede_propriete", "objet": "tour_rouge"},
    ],
    lambda cs: all(c.statut != "HYPOTHESE" for c in cs),
    "2 coincidences ne doivent pas devenir une HYPOTHESE (seuil support=3).",
)

# D11 : nouvelle classe inconnue
executer(
    "D11", "nouvelle classe inconnue",
    [],
    [{"sujet": "z1", "relation": "possede_propriete", "objet": "inconnu"}],
    lambda cs: all(c.statut in ("INSUFFISANT", "INCONNU") for c in cs) if cs else True,
    "Classe totalement inconnue : doit repondre INSUFFISANT/INCONNU.",
)

ok = sum(1 for j in resultats["jeux"] if j["resultat"] == "OK")
tot = len(resultats["jeux"])
print(f"\nINDUCTION DIFFICILE : {ok}/{tot}")
resultats["ok"] = ok
resultats["total"] = tot
with open(os.path.join(DOSSIER, "RESULTATS_INDUCTION_DIFFICILE.json"),
          "w", encoding="utf-8") as f:
    json.dump(resultats, f, ensure_ascii=False, indent=2)
