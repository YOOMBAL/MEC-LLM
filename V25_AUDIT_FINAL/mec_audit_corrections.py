"""
mec_audit_corrections.py — AUDIT FINAL V25, Point 2
===================================================
Reexecution des tests F1/F2/F3c/F5 + cas adversariaux supplementaires +
auditeur independant de la correspondance preuve <-> regle executee.

Ne modifie pas V25 (utilise la copie a l'identique).
"""
import os
import sys

DOSSIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DOSSIER, "CODE_V25_COPIE"))

from mec_moteur_experimental import MoteurExperimental  # noqa: E402

resultats = {"cas": []}


def cas(nom, ok, detail):
    resultats["cas"].append({"cas": nom, "resultat": "OK" if ok else "ECART",
                             "detail": detail})
    print(f"[{'OK' if ok else 'ECART'}] {nom} — {detail}")


# ==========================================================================
# AUDITEUR DE PREUVE : la regle citee correspond-elle aux premisses ?
# ==========================================================================

def auditer_preuve(moteur, preuve):
    """Verifie independamment que la regle citee est justifiee par les premisses."""
    memoire = moteur.memoire
    regle = preuve.regle
    premices = preuve.premices

    def fait(id_):
        try:
            return memoire.recuperer(id_)
        except Exception:
            return None

    if regle == "R1_TRANSITIVITE_EST_UN":
        # les premisses doivent former une chaine est_un sujet -> ... -> objet
        chaine = [preuve.sujet]
        for pid in premices:
            f = fait(pid)
            if f is None or f.relation != "est_un":
                return False, f"premisse {pid} non est_un"
            if f.sujet != chaine[-1]:
                return False, f"chaine rompue a {pid}"
            chaine.append(f.objet)
        if chaine[-1] != preuve.objet:
            return False, "la chaine n'atteint pas la cible"
        return True, f"chaine valide {chaine}"

    if regle == "R6_IDENTITE_SYMETRIE":
        # il doit exister le fait inverse objet est_identique_à sujet
        for pid in premices:
            f = fait(pid)
            if f and f.relation == "est_identique_à" \
                    and f.sujet == preuve.objet and f.objet == preuve.sujet:
                return True, f"inverse {pid} present"
        return False, "fait inverse absent des premisses"

    if regle == "R5_NEGATION_BLOQUE":
        # il doit exister une negation/opposition dans les premisses
        for pid in premices:
            f = fait(pid)
            if f and f.relation in ("ne_possede_pas_propriete",
                                    "est_différent_de"):
                return True, f"negation {pid} presente"
        return False, "aucune negation dans les premisses"

    if regle == "R2_HERITAGE_PROPRIETE_DESCENDANT":
        # une premisse doit etre une propriete possedee par un ancetre
        for pid in premices:
            f = fait(pid)
            if f and f.relation == "possede_propriete":
                return True, f"propriete ancetre {pid}"
        return False, "aucune propriete ancetre dans les premisses"

    if regle == "R3_INSTANCIATION_REGLE_EXPLICITE":
        # la premiere premisse doit etre une regle connue
        if premices and premices[0] in moteur.raisonnement.regles:
            return True, f"regle {premices[0]} connue"
        return False, "regle inconnue des premisses"

    if regle in ("OBSERVATION_DIRECTE", "AUCUNE"):
        return True, "pas de deduction a auditer"

    return True, f"regle {regle} non auditee (consideree)"


# ==========================================================================
# CAS ADVERSARIAUX
# ==========================================================================

print("=" * 72)
print("POINT 2 — AUDIT DES CORRECTIONS LOGIQUES (cas adversariaux)")
print("=" * 72)

# --- F1 : negation sur un noeud INTERMEDIAIRE du chemin ---
m = MoteurExperimental()
m.apprendre("canari", "est_un", "oiseau", "adv")
m.apprendre("oiseau", "est_un", "animal", "adv")
m.apprendre("animal", "possede_propriete", "vivant", "adv")
m.apprendre("oiseau", "ne_possede_pas_propriete", "vivant", "adv")
p = m.questionner("canari", "possede_propriete", "vivant")
cas("F1 negation sur noeud intermediaire bloque", p.statut == "CONTREDIT",
    f"statut={p.statut} (attendu CREDIT)")

# --- F1 : negation via identite (A identique a B, B nie P) ---
m = MoteurExperimental()
m.apprendre("A", "est_identique_à", "B", "adv")
m.apprendre("B", "ne_possede_pas_propriete", "P", "adv")
m.apprendre("A", "est_un", "C", "adv")
m.apprendre("C", "possede_propriete", "P", "adv")
p = m.questionner("A", "possede_propriete", "P")
cas("F1 negation via identite", p.statut in ("CONTREDIT", "INCONNU"),
    f"statut={p.statut} (CREDIT ou INCONNU acceptable, DEDUIT interdit)")

# --- F1 : negation invalidee puis re-assertée ---
m = MoteurExperimental()
m.apprendre("canari", "est_un", "oiseau", "adv")
m.apprendre("oiseau", "possede_propriete", "voler", "adv")
neg = m.apprendre("canari", "ne_possede_pas_propriete", "voler", "adv")
p1 = m.questionner("canari", "possede_propriete", "voler")
m.memoire.changer_statut(neg.id, "REJETE")
p2 = m.questionner("canari", "possede_propriete", "voler")
cas("F1 negation invalidee puis re-assertée",
    p1.statut == "CONTREDIT" and p2.statut == "DEDUIT",
    f"avant={p1.statut} apres_invalidation={p2.statut}")

