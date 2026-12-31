"""
mec_tests_v25_1.py — SUITE DE VALIDATION MEC-LLM V25.1
=====================================================
Couvre :
  - Objectif 1 : F1 via identite (10 tests)
  - Objectif 2 : R6 en chaine / fermeture transitive (9 tests)
  - Objectif 3 : Induction repetee sans contamination (7 tests)
  - Objectif 4 : Clarification D01 (1 test)

Executer : python3 mec_tests_v25_1.py
"""
import json
import os
import sys
import tempfile

DOSSIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, DOSSIER)

from mec_moteur_experimental import MoteurExperimental  # noqa: E402

resultats = {"tests": []}


def verifier(code: str, ok: bool, detail: str) -> None:
    resultats["tests"].append({"code": code, "resultat": "REUSSI" if ok else "ECHEC",
                               "detail": detail})
    print(f"[{'REUSSI' if ok else 'ECHEC'}] {code} — {detail}")


print("=" * 72)
print("MEC-LLM V25.1 — SUITE DE VALIDATION (Objectifs 1, 2, 3, 4)")
print("=" * 72)

# ==========================================================================
# OBJECTIF 1 — F1 VIA IDENTITE (10 tests)
# ==========================================================================
print("\n--- Objectif 1 : F1 via identite ---")

# 1.1 Negation portee par A
m = MoteurExperimental()
m.apprendre("A", "est_identique_à", "B", "t1")
m.apprendre("A", "ne_possede_pas_propriete", "P", "t1")
m.apprendre("A", "est_un", "C", "t1")
m.apprendre("C", "possede_propriete", "P", "t1")
p = m.questionner("A", "possede_propriete", "P")
verifier("F1_ID.1 negation portee par A", p.statut == "CONTREDIT",
         f"statut={p.statut} regle={p.regle}")

# 1.2 Negation portee par B
m = MoteurExperimental()
m.apprendre("A", "est_identique_à", "B", "t1")
m.apprendre("B", "ne_possede_pas_propriete", "P", "t1")
m.apprendre("A", "est_un", "C", "t1")
m.apprendre("C", "possede_propriete", "P", "t1")
p = m.questionner("A", "possede_propriete", "P")
verifier("F1_ID.2 negation portee par B",
         p.statut == "CONTREDIT" and p.regle == "R5_NEGATION_BLOQUE",
         f"statut={p.statut} regle={p.regle} premices={p.premices}")

# 1.3 Identite inversee (B est_identique_à A)
m = MoteurExperimental()
m.apprendre("B", "est_identique_à", "A", "t1")
m.apprendre("B", "ne_possede_pas_propriete", "P", "t1")
m.apprendre("A", "est_un", "C", "t1")
m.apprendre("C", "possede_propriete", "P", "t1")
p = m.questionner("A", "possede_propriete", "P")
verifier("F1_ID.3 identite inversee", p.statut == "CONTREDIT",
         f"statut={p.statut} premices={p.premices}")

# 1.4 Plusieurs alias (A=B, B=D, D nie P)
m = MoteurExperimental()
m.apprendre("A", "est_identique_à", "B", "t1")
m.apprendre("B", "est_identique_à", "D", "t1")
m.apprendre("D", "ne_possede_pas_propriete", "P", "t1")
m.apprendre("A", "est_un", "C", "t1")
m.apprendre("C", "possede_propriete", "P", "t1")
p = m.questionner("A", "possede_propriete", "P")
verifier("F1_ID.4 plusieurs alias", p.statut == "CONTREDIT",
         f"statut={p.statut} premices={p.premices}")

# 1.5 Propriete heritee par classe (A est_un S, S est_un C, C possede P)
m = MoteurExperimental()
m.apprendre("A", "est_identique_à", "B", "t1")
m.apprendre("B", "ne_possede_pas_propriete", "P", "t1")
m.apprendre("A", "est_un", "S", "t1")
m.apprendre("S", "est_un", "C", "t1")
m.apprendre("C", "possede_propriete", "P", "t1")
p = m.questionner("A", "possede_propriete", "P")
verifier("F1_ID.5 propriete heritee multi-niveaux", p.statut == "CONTREDIT",
         f"statut={p.statut} premices={p.premices}")

