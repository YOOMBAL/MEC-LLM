"""
mec_tests_v53.py — SUITE EXPERIMENTALE MEC-LLM V53 (120 expériences)
=====================================================================
12 familles (S01–S12) x 10 expériences = 120 tests.
"""
from __future__ import annotations

import copy
import json
import os
import sys
import time

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

from mec_apprentissage_semantique_v53 import ApprentissageSemantiqueV53  # noqa: E402
from mec_auditeur_v53 import auditer_v53  # noqa: E402
from mec_composition_semantique_v53 import composer_contraintes  # noqa: E402
from mec_conditions_v53 import analyser_conditions  # noqa: E402
from mec_desambiguation_v53 import desambiguiser_terme  # noqa: E402
from mec_fidelite_v53 import verifier_fidelite_v53  # noqa: E402
from mec_negations_v53 import analyser_negations  # noqa: E402
from mec_normalisation_v53 import normaliser_enonce, sont_equivalentes  # noqa: E402
from mec_paraphrases_v53 import comparer_paraphrases  # noqa: E402
from mec_quantites_v53 import extraire_bornes  # noqa: E402
from mec_resolution_v53 import verifier_valeur_contre_texte  # noqa: E402
from mec_unites_v53 import convertir, sont_compatibles  # noqa: E402


