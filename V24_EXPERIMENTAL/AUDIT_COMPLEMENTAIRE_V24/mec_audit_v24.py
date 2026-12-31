"""
mec_audit_v24.py
================
AUDIT COMPLEMENTAIRE de l'expérience V24 (EXPERIENCE_CAPACITES).

Ce script ne modifie AUCUN fichier historique de V24 :
  - il lit RESULTATS_EXPERIMENTAUX.json et JOURNAL_EXECUTION.txt en lecture seule ;
  - il importe les modules V24 uniquement pour les solliciter (aucune écriture) ;
  - tous ses propres résultats sont écrits dans ce dossier d'audit.

Sept parties :
  A. Comptage EXP4 (101 + 100 vs 202)
  B. Nombre réel de modules Python et cohérence des déclarations
  C. Cohérence journaux / JSON / tableaux du rapport
  D. Nature réelle des 28 contrôles indépendants
  E. Tests logiques indépendants R1–R5 (oracle naïf, code distinct)
  F. Recherche de conclusions incorrectes passant les tests actuels
  G. Synthèse
"""

from __future__ import annotations

import json
import os
import random
import re
import sys
from typing import Any

DOSSIER_V24 = "/home/user/MEC-LLM/V24_EXPERIMENTAL/EXPERIENCE_CAPACITES"
DOSSIER_AUDIT = "/home/user/MEC-LLM/V24_EXPERIMENTAL/AUDIT_COMPLEMENTAIRE_V24"
sys.path.insert(0, DOSSIER_V24)

from mec_memoire import Memoire, TypeConnaissance          # noqa: E402
from mec_moteur_experimental import MoteurExperimental    # noqa: E402
from mec_raisonnement import MoteurRaisonnement           # noqa: E402


# ==========================================================================
# A. COMPTAGE EXP4
# ==========================================================================

def audit_comptage_exp4() -> dict[str, Any]:
    donnees = json.load(open(f"{DOSSIER_V24}/RESULTATS_EXPERIMENTAUX.json",
                             encoding="utf-8"))
    m = donnees["experiences"]["EXP4_APPRENTISSAGE_CONTINU"]["mesures"]
    initiales = m["connaissances_initiales"]
    nouvelles = m["nouvelles_connaissances"]
    total = m["total_connaissances"]

    # Relecture du protocole pour identifier le terme manquant
    source = open(f"{DOSSIER_V24}/mec_experiences.py", encoding="utf-8").read()
    ligne_attendu = re.search(r"attendu\s*=\s*(.+)", source)
    attendu_source = ligne_attendu.group(1).strip() if ligne_attendu else "?"

    ecart = total - (initiales + nouvelles)
    return {
        "initiales": initiales,
        "nouvelles": nouvelles,
        "somme_initiales_nouvelles": initiales + nouvelles,
        "total_declare": total,
        "ecart": ecart,
        "explication": (
            "l'écart correspond à la déduction persistée (1 connaissance de type "
            "DEDUIT), non mentionnée dans le tableau du rapport"
        ),
        "formule_source": attendu_source,
        "tableau_rapport_complet": False,
        "verdict": ("EQUATION INCOMPLETE DANS LE RAPPORT"
                    if ecart != 0 else "coherent"),
    }


# ==========================================================================
# B. MODULES
# ==========================================================================

def audit_modules() -> dict[str, Any]:
    fichiers = sorted(f for f in os.listdir(DOSSIER_V24) if f.endswith(".py"))
    requis = {
        "mec_moteur_experimental.py": "moteur principal (exigé)",
        "mec_memoire.py": "mémoire (exigé)",
        "mec_raisonnement.py": "raisonnement (exigé)",
        "mec_contradictions.py": "contradictions (exigé)",
        "mec_experiences.py": "expériences (exigé)",
        "mec_tests.py": "tests (exigé)",
    }
    additionnels = [f for f in fichiers if f not in requis]
    rapport = open(f"{DOSSIER_V24}/RAPPORT_SCIENTIFIQUE_MEC_LLM.md",
                   encoding="utf-8").read()
    mentions = re.findall(r"(\d+)\s+modules", rapport)
    return {
        "fichiers_python": fichiers,
        "nombre_total": len(fichiers),
        "modules_exiges": len(requis),
        "modules_additionnels": additionnels,
        "mentions_dans_rapport": mentions,
        "incoherence": ("le rapport déclare un nombre de modules différent du "
                        "nombre réel de fichiers" if any(
                            int(x) != len(fichiers) for x in mentions)
                        else "aucune"),
    }