# 1.6 Propriete acquise directement sur A, negation sur B
m = MoteurExperimental()
m.apprendre("A", "est_identique_à", "B", "t1")
m.apprendre("A", "possede_propriete", "P", "t1")
m.apprendre("B", "ne_possede_pas_propriete", "P", "t1")
p = m.questionner("A", "possede_propriete", "P")
verifier("F1_ID.6 propriete directe vs negation sur B",
         p.statut == "CONTREDIT" and p.regle == "R5_NEGATION_BLOQUE",
         f"statut={p.statut} premices={p.premices}")

# 1.7 Identite contradictoire (A=B et A!=B)
m = MoteurExperimental()
m.apprendre("A", "est_identique_à", "B", "t1")
m.apprendre("A", "est_différent_de", "B", "t1")
p = m.questionner("A", "est_identique_à", "B")
verifier("F1_ID.7 identite contradictoire", p.statut == "CONTREDIT",
         f"statut={p.statut} regle={p.regle}")

# 1.8 Identite non validee (HYPOTHESE) ne propage pas la negation
m = MoteurExperimental()
m.memoire.enregistrer(sujet="A", relation="est_identique_à", objet="B",
                      origine="t1", type="HYPOTHESE")
m.apprendre("B", "ne_possede_pas_propriete", "P", "t1")
m.apprendre("A", "est_un", "C", "t1")
m.apprendre("C", "possede_propriete", "P", "t1")
p = m.questionner("A", "possede_propriete", "P")
verifier("F1_ID.8 identite non validee exclue", p.statut == "DEDUIT",
         f"statut={p.statut} (attendu DEDUIT car A=B est seulement HYPOTHESE)")

# 1.9 Negation invalidee par decision humaine
m = MoteurExperimental()
m.apprendre("A", "est_identique_à", "B", "t1")
neg = m.apprendre("B", "ne_possede_pas_propriete", "P", "t1")
m.apprendre("A", "est_un", "C", "t1")
m.apprendre("C", "possede_propriete", "P", "t1")
p_avant = m.questionner("A", "possede_propriete", "P")
m.memoire.changer_statut(neg.id, "REJETE")
p_apres = m.questionner("A", "possede_propriete", "P")
verifier("F1_ID.9 negation invalidee par humain",
         p_avant.statut == "CONTREDIT" and p_apres.statut == "DEDUIT",
         f"avant={p_avant.statut} apres={p_apres.statut}")

# 1.10 Plusieurs chemins d'heritage
m = MoteurExperimental()
m.apprendre("A", "est_identique_à", "B", "t1")
m.apprendre("B", "ne_possede_pas_propriete", "P", "t1")
m.apprendre("A", "est_un", "C1", "t1")
m.apprendre("A", "est_un", "C2", "t1")
m.apprendre("C1", "possede_propriete", "P", "t1")
m.apprendre("C2", "possede_propriete", "P", "t1")
p = m.questionner("A", "possede_propriete", "P")
verifier("F1_ID.10 plusieurs chemins d'heritage", p.statut == "CONTREDIT",
         f"statut={p.statut} regle={p.regle}")


# ==========================================================================
# OBJECTIF 2 — R6 EN CHAINE / FERMETURE TRANSITIVE (9 tests)
# ==========================================================================
print("\n--- Objectif 2 : R6 en chaine ---")

# 2.1 A=B et B=C -> C=A
m = MoteurExperimental()
m.apprendre("A", "est_identique_à", "B", "t2")
m.apprendre("B", "est_identique_à", "C", "t2")
p = m.questionner("C", "est_identique_à", "A")
verifier("R6_CH.1 A=B et B=C -> C=A", p.statut == "DEDUIT",
         f"statut={p.statut} regle={p.regle} premices={p.premices}")

# 2.2 A=B, B=C, C=D -> D=A et A=D
m = MoteurExperimental()
m.apprendre("A", "est_identique_à", "B", "t2")
m.apprendre("B", "est_identique_à", "C", "t2")
m.apprendre("C", "est_identique_à", "D", "t2")
p1 = m.questionner("A", "est_identique_à", "D")
p2 = m.questionner("D", "est_identique_à", "A")
verifier("R6_CH.2 A=B=C=D dans les deux sens",
         p1.statut == "DEDUIT" and p2.statut == "DEDUIT",
         f"A->D={p1.statut} D->A={p2.statut}")

# 2.3 Identites dans un ordre inverse
m = MoteurExperimental()
m.apprendre("C", "est_identique_à", "B", "t2")
m.apprendre("B", "est_identique_à", "A", "t2")
p = m.questionner("A", "est_identique_à", "C")
verifier("R6_CH.3 ordre inverse", p.statut == "DEDUIT",
         f"statut={p.statut} premices={p.premices}")

