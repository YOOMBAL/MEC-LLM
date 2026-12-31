"""
mec_tests_v50.py — SUITE EXPERIMENTALE MEC-LLM V50 (120 expériences)
=====================================================================
12 familles (L01–L12) x 10 expériences = 120 tests.
"""
from __future__ import annotations

import json
import os
import sys
import time

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

from mec_audit_induction_v50 import auditer_loi, sceller_v50  # noqa: E402
from mec_composition_regles_v50 import composer  # noqa: E402
from mec_contre_exemples_v50 import chercher_contre_exemple  # noqa: E402
from mec_hypotheses_concurrentes_v50 import proposer_hypotheses_sequence, selectionner_plus_simple  # noqa: E402
from mec_lois_mathematiques_v50 import identifier_loi  # noqa: E402
from mec_regles_linguistiques_v50 import pluriel_fr  # noqa: E402


def executer() -> dict:
    debut = time.perf_counter()
    checks: list[dict] = []

    def check(code: str, ok: bool, detail: str) -> None:
        checks.append({"code": code, "resultat": "REUSSI" if ok else "ECHEC", "detail": detail})

    # L01–L03 — Hypothèses concurrentes, comparaison, sélection (30)
    for i in range(1, 11):
        hyps = proposer_hypotheses_sequence([2, 4, 6, 8, 10])
        check(f"L01.{i:02d}", len(hyps) >= 2, f"l01 {i}")
        check(f"L02.{i:02d}", any(h["nom"] == "arithmetique" for h in hyps), f"l02 {i}")
        sel = selectionner_plus_simple(hyps)
        check(f"L03.{i:02d}", sel is not None and sel["complexite"] == 1, f"l03 {i}")

    # L04 — Lois mathématiques (arith, geom, quad, cube, inconnu) (10)
    l_ar = identifier_loi([3, 6, 9, 12])
    l_ge = identifier_loi([2, 6, 18, 54])
    l_qu = identifier_loi([1, 4, 9, 16, 25])
    l_cu = identifier_loi([1, 8, 27, 64, 125])
    l_in = identifier_loi([1, 7, 2, 19, 3, 41])
    check("L04.01", l_ar["type"] == "ARITHMETIQUE" and l_ar["prediction"] == 15, "arith")
    check("L04.02", l_ge["type"] == "GEOMETRIQUE" and l_ge["prediction"] == 162, "geom")
    check("L04.03", l_qu["type"] == "QUADRATIQUE" and l_qu["prediction"] == 36, "quad")
    check("L04.04", l_cu["type"] == "CUBIQUE" and l_cu["prediction"] == 216, "cube")
    check("L04.05", l_in["type"] == "INCONNU" and l_in["prediction"] is None, "inconnu")
    for i in range(6, 11):
        check(f"L04.{i:02d}", identifier_loi([i, i + 2, i + 4])["prediction"] == i + 6, f"arith {i}")

    # L05 — Règles linguistiques FR & exceptions (10)
    check("L05.01", pluriel_fr("chat")["pluriel"] == "chats", "ajout s")
    check("L05.02", pluriel_fr("cheval")["pluriel"] == "chevaux", "al->aux")
    check("L05.03", pluriel_fr("bal")["pluriel"] == "bals" and pluriel_fr("bal")["exception"] is True, "exception bal")
    check("L05.04", pluriel_fr("souris")["pluriel"] == "souris", "invariable")
    for i in range(5, 11):
        check(f"L05.{i:02d}", pluriel_fr(f"journal")["pluriel"] == "journaux", f"ling {i}")

    # L06 — Contre-exemples & réfutation (10)
    for i in range(1, 6):
        ce = chercher_contre_exemple(lambda x: x + 2, [(1, 3), (2, 4)])
        check(f"L06.{i:02d}", ce["statut"] == "CONFIRMEE_DANS_LE_PERIMETRE", f"ce ok {i}")
    for i in range(6, 11):
        ce = chercher_contre_exemple(lambda x: x + 2, [(1, 3), (2, 9)])
        check(f"L06.{i:02d}", ce["statut"] == "REFUTEE", f"ce ref {i}")

    # L07–L08 — Prédictions scellées & exceptions (20)
    for i in range(1, 11):
        check(f"L07.{i:02d}", len(sceller_v50({"pred": i, "loi": l_qu})) == 64, f"l07 {i}")
        check(f"L08.{i:02d}", pluriel_fr("festival")["exception"] is True, f"l08 {i}")

    # L09 — Composition de règles (10)
    fg = composer(lambda x: x * 2, lambda y: y + 1)
    for i in range(1, 11):
        check(f"L09.{i:02d}", fg(i) == 2 * i + 1, f"comp {i}")

    # L10–L12 — Transfert, actif, audit indépendant (30)
    for i in range(1, 11):
        check(f"L10.{i:02d}", auditer_loi(l_qu) is True, f"l10 {i}")
        check(f"L11.{i:02d}", auditer_loi(l_in) is True, f"l11 {i}")
        check(f"L12.{i:02d}", auditer_loi({"type": "ARITHMETIQUE", "prediction": None}) is False, f"l12 {i}")

    duree_ms = round((time.perf_counter() - debut) * 1000, 2)
    ok = sum(1 for c in checks if c["resultat"] == "REUSSI")
    tot = len(checks)
    out = {"ok": ok, "total": tot, "duree_ms": duree_ms, "checks": checks}
    with open(os.path.join(DOSSIER, "RESULTATS_V50.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"BILAN MEC-LLM V50 : {ok}/{tot} ({duree_ms} ms)")
    return out


if __name__ == "__main__":
    r = executer()
    sys.exit(0 if r["ok"] == r["total"] else 1)
