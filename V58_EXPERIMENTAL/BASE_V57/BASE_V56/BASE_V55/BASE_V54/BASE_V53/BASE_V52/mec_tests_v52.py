"""
mec_tests_v52.py — SUITE EXPERIMENTALE MEC-LLM V52 (120 expériences)
=====================================================================
12 familles (T01–T12) x 10 expériences = 120 tests.
"""
from __future__ import annotations

import json
import os
import sys
import time

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

from mec_analyse_fr_v52 import analyser_texte  # noqa: E402
from mec_apprentissage_erreurs_v52 import RegistreErreursV52  # noqa: E402
from mec_auditeur_v52 import auditer_pipeline, executer_pipeline_v52  # noqa: E402
from mec_extraction_v52 import extraire_contraintes, extraire_entites  # noqa: E402
from mec_fidelite_v52 import verifier_fidelite  # noqa: E402
from mec_formalisation_v52 import formaliser_probleme  # noqa: E402
from mec_intentions_v52 import identifier_intention  # noqa: E402
from mec_validation_v52 import valider_solution  # noqa: E402


def executer() -> dict:
    debut = time.perf_counter()
    checks: list[dict] = []

    def check(code: str, ok: bool, detail: str) -> None:
        checks.append({"code": code, "resultat": "REUSSI" if ok else "ECHEC", "detail": detail})

    # T01 — Compréhension des demandes (10)
    cas_t01 = [
        ("Combien coûtent 10 euros et 5 euros ?", "CALCULER"),
        ("Compare le prix de 12 euros et 15 euros.", "COMPARER"),
        ("Est-ce que 8 kg respecte un maximum de 10 kg ?", "VERIFIER"),
        ("Y a-t-il une contradiction entre au moins 12 euros et au plus 8 euros ?", "CONTRADICTION"),
        ("Planifie : A avant B.", "PLANIFIER"),
        ("Prédis le terme suivant de 2, 4, 6, 8.", "PREDIRE"),
        ("Définis le mot énergie.", "DEFINIR"),
        ("Pourquoi le ciel est-il bleu ?", "EXPLIQUER"),
        ("Classe ces éléments par catégorie.", "CLASSER"),
        ("Trouve la valeur manquante.", "RESOUDRE"),
    ]
    for i, (txt, attendu) in enumerate(cas_t01, 1):
        res = identifier_intention(txt)
        check(f"T01.{i:02d}", res["principale"] == attendu, f"{res['principale']} vs {attendu}")

    # T02 — Extraction des informations (10)
    for i in range(1, 11):
        txt = f"Amadou achète {i} kg de riz et {i + 2} kg de sucre pour Paul."
        ent = extraire_entites(txt)
        ana = analyser_texte(txt)
        check(f"T02.{i:02d}", "Amadou" in ent and len(ana["quantites_unites"]) == 2, f"t02 {i}: {ent}")

    # T03 — Négations et exceptions (10)
    for i in range(1, 11):
        txt = f"Ne pas dépasser {10 + i} euros, sauf urgence."
        ana = analyser_texte(txt)
        ctr = extraire_contraintes(txt)
        types = {c["type"] for c in ctr}
        check(f"T03.{i:02d}", bool(ana["negations"]) and bool(ana["exceptions"]) and "EXCEPTION" in types, f"t03 {i}")

    # T04 — Conditions et dépendances (10)
    for i in range(1, 11):
        txt = f"Si budget de {20 + i} euros, effectuer A avant B."
        ana = analyser_texte(txt)
        ctr = extraire_contraintes(txt)
        types = {c["type"] for c in ctr}
        check(f"T04.{i:02d}", bool(ana["conditions"]) and "ORDRE" in types, f"t04 {i}")

    # T05 — Coréférence (détection de pronoms) (10)
    for i in range(1, 11):
        txt = f"Amina a {i + 5} livres. Elle en donne 2 livres."
        ana = analyser_texte(txt)
        check(f"T05.{i:02d}", "elle" in ana["pronoms"], f"t05 {i}: {ana['pronoms']}")

    # T06 — Formalisation (10)
    for i in range(1, 11):
        txt = f"Combien font {i} euros et {2 * i} euros ?"
        rep = formaliser_probleme(txt, source_id=f"T06_{i}")
        fid = verifier_fidelite(txt, rep)
        check(f"T06.{i:02d}", rep["statut_formalisation"] == "FORMALISE" and fid["fidele"], f"t06 {i}")

    # T07 — Résolution intégrée (10)
    for i in range(1, 6):
        p = executer_pipeline_v52(f"Combien font {i} euros et {i + 4} euros ?")
        check(f"T07.{i:02d}", p["solution"]["statut"] == "RESOLU" and p["solution"]["resultat"] == 2 * i + 4, f"t07 add {i}")
    for i in range(6, 11):
        p = executer_pipeline_v52(f"Il a {i + 10} euros et dépense {i} euros. Combien reste ?")
        check(f"T07.{i:02d}", p["solution"]["statut"] == "RESOLU" and p["solution"]["resultat"] == 10, f"t07 sub {i}")

    # T08 — Contrôle des solutions (détection de solutions fausses) (10)
    for i in range(1, 11):
        rep = formaliser_probleme(f"Combien font {i} euros ? Maximum {i} euros.")
        fausse_sol = {"statut": "RESOLU", "resultat": i + 5, "unite": "euro", "etapes": []}
        val = valider_solution(rep, fausse_sol)
        check(f"T08.{i:02d}", val["valide"] is False and val["type_validation"] == "SOLUTION_REJETEE", f"t08 {i}")

    # T09 — Ambiguïtés et abstentions (10)
    for i in range(1, 6):
        p = executer_pipeline_v52(f"Combien font {i} kg et 3 euros ?")
        check(f"T09.{i:02d}", p["statut_probleme"]["classe"] == "AMBIGU", f"t09 amb {i}")
    for i in range(6, 11):
        p = executer_pipeline_v52(f"Il faut au moins {20 + i} euros et au plus {10 + i} euros. Combien ?")
        check(f"T09.{i:02d}", p["statut_probleme"]["classe"] == "CONTRADICTOIRE", f"t09 ctr {i}")

    # T10 — Correction d'erreurs sans régression (10)
    reg = RegistreErreursV52()
    for i in range(1, 11):
        reg.enregistrer(f"E{i}", "FORMALISATION", "Omission de contrainte", "Ajouter motif regex")
        v = reg.verifier_correction(f"E{i}", 10, 11, 12, True)
        check(f"T10.{i:02d}", v["sans_regression"] is True, f"t10 {i}")

    # T11 — Transfert de méthodes (induction V50 sur suite inédite) (10)
    for i in range(1, 11):
        p = executer_pipeline_v52(f"Prédis le terme suivant de {i}, {i + 3}, {i + 6}, {i + 9}.")
        check(f"T11.{i:02d}", p["solution"]["statut"] == "RESOLU" and p["solution"]["resultat"] == i + 12, f"t11 {i}")

    # T12 — Missions complètes & audit indépendant (10)
    for i in range(1, 11):
        p = executer_pipeline_v52(f"Fatou a {10 + i} euros et dépense {i} euros. Combien reste ?")
        aud = auditer_pipeline(p["texte"], p["representation"], p["fidelite"], p["solution"], p["validation"], p["reponse"])
        check(f"T12.{i:02d}", p["audit"]["audit_ok"] and aud["audit_ok"] and len(p["sceau_sha256"]) == 64, f"t12 {i}")

    duree_ms = round((time.perf_counter() - debut) * 1000, 2)
    ok = sum(1 for c in checks if c["resultat"] == "REUSSI")
    tot = len(checks)
    out = {"ok": ok, "total": tot, "duree_ms": duree_ms, "checks": checks}
    with open(os.path.join(DOSSIER, "RESULTATS_V52.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"BILAN MEC-LLM V52 : {ok}/{tot} ({duree_ms} ms)")
    return out


if __name__ == "__main__":
    r = executer()
    sys.exit(0 if r["ok"] == r["total"] else 1)