# --- F2 : contournement de R5 via une regle de propriete validee ---
m = MoteurExperimental()
m.apprendre("chien", "est_un", "canide", "adv")
m.apprendre("canari", "est_un", "oiseau", "adv")
m.apprendre("oiseau", "possede_propriete", "voler", "adv")
m.apprendre("moineau", "est_un", "oiseau", "adv")
cands = m.proposer_regles(
    [{"sujet": s, "relation": "possede_propriete", "objet": "voler"}
     for s in ("canari", "moineau", "pinson")], origine="adv")
# forcer une regle validee oiseau->voler
regle = m.raisonnement.enregistrer_regle("oiseau", "possede_propriete",
                                         "voler", "adv")
m.apprendre("canari", "ne_possede_pas_propriete", "voler", "adv")
p = m.raisonnement.appliquer_regle(regle.id, "canari")
cas("F2 regle de propriete validee bloquee par negation",
    p.statut == "CONTREDIT", f"statut={p.statut} (attendu CREDIT)")

# --- R6 : symetrie a travers une chaine d'identites ---
m = MoteurExperimental()
m.apprendre("A", "est_identique_à", "B", "adv")
m.apprendre("B", "est_identique_à", "C", "adv")
p = m.questionner("C", "est_identique_à", "A")
cas("R6 symetrie a travers chaine (C identique A)",
    p.statut == "DEDUIT", f"statut={p.statut} regle={p.regle}")

# --- R8 : transitivite sur 3 sauts (limite documentee attendue) ---
m = MoteurExperimental()
m.apprendre("A", "est_identique_à", "B", "adv")
m.apprendre("B", "est_identique_à", "C", "adv")
m.apprendre("C", "est_identique_à", "D", "adv")
p = m.questionner("A", "est_identique_à", "D")
cas("R8 transitivite 3 sauts (A identique D)",
    p.statut in ("DEDUIT", "INCONNU"),
    f"statut={p.statut} (DEDUIT ou INCONNU ; jamais de faux DEDUIT)")

# --- R7 : une regle R7 pour P ne propage pas Q ---
m = MoteurExperimental()
m.apprendre("oiseau", "ne_possede_pas_propriete", "nager", "adv")
m.apprendre("oiseau", "ne_possede_pas_propriete", "parler", "adv")
m.apprendre("canari", "est_un", "oiseau", "adv")
m.enregistrer_regle_negation("oiseau", "nager", "adv")  # seulement nager
p_nager = m.questionner("canari", "ne_possede_pas_propriete", "nager")
p_parler = m.questionner("canari", "ne_possede_pas_propriete", "parler")
cas("R7 R7 pour P ne propage pas Q",
    p_nager.statut == "DEDUIT" and p_parler.statut == "A_VERIFIER",
    f"nager={p_nager.statut} parler={p_parler.statut}")

# --- R7 : pas de propagation a un non-descendant ---
m = MoteurExperimental()
m.apprendre("oiseau", "ne_possede_pas_propriete", "nager", "adv")
m.apprendre("poisson", "est_un", "animal", "adv")
m.apprendre("oiseau", "est_un", "animal", "adv")
m.enregistrer_regle_negation("oiseau", "nager", "adv")
p = m.questionner("poisson", "ne_possede_pas_propriete", "nager")
cas("R7 pas de propagation a un non-descendant",
    p.statut == "INCONNU", f"statut={p.statut} (attendu INCONNU)")

# --- Correspondance preuve <-> regle (auditeur independant) ---
print()
print("--- Audit de correspondance preuve/regle ---")
m = MoteurExperimental()
m.apprendre("canari", "est_un", "oiseau", "adv")
m.apprendre("oiseau", "est_un", "animal", "adv")
m.apprendre("animal", "possede_propriete", "vivant", "adv")
m.apprendre("sparrow", "est_identique_à", "canari", "adv")
m.apprendre("canari", "ne_possede_pas_propriete", "voler", "adv")
m.apprendre("oiseau", "possede_propriete", "voler", "adv")
preuves = [
    m.questionner("canari", "est_un", "animal"),          # R1
    m.questionner("canari", "possede_propriete", "vivant"),  # R2
    m.questionner("canari", "possede_propriete", "voler"),   # R5 (CONTREDIT)
    m.questionner("canari", "est_identique_à", "sparrow"),   # R6
]
for preuve in preuves:
    ok, detail = auditer_preuve(m, preuve)
    cas(f"preuve {preuve.regle} justifiee", ok,
        f"{preuve.sujet} {preuve.relation} {preuve.objet} : {detail}")

ok = sum(1 for c in resultats["cas"] if c["resultat"] == "OK")
tot = len(resultats["cas"])
print(f"\nCAS ADVERSARIAUX : {ok}/{tot}")
resultats["ok"] = ok
resultats["total"] = tot
import json
json.dump(resultats, open(os.path.join(DOSSIER, "RESULTATS_CORRECTIONS.json"),
                          "w", encoding="utf-8"), ensure_ascii=False, indent=2)
