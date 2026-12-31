"""
mec_tests_v57.py — SUITE EXPERIMENTALE MEC-LLM V57 (120 expériences)
=====================================================================
12 familles (M01–M12) x 10 expériences = 120 tests.
"""
from __future__ import annotations

import json
import os
import sys
import time

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

from mec_auditeur_v57 import verifier_sceau_prediction  # noqa: E402
from mec_causalite_v57 import tester_intervention  # noqa: E402
from mec_dependances_v57 import classifier_relation  # noqa: E402
from mec_explication_modeles_v57 import expliquer_modele  # noqa: E402
from mec_generalisation_v57 import classifier_generalisation  # noqa: E402
from mec_modeles_v57 import construire_modele  # noqa: E402
from mec_observations_v57 import confronter  # noqa: E402
from mec_prediction_v57 import produire_prediction_scellee  # noqa: E402
from mec_revision_modeles_v57 import reviser_modele  # noqa: E402
from mec_simulation_v57 import simuler_modele  # noqa: E402
from mec_systemes_v57 import definir_systeme  # noqa: E402
from mec_variables_v57 import declarer_variable, verifier_coherence_unites  # noqa: E402


def executer() -> dict:
    debut = time.perf_counter()
    checks: list[dict] = []

    def check(code: str, ok: bool, detail: str) -> None:
        checks.append({"code": code, "resultat": "REUSSI" if ok else "ECHEC", "detail": detail})

    # M01 — Systèmes (10)
    for i in range(1, 11):
        s = definir_systeme(f"Sys{i}", ["bloc"], ["x"], ["y"], ["air"])
        check(f"M01.{i:02d}", s["frontiere_definie"] is True, f"m01 {i}")

    # M02 — Modèles (10)
    for i in range(1, 11):
        m = construire_modele(f"M{i}", "Physique", ["x", "y"], 2.0, float(i))
        check(f"M02.{i:02d}", m["statut"] == "HYPOTHESE_MODELE", f"m02 {i}")

    # M03 — Variables et unités (10)
    for i in range(1, 6):
        v = declarer_variable(f"v{i}", "INDEPENDANTE", "m")
        check(f"M03.{i:02d}", v["unite"] == "m" and verifier_coherence_unites("m", "m"), f"m03 ok {i}")
    for i in range(6, 11):
        check(f"M03.{i:02d}", verifier_coherence_unites("m", "kg") is False, f"m03 ko {i}")

    # M04 — Corrélation vs causalité (10)
    for i in range(1, 6):
        check(f"M04.{i:02d}", classifier_relation(True, False) == "CORRELATION_NON_CAUSALE", f"m04 cor {i}")
    for i in range(6, 11):
        check(f"M04.{i:02d}", classifier_relation(True, False, True) == "CORRELATION_CONFONDUE", f"m04 conf {i}")

    # M05 — Interventions simulées (10)
    for i in range(1, 6):
        check(f"M05.{i:02d}", tester_intervention(10, 10 + i, 1)["etayee"] is True, f"m05 et {i}")
    for i in range(6, 11):
        check(f"M05.{i:02d}", tester_intervention(10, 10, 0)["etayee"] is False, f"m05 non {i}")

    # M06 — Simulation (10)
    for i in range(1, 11):
        m = construire_modele("M", "Math", ["x", "y"], 3.0, 1.0)
        sim = simuler_modele(m, float(i))
        check(f"M06.{i:02d}", sim["y_simule"] == 3.0 * i + 1.0 and sim["type"] == "SIMULATION_ISOLEE", f"m06 {i}")

    # M07 — Prédictions scellées (10)
    for i in range(1, 11):
        m = construire_modele("M", "Math", ["x", "y"], 2.0, 0.0)
        p = produire_prediction_scellee(m, float(i))
        check(f"M07.{i:02d}", p["statut"] == "SCELLEE_AVANT_OBSERVATION" and len(p["sceau_sha256"]) == 64, f"m07 {i}")

    # M08 — Confrontation observations (10)
    for i in range(1, 6):
        m = construire_modele("M", "Math", ["x", "y"], 2.0, 0.0)
        p = produire_prediction_scellee(m, float(i))
        c = confronter(p, 2.0 * i)
        check(f"M08.{i:02d}", c["verdict"] == "PREDICTION_CORRECTE", f"m08 ok {i}")
    for i in range(6, 11):
        m = construire_modele("M", "Math", ["x", "y"], 2.0, 0.0)
        p = produire_prediction_scellee(m, float(i))
        c = confronter(p, 2.0 * i + 10.0)
        check(f"M08.{i:02d}", c["verdict"] == "PREDICTION_INCORRECTE", f"m08 ko {i}")

    # M09 — Révision de modèle avec historique (10)
    for i in range(1, 11):
        ancien = construire_modele(f"A{i}", "Physique", ["x", "y"], 1.0, 0.0)
        rev = reviser_modele(ancien, [0.0, 5.0], [1.0, 11.0], f"N{i}")
        check(f"M09.{i:02d}", rev["statut"] == "REVISE" and rev["nouveau"]["parametres"]["pente"] == 2.0 and len(rev["historique"]) == 2, f"m09 {i}")

    # M10 — Généralisation (10)
    for i in range(1, 6):
        check(f"M10.{i:02d}", classifier_generalisation(5, 0, 10) == "INTERPOLATION", f"m10 int {i}")
    for i in range(6, 11):
        check(f"M10.{i:02d}", classifier_generalisation(15, 0, 10) == "EXTRAPOLATION", f"m10 ext {i}")

    # M11 — Explication (10)
    for i in range(1, 11):
        m = construire_modele(f"E{i}", "Eco", ["x", "y"], 2.0, 1.0)
        txt = expliquer_modele(m)
        check(f"M11.{i:02d}", "y = 2.0*x + 1.0" in txt, f"m11 {i}")

    # M12 — Audit indépendant du sceau SHA-256 (10)
    for i in range(1, 6):
        m = construire_modele("M", "Math", ["x", "y"], 2.0, 0.0)
        p = produire_prediction_scellee(m, float(i))
        check(f"M12.{i:02d}", verifier_sceau_prediction(p) is True, f"m12 ok {i}")
    for i in range(6, 11):
        m = construire_modele("M", "Math", ["x", "y"], 2.0, 0.0)
        p = produire_prediction_scellee(m, float(i))
        p["y_predit"] += 99.0  # falsification volontaire
        check(f"M12.{i:02d}", verifier_sceau_prediction(p) is False, f"m12 fals {i}")

    duree_ms = round((time.perf_counter() - debut) * 1000, 2)
    ok = sum(1 for c in checks if c["resultat"] == "REUSSI")
    tot = len(checks)
    out = {"ok": ok, "total": tot, "duree_ms": duree_ms, "checks": checks}
    with open(os.path.join(DOSSIER, "RESULTATS_V57.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"BILAN MEC-LLM V57 : {ok}/{tot} ({duree_ms} ms)")
    return out


if __name__ == "__main__":
    r = executer()
    sys.exit(0 if r["ok"] == r["total"] else 1)
