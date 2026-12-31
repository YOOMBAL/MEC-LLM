"""
mec_tests_v46.py — SUITE EXPERIMENTALE MEC-LLM V46 (120 expériences)
=====================================================================
12 familles (D01–D12) x 10 expériences = 120 tests.
"""
from __future__ import annotations

import json
import os
import sys
import time

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

from mec_apprentissage_erreurs_v46 import reviser_methode_apres_echec  # noqa: E402
from mec_apprentissage_strategies_v46 import choisir_meilleure_strategie  # noqa: E402
from mec_composition_methodes_v46 import composer_methodes  # noqa: E402
from mec_construction_procedures_v46 import construire_procedure  # noqa: E402
from mec_decomposition_problemes_v46 import decomposer_et_ordonner  # noqa: E402
from mec_decouverte_methodes_v46 import decouvrir_methode_commune  # noqa: E402
from mec_evaluation_aveugle_v46 import sceller_v46, statut_externe_v46  # noqa: E402
from mec_execution_procedures_v46 import executer_procedure  # noqa: E402
from mec_generalisation_procedures_v46 import evaluer_generalisation  # noqa: E402
from mec_meta_apprentissage_v46 import MetaApprentissageV46  # noqa: E402
from mec_orchestrateur_methodes_v46 import executer_avec_revision  # noqa: E402
from mec_representation_methodes_v46 import creer_methode  # noqa: E402
from mec_transfert_methodes_v46 import evaluer_transfert_methode  # noqa: E402


def executer() -> dict:
    debut = time.perf_counter()
    checks: list[dict] = []

    def check(code: str, ok: bool, detail: str) -> None:
        checks.append({"code": code, "resultat": "REUSSI" if ok else "ECHEC", "detail": detail})

    # D01 — Représentation des méthodes (10)
    for i in range(1, 11):
        m = creer_methode(f"M{i}", f"Methode {i}", ["lire", "calculer"], ["donnees"])
        check(f"D01.{i:02d}", m["statut"] == "METHODE_CANDIDATE", f"d01 {i}")

    # D02 — Découverte à partir d'exemples (10)
    for i in range(1, 6):
        d = decouvrir_methode_commune([{"etapes": ["lire", "sommer", "verif"]}, {"etapes": ["lire", "sommer"]}])
        check(f"D02.{i:02d}", d["etapes_communes"] == ["lire", "sommer"], f"d02 pos {i}")
    for i in range(6, 11):
        d = decouvrir_methode_commune([{"etapes": ["a"]}, {"etapes": ["b"]}])
        check(f"D02.{i:02d}", d["statut"] == "METHODE_INSUFFISAMMENT_DOCUMENTEE", f"d02 neg {i}")

    # D03 — Décomposition & cycles (10)
    for i in range(1, 6):
        o = decomposer_et_ordonner({"B": ["A"], "C": ["B"], "A": []})
        check(f"D03.{i:02d}", o["statut"] == "ORDONNE" and o["ordre"] == ["A", "B", "C"], f"d03 ord {i}")
    for i in range(6, 11):
        o = decomposer_et_ordonner({"A": ["B"], "B": ["A"]})
        check(f"D03.{i:02d}", o["statut"] == "CYCLE_DETECTE", f"d03 cyc {i}")

    # D04 — Construction de procédures (10)
    for i in range(1, 11):
        p = construire_procedure(f"P{i}", ["collecter", "verifier"], ["source"], ["doc"])
        check(f"D04.{i:02d}", p["statut"] == "CANDIDATE" and len(p["etapes"]) == 2, f"d04 {i}")

    # D05 — Exécution & vérification (10)
    fns = {"somme": lambda ctx: sum(ctx["vals"]), "echec": lambda ctx: (_ for _ in ()).throw(ValueError("boom"))}
    for i in range(1, 6):
        r = executer_procedure({"etapes": ["somme"], "preconditions": ["vals"]}, {"vals": [1, 2, i]}, fns)
        check(f"D05.{i:02d}", r["statut"] == "REUSSI" and r["resultat"] == 3 + i, f"d05 ok {i}")
    for i in range(6, 11):
        r = executer_procedure({"etapes": ["echec"], "preconditions": []}, {}, fns)
        check(f"D05.{i:02d}", r["statut"] == "ECHEC_EXECUTION" and r["etape_echec"] == "echec", f"d05 err {i}")

    # D06 — Apprentissage par les erreurs (10)
    for i in range(1, 11):
        m = creer_methode(f"E{i}", "Test", ["echec"], [])
        mr = reviser_methode_apres_echec(m, "echec", "somme", "ValueError")
        check(f"D06.{i:02d}", mr["etapes"] == ["somme"] and len(mr["historique"]) == 1, f"d06 {i}")

    # D07 — Sélection de stratégies (10)
    for i in range(1, 11):
        ch = choisir_meilleure_strategie({"aleatoire": {"succes": 0.3, "cout": 1.0}, "v46": {"succes": 0.9, "cout": 1.0}})
        check(f"D07.{i:02d}", ch == "v46", f"d07 {i}")

    # D08 — Transfert de méthodes (10)
    for i in range(1, 6):
        check(f"D08.{i:02d}", evaluer_transfert_methode({"vals"}, {"vals", "extra"})["statut"] == "TRANSFERT_METHODE_JUSTIFIE", f"d08 ok {i}")
    for i in range(6, 11):
        check(f"D08.{i:02d}", evaluer_transfert_methode({"vals"}, {"texte"})["statut"] == "TRANSFERT_REFUSE", f"d08 ref {i}")

    # D09 — Composition de méthodes (10)
    for i in range(1, 11):
        mc = composer_methodes(creer_methode("M1", "A", ["a", "b"], ["x"]), creer_methode("M2", "B", ["b", "c"], ["y"]))
        check(f"D09.{i:02d}", mc["etapes"] == ["a", "b", "c"] and mc["composee"] is True, f"d09 {i}")

    # D10 — Méta-apprentissage contrôlé & réversible (10)
    ma = MetaApprentissageV46()
    for i in range(1, 11):
        ma.ajuster("v46", 0.1)
        ok_rest = ma.restaurer()
        check(f"D10.{i:02d}", ok_rest and ma.poids == {}, f"d10 {i}")

    # D11 — Généralisation & scellement (10)
    ext = statut_externe_v46()
    for i in range(1, 11):
        g = evaluer_generalisation([1, 2, 3], [1, 2, 3])
        check(f"D11.{i:02d}", g["taux"] == 1.0 and len(sceller_v46({"d": i})) == 64 and ext["evaluation_externe"] == "NON_REALISEE", f"d11 {i}")

    # D12 — Mission cognitive intégrée (exécution -> échec -> révision -> succès) (10)
    for i in range(1, 11):
        m = creer_methode(f"INT{i}", "Init", ["echec"], ["vals"])
        out_r = executer_avec_revision(m, {"vals": [1, 2, 3]}, fns, fallback_etape="somme")
        check(f"D12.{i:02d}", out_r["revisee"] is True and out_r["resultat"]["statut"] == "REUSSI", f"d12 {i}")

    duree_ms = round((time.perf_counter() - debut) * 1000, 2)
    ok = sum(1 for c in checks if c["resultat"] == "REUSSI")
    tot = len(checks)
    out = {"ok": ok, "total": tot, "duree_ms": duree_ms, "checks": checks}
    with open(os.path.join(DOSSIER, "RESULTATS_V46.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"BILAN MEC-LLM V46 : {ok}/{tot} ({duree_ms} ms)")
    return out


if __name__ == "__main__":
    r = executer()
    sys.exit(0 if r["ok"] == r["total"] else 1)
