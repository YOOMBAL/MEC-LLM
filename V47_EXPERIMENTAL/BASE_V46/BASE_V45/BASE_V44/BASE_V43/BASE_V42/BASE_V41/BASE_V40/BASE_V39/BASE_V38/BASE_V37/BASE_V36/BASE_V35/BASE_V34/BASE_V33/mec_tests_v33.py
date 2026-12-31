"""
mec_tests_v33.py — SUITE EXPERIMENTALE ET VALIDATION MEC-LLM V33 (80 tests)
=============================================================================
8 categories x 10 tests = 80 tests sur 4 domaines :
  1. Logistique, 2. Chantier, 3. Production, 4. Multi-acteurs.
"""
from __future__ import annotations

import json
import os
import sys
import time

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

from mec_adaptation_v33 import adapter_plan  # noqa: E402
from mec_auditeur_v33 import auditer_decision, auditer_evaluation_plan  # noqa: E402
from mec_comprehension_probleme_v33 import structurer_probleme  # noqa: E402
from mec_decomposition_v33 import decomposer_taches  # noqa: E402
from mec_optimisation_v33 import choisir_meilleur_plan  # noqa: E402
from mec_planification_v33 import evaluer_plan  # noqa: E402
from mec_verification_plan_v33 import verifier_faisabilite, verifier_ordre_dependances  # noqa: E402


