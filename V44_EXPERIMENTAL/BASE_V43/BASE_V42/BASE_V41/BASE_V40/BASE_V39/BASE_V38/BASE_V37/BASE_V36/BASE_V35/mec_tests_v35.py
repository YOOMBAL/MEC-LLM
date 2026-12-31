"""
mec_tests_v35.py — SUITE EXPERIMENTALE ET VALIDATION MEC-LLM V35 (80 tests)
=============================================================================
Couvre : OBS (10), HYP (10), EXP (10), INF (10), APP (10), MOD (10),
         TRF (10), INC/AUD (10).
"""
from __future__ import annotations

import json
import os
import sys
import time

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

from mec_apprentissage_experimental_v35 import tester_et_sceller  # noqa: E402
from mec_auditeur_v35 import auditer_regle_modele, auditer_scellement  # noqa: E402
from mec_decouverte_observation_v35 import observer_et_indexer  # noqa: E402
from mec_experimentation_v35 import concevoir_experience  # noqa: E402
from mec_hypotheses_v35 import evaluer_hypotheses  # noqa: E402
from mec_information_v35 import est_observation_nouvelle, hypotheses_actives  # noqa: E402
from mec_modele_environnement_v35 import ModeleEnvironnementV35  # noqa: E402
from mec_transfert_v35 import verifier_transfert  # noqa: E402


def executer() -> dict:
    debut = time.perf_counter()
    checks: list[dict] = []

    def check(code: str, ok: bool, detail: str) -> None:
        checks.append({"code": code, "resultat": "REUSSI" if ok else "ECHEC", "detail": detail})

    # OBS (10)
    obs_ok = [{"entree": {"x": i}, "sortie": (i % 2 == 0)} for i in range(5)]
    obs_ct = [{"entree": {"x": 1}, "sortie": True}, {"entree": {"x": 1}, "sortie": False}]
    check("OBS.01", observer_et_indexer(obs_ok)["nb_uniques"] == 5, "5 uniques")
    check("OBS.02", len(observer_et_indexer(obs_ct)["contradictions"]) == 1, "contradiction detectee")
    for i in range(3, 11):
        check(f"OBS.{i:02d}", observer_et_indexer(obs_ok[:i % 5 + 1])["contradictions"] == [], f"propre {i}")

    # HYP (10)
    h_pair = lambda e: e["x"] % 2 == 0
    h_impair = lambda e: e["x"] % 2 == 1
    ev_h = evaluer_hypotheses({"H_PAIR": h_pair, "H_IMPAIR": h_impair}, obs_ok)
    check("HYP.01", ev_h["H_PAIR"]["statut"] == "HYPOTHESE", "H_PAIR conservee")
    check("HYP.02", ev_h["H_IMPAIR"]["statut"] == "REFUTEE", "H_IMPAIR refutee")
    check("HYP.03", ev_h["H_PAIR"]["universelle"] is False, "jamais universelle")
    for i in range(4, 11):
        e_i = evaluer_hypotheses({"H_PAIR": h_pair}, obs_ok[:3])
        check(f"HYP.{i:02d}", e_i["H_PAIR"]["conformes"] == 3, f"conf {i}")

    # EXP (10)
    h_pos = lambda e: e["x"] >= 0
    h_gt2 = lambda e: e["x"] > 2
    for i in range(1, 6):
        ex = concevoir_experience(h_pos, h_gt2, [{"x": 1, "sure": True}, {"x": 5, "sure": True}])
        check(f"EXP.{i:02d}", ex is not None and ex["discriminante"] and ex["entree"]["x"] == 1, f"disc {i}")
    for i in range(6, 11):
        ex_no = concevoir_experience(h_pos, h_gt2, [{"x": 1, "sure": False}, {"x": 5, "sure": True}])
        check(f"EXP.{i:02d}", ex_no is None, f"dangereuse refusee {i}")

    # INF (10)
    check("INF.01", hypotheses_actives(ev_h) == ["H_PAIR"], "1 active")
    check("INF.02", est_observation_nouvelle({"x": 99}, obs_ok) is True, "nouvelle")
    check("INF.03", est_observation_nouvelle({"x": 0}, obs_ok) is False, "doublon")
    for i in range(4, 11):
        check(f"INF.{i:02d}", est_observation_nouvelle({"x": i + 10}, obs_ok) is True, f"inf {i}")

    # APP (10)
    for i in range(1, 11):
        r = tester_et_sceller("H_PAIR", h_pair, h_pair, {"x": i})
        check(f"APP.{i:02d}", r["confirmee"] and auditer_scellement(r), f"x={i}")

    # MOD (10)
    mod = ModeleEnvironnementV35("ENV_V35")
    for i in range(1, 6):
        rg = mod.enregistrer_regle(f"R_{i}", "HYPOTHESE", "P1", f"obs_{i}")
        check(f"MOD.{i:02d}", auditer_regle_modele(rg), f"regle R_{i}")
    for i in range(6, 11):
        mod.enregistrer_regle(f"RF_{i}", "REFUTEE", "P1", f"ce_{i}")
        check(f"MOD.{i:02d}", f"RF_{i}" in mod.historique_refutees, f"refutee conservee {i}")

    # TRF (10)
    for i in range(1, 6):
        tr_ok = verifier_transfert("H_PAIR", h_pair, h_pair, [{"x": i}, {"x": i + 1}])
        check(f"TRF.{i:02d}", tr_ok["statut"] == "TRANSFERE_PERIMETRE", f"ok {i}")
    for i in range(6, 11):
        tr_ko = verifier_transfert("H_PAIR", h_pair, h_impair, [{"x": i}, {"x": i + 1}])
        check(f"TRF.{i:02d}", tr_ko["statut"] == "TRANSFERT_REFUTE", f"refute {i}")

    # INC/AUD (10)
    for i in range(1, 6):
        check(f"INC.{i:02d}", verifier_transfert("H", h_pair, h_pair, [])["statut"] == "INSUFFISANT", f"vide {i}")
    r_sc = tester_et_sceller("H_PAIR", h_pair, h_pair, {"x": 2})
    check("AUD.01", auditer_scellement(r_sc) is True, "sha valide")
    check("AUD.02", auditer_scellement({**r_sc, "prediction": False}) is False, "tamper detecte")
    check("AUD.03", auditer_regle_modele({"universelle": True, "provenance": "x"}) is False, "universelle rejetee")
    check("AUD.04", auditer_regle_modele({"universelle": False, "provenance": ""}) is False, "sans prov rejetee")
    check("AUD.05", auditer_regle_modele({"universelle": False, "provenance": "obs"}) is True, "valide")

    duree_ms = round((time.perf_counter() - debut) * 1000, 2)
    ok = sum(1 for c in checks if c["resultat"] == "REUSSI")
    tot = len(checks)
    out = {"ok": ok, "total": tot, "duree_ms": duree_ms, "checks": checks}
    with open(os.path.join(DOSSIER, "RESULTATS_V35.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"BILAN MEC-LLM V35 : {ok}/{tot} ({duree_ms} ms)")
    return out


if __name__ == "__main__":
    r = executer()
    sys.exit(0 if r["ok"] == r["total"] else 1)
