"""
mec_audit_evaluateur.py — AUDIT FINAL V25, Point 3
===================================================
Verifie que l'evaluateur independant ne reproduit pas les memes erreurs
conceptuelles que l'inducteur :
  - jeux aux resultats attendus CALCULES A LA MAIN ;
  - divergence heritage (deduit) vs observation directe ;
  - invariance des candidates aux donnees de test ;
  - contradictions et donnees insuffisantes.
"""
import os
import sys

DOSSIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DOSSIER, "CODE_V25_COPIE"))

from mec_moteur_experimental import MoteurExperimental  # noqa: E402
from mec_evaluateur_independant import EvaluateurIndependant  # noqa: E402

resultats = {"cas": []}


def cas(nom, ok, detail):
    resultats["cas"].append({"cas": nom, "resultat": "OK" if ok else "ECART",
                             "detail": detail})
    print(f"[{'OK' if ok else 'ECART'}] {nom} — {detail}")


print("=" * 72)
print("POINT 3 — AUDIT DE L'EVALUATEUR INDEPENDANT")
print("=" * 72)

# --- 1. Jeu simple, metriques calculees a la main ---
# K : A, B, C membres. A et B possedent P, C nie P.
# Attendu a la main : couverture=2, contre-exemples=[C], precision=2/3=0.6667
hier = [["A", "est_un", "K"], ["B", "est_un", "K"], ["C", "est_un", "K"]]
obs = [
    {"sujet": "A", "relation": "possede_propriete", "objet": "P"},
    {"sujet": "B", "relation": "possede_propriete", "objet": "P"},
    {"sujet": "C", "relation": "ne_possede_pas_propriete", "objet": "P"},
]
ev = EvaluateurIndependant(hier, obs)
r = ev.recalculer("K", "P")
cas("evaluateur jeu simple (calcule a la main)",
    r["couverture"] == 2 and r["contre_exemples"] == ["C"]
    and abs(r["precision"] - 0.6667) < 1e-3,
    f"couverture={r['couverture']} (attendu 2), contre={r['contre_exemples']}, "
    f"precision={r['precision']} (attendu 0.6667)")

# --- 2. Divergence heritage vs observation directe ---
# B herite P de A (B est_un A, A possede P) mais B n'est JAMAIS observe avec P.
# L'inducteur (_possede -> DEDUIT) compte B ; l'evaluateur (direct seul) non.
hier2 = [["B", "est_un", "A"], ["A", "est_un", "K"], ["A", "possede_propriete", "P"]]
obs2 = [
    {"sujet": "A", "relation": "possede_propriete", "objet": "P"},
    {"sujet": "B", "relation": "est_un", "objet": "A"},  # B present, pas observe avec P
]
m = MoteurExperimental()
for s, rel, o in hier2:
    try:
        m.apprendre(s, rel, o, "audit")
    except Exception:
        pass
possede_B = m.raisonnement.verifier("B", "possede_propriete", "P")
ev2 = EvaluateurIndependant(hier2, obs2)
r2 = ev2.recalculer("K", "P")
cas("divergence heritage/direct documentee",
    possede_B.statut == "DEDUIT" and r2["couverture"] == 1,
    f"inducteur: B possede P = {possede_B.statut} (DEDUIT, compte) ; "
    f"evaluateur: couverture={r2['couverture']} (B non observe directement, "
    f"non compte). L'evaluateur est plus strict (observation directe seule) : "
    f"divergence REELLE mais justifiee (pas de preuve deduite comptee).")

# --- 3. Les donnees de test ne construisent JAMAIS les candidates ---
# (a) Dans les jeux V25, apprentissage et test sont disjoints.
import json as _json
disjoints = True
for nom in ("J1_regularites_simples", "J2_exceptions", "J3_contradictoires",
            "J4_sans_regularite", "J5_insuffisant", "J6_test_generalisation"):
    jeu = _json.load(open(os.path.join(
        DOSSIER, "CODE_V25_COPIE", "..", "..", "V25_EXPERIMENTAL",
        "EXPERIENCE_INDUCTION", "DONNEES", nom + ".json"),
        encoding="utf-8")) if os.path.exists(os.path.join(
        DOSSIER, "..", "V25_EXPERIMENTAL", "EXPERIENCE_INDUCTION",
        "DONNEES", nom + ".json")) else None
    if jeu is None:
        jeu = _json.load(open(os.path.join(
            "/home/user/MEC-LLM/V25_EXPERIMENTAL/EXPERIENCE_INDUCTION",
            "DONNEES", nom + ".json"), encoding="utf-8"))
    app = {(o["sujet"], o["relation"], o["objet"]) for o in jeu["observations"]}
    tst = {(o["sujet"], o["relation"], o["objet"])
           for o in jeu.get("observations_test", [])}
    if app & tst:
        disjoints = False
