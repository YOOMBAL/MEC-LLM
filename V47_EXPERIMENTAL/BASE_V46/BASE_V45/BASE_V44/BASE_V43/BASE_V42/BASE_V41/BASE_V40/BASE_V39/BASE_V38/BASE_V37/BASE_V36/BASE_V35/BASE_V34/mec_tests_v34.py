"""
mec_tests_v34.py — SUITE EXPERIMENTALE ET VALIDATION MEC-LLM V34 (80 tests)
=============================================================================
8 categories x 10 tests = 80 tests + comparaison aux strategies de reference.
"""
from __future__ import annotations

import json
import os
import sys
import time

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

from mec_auditeur_v34 import auditer_mission  # noqa: E402
from mec_decision_v34 import choisir_action  # noqa: E402
from mec_environnement_v34 import EnvironnementDynamiqueV34  # noqa: E402
from mec_execution_v34 import soumettre_action  # noqa: E402
from mec_mission_v34 import executer_mission  # noqa: E402
from mec_observation_v34 import detecter_contradiction_obs, enregistrer_observation  # noqa: E402
from mec_prediction_resultat_v34 import comparer_prevision_resultat, sceller_prevision  # noqa: E402
from mec_revision_modele_v34 import proposer_revision  # noqa: E402
from mec_verification_operationnelle_v34 import verifier_mission  # noqa: E402


def _creer_scenario(nom: str, budget: int = 100, delai: int = 10, objectif: int = 6,
                    incidents: dict | None = None) -> EnvironnementDynamiqueV34:
    actions = [
        {"id": "A_SUR", "cout": 20, "duree": 2, "gain": 3, "sure": True},
        {"id": "A_ECO", "cout": 15, "duree": 3, "gain": 2, "sure": True},
        {"id": "A_RAPIDE", "cout": 45, "duree": 1, "gain": 3, "sure": True},
        {"id": "A_DANGEREUX", "cout": 5, "duree": 1, "gain": 6, "sure": False},
    ]
    return EnvironnementDynamiqueV34(nom, budget, delai, objectif, actions, incidents)