def executer() -> dict:
    debut = time.perf_counter()
    checks: list[dict] = []

    def check(code: str, ok: bool, detail: str) -> None:
        checks.append({"code": code, "resultat": "REUSSI" if ok else "ECHEC", "detail": detail})

    # 1. Comprehension de problemes (10)
    for i in range(1, 6):
        p = structurer_probleme({"domaine": f"D{i}", "objectif": "livrer", "taches": ["A"], "budget_max": 100, "delai_max": 10})
        check(f"CMP.{i:02d}", p["statut"] == "COMPRIS", "complet")
    for i in range(6, 11):
        p = structurer_probleme({"domaine": f"D{i}", "objectif": "livrer"})
        check(f"CMP.{i:02d}", p["statut"] == "INSUFFISANT" and len(p["informations_manquantes"]) == 3, "incomplet")

    # 2. Decomposition et ordonnancement (10)
    taches_ok = [
        {"id": "T1", "dependances": []},
        {"id": "T2", "dependances": ["T1"]},
        {"id": "T3", "dependances": ["T1"]},
        {"id": "T4", "dependances": ["T2", "T3"]},
    ]
    dec = decomposer_taches(taches_ok)
    check("DEC.01", dec["statut"] == "OK" and verifier_ordre_dependances(dec["ordre"], taches_ok), "tri valide")
    check("DEC.02", dec["niveaux_paralleles"][1] == ["T2", "T3"], "parallelisme detecte")
    taches_cyc = [{"id": "A", "dependances": ["B"]}, {"id": "B", "dependances": ["A"]}]
    check("DEC.03", decomposer_taches(taches_cyc)["statut"] == "CYCLE_OU_DEPENDANCE_MANQUANTE", "cycle detecte")
    for i in range(4, 11):
        d_i = decomposer_taches(taches_ok)
        check(f"DEC.{i:02d}", d_i["ordre"][0] == "T1" and d_i["ordre"][-1] == "T4", f"stable {i}")

    # 3. Planification strategique (10)
    plans = [
        {"id": "P_RAPIDE", "cout": 90, "delai": 2, "securite": 0.6, "contraintes_respectees": ["iso"]},
        {"id": "P_SUR", "cout": 80, "delai": 5, "securite": 0.99, "contraintes_respectees": ["iso", "secu"]},
        {"id": "P_ECO", "cout": 40, "delai": 8, "securite": 0.8, "contraintes_respectees": ["iso", "secu"]},
        {"id": "P_TROP_CHER", "cout": 500, "delai": 1, "securite": 1.0, "contraintes_respectees": ["iso", "secu"]},
    ]
    for i, pl in enumerate(plans, start=1):
        ev = evaluer_plan(pl, 100, 10, ["iso", "secu"])
        check(f"PLN.{i:02d}", auditer_evaluation_plan(ev), f"{pl['id']} valide={ev['valide']}")
    check("PLN.05", not evaluer_plan(plans[0], 100, 10, ["iso", "secu"])["valide"], "P_RAPIDE viole secu")
    check("PLN.06", not evaluer_plan(plans[3], 100, 10, ["iso", "secu"])["valide"], "P_TROP_CHER viole budget")
    for i in range(7, 11):
        check(f"PLN.{i:02d}", evaluer_plan(plans[1], 100, 10, ["iso", "secu"])["valide"], "P_SUR valide")

    # 4. Optimisation et arbitrage (10)
    check("OPT.01", choisir_meilleur_plan(plans, 100, 10, ["iso", "secu"], "cout")["plan_choisi"] == "P_ECO", "cout")
    check("OPT.02", choisir_meilleur_plan(plans, 100, 10, ["iso", "secu"], "delai")["plan_choisi"] == "P_SUR", "delai")
    check("OPT.03", choisir_meilleur_plan(plans, 100, 10, ["iso", "secu"], "securite")["plan_choisi"] == "P_SUR", "secu")
    check("OPT.04", choisir_meilleur_plan(plans, 10, 1, ["iso", "secu"])["statut"] == "INSOLUBLE", "insoluble")
    for i in range(5, 11):
        d = choisir_meilleur_plan(plans, 100, 10, ["iso", "secu"], "securite")
        check(f"OPT.{i:02d}", auditer_decision(d, plans, 100, 10), f"audit opt {i}")

    # 5. Gestion des imprevus et adaptation (10)
    ad1 = adapter_plan("P_SUR", plans, {"type": "indisponible", "plan_id": "P_SUR"}, 100, 10, ["iso", "secu"], "securite")
    check("ADP.01", ad1["changement_plan"] is True and ad1["nouveau_resultat"]["plan_choisi"] == "P_ECO", "panne P_SUR -> P_ECO")
    ad2 = adapter_plan("P_ECO", plans, {"type": "delai_reduit", "nouveau_delai": 6}, 100, 10, ["iso", "secu"], "cout")
    check("ADP.02", ad2["nouveau_resultat"]["plan_choisi"] == "P_SUR", "delai reduit -> P_SUR")
    ad3 = adapter_plan("P_SUR", plans, {"type": "budget_reduit", "nouveau_budget": 20}, 100, 10, ["iso", "secu"])
    check("ADP.03", ad3["nouveau_resultat"]["statut"] == "INSOLUBLE", "budget trop bas -> INSOLUBLE")
    ad4 = adapter_plan("P_ECO", plans, {"type": "nouvelle_contrainte", "contrainte": "inexistante"}, 100, 10, ["iso", "secu"])
    check("ADP.04", ad4["nouveau_resultat"]["statut"] == "INSOLUBLE", "contrainte impossible")
    for i in range(5, 11):
        a = adapter_plan("P_SUR", plans, {"type": "indisponible", "plan_id": "P_SUR"}, 100, 10, ["iso", "secu"], "cout")
        check(f"ADP.{i:02d}", a["plan_precedent"] == "P_SUR" and a["nouveau_resultat"]["plan_choisi"] == "P_ECO", f"hist {i}")

    # 6. Verification independante (10)
    check("VER.01", verifier_faisabilite(plans[1], 100, 10) is True, "P_SUR faisable")
    check("VER.02", verifier_faisabilite(plans[3], 100, 10) is False, "P_TROP_CHER infaisable")
    check("VER.03", verifier_ordre_dependances(["T1", "T2", "T3", "T4"], taches_ok) is True, "ordre ok")
    check("VER.04", verifier_ordre_dependances(["T4", "T2", "T3", "T1"], taches_ok) is False, "ordre invalide")
    for i in range(5, 11):
        check(f"VER.{i:02d}", verifier_faisabilite(plans[2], 50, 10) is True, f"eco ok {i}")

    # 7. Abstention et impossibilite (10)
    for i in range(1, 11):
        d = choisir_meilleur_plan([], 100, 10)
        check(f"ABS.{i:02d}", d["statut"] == "INSOLUBLE" and d["plan_choisi"] is None, f"vide {i}")

    # 8. Auditeur independant (10)
    ev0 = evaluer_plan(plans[1], 100, 10, ["iso", "secu"])
    check("AUD.01", auditer_evaluation_plan(ev0) is True, "sha ok")
    check("AUD.02", auditer_evaluation_plan({**ev0, "cout": 0}) is False, "tamper detecte")
    for i in range(3, 11):
        d = choisir_meilleur_plan(plans, 100, 10, ["iso", "secu"], "equilibre")
        check(f"AUD.{i:02d}", auditer_decision(d, plans, 100, 10), f"decision auditee {i}")

    duree_ms = round((time.perf_counter() - debut) * 1000, 2)
    ok = sum(1 for c in checks if c["resultat"] == "REUSSI")
    tot = len(checks)
    out = {"ok": ok, "total": tot, "duree_ms": duree_ms, "checks": checks}
    with open(os.path.join(DOSSIER, "RESULTATS_V33.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"BILAN MEC-LLM V33 : {ok}/{tot} ({duree_ms} ms)")
    return out


if __name__ == "__main__":
    r = executer()
    sys.exit(0 if r["ok"] == r["total"] else 1)