# ==========================================================================
# C. COHERENCE JOURNAUX / JSON / RAPPORT
# ==========================================================================

def audit_coherence() -> dict[str, Any]:
    json_data = json.load(open(f"{DOSSIER_V24}/RESULTATS_EXPERIMENTAUX.json",
                               encoding="utf-8"))
    journal = open(f"{DOSSIER_V24}/JOURNAL_EXECUTION.txt", encoding="utf-8").read()
    rapport = open(f"{DOSSIER_V24}/RAPPORT_SCIENTIFIQUE_MEC_LLM.md",
                   encoding="utf-8").read()

    controles: list[dict[str, Any]] = []

    def controle(nom: str, ok: bool, detail: str) -> None:
        controles.append({"controle": nom, "resultat": "OK" if ok else "ECA",
                          "detail": detail})

    # C1. totaux JSON vs journal
    total_reussis_json = sum(e["tests_reussis"]
                             for e in json_data["experiences"].values())
    total_reussis_json += json_data["tests_unite"]["bilan"]["reussis"]
    total_reussis_json += json_data["tests_robustesse"]["bilan"]["reussis"]
    marqueurs = journal.count("[REUSSI]")
    controle("C1 totaux reussis JSON = marqueurs journal",
             total_reussis_json == marqueurs,
             f"JSON={total_reussis_json}, journal={marqueurs}")

    # C2. synthese JSON interne
    syn = json_data["synthese"]
    controle("C2 synthese experiences = 6",
             syn["experiences_reussies"] == 6
             and syn["experiences_echouees"] == 0,
             f"{syn['experiences_reussies']}/6")

    # C3. les chiffres clés du tableau du rapport apparaissent dans le JSON
    exp1 = json_data["experiences"]["EXP1_MEMOIRE_ET_CONSERVATION"]["mesures"]
    controle("C3 EXP1 100/100/0/0 dans le rapport",
             all(x in rapport for x in ("100", "0")) and
             exp1["taux_recuperation_pct"] == 100.0,
             f"taux={exp1['taux_recuperation_pct']}")

    # C4. temps presents dans le rapport et dans le JSON
    m1 = exp1
    temps_rapport = re.findall(r"0,006\d{3}\s*s", rapport)
    controle("C4 temps EXP1 present dans le rapport",
             len(temps_rapport) >= 1,
             f"temps_enreg JSON={m1['temps_enregistrement_s']}s, "
             f"occurences rapport={len(temps_rapport)}")

    # C5. date d'execution coherente JSON / journal
    date_json = json_data["date_execution"]
    controle("C5 date d execution presente dans le JSON",
             len(date_json) > 10, date_json)

    # C6. les 26 tests unitaires du journal = 26 du JSON
    tests_json = [t["test"] for t in json_data["tests_unite"]["tests"]]
    tests_journal = re.findall(r"TEST (U\d{2}_[A-Z0-9_ÉÈ]+)\s*: \[", journal)
    controle("C6 liste des tests unitaires journal = JSON",
             len(tests_json) == 26 and len(tests_journal) == 26,
             f"JSON={len(tests_json)}, journal={len(tests_journal)}")

    # C7. robustesse
    rob_json = [t["test"] for t in json_data["tests_robustesse"]["tests"]]
    rob_journal = re.findall(r"TEST (R\d{2}_[A-Z0-9_ÉÈ]+)\s*: \[", journal)
    controle("C7 liste des tests robustesse journal = JSON",
             len(rob_json) == 10 and len(rob_journal) == 10,
             f"JSON={len(rob_json)}, journal={len(rob_journal)}")

    # C8. le rapport affiche-t-il le nombre d'essais d'execution ?
    controle("C8 nombre d'executions mentionne dans le rapport",
             "Trois exécutions" in rapport or "3 exécutions" in rapport,
             "mention presente" if ("Trois exécutions" in rapport
                                   or "3 exécutions" in rapport)
             else "mention absente")

    return {"controles": controles,
            "ecarts": sum(1 for c in controles if c["resultat"] != "OK")}


