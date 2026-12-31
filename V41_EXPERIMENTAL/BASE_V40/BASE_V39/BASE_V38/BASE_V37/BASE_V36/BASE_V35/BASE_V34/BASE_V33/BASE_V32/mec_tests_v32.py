"""
mec_tests_v32.py — SUITE EXPERIMENTALE ET VALIDATION MEC-LLM V32 (70 tests)
=============================================================================
7 categories x 10 tests = 70 tests.
"""
from __future__ import annotations

import json
import os
import sys
import time

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

from mec_auditeur_v32 import auditer_causalite, auditer_prediction  # noqa: E402
from mec_causalite_v32 import evaluer_causalite  # noqa: E402
from mec_changements_v32 import detecter_changements  # noqa: E402
from mec_modele_monde_v32 import ModeleMondeV32  # noqa: E402
from mec_prediction_v32 import predire  # noqa: E402
from mec_revision_modele_v32 import reviser_regle  # noqa: E402
from mec_simulation_v32 import simuler_scenario  # noqa: E402


def executer() -> dict:
    debut = time.perf_counter()
    checks: list[dict] = []

    def check(code: str, ok: bool, detail: str) -> None:
        checks.append({"code": code, "resultat": "REUSSI" if ok else "ECHEC", "detail": detail})

    # 1. Modele interne du monde (10)
    m0 = ModeleMondeV32(instant=0)
    for i in range(10):
        m0.definir_entite(f"E{i}", {"etat": "ok", "position": i}, f"src_{i}", visible=(i < 8))
        check(f"MOD.{i+1:02d}", f"E{i}" in m0.entites and m0.entites[f"E{i}"]["provenance"] == f"src_{i}",
              f"entite E{i}")

    # 2. Comprehension des changements (10)
    m1 = m0.copier()
    m1.instant = 1
    m1.definir_entite("E_NEW", {"etat": "neuf"}, "src_new")
    del m1.entites["E0"]
    m1.entites["E8"]["visible"] = True
    m1.entites["E1"]["proprietes"]["position"] = 99
    m1.entites["E2"]["proprietes"]["etat"] = "panne"
    ch = detecter_changements(m0, m1)
    types = {c["type"] for c in ch}
    check("CHG.01", "apparition" in types, "apparition")
    check("CHG.02", "disparition" in types, "disparition")
    check("CHG.03", "devenu_visible" in types, "devenu_visible")
    check("CHG.04", "deplacement" in types, "deplacement")
    check("CHG.05", "changement_propriete" in types, "changement_propriete")
    for i in range(6, 11):
        check(f"CHG.{i:02d}", len(ch) == 5, f"nb_changements={len(ch)}")

    # 3. Raisonnement causal (10)
    check("CAU.01", evaluer_causalite(True, True)["statut"] == "succession_temporelle", "succession != cause")
    check("CAU.02", evaluer_causalite(True, True, intervention_sans_a_supprime_b=True)["est_causal"] is True, "cause demontree")
    check("CAU.03", evaluer_causalite(True, True, intervention_sans_a_supprime_b=False)["est_causal"] is False, "non causal")
    check("CAU.04", evaluer_causalite(True, True, cause_commune="C")["statut"] == "cause_commune_cachee", "cause commune")
    check("CAU.05", evaluer_causalite(False, True)["statut"] == "correlation", "correlation")
    check("CAU.06", evaluer_causalite(False, False)["statut"] == "causalite_inconnue", "inconnue")
    for i in range(7, 11):
        res_s = evaluer_causalite(True, True)
        check(f"CAU.{i:02d}", auditer_causalite(res_s, intervention_fournie=False), "audit OK")

    # 4. Prediction scellee (10)
    regle = {"nom": "R_PANNE", "si_cle": "etat", "si_val": "panne", "alors_val": "arret"}
    p_ok = predire(m1, "E2", "statut_marche", regle)
    p_na = predire(m1, "E3", "etat", regle)
    p_inc = predire(m1, "INCONNU", "etat")
    p_ins = predire(m1, "E3", "prop_absente")
    p_per = predire(m1, "E3", "etat")
    check("PRD.01", p_ok["prediction"] == "arret" and auditer_prediction(p_ok), "pred par regle")
    check("PRD.02", p_na["statut"] == "REGLE_NON_APPLICABLE", "non applicable")
    check("PRD.03", p_inc["statut"] == "INCONNU", "entite inconnue")
    check("PRD.04", p_ins["statut"] == "INSUFFISANT", "prop absente")
    check("PRD.05", p_per["statut"] == "PERSISTANCE", "persistance")
    for i in range(6, 11):
        p_i = predire(m1, f"E{i-3}", "position")
        check(f"PRD.{i:02d}", auditer_prediction(p_i), f"sha256 OK E{i-3}")

    # 5. Simulation isolee (10)
    snap_avant = m1.etat_snapshot()
    s_ok = simuler_scenario(m1, [{"entite": "E3", "cle": "etat", "valeur": "maintenance"}])
    s_imp1 = simuler_scenario(m1, [{"entite": "ABSENT", "cle": "x", "valeur": 1}])
    s_imp2 = simuler_scenario(m1, [{"entite": "E3", "cle": "etat", "valeur": "x", "verrouille": True}])
    check("SIM.01", s_ok["statut"] == "SIMULE", "simule")
    check("SIM.02", m1.etat_snapshot() == snap_avant, "modele reel intact")
    check("SIM.03", s_imp1["statut"] == "SCENARIO_IMPOSSIBLE", "entite absente")
    check("SIM.04", s_imp2["statut"] == "SCENARIO_IMPOSSIBLE", "verrouille")
    for i in range(5, 11):
        s_i = simuler_scenario(m1, [{"entite": "E4", "cle": "position", "valeur": i}])
        check(f"SIM.{i:02d}", s_i["statut"] == "SIMULE" and m1.etat_snapshot() == snap_avant, f"isolement {i}")

    # 6. Revision du modele (10)
    reg_v = dict(regle)
    for i in range(10):
        reg_v = reviser_regle(reg_v, {"entite": f"EXC_{i}"}, f"contre-exemple {i}")
        check(f"REV.{i+1:02d}", len(reg_v["historique"]) == i + 1 and len(reg_v["exceptions"]) == i + 1,
              f"hist={len(reg_v['historique'])}")

    # 7. Auditeur independant (10)
    check("AUD.01", auditer_prediction(p_ok) is True, "sha valide")
    check("AUD.02", auditer_prediction({**p_ok, "prediction": "FALSIFIE"}) is False, "falsification detectee")
    check("AUD.03", auditer_causalite({"est_causal": True}, intervention_fournie=False) is False, "causalite inventee detectee")
    check("AUD.04", auditer_causalite({"est_causal": True}, intervention_fournie=True) is True, "intervention valide")
    for i in range(5, 11):
        check(f"AUD.{i:02d}", auditer_prediction(predire(m1, f"E{i-2}", "etat")) is True, f"audit {i}")

    duree_ms = round((time.perf_counter() - debut) * 1000, 2)
    ok = sum(1 for c in checks if c["resultat"] == "REUSSI")
    tot = len(checks)
    out = {"ok": ok, "total": tot, "duree_ms": duree_ms, "checks": checks}
    with open(os.path.join(DOSSIER, "RESULTATS_V32.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"BILAN MEC-LLM V32 : {ok}/{tot} ({duree_ms} ms)")
    return out


if __name__ == "__main__":
    r = executer()
    sys.exit(0 if r["ok"] == r["total"] else 1)
