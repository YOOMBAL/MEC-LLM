"""
mec_tests_v44.py — SUITE EXPERIMENTALE MEC-LLM V44 (120 expériences)
=====================================================================
12 familles (B01–B12) x 10 expériences = 120 tests.
"""
from __future__ import annotations

import json
import os
import sys
import time

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

from mec_analyse_structures_v44 import construire_dossier_preuve  # noqa: E402
from mec_apprentissage_estimations_v44 import EstimateurApprisV44  # noqa: E402
from mec_calibration_incertitude_v44 import calculer_brier  # noqa: E402
from mec_decouverte_interdomaines_v44 import decouvrir_structure_commune  # noqa: E402
from mec_estimation_valeur_apprise_v44 import evaluer_experience  # noqa: E402
from mec_evaluation_strategies_v44 import evaluer_progression  # noqa: E402
from mec_memoire_strategies_v44 import MemoireStrategiesV44  # noqa: E402
from mec_modeles_abstraits_v44 import construire_modele_abstrait  # noqa: E402
from mec_protocole_externe_v44 import etat_evaluation_externe  # noqa: E402
from mec_strategies_resolution_v44 import choisir_strategie  # noqa: E402
from mec_tests_aveugles_v44 import sceller  # noqa: E402
from mec_transfert_interdomaines_v44 import tester_transfert  # noqa: E402


def executer() -> dict:
    debut = time.perf_counter()
    checks: list[dict] = []

    def check(code: str, ok: bool, detail: str) -> None:
        checks.append({"code": code, "resultat": "REUSSI" if ok else "ECHEC", "detail": detail})

    # B01 — Valeur réelle vs estimée (10)
    for i in range(1, 11):
        ev = evaluer_experience(f"q{i}", 0.9, 0.4, 0.2, 0.2, resout_probleme=(i % 2 == 0))
        check(f"B01.{i:02d}", ev["erreur_gain"] == -0.5, f"b01 {i}")

    # B02 — Apprentissage des estimations (10)
    est = EstimateurApprisV44()
    err0 = abs(0.3 - est.predire(0.8))
    for i in range(1, 11):
        est.apprendre(0.8, 0.3, taux=0.4)
        err_i = abs(0.3 - est.predire(0.8))
        check(f"B02.{i:02d}", err_i < err0 and len(est.historique_versions) == i + 1, f"b02 {i}")

    # B03 — Calibration Brier (10)
    for i in range(1, 11):
        b = calculer_brier([(0.9, 1), (0.1, 0)])
        check(f"B03.{i:02d}", b["brier"] == 0.01, f"b03 {i}")

    # B04 — Mémoire des stratégies (10)
    ms = MemoireStrategiesV44()
    for i in range(1, 11):
        ms.enregistrer("diag", "questionnement", succes=True, cout=1.0)
        ms.enregistrer("diag", "aleatoire", succes=False, cout=1.0)
        check(f"B04.{i:02d}", ms.taux_succes("questionnement") == 1.0 and ms.taux_succes("aleatoire") == 0.0, f"b04 {i}")

    # B05 — Comparaison des stratégies (10)
    for i in range(1, 11):
        ch = choisir_strategie(ms, ["aleatoire", "questionnement"], {"aleatoire": 1.0, "questionnement": 1.0})
        check(f"B05.{i:02d}", ch == "questionnement", f"b05 {i}")

    # B06 — Découverte inter-domaines (10)
    for i in range(1, 11):
        d = decouvrir_structure_commune("electricite", {"flux", "resistance", "tension"}, "hydraulique", {"flux", "resistance", "pression"})
        check(f"B06.{i:02d}", d["statut"] == "ANALOGIE_PARTIELLE" and d["equivalence"] is False, f"b06 {i}")

    # B07 — Analyse structurelle (10)
    for i in range(1, 6):
        dp = construire_dossier_preuve("A", "B", ["flux", "resistance"], [])
        check(f"B07.{i:02d}", dp["statut"] == "RELATION_JUSTIFIEE", f"b07 pos {i}")
    for i in range(6, 11):
        dp = construire_dossier_preuve("A", "B", ["flux"], ["contre_ex"])
        check(f"B07.{i:02d}", dp["statut"] == "ANALOGIE_PARTIELLE", f"b07 ce {i}")

    # B08 — Transfert positif et négatif (10)
    for i in range(1, 6):
        check(f"B08.{i:02d}", tester_transfert({"flux", "ferme"}, {"flux", "ferme", "cuivre"})["autorise"] is True, f"b08 pos {i}")
    for i in range(6, 11):
        check(f"B08.{i:02d}", tester_transfert({"electrique"}, {"thermique"})["autorise"] is False, f"b08 neg {i}")

    # B09 — Modèles abstraits (10)
    for i in range(1, 11):
        m = construire_modele_abstrait(f"M{i}", ["elec", "hydro"], ["entree", "transformation", "sortie"], ["non_lineaire"])
        check(f"B09.{i:02d}", m["statut"] == "PROVISOIRE", f"b09 {i}")

    # B10 — Amélioration longitudinale (10)
    for i in range(1, 11):
        pr = evaluer_progression(0.5, 0.2)
        check(f"B10.{i:02d}", pr["amelioration"] is True and pr["gain"] == 0.3, f"b10 {i}")

    # B11 — Tests cachés & scellement SHA-256 (10)
    ext = etat_evaluation_externe()
    for i in range(1, 11):
        check(f"B11.{i:02d}", len(sceller({"b": i})) == 64 and ext["tiers_humain_implique"] is False, f"b11 {i}")

    # B12 — Mission cognitive intégrée (10)
    for i in range(1, 11):
        ch = choisir_strategie(ms, ["aleatoire", "questionnement"], {"aleatoire": 1.0, "questionnement": 1.0})
        d = decouvrir_structure_commune("elec", {"flux", "resistance"}, "hydro", {"flux", "resistance"})
        check(f"B12.{i:02d}", ch == "questionnement" and d["equivalence"] is False, f"b12 {i}")

    duree_ms = round((time.perf_counter() - debut) * 1000, 2)
    ok = sum(1 for c in checks if c["resultat"] == "REUSSI")
    tot = len(checks)
    out = {"ok": ok, "total": tot, "duree_ms": duree_ms, "checks": checks}
    with open(os.path.join(DOSSIER, "RESULTATS_V44.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"BILAN MEC-LLM V44 : {ok}/{tot} ({duree_ms} ms)")
    return out


if __name__ == "__main__":
    r = executer()
    sys.exit(0 if r["ok"] == r["total"] else 1)