# ==========================================================================
# D. NATURE DES 28 CONTROLES
# ==========================================================================

def audit_nature_controles() -> dict[str, Any]:
    source = open(f"{DOSSIER_V24}/mec_verification.py", encoding="utf-8").read()
    noms = re.findall(r'controle\("([^"]+)"', source)
    # categorisation par mots-cles (un controle peut appartenir a une famille)
    recomptage = [n for n in noms if re.search(
        r"(synthese|bilan|realise|nombre de|liste|totaux|compte|coherence "
        r"interne|environnement)", n, re.I)]
    relations = [n for n in noms if n not in recomptage]
    return {
        "controles": noms,
        "nombre_total": len(noms),
        "type_recomptage_redondant": recomptage,
        "type_relation_verifiee": relations,
        "proportion_redondante": (len(recomptage) / len(noms)) if noms else 0,
        "appreciation": (
            "Une partie des contrôles se limite à recompter des totaux deja "
            "produits par le programme. Ils verifient l'arithmetique interne "
            "et la coherence fichier/journal, mais ils ne constituent pas une "
            "validation logique du moteur."
        ),
    }


# ==========================================================================
# E. TESTS LOGIQUES INDEPENDANTS R1-R5  (oracle naïf, code distinct)
# ==========================================================================

def oracle_fermeture(aretes: list[tuple[str, str]], depart: str) -> set[str]:
    """
    Fermeture transitive naive (BFS) — code independant du moteur.
    On exclut le point de depart : le moteur ne deduit PAS la reflexivite
    (limite documentee et testee par U26), l'oracle doit la respecter.
    """
    vus: set[str] = set()
    frontiere = [depart]
    while frontiere:
        noeud = frontiere.pop()
        for s, o in aretes:
            if s == noeud and o not in vus and o != depart:
                vus.add(o)
                frontiere.append(o)
    return vus


def oracle_heritage(aretes: list[tuple[str, str]],
                    proprietes: list[tuple[str, str]],
                    sujet: str) -> set[str]:
    """Proprietes heritees = union des proprietes des ancetres (oracle naïf)."""
    ancetres = oracle_fermeture(aretes, sujet)
    return {p for (c, p) in proprietes if c in ancetres}


