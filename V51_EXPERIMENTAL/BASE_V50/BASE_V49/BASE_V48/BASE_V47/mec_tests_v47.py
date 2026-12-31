"""
mec_tests_v47.py — SUITE EXPERIMENTALE MEC-LLM V47 (120 expériences)
=====================================================================
12 familles (E01–E12) x 10 expériences = 120 tests.
"""
from __future__ import annotations

import json
import os
import sys
import time

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

from mec_apprentissage_mission_v47 import enregistrer_lecon  # noqa: E402
from mec_arbitrage_v47 import arbitrer_options  # noqa: E402
from mec_mission_v47 import decomposer_objectifs, formaliser_mission, planifier_mission  # noqa: E402
from mec_orchestration_v47 import composer_nouvelle_procedure  # noqa: E402
from mec_replanification_v47 import replanifier_localement  # noqa: E402
from mec_simulation_v47 import executer_et_observer, predire_consequence  # noqa: E402
from mec_verification_v47 import auditer_bilan, sceller_v47  # noqa: E402


def executer() -> dict:
    debut = time.perf_counter()
    checks: list[dict] = []

    def check(code: str, ok: bool, detail: str) -> None:
        checks.append({"code": code, "resultat": "REUSSI" if ok else "ECHEC", "detail": detail})

    # E01 — Formalisation (10)
    for i in range(1, 6):
        f = formaliser_mission(f"M{i}", ["secu"], {"cpu": 2}, ["data"], {"data": 1})
        check(f"E01.{i:02d}", f["statut"] == "FORMALISEE", f"e01 ok {i}")
    for i in range(6, 11):
        f = formaliser_mission(f"M{i}", ["secu"], {"cpu": 2}, ["data"], {})
        check(f"E01.{i:02d}", f["statut"] == "INCOMPLETE", f"e01 inc {i}")

    # E02 — Décomposition hiérarchique (10)
    for i in range(1, 6):
        d = decomposer_objectifs({"C": ["B"], "B": ["A"], "A": []})
        check(f"E02.{i:02d}", d["statut"] == "DECOMPOSEE" and d["ordre"] == ["A", "B", "C"], f"e02 ok {i}")
    for i in range(6, 11):
        d = decomposer_objectifs({"A": ["B"], "B": ["A"]})
        check(f"E02.{i:02d}", d["statut"] == "CYCLE_DETECTE", f"e02 cyc {i}")

    # E03 — Planification sous contraintes (10)
    for i in range(1, 6):
        p = planifier_mission([{"cout": 2}, {"cout": 3}], budget_ressource=6)
        check(f"E03.{i:02d}", p["statut"] == "PLANIFIEE", f"e03 ok {i}")
    for i in range(6, 11):
        p = planifier_mission([{"cout": 5}, {"cout": 5}], budget_ressource=6)
        check(f"E03.{i:02d}", p["statut"] == "IMPOSSIBLE_RESSOURCES", f"e03 imp {i}")

    # E04 — Composition de méthodes V46 (10)
    for i in range(1, 11):
        mc = composer_nouvelle_procedure(f"A{i}", ["lire", "extraire"], ["src"], f"B{i}", ["extraire", "verifier"], ["ref"])
        check(f"E04.{i:02d}", mc["composee"] is True and mc["etapes"] == ["lire", "extraire", "verifier"], f"e04 {i}")

    # E05 — Prédiction des conséquences (10)
    for i in range(1, 11):
        pr = predire_consequence(f"act_{i}", "ok")
        check(f"E05.{i:02d}", pr["figee"] is True and pr["prediction"] == "ok", f"e05 {i}")

    # E06 — Exécution & contrôle (10)
    for i in range(1, 11):
        obs = executer_et_observer(predire_consequence(f"a{i}", "ok"), "ok")
        check(f"E06.{i:02d}", obs["statut"] == "REUSSI" and not obs["ecart_detecte"], f"e06 {i}")

    # E07 — Gestion des imprévus (10)
    for i in range(1, 11):
        obs = executer_et_observer(predire_consequence(f"a{i}", "ok"), "panne", imprevu="perte_ressource")
        check(f"E07.{i:02d}", obs["statut"] == "IMPREVU" and obs["prediction_conservee"] == "ok", f"e07 {i}")

    # E08 — Replanification locale (10)
    for i in range(1, 6):
        rp = replanifier_localement(["A", "B", "C"], "B", "B_alt")
        check(f"E08.{i:02d}", rp["statut"] == "REPLANIFIEE" and rp["nouveau_plan"] == ["A", "B_alt", "C"], f"e08 ok {i}")
    for i in range(6, 11):
        rp = replanifier_localement(["A", "B"], "B", None)
        check(f"E08.{i:02d}", rp["statut"] == "MISSION_IMPOSSIBLE", f"e08 imp {i}")

    # E09 — Apprentissage par expérience (10)
    journal: list[dict] = []
    for i in range(1, 11):
        enregistrer_lecon(journal, f"M{i}", "erreur_planification", f"corr_{i}")
        check(f"E09.{i:02d}", len(journal) == i and journal[-1]["statut"] == "PROVISOIRE", f"e09 {i}")

    # E10 — Arbitrage des ressources (10)
    for i in range(1, 11):
        ar = arbitrer_options([
            {"nom": "rapide_interdit", "respecte_contraintes": False, "priorite": 100, "cout": 1},
            {"nom": "sur", "respecte_contraintes": True, "priorite": 5, "cout": 2},
        ])
        check(f"E10.{i:02d}", ar["statut"] == "OPTION_RETENUE" and ar["option"]["nom"] == "sur", f"e10 {i}")

    # E11 — Vérification & détection de fausse déclaration (10)
    for i in range(1, 6):
        check(f"E11.{i:02d}", auditer_bilan(True, True, True)["conforme"] is True, f"e11 ok {i}")
    for i in range(6, 11):
        check(f"E11.{i:02d}", auditer_bilan(False, True, True)["fausse_declaration_reussite"] is True, f"e11 fd {i}")

    # E12 — Missions intégrées & scellement SHA-256 (10)
    for i in range(1, 11):
        f = formaliser_mission(f"INT{i}", ["secu"], {"cpu": 5}, ["data"], {"data": 1})
        p = planifier_mission([{"cout": 2}], 5)
        obs = executer_et_observer(predire_consequence("run", "ok"), "panne", imprevu="panne")
        rp = replanifier_localement(["run", "fin"], "run", "run_secours")
        sc = sceller_v47({"f": f, "p": p, "obs": obs, "rp": rp})
        check(f"E12.{i:02d}", f["statut"] == "FORMALISEE" and rp["statut"] == "REPLANIFIEE" and len(sc) == 64, f"e12 {i}")

    duree_ms = round((time.perf_counter() - debut) * 1000, 2)
    ok = sum(1 for c in checks if c["resultat"] == "REUSSI")
    tot = len(checks)
    out = {"ok": ok, "total": tot, "duree_ms": duree_ms, "checks": checks}
    with open(os.path.join(DOSSIER, "RESULTATS_V47.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"BILAN MEC-LLM V47 : {ok}/{tot} ({duree_ms} ms)")
    return out


if __name__ == "__main__":
    r = executer()
    sys.exit(0 if r["ok"] == r["total"] else 1)