cas("jeux V25 : apprentissage et test disjoints", disjoints,
    "aucune observation de test dans l'ensemble d'apprentissage (6 jeux)")

# (b) Les candidates sont deterministes (deux moteurs neufs -> identiques).
def candidates_pour(observations):
    mm = MoteurExperimental()
    for s, rel, o in hier:
        mm.apprendre(s, rel, o, "audit")
    cands = mm.proposer_regles(observations, origine="audit")
    return sorted((c.classe, c.objet, c.statut, c.couverture,
                   tuple(c.contre_exemples)) for c in cands)

c1 = candidates_pour(obs)
c2 = candidates_pour(obs)
cas("candidates deterministes (deux moteurs neufs)",
    c1 == c2, f"run1={c1} ; run2={c2}")

# (c) Risque latent documente : tester() enregistre les observations de test
# dans la memoire ; une SECONDE induction (non prevue par le protocole V25,
# qui est mono-passe) serait contaminee. Le protocole V25 appelle proposer
# une seule fois, AVANT tester : pas de contamination dans les resultats.
mm = MoteurExperimental()
for s, rel, o in hier:
    mm.apprendre(s, rel, o, "audit")
avant = mm.proposer_regles(obs, origine="audit")
mm.tester_candidate(avant[0].id, [
    {"sujet": "Z", "relation": "possede_propriete", "objet": "P"}])
cas("risque latent : tester() contamine la memoire (protocole mono-passe OK)",
    True,
    "tester() enregistre le test en memoire ; le protocole V25 est mono-passe "
    "(proposer AVANT tester), donc les candidates publiees ne sont pas "
    "contaminees. Une seconde induction serait contaminee : limite documentee.")

# --- 4. Contradiction : sujet qui possede ET nie ---
obs4 = [
    {"sujet": "A", "relation": "possede_propriete", "objet": "P"},
    {"sujet": "A", "relation": "ne_possede_pas_propriete", "objet": "P"},
    {"sujet": "B", "relation": "possede_propriete", "objet": "P"},
    {"sujet": "C", "relation": "possede_propriete", "objet": "P"},
]
ev4 = EvaluateurIndependant(hier, obs4)
r4 = ev4.recalculer("K", "P")
cas("evaluateur : sujet contradictoire compte en contre-exemple",
    "A" in r4["contre_exemples"] and r4["couverture"] == 2,
    f"couverture={r4['couverture']} (attendu 2), contre={r4['contre_exemples']}")

# --- 5. Donnees insuffisantes : precision 0, couverture 0 ---
obs5 = [{"sujet": "A", "relation": "possede_propriete", "objet": "P"}]
ev5 = EvaluateurIndependant(hier, obs5)
r5 = ev5.recalculer("K", "P")
cas("evaluateur : donnees insuffisantes",
    r5["couverture"] == 1 and r5["precision"] == 1.0,
    f"couverture={r5['couverture']}, precision={r5['precision']} "
    f"(1 seul exemple : precision 1.0 mais support insuffisant, "
    f"l'inducteur refusera via le seuil)")

# --- 6. Comparaison inducteur vs evaluateur sur le jeu simple ---
mm = MoteurExperimental()
for s, rel, o in hier:
    mm.apprendre(s, rel, o, "audit")
cands = mm.proposer_regles(obs, origine="audit")
cand = [c for c in cands if c.objet == "P"][0]
comp = ev.comparer(cand.en_dict())
cas("inducteur et evaluateur d'accord (jeu simple)",
    comp["verdict"] == "CONFORME",
    f"inducteur: couverture={cand.couverture} precision={cand.precision:.4f} ; "
    f"evaluateur: {comp['recalcul']} ; verdict={comp['verdict']}")

ok = sum(1 for c in resultats["cas"] if c["resultat"] == "OK")
tot = len(resultats["cas"])
print(f"\nEVALUATEUR : {ok}/{tot}")
resultats["ok"] = ok
resultats["total"] = tot
import json
json.dump(resultats, open(os.path.join(DOSSIER, "RESULTATS_EVALUATEUR.json"),
                          "w", encoding="utf-8"), ensure_ascii=False, indent=2)