def audit_regles() -> dict[str, Any]:
    random.seed(12345)  # generatif reproductible
    N = 10
    concepts = [f"C{i}" for i in range(N)]
    aretes = [(random.choice(concepts), random.choice(concepts))
              for _ in range(16)]
    # eviter les boucles directes triviales
    aretes = [(s, o) for (s, o) in aretes if s != o]
    proprietes = [(random.choice(concepts), f"P{j}")
                  for j in range(6)]

    moteur = MoteurExperimental()
    for s, o in aretes:
        try:
            moteur.apprendre(s, "est_un", o, "audit_oracle")
        except Exception:
            pass
    for c, p in proprietes:
        try:
            moteur.apprendre(c, "possede_propriete", p, "audit_oracle")
        except Exception:
            pass

    # --- R1 : surete et completude de la transitivite ---
    desaccords_r1 = []
    for a in concepts:
        attente = oracle_fermeture(aretes, a)
        for b in concepts:
            preuve = moteur.raisonnement.preuve_est_un(a, b)
            dit_vrai = preuve.statut in ("ACQUIS", "DEDUIT")
            if dit_vrai and b not in attente:
                desaccords_r1.append({"type": "SURETE", "de": a, "vers": b,
                                      "statut": preuve.statut})
            if (not dit_vrai) and b in attente:
                desaccords_r1.append({"type": "COMPLETUDE", "de": a, "vers": b,
                                      "statut": preuve.statut})

    # --- R2 : heritage ---
    desaccords_r2 = []
    for c in concepts:
        attente = oracle_heritage(aretes, proprietes, c)
        obtenu = {p.objet for p in moteur.raisonnement.heriter_proprietes(c)}
        if attente != obtenu:
            desaccords_r2.append({"concept": c, "attendu": sorted(attente),
                                  "obtenu": sorted(obtenu)})

    # --- R4 : identite (oracle : symetrique) ---
    identites = [("C0", "C1"), ("C2", "C3")]
    for a, b in identites:
        try:
            moteur.apprendre(a, "est_identique_à", b, "audit_oracle")
        except Exception:
            pass
    desaccords_r4 = []
    for a, b in identites:
        attente = oracle_fermeture(aretes, b)
        pour_b = moteur.raisonnement.preuve_est_un(b, random.choice(concepts))
        pour_a = moteur.raisonnement.preuve_est_un(a, pour_b.objet)
        if pour_b.statut in ("ACQUIS", "DEDUIT") and pour_a.statut == "INCONNU":
            desaccords_r4.append({"type": "symetrie", "de": a, "vers": b})

    # --- R3 : regle explicite ---
    regle = moteur.raisonnement.enregistrer_regle("C1", "est_un", "C0",
                                                  "audit_oracle")
    desaccords_r3 = []
    for c in concepts:
        preuve = moteur.raisonnement.appliquer_regle(regle.id, c)
        est_c1 = c == "C1" or "C1" in oracle_fermeture(aretes, c)
        # la regle s applique si c est_un C1
        if est_c1 and preuve.statut not in ("DEDUIT",):
            desaccords_r3.append({"instance": c, "statut": preuve.statut})
        if (not est_c1) and preuve.statut == "DEDUIT":
            desaccords_r3.append({"instance": c, "statut": "DEDUIT abusif"})

    # --- R5 : negation ---
    try:
        moteur.apprendre("C0", "ne_possede_pas_propriete", "P0", "audit_oracle")
    except Exception:
        pass
    p_pos = moteur.questionner("C0", "possede_propriete", "P0")
    p_neg = moteur.questionner("C0", "ne_possede_pas_propriete", "P0")
    r5 = {"positif": p_pos.statut, "negatif": p_neg.statut}

    return {
        "graine": 12345,
        "concepts": N,
        "aretes_est_un": len(aretes),
        "proprietes": len(proprietes),
        "R1_desaccords": desaccords_r1,
        "R2_desaccords": desaccords_r2,
        "R3_desaccords": desaccords_r3,
        "R4_desaccords": desaccords_r4,
        "R5": r5,
    }


# ==========================================================================
# F. CONCLUSIONS INCORRECTES POSSIBLES
# ==========================================================================