# 2.4 Chaine longue (10 noeuds)
m = MoteurExperimental()
for i in range(9):
    m.apprendre(f"N{i}", "est_identique_à", f"N{i+1}", "t2")
p = m.questionner("N9", "est_identique_à", "N0")
verifier("R6_CH.4 chaine longue (10 noeuds)",
         p.statut == "DEDUIT" and len(p.premices) == 9,
         f"statut={p.statut} len(premices)={len(p.premices)}")

# 2.5 Cycle A=B=C=A sans boucle infinie
m = MoteurExperimental()
m.apprendre("A", "est_identique_à", "B", "t2")
m.apprendre("B", "est_identique_à", "C", "t2")
m.apprendre("C", "est_identique_à", "A", "t2")
p = m.questionner("A", "est_identique_à", "Z")
verifier("R6_CH.5 cycle sans boucle infinie", p.statut == "INCONNU",
         f"statut={p.statut}")

# 2.6 Identite inconnue
m = MoteurExperimental()
m.apprendre("A", "est_identique_à", "B", "t2")
p = m.questionner("A", "est_identique_à", "X")
verifier("R6_CH.6 identite inconnue", p.statut == "INCONNU",
         f"statut={p.statut}")

# 2.7 Identite contradictoire en chaine (A=B, B=C, A!=C)
m = MoteurExperimental()
m.apprendre("A", "est_identique_à", "B", "t2")
m.apprendre("B", "est_identique_à", "C", "t2")
m.apprendre("A", "est_différent_de", "C", "t2")
p = m.questionner("C", "est_identique_à", "A")
verifier("R6_CH.7 contradiction en chaine", p.statut == "CONTREDIT",
         f"statut={p.statut} regle={p.regle}")

# 2.8 Relations seulement hypothetiques exclues
m = MoteurExperimental()
m.memoire.enregistrer(sujet="A", relation="est_identique_à", objet="B",
                      origine="t2", type="HYPOTHESE")
m.apprendre("B", "est_identique_à", "C", "t2")
p = m.questionner("C", "est_identique_à", "A")
verifier("R6_CH.8 hypothese exclue de la fermeture", p.statut == "INCONNU",
         f"statut={p.statut}")

# 2.9 Redemarrage et persistance
with tempfile.TemporaryDirectory() as tmp:
    chemin = os.path.join(tmp, "mem.json")
    m1 = MoteurExperimental()
    m1.apprendre("A", "est_identique_à", "B", "t2")
    m1.apprendre("B", "est_identique_à", "C", "t2")
    m1.memoire.sauvegarder_json(chemin)
    from mec_memoire import Memoire
    m2 = MoteurExperimental()
    m2.memoire = Memoire.charger_json(chemin)
    m2.raisonnement.memoire = m2.memoire
    p = m2.questionner("C", "est_identique_à", "A")
    verifier("R6_CH.9 persistance apres redemarrage", p.statut == "DEDUIT",
             f"statut={p.statut} premices={p.premices}")


# ==========================================================================
# OBJECTIF 3 — INDUCTION REPETEE SANS CONTAMINATION (7 tests)
# ==========================================================================
print("\n--- Objectif 3 : Induction repetee sans contamination ---")

hier = [["x1", "est_un", "K"], ["x2", "est_un", "K"], ["x3", "est_un", "K"]]
obs_app = [{"sujet": s, "relation": "possede_propriete", "objet": "P"}
           for s in ("x1", "x2", "x3")]
obs_test = [
    {"sujet": "t1", "relation": "possede_propriete", "objet": "P"},
    {"sujet": "t2", "relation": "ne_possede_pas_propriete", "objet": "P"},
]

# 3.1 Deux inductions successives sur la meme instance apres tester()
m = MoteurExperimental()
for s, rel, o in hier:
    m.apprendre(s, rel, o, "t3")
c1 = m.proposer_regles(obs_app, origine="t3")
nb_faits_avant = len(m.memoire.tous())
res_test = m.tester_candidate(c1[0].id, obs_test)
nb_faits_apres = len(m.memoire.tous())
c2 = m.proposer_regles(obs_app, origine="t3")
verifier("IND.1 pas de contamination apres tester()",
         nb_faits_avant == nb_faits_apres
         and res_test["memoire_modifiee"] is False
         and c1[0].couverture == c2[0].couverture
         and c1[0].precision == c2[0].precision,
         f"faits avant={nb_faits_avant} apres={nb_faits_apres} "
         f"cov1={c1[0].couverture} cov2={c2[0].couverture}")

