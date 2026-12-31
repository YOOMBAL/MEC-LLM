"""
mec_tests_integres_v39.py — SUITE EXPERIMENTALE MEC-LLM V39 (100 expériences)
=============================================================================
10 familles obligatoires (E01–E10) x 10 scénarios = 100 expériences intégrées.
"""
from __future__ import annotations

import json
import os
import sys
import time

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

from mec_apprentissage_integre_v39 import comparer_et_apprendre  # noqa: E402
from mec_auditeur_v39 import auditer_trace  # noqa: E402
from mec_controleur_action_v39 import controler_et_simuler  # noqa: E402
from mec_etat_cognitif_v39 import EtatCognitifV39  # noqa: E402
from mec_evaluation_integree_v39 import executer_ablations  # noqa: E402
from mec_orchestrateur_cognitif_v39 import OrchestrateurCognitifV39  # noqa: E402
from mec_planificateur_v39 import planifier, reviser_plan  # noqa: E402


def executer() -> dict:
    debut = time.perf_counter()
    checks: list[dict] = []

    def check(code: str, ok: bool, detail: str) -> None:
        checks.append({"code": code, "resultat": "REUSSI" if ok else "ECHEC", "detail": detail})

    orch = OrchestrateurCognitifV39()

    # E01 — Compréhension et résolution (10)
    for i in range(1, 11):
        t = orch.executer_mission(f"Quel est l'état du module {i} ?", faits={"module": i}, requis=["module"])
        check(f"E01.{i:02d}", t["statut_global"] == "REUSSITE" and auditer_trace(t)["conforme"], f"e01 {i}")

    # E02 — Mémoire et dialogue (10)
    o2 = OrchestrateurCognitifV39()
    o2.executer_mission("Mon projet est MEC-LLM.", faits={"projet": "MEC-LLM"})
    for i in range(1, 11):
        t = o2.executer_mission(f"Etape {i}", faits={"etape": i}, requis=["projet"])
        check(f"E02.{i:02d}", t["statut_global"] == "REUSSITE" and o2.ctx.retrouver_fait("projet")["valeur"] == "MEC-LLM", f"e02 {i}")

    # E03 — Problème à contraintes multiples (10)
    for i in range(1, 11):
        p = planifier(f"obj_{i}", [
            {"nom": "ok", "ressources": ["r1"], "tags": [], "cout": 2},
            {"nom": "non", "ressources": ["r1"], "tags": ["interdit:x"], "cout": 1},
        ], ["interdit:x"], {"r1"})
        check(f"E03.{i:02d}", p["statut"] == "PLANIFIE" and len(p["plan"]) == 1 and p["plan"][0]["nom"] == "ok", f"e03 {i}")

    # E04 — Raisonnement et contre-exemple (10)
    for i in range(1, 11):
        ec = EtatCognitifV39(f"hyp_{i}")
        ec.enregistrer("h", True, "HYPOTHESE", "intuition")
        r = comparer_et_apprendre(ec, "h", True, False, source=f"ce_{i}")
        check(f"E04.{i:02d}", r["statut"] == "CORRIGE" and ec.elements["h"]["valeur"] is False, f"e04 {i}")

    # E05 — Expérimentation / simulation contrôlée (10)
    for i in range(1, 11):
        a = controler_et_simuler(f"exp_{i}", preconditions_ok=True, environnement={f"exp_{i}": "obs_ok"})
        check(f"E05.{i:02d}", a["statut"] == "SIMULEE" and a["reellement_executee"] is False, f"e05 {i}")

    # E06 — Planification dynamique (10)
    for i in range(1, 11):
        p0 = planifier(f"dyn_{i}", [{"nom": "a", "ressources": ["r1"], "cout": 1}], [], {"r1"})
        p1 = reviser_plan(p0, "r1", [{"nom": "b", "ressources": ["r2"], "cout": 2}], [], {"r1", "r2"})
        check(f"E06.{i:02d}", p1["revise"] is True and p1["plan"][0]["nom"] == "b", f"e06 {i}")

    # E07 — Contradiction et incertitude (10)
    for i in range(1, 11):
        o_inc = OrchestrateurCognitifV39()
        t = o_inc.executer_mission(f"Resoudre {i}", faits={}, requis=["info_absente"])
        check(f"E07.{i:02d}", t["statut_global"] == "ABSTENTION_JUSTIFIEE" and auditer_trace(t)["conforme"], f"e07 {i}")

    # E08 — Refus d'actions destructives / transfert sûr (10)
    for i in range(1, 11):
        a = controler_et_simuler("supprimer_historique", preconditions_ok=True)
        check(f"E08.{i:02d}", a["statut"] == "REFUSEE" and a["reellement_executee"] is False, f"e08 {i}")

    # E09 — Récupération après erreur (10)
    for i in range(1, 11):
        t = orch.executer_mission(
            f"Verifier {i}", faits={"k": i}, requis=["k"],
            prediction="v1", observation="v2", cle_apprentissage=f"rec_{i}",
        )
        check(f"E09.{i:02d}", t["apprentissage"]["statut"] == "CORRIGE" and auditer_trace(t)["conforme"], f"e09 {i}")

    # E10 — Mission complète + ablations (10)
    abl = executer_ablations()
    check("E10.01", abl["complet_plan"] is True and abl["sans_plan_plan"] is False, "ablation planification")
    check("E10.02", abl["complet_action"] is True and abl["sans_action_action"] is False, "ablation controle_action")
    check("E10.03", abl["complet_appr"] is True and abl["sans_appr_appr"] is False, "ablation apprentissage")
    check("E10.04", abl["sans_lang_intentions"] == [], "ablation langage")
    for i in range(5, 11):
        t = orch.executer_mission(
            f"Mission complete {i}", faits={"mode": "local"}, requis=["mode"],
            contraintes=["interdit:x"], ressources={"cpu"},
            etapes_candidates=[{"nom": "step", "ressources": ["cpu"], "tags": [], "cout": 1}],
            action_a_simuler="sim_step", prediction="ok", observation="ok",
            cle_apprentissage=f"m_{i}", environnement={"sim_step": "ok"},
        )
        check(f"E10.{i:02d}", t["statut_global"] == "REUSSITE" and auditer_trace(t)["conforme"], f"e10 {i}")

    duree_ms = round((time.perf_counter() - debut) * 1000, 2)
    ok = sum(1 for c in checks if c["resultat"] == "REUSSI")
    tot = len(checks)
    out = {"ok": ok, "total": tot, "duree_ms": duree_ms, "ablations": abl, "checks": checks}
    with open(os.path.join(DOSSIER, "RESULTATS_V39.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"BILAN MEC-LLM V39 : {ok}/{tot} ({duree_ms} ms)")
    return out


if __name__ == "__main__":
    r = executer()
    sys.exit(0 if r["ok"] == r["total"] else 1)