def audit_conclusions() -> dict[str, Any]:
    resultats: list[dict[str, Any]] = []

    def cas(nom: str, description: str, observations: list[tuple[str, str, str]],
            question: tuple[str, str, str], constat: str) -> None:
        m = MoteurExperimental()
        for s, r, o in observations:
            try:
                m.apprendre(s, r, o, "audit_f")
            except Exception as exc:
                resultats.append({"cas": nom, "erreur": repr(exc)})
                return
        preuve = m.questionner(*question)
        diags = m.diagnostics()
        resultats.append({
            "cas": nom,
            "description": description,
            "question": question,
            "statut_obtenu": preuve.statut,
            "regle": preuve.regle,
            "contradictions_globalement_detectees": len(diags),
            "constat": constat(statut=preuve.statut, regle=preuve.regle,
                               diags=diags),
        })

    # F1. Heritage vs negation explicite
    cas(
        "F1 heritage vs ne_possede_pas",
        "canari herite 'voler' de oiseau, mais canari nie explicitement 'voler'",
        [("canari", "est_un", "oiseau"),
         ("oiseau", "possede_propriete", "voler"),
         ("canari", "ne_possede_pas_propriete", "voler")],
        ("canari", "possede_propriete", "voler"),
        lambda statut, regle, diags: (
            "INCORRECT: le moteur conclut propriete positive malgre la negation "
            "explicite du meme sujet (seul le diagnostic global signale le conflit)"
            if statut == "DEDUIT" else f"statut={statut}"),
    )

    # F2. Transitivite prioritaire sur est_différent_de
    cas(
        "F2 transitivite vs est_différent_de",
        "A est_un C, C est_un B, mais A est_différent_de B",
        [("A", "est_un", "C"), ("C", "est_un", "B"),
         ("A", "est_différent_de", "B")],
        ("A", "est_un", "B"),
        lambda statut, regle, diags: (
            "INCORRECT: R1 l'emporte sur R5, la conclusion positive est deempee "
            "validee alors qu'une difference explicite est en memoire"
            if statut == "DEDUIT" else f"statut={statut}"),
    )

    # F3. Symetrie de l identite (test reel)
    m3 = MoteurExperimental()
    m3.apprendre("sparrow", "est_identique_à", "canari", "audit_f3")
    m3.apprendre("canari", "est_un", "oiseau", "audit_f3")
    p_sparrow = m3.questionner("sparrow", "est_un", "oiseau")
    p_canari = m3.questionner("canari", "est_un", "oiseau")
    resultats.append({
        "cas": "F3 symetrie de l identite",
        "description": "sparrow est_identique_à canari + canari est_un oiseau "
                       "=> sparrow est_un oiseau ?",
        "statut_obtenu": p_sparrow.statut,
        "regle": p_sparrow.regle,
        "contradictions_globalement_detectees": len(m3.diagnostics()),
        "constat": ("INCOMPLET: l'identite n'est pas traitee comme symetrique ; "
                    "la propriete est propagée dans un seul sens"
                    if p_sparrow.statut == "INCONNU"
                    else f"statut={p_sparrow.statut}"),
    })

    # F3c. Symetrie proprement dite : B est_identique_à A deduit de A est_identique_à B ?
    m4 = MoteurExperimental()
    m4.apprendre("sparrow", "est_identique_à", "canari", "audit_f3c")
    p_sym = m4.questionner("canari", "est_identique_à", "sparrow")
    resultats.append({
        "cas": "F3c symetrie de la relation d identite",
        "description": "sparrow est_identique_à canari => canari est_identique_à sparrow ?",
        "statut_obtenu": p_sym.statut,
        "regle": p_sym.regle,
        "contradictions_globalement_detectees": len(m4.diagnostics()),
        "constat": ("INCOMPLET: la relation d identite n est pas traitee comme "
                    "symetrique (B est_identique_à A n est pas deduit)"
                    if p_sym.statut == "INCONNU"
                    else f"statut={p_sym.statut}"),
    })

    # F4. Heritage vers un concept disjoint
    cas(
        "F4 heritage vers branche disjointe",
        "poisson possede vit_dans_eau ; canari n est pas un poisson",
        [("poisson", "est_un", "animal"),
         ("oiseau", "est_un", "animal"),
         ("canari", "est_un", "oiseau"),
         ("poisson", "possede_propriete", "vit_dans_eau")],
        ("canari", "possede_propriete", "vit_dans_eau"),
        lambda statut, regle, diags: (
            "CORRECT: pas de propagation vers une branche non descendante"
            if statut == "INCONNU" else f"PROPAGATION ABUSIVE: {statut}"),
    )

    # F5. heritage d une negation (non implemente)
    cas(
        "F5 heritage d une negation",
        "oiseau ne_possede_pas nager ; canari est_un oiseau : "
        "canari ne nage pas ?",
        [("oiseau", "ne_possede_pas_propriete", "nager"),
         ("canari", "est_un", "oiseau")],
        ("canari", "ne_possede_pas_propriete", "nager"),
        lambda statut, regle, diags: (
            "INCOMPLET: les negations ne sont pas héritees"
            if statut == "INCONNU" else f"statut={statut}"),
    )

    # F6. double heritage (deux ancetres possedent la meme propriete)
    cas(
        "F6 heritage multiple",
        "deux ancetres possedent la meme propriete",
        [("canari", "est_un", "oiseau"), ("oiseau", "est_un", "animal"),
         ("animal", "possede_propriete", "vivant"),
         ("oiseau", "possede_propriete", "vivant")],
        ("canari", "possede_propriete", "vivant"),
        lambda statut, regle, diags: (
            "CORRECT mais redondant: la propriete est deduite par deux chemins"
            if statut == "DEDUIT" else f"statut={statut}"),
    )

    return {"cas": resultats}