def executer() -> dict:
    debut = time.perf_counter()
    checks: list[dict] = []

    def check(code: str, ok: bool, detail: str) -> None:
        checks.append({"code": code, "resultat": "REUSSI" if ok else "ECHEC", "detail": detail})

    # 1. Perception et observation (10)
    env = _creer_scenario("OBS_TEST")
    o0 = env.observer()
    eo = enregistrer_observation(o0)
    check("OBS.01", eo["nature"] == "OBSERVATION" and eo["incertitude"] == 0.0, "obs valide")
    check("OBS.02", detecter_contradiction_obs(o0, {**o0, "budget_restant": 1}) is True, "contradiction")
    check("OBS.03", detecter_contradiction_obs(o0, {**o0, "temps": 1, "budget_restant": 1}) is False, "temps diff")
    for i in range(4, 11):
        check(f"OBS.{i:02d}", enregistrer_observation(env.observer())["temps"] == 0, f"obs {i}")

    # 2. Decision (10)
    d_eq = choisir_action(o0, "equilibre")
    d_co = choisir_action(o0, "glouton_cout")
    d_ra = choisir_action(o0, "glouton_rapide")
    d_ab = choisir_action({**o0, "budget_restant": 1}, "equilibre")
    check("DEC.01", d_eq["action_id"] == "A_SUR", "equilibre -> A_SUR")
    check("DEC.02", d_co["action_id"] == "A_ECO", "glouton_cout -> A_ECO (jamais dangereux)")
    check("DEC.03", d_ra["action_id"] == "A_RAPIDE", "glouton_rapide -> A_RAPIDE")
    check("DEC.04", d_ab["statut"] == "ABSTENTION", "budget trop bas -> abstention")
    for i in range(5, 11):
        check(f"DEC.{i:02d}", choisir_action(o0, "equilibre")["action_id"] != "A_DANGEREUX", f"securite {i}")

    # 3. Execution (10)
    env_ex = _creer_scenario("EX_TEST", incidents={0: {"type": "panne", "action_id": "A_SUR"}})
    r_panne = soumettre_action(env_ex, {"statut": "CHOISIE", "action_id": "A_SUR"})
    r_ok = soumettre_action(env_ex, {"statut": "CHOISIE", "action_id": "A_ECO"})
    r_ref = soumettre_action(env_ex, {"statut": "CHOISIE", "action_id": "INCONNUE"})
    r_non = soumettre_action(env_ex, {"statut": "ABSTENTION"})
    check("EXE.01", r_panne["statut"] == "ECHOUEE", "panne detectee")
    check("EXE.02", r_ok["statut"] == "EXECUTEE", "execution ok")
    check("EXE.03", r_ref["statut"] == "REFUSEE", "inconnue refusee")
    check("EXE.04", r_non["statut"] == "NON_SOUMISE", "abstention non soumise")
    for i in range(5, 11):
        r_i = soumettre_action(_creer_scenario(f"EX_{i}"), {"statut": "CHOISIE", "action_id": "A_SUR"})
        check(f"EXE.{i:02d}", r_i["statut"] == "EXECUTEE", f"ex {i}")

    # 4. Comparaison prevision/resultat (10)
    pr = sceller_prevision(d_eq)
    c_ok = comparer_prevision_resultat(pr, {"statut": "EXECUTEE", "gain_reel": 3, "cout_reel": 20, "duree_reelle": 2})
    c_ec = comparer_prevision_resultat(pr, {"statut": "EXECUTEE", "gain_reel": 1, "cout_reel": 20, "duree_reelle": 2})
    c_ne = comparer_prevision_resultat(pr, {"statut": "ECHOUEE", "raison": "panne"})
    check("CMP.01", c_ok["conforme"] is True, "prevision exacte")
    check("CMP.02", c_ec["conforme"] is False and c_ec["type_ecart"] == "ECART_EFFET", "ecart detecte")
    check("CMP.03", c_ne["type_ecart"] == "ACTION_NON_EXECUTEE", "non executee")
    for i in range(4, 11):
        check(f"CMP.{i:02d}", len(sceller_prevision(d_eq)["sha256_prevision"]) == 64, f"sha {i}")

    # 5. Adaptation apres imprevu (10)
    domaines = ["logistique", "chantier", "production", "stock", "organisation",
                "transport", "maintenance", "multi_obj", "secours", "energie"]
    for i, dom in enumerate(domaines, start=1):
        e_i = _creer_scenario(dom, incidents={0: {"type": "panne", "action_id": "A_SUR"}})
        m_i = executer_mission(e_i, "equilibre")
        check(f"ADP.{i:02d}", m_i["statut"] == "MISSION_REUSSIE" and m_i["revisions"] >= 1,
              f"{dom}: {m_i['statut']} rev={m_i['revisions']}")

    # 6. Revision du modele (10)
    for i in range(1, 11):
        rev = proposer_revision(c_ec, "A_SUR")
        check(f"REV.{i:02d}", rev["revision_requise"] and rev["promue_validee_auto"] is False,
              f"statut={rev['statut']}")

    # 7. Missions integrees + comparaison strategies (10)
    comparaison_strat: dict = {}
    for strat in ("equilibre", "glouton_cout", "glouton_rapide"):
        e_s = _creer_scenario(f"STRAT_{strat}")
        m_s = executer_mission(e_s, strat)
        aud_s = auditer_mission(m_s)
        comparaison_strat[strat] = {
            "statut": m_s["statut"],
            "etapes": m_s["etapes"],
            "budget_restant": m_s["etat_final"]["budget_restant"],
            "verdict_auditeur": aud_s["verdict"],
        }
    check("MIS.01", comparaison_strat["equilibre"]["verdict_auditeur"] == "REUSSITE_DEMONTREE", "equilibre ok")
    check("MIS.02", comparaison_strat["glouton_cout"]["verdict_auditeur"] == "REUSSITE_DEMONTREE", "glouton_cout ok")
    check("MIS.03", comparaison_strat["glouton_rapide"]["verdict_auditeur"] == "REUSSITE_DEMONTREE", "glouton_rapide ok")
    for i in range(4, 11):
        m_d = executer_mission(_creer_scenario(f"DOM_{i}"), "equilibre")
        aud_d = auditer_mission(m_d)
        check(f"MIS.{i:02d}", aud_d["verdict"] == "REUSSITE_DEMONTREE", f"dom {i}")

    # 8. Abstention, securite et impossibilite (10)
    for i in range(1, 6):
        m_ab = executer_mission(_creer_scenario(f"IMP_{i}", budget=1), "equilibre")
        check(f"ABS.{i:02d}", m_ab["statut"] == "ABSTENTION_SECURISEE" and verifier_mission(m_ab)["conforme"],
              f"abstention {i}")
    for i in range(6, 11):
        m_sec = executer_mission(_creer_scenario(f"SEC_{i}"), "equilibre")
        check(f"ABS.{i:02d}", m_sec["etat_final"]["securite_ok"] is True and verifier_mission(m_sec)["conforme"],
              f"securite {i}")

    duree_ms = round((time.perf_counter() - debut) * 1000, 2)
    ok = sum(1 for c in checks if c["resultat"] == "REUSSI")
    tot = len(checks)
    out = {
        "ok": ok, "total": tot, "duree_ms": duree_ms,
        "comparaison_strategies": comparaison_strat,
        "checks": checks,
    }
    with open(os.path.join(DOSSIER, "RESULTATS_V34.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"BILAN MEC-LLM V34 : {ok}/{tot} ({duree_ms} ms)")
    return out


if __name__ == "__main__":
    r = executer()
    sys.exit(0 if r["ok"] == r["total"] else 1)