def executer() -> dict:
    debut = time.perf_counter()
    checks: list[dict] = []

    def check(code: str, ok: bool, detail: str) -> None:
        checks.append({"code": code, "resultat": "REUSSI" if ok else "ECHEC", "detail": detail})

    # S01 — Expressions quantitatives et bornes strictes vs inclusives (10)
    cas_s01 = [
        ("maximum de 20 euros", "<=", 20, True),
        ("minimum de 10 euros", ">=", 10, True),
        ("au plus 20 euros", "<=", 20, True),
        ("au moins 10 euros", ">=", 10, True),
        ("plafond de dépenses de 20 euros", "<=", 20, True),
        ("seuil minimal de 10 euros", ">=", 10, True),
        ("strictement inférieur à 20 euros", "<", 20, False),
        ("strictement supérieur à 10 euros", ">", 10, False),
        ("ne peut excéder 20 euros", "<=", 20, True),
        ("doit atteindre au moins 10 euros", ">=", 10, True),
    ]
    for i, (txt, op, val, inc) in enumerate(cas_s01, 1):
        b = extraire_bornes(txt)
        ok = len(b) == 1 and b[0]["operateur"] == op and b[0]["valeur"] == val and b[0]["inclusive"] is inc
        check(f"S01.{i:02d}", ok, f"{txt} -> {b}")

    # S02 — Composition & portées (10)
    for i in range(1, 6):
        c = composer_contraintes(f"maximum de {10 + i} euros par personne")
        check(f"S02.{i:02d}", len(c) == 1 and c[0]["portee"] == "PAR_PERSONNE", f"s02 pp {i}")
    for i in range(6, 11):
        c = composer_contraintes(f"minimum de {i} euros au total")
        check(f"S02.{i:02d}", len(c) == 1 and c[0]["portee"] == "TOTAL", f"s02 tot {i}")

    # S03 — Négations et portée (10)
    for i in range(1, 6):
        n = analyser_negations(f"Il est interdit de dépasser {10 + i} euros.")
        check(f"S03.{i:02d}", n["presente"] and "INTERDICTION" in n["types"], f"s03 int {i}")
    for i in range(6, 11):
        n = analyser_negations(f"Tous les montants ne sont pas supérieurs à {i} euros.")
        check(f"S03.{i:02d}", "NEGATION_PARTIELLE" in n["types"], f"s03 part {i}")

    # S04 — Conditions et exceptions (10)
    for i in range(1, 6):
        c = analyser_conditions(f"Seulement si le budget atteint {i} euros.")
        check(f"S04.{i:02d}", "CONDITION_NECESSAIRE" in c["relations"], f"s04 nec {i}")
    for i in range(6, 11):
        c = analyser_conditions(f"Sauf exception, maximum de {10 + i} euros.")
        check(f"S04.{i:02d}", "EXCEPTION" in c["relations"], f"s04 exc {i}")

    # S05 — Normalisation sémantique (10)
    for i in range(1, 11):
        r1 = normaliser_enonce(f"Le budget ne peut pas dépasser {15 + i} euros.", "budget")
        r2 = normaliser_enonce(f"Le budget est plafonné à {15 + i} euros.", "budget")
        check(f"S05.{i:02d}", sont_equivalentes(r1, r2), f"s05 {i}")

    # S06 — Unités et dimensions (10)
    for i in range(1, 6):
        conv = convertir(i, "kg", "g")
        check(f"S06.{i:02d}", conv["ok"] and conv["valeur"] == i * 1000, f"s06 conv {i}")
    for i in range(6, 11):
        check(f"S06.{i:02d}", sont_compatibles("EUR", "kg") is False, f"s06 inc {i}")

    # S07 — Paraphrases équivalentes vs fausses équivalences (10)
    for i in range(1, 6):
        p = comparer_paraphrases(f"maximum de {20 + i} euros", f"au plus {20 + i} euros")
        check(f"S07.{i:02d}", p["equivalentes"] is True, f"s07 eq {i}")
    for i in range(6, 11):
        p = comparer_paraphrases(f"maximum de {20 + i} euros", f"strictement inférieur à {20 + i} euros")
        check(f"S07.{i:02d}", p["equivalentes"] is False, f"s07 neq {i}")

    # S08 — Désambiguïsation contextuelle (10)
    for i in range(1, 6):
        d = desambiguiser_terme("charge", "batterie électrique 12 volt")
        check(f"S08.{i:02d}", d["sens"] == "CHARGE_ELECTRIQUE" and not d["ambigu"], f"s08 el {i}")
    for i in range(6, 11):
        d = desambiguiser_terme("charge", "budget en euros")
        check(f"S08.{i:02d}", d["sens"] == "CHARGE_FINANCIERE" and not d["ambigu"], f"s08 fi {i}")

    # S09 — Détection de corruption sémantique (10)
    for i in range(1, 11):
        txt = f"maximum de {10 + i} euros"
        rep_ok = normaliser_enonce(txt)
        rep_bad = copy.deepcopy(rep_ok)
        rep_bad["contraintes"][0]["operateur"] = "<"
        check(f"S09.{i:02d}", verifier_fidelite_v53(txt, rep_bad)["fidele"] is False, f"s09 {i}")

    # S10 — Apprentissage sémantique prudent (10)
    app = ApprentissageSemantiqueV53()
    for i in range(1, 6):
        h = app.proposer(f"expr_{i}", "<=", 3, 0)
        check(f"S10.{i:02d}", h["statut"] == "VALIDEE", f"s10 ok {i}")
    for i in range(6, 11):
        h = app.proposer(f"expr_{i}", "<=", 2, 1)
        check(f"S10.{i:02d}", h["statut"] == "REJETEE", f"s10 rej {i}")

    # S11 — Résolution depuis le texte brut (incl. régression B1/B2/C4 V52) (10)
    r_b1 = verifier_valeur_contre_texte(15, "EUR", "Est-ce que 15 euros respecte un maximum de 20 euros ?")
    r_b2 = verifier_valeur_contre_texte(25, "EUR", "Est-ce que 25 euros respecte un maximum de 20 euros ?")
    r_c4 = verifier_valeur_contre_texte(20, "EUR", "Est-ce que 20 euros respecte un minimum de 10 euros ?")
    check("S11.01", r_b1["respecte"] is True, "B1 V52")
    check("S11.02", r_b2["respecte"] is False, "B2 V52")
    check("S11.03", r_c4["respecte"] is True, "C4 V52")
    for i in range(4, 11):
        rv = verifier_valeur_contre_texte(i, "EUR", f"Une dépense ne peut excéder {i + 5} euros.")
        check(f"S11.{i:02d}", rv["statut"] == "RESOLU" and rv["respecte"] is True, f"s11 {i}")

    # S12 — Missions intégrées & audit indépendant (10)
    for i in range(1, 11):
        txt = f"Plafond de dépenses de {10 + i} euros."
        rv = verifier_valeur_contre_texte(10, "EUR", txt)
        aud = auditer_v53(txt, rv["representation"], rv)
        check(f"S12.{i:02d}", rv["respecte"] is True and aud["audit_ok"] and len(aud["sceau"]) == 64, f"s12 {i}")

    duree_ms = round((time.perf_counter() - debut) * 1000, 2)
    ok = sum(1 for c in checks if c["resultat"] == "REUSSI")
    tot = len(checks)
    out = {"ok": ok, "total": tot, "duree_ms": duree_ms, "checks": checks}
    with open(os.path.join(DOSSIER, "RESULTATS_V53.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"BILAN MEC-LLM V53 : {ok}/{tot} ({duree_ms} ms)")
    return out


if __name__ == "__main__":
    r = executer()
    sys.exit(0 if r["ok"] == r["total"] else 1)