# 3.2 Deux moteurs independants donnent le meme resultat
m_a = MoteurExperimental()
m_b = MoteurExperimental()
for mm in (m_a, m_b):
    for s, rel, o in hier:
        mm.apprendre(s, rel, o, "t3")
ca = m_a.proposer_regles(obs_app, origine="t3")[0]
cb = m_b.proposer_regles(obs_app, origine="t3")[0]
verifier("IND.2 deux moteurs independants identiques",
         (ca.classe, ca.objet, ca.statut, ca.couverture, ca.precision)
         == (cb.classe, cb.objet, cb.statut, cb.couverture, cb.precision),
         f"A=({ca.classe},{ca.statut},{ca.couverture}) B=({cb.classe},{cb.statut},{cb.couverture})")

# 3.3 Idempotence de tester() (repetition du meme jeu)
r1 = m.tester_candidate(c1[0].id, obs_test)
r2 = m.tester_candidate(c1[0].id, obs_test)
verifier("IND.3 idempotence de tester()",
         r1["metriques"] == r2["metriques"],
         f"r1={r1['metriques']} r2={r2['metriques']}")

# 3.4 Changement d'ordre des jeux de test
r_inv = m.tester_candidate(c1[0].id, list(reversed(obs_test)))
verifier("IND.4 invariance a l'ordre du jeu de test",
         r1["metriques"] == r_inv["metriques"],
         f"normal={r1['metriques']} inverse={r_inv['metriques']}")

# 3.5 Redemarrage : memoire non polluee par le test
with tempfile.TemporaryDirectory() as tmp:
    chemin = os.path.join(tmp, "mem_ind.json")
    m.memoire.sauvegarder_json(chemin)
    from mec_memoire import Memoire
    m_re = MoteurExperimental()
    m_re.memoire = Memoire.charger_json(chemin)
    m_re.raisonnement.memoire = m_re.memoire
    t_presents = [f for f in m_re.memoire.tous() if f.sujet in ("t1", "t2")]
    verifier("IND.5 memoire apres redemarrage sans faits de test",
             len(t_presents) == 0,
             f"faits de test retrouves={len(t_presents)}")

# 3.6 Reutilisation d'une memoire pour une autre induction
c3 = m.proposer_regles(obs_app, origine="t3_bis")
verifier("IND.6 reutilisation de la memoire stable",
         c3[0].couverture == c1[0].couverture,
         f"cov1={c1[0].couverture} cov3={c3[0].couverture}")

# 3.7 Ajout explicite d'une nouvelle observation d'apprentissage autorisee
m.apprendre("x4", "est_un", "K", "t3_app")
c4 = m.proposer_regles(
    obs_app + [{"sujet": "x4", "relation": "possede_propriete", "objet": "P"}],
    origine="t3_app",
)
verifier("IND.7 ajout explicite d'apprentissage pris en compte",
         c4[0].couverture == 4,
         f"couverture={c4[0].couverture} (attendu 4)")


# ==========================================================================
# OBJECTIF 4 — CLARIFICATION D01 (1 test)
# ==========================================================================
print("\n--- Objectif 4 : Clarification D01 ---")

m = MoteurExperimental()
for s in ("a1", "a2", "a3", "a4"):
    m.apprendre(s, "est_un", "reptile", "D01")
c_d01 = m.proposer_regles(
    [{"sujet": s, "relation": "possede_propriete", "objet": "ecailles"}
     for s in ("a1", "a2", "a3", "a4")],
    origine="D01",
)[0]
verifier("D01.1 prudence classe racine (profondeur 0 -> A_VERIFIER)",
         c_d01.statut == "A_VERIFIER"
         and any("profondeur 0" in j for j in c_d01.justification),
         f"statut={c_d01.statut} justification={c_d01.justification[-2]}")

# ==========================================================================
# BILAN
# ==========================================================================
ok = sum(1 for t in resultats["tests"] if t["resultat"] == "REUSSI")
tot = len(resultats["tests"])
resultats["ok"] = ok
resultats["total"] = tot
with open(os.path.join(DOSSIER, "RESULTATS_V25_1.json"),
          "w", encoding="utf-8") as f:
    json.dump(resultats, f, ensure_ascii=False, indent=2)
print(f"\nBILAN SUITE V25.1 : {ok}/{tot}")
sys.exit(0 if ok == tot else 1)