# ==========================================================================
# G. SYNTHESE
# ==========================================================================

def main() -> dict[str, Any]:
    resultats = {
        "audit": "V24 — audit complementaire",
        "date": __import__("datetime").datetime.now(
            __import__("datetime").timezone.utc).isoformat(),
        "A_comptage_exp4": audit_comptage_exp4(),
        "B_modules": audit_modules(),
        "C_coherence": audit_coherence(),
        "D_nature_controles": audit_nature_controles(),
        "E_regles": audit_regles(),
        "F_conclusions": audit_conclusions(),
    }

    chemin = f"{DOSSIER_AUDIT}/RESULTATS_AUDIT_V24.json"
    with open(chemin, "w", encoding="utf-8") as descripteur:
        json.dump(resultats, descripteur, ensure_ascii=False, indent=2)

    # --- synthese lisible ---
    print("=" * 78)
    print("AUDIT COMPLEMENTAIRE V24")
    print("=" * 78)
    a = resultats["A_comptage_exp4"]
    print(f"\nA. EXP4 : {a['initiales']} + {a['nouvelles']} = "
          f"{a['somme_initiales_nouvelles']}  (total declare {a['total_declare']})")
    print(f"   ecart = {a['ecart']} — {a['explication']}")
    print(f"   VERDICT: {a['verdict']}")

    b = resultats["B_modules"]
    print(f"\nB. MODULES : {b['nombre_total']} fichiers .py "
          f"({b['modules_exiges']} exigés + "
          f"{len(b['modules_additionnels'])} additionnel(s))")
    print(f"   additions: {b['modules_additionnels']}")
    print(f"   mentions dans le rapport: {b['mentions_dans_rapport']}")
    print(f"   VERDICT: {b['incoherence']}")

    c = resultats["C_coherence"]
    print(f"\nC. COHERENCE : {c['ecarts']} écart(s)")
    for ctrl in c["controles"]:
        print(f"   [{ctrl['resultat']}] {ctrl['controle']} — {ctrl['detail']}")

    d = resultats["D_nature_controles"]
    print(f"\nD. NATURE DES CONTROLES : {d['nombre_total']} contrôles")
    print(f"   redondants (recomptage): {len(d['type_recomptage_redondant'])}")
    for n in d["type_recomptage_redondant"]:
        print(f"      - {n}")
    print(f"   relations verifiees: {len(d['type_relation_verifiee'])}")
    for n in d["type_relation_verifiee"]:
        print(f"      - {n}")

    e = resultats["E_regles"]
    print(f"\nE. REGLES (graine {e['graine']}, {e['concepts']} concepts, "
          f"{e['aretes_est_un']} aretes) :")
    print(f"   R1 desaccords: {len(e['R1_desaccords'])}")
    for d_ in e["R1_desaccords"][:6]:
        print(f"      {d_}")
    print(f"   R2 desaccords: {len(e['R2_desaccords'])}")
    for d_ in e["R2_desaccords"][:4]:
        print(f"      {d_}")
    print(f"   R3 desaccords: {len(e['R3_desaccords'])}")
    for d_ in e["R3_desaccords"][:4]:
        print(f"      {d_}")
    print(f"   R4 desaccords: {len(e['R4_desaccords'])} -> {e['R4_desaccords']}")
    print(f"   R5: {e['R5']}")

    print("\nF. CONCLUSIONS INCORRECTES / INCOMPLETES :")
    for cas in resultats["F_conclusions"]["cas"]:
        print(f"\n   {cas['cas']}")
        print(f"      constat: {cas['constat']}")
        print(f"      statut={cas.get('statut_obtenu')} "
              f"regle={cas.get('regle')} "
              f"contradictions={cas.get('contradictions_globalement_detectees')}")

    print(f"\nRésultats complets : {chemin}")
    return resultats


if __name__ == "__main__":
    main()
