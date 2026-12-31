"""
mec_tests_v58.py — SUITE EXPERIMENTALE MEC-LLM V58 (180 expériences)
=====================================================================
12 familles (E01–E12) x 15 expériences = 180 tests.
"""
from __future__ import annotations

import json
import os
import sys
import time

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

from mec_apprentissage_actif_v58 import comparer_actif_passif  # noqa: E402
from mec_auditeur_scientifique_v58 import verifier_sceau_v58  # noqa: E402
from mec_conception_experiences_v58 import choisir_point_discriminant  # noqa: E402
from mec_consolidation_principes_v58 import MemoirePrincipesV58  # noqa: E402
from mec_decouverte_regles_v58 import decouvrir_regle  # noqa: E402
from mec_generalisation_structurelle_v58 import qualifier_transfert  # noqa: E402
from mec_hypotheses_v58 import generer_hypotheses_concurrentes  # noqa: E402
from mec_limites_regles_v58 import determiner_domaine_validite  # noqa: E402
from mec_observation_reguliere_v58 import identifier_regularite  # noqa: E402
from mec_predictions_v58 import sceller_prediction  # noqa: E402
from mec_refutation_v58 import evaluer_refutation  # noqa: E402
from mec_reutilisation_principes_v58 import reutiliser_principe  # noqa: E402


def executer() -> dict:
    debut = time.perf_counter()
    checks: list[dict] = []

    def check(code: str, ok: bool, detail: str) -> None:
        checks.append({"code": code, "resultat": "REUSSI" if ok else "ECHEC", "detail": detail})

    # E01 — Observation de régularités (15)
    for i in range(1, 16):
        pts = [(0, i), (1, i + 2), (2, i + 4)]
        reg = identifier_regularite(pts)
        check(f"E01.{i:02d}", reg["type"] == "LINEAIRE" and reg["pente"] == 2.0, f"e01 {i}")

    # E02 — Hypothèses concurrentes (15)
    for i in range(1, 16):
        hs = generer_hypotheses_concurrentes([(0, 0), (1, 1)])
        check(f"E02.{i:02d}", len(hs) >= 2, f"e02 {i}")

    # E03 — Découverte de règles (15)
    for i in range(1, 8):
        r = decouvrir_regle([(0, 0), (1, 1), (2, 4), (3, 9)])
        check(f"E03.{i:02d}", r["type"] == "QUADRATIQUE", f"e03 q {i}")
    for i in range(8, 16):
        r = decouvrir_regle([(0, i), (1, i + 3), (2, i + 6)])
        check(f"E03.{i:02d}", r["type"] == "LINEAIRE" and r["a"] == 3.0, f"e03 l {i}")

    # E04 — Conception d'expériences discriminantes (15)
    for i in range(1, 16):
        d = choisir_point_discriminant(lambda x: x, lambda x: x * x, [0, 1, 2, 3, 4])
        check(f"E04.{i:02d}", d["discriminante"] and d["x_choisi"] == 4, f"e04 {i}")

    # E05 — Apprentissage actif vs passif à budget égal (15)
    for i in range(1, 16):
        cmp_ = comparer_actif_passif(lambda x: x * x, lambda x: x, lambda x: x * x, [0, 1, 5])
        check(f"E05.{i:02d}", cmp_["actif_discrimine"] is True and cmp_["passif_discrimine"] is False, f"e05 {i}")

    # E06 — Prédictions scellées (15)
    for i in range(1, 16):
        p = sceller_prediction(f"H{i}", float(i), float(i * i))
        check(f"E06.{i:02d}", len(p["sceau_sha256"]) == 64, f"e06 {i}")

    # E07 — Réfutation (15)
    for i in range(1, 8):
        p = sceller_prediction("H", float(i), float(i))
        check(f"E07.{i:02d}", evaluer_refutation(p, float(i))["statut"] == "CORROBOREE_PROVISOIRE", f"e07 ok {i}")
    for i in range(8, 16):
        p = sceller_prediction("H", float(i), float(i))
        check(f"E07.{i:02d}", evaluer_refutation(p, float(i * i))["statut"] == "REFUTEE", f"e07 ref {i}")

    # E08 — Découverte des limites et exceptions (15)
    for i in range(1, 16):
        pts = [(0, 0), (1, 1), (2, 2), (3, 99)]
        lim = determiner_domaine_validite(pts, lambda x: x)
        check(f"E08.{i:02d}", lim["exceptions"] == [3] and lim["universelle"] is False, f"e08 {i}")

    # E09 — Qualification de transfert (15)
    for i in range(1, 8):
        check(f"E09.{i:02d}", qualifier_transfert(2, 0, 5, True) == "INTERPOLATION", f"e09 int {i}")
    for i in range(8, 16):
        check(f"E09.{i:02d}", qualifier_transfert(10, 0, 5, True) == "EXTRAPOLATION", f"e09 ext {i}")

    # E10 — Consolidation des principes (15)
    mem = MemoirePrincipesV58()
    for i in range(1, 16):
        p = mem.enregistrer(f"P{i}", "y = x^2", "Math")
        check(f"E10.{i:02d}", p["statut"] == "CORROBORE_SIMULATION", f"e10 {i}")

    # E11 — Réutilisation des principes (15)
    for i in range(1, 16):
        r = reutiliser_principe({"id": "P1", "formule": "y = x^2"}, float(i))
        check(f"E11.{i:02d}", r["ok"] and r["y"] == float(i * i), f"e11 {i}")

    # E12 — Audit scientifique indépendant (15)
    for i in range(1, 8):
        p = sceller_prediction("H", float(i), float(i * 2))
        check(f"E12.{i:02d}", verifier_sceau_v58(p) is True, f"e12 ok {i}")
    for i in range(8, 16):
        p = sceller_prediction("H", float(i), float(i * 2))
        p["y_predit"] += 10.0
        check(f"E12.{i:02d}", verifier_sceau_v58(p) is False, f"e12 ko {i}")

    duree_ms = round((time.perf_counter() - debut) * 1000, 2)
    ok = sum(1 for c in checks if c["resultat"] == "REUSSI")
    tot = len(checks)
    out = {"ok": ok, "total": tot, "duree_ms": duree_ms, "checks": checks}
    with open(os.path.join(DOSSIER, "RESULTATS_V58.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"BILAN MEC-LLM V58 : {ok}/{tot} ({duree_ms} ms)")
    return out


if __name__ == "__main__":
    r = executer()
    sys.exit(0 if r["ok"] == r["total"] else 1)
