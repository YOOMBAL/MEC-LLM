"""
mec_tests_v55.py — SUITE EXPERIMENTALE MEC-LLM V55 (120 expériences)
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

from mec_auditeur_v55 import auditer_connaissances  # noqa: E402
from mec_classification_epistemique_v55 import classifier_phrase  # noqa: E402
from mec_comprehension_multidocuments_v55 import comparer_documents  # noqa: E402
from mec_consolidation_v55 import MemoireDocumentaireV55  # noqa: E402
from mec_contradictions_documentaires_v55 import detecter_contradictions  # noqa: E402
from mec_extraction_connaissances_v55 import extraire_depuis_phrase  # noqa: E402
from mec_lacunes_v55 import detecter_lacunes  # noqa: E402
from mec_lecture_documentaire_v55 import lire_document  # noqa: E402
from mec_normalisation_documentaire_v55 import normaliser_unite  # noqa: E402
from mec_provenance_v55 import creer_connaissance  # noqa: E402
from mec_raisonnement_documentaire_v55 import deduire_somme_sources  # noqa: E402
from mec_reponse_documentaire_v55 import repondre_avec_preuves  # noqa: E402


def executer() -> dict:
    debut = time.perf_counter()
    checks: list[dict] = []

    def check(code: str, ok: bool, detail: str) -> None:
        checks.append({"code": code, "resultat": "REUSSI" if ok else "ECHEC", "detail": detail})

    # D01 — Lecture & extraction d'informations explicites (10)
    for i in range(1, 11):
        doc = lire_document(f"DOC_{i}", f"Dakar a reçu {10 + i} tonnes de riz en 2025. Le coût est de {i * 10} euros.")
        ext = extraire_depuis_phrase(doc["phrases"][1])
        check(f"D01.{i:02d}", doc["nb_phrases"] == 2 and len(ext["quantites"]) == 1, f"d01 {i}")

    # D02 — Classification épistémique (10)
    cas_d02 = [
        ("La réunion a eu lieu en 2025.", "FAIT_EXPLICITE"),
        ("Je pense que ce projet est meilleur.", "OPINION"),
        ("Il se pourrait que le délai augmente.", "HYPOTHESE"),
        ("Le coût est d'environ 500 euros.", "ESTIMATION"),
        ("Quel est le budget final ?", "QUESTION"),
        ("En conclusion, le plan est prêt.", "CONCLUSION"),
        ("Selon moi, la méthode échoue.", "OPINION"),
        ("Supposons que la charge double.", "HYPOTHESE"),
        ("Dakar est la capitale du Sénégal.", "FAIT_EXPLICITE"),
        ("", "INFORMATION_INCOMPLETE"),
    ]
    for i, (txt, att) in enumerate(cas_d02, 1):
        check(f"D02.{i:02d}", classifier_phrase(txt) == att, f"d02 {i}: {classifier_phrase(txt)} vs {att}")

    # D03 — Entités, dates, quantités (10)
    for i in range(1, 11):
        doc = lire_document(f"D3_{i}", f"Amina a livré {i} kg à Thiès en 2026.")
        ext = extraire_depuis_phrase(doc["phrases"][0])
        check(f"D03.{i:02d}", "Amina" in ext["entites"] and "2026" in ext["dates"], f"d03 {i}")

    # D04 — Provenance & statut de validation (10)
    for i in range(1, 6):
        k = creer_connaissance(f"D{i}", 0, 0, f"Fait {i}.", "FAIT_EXPLICITE", "budget", 10 + i)
        check(f"D04.{i:02d}", k["statut_validation"] == "FAIT_VALIDE" and len(k["id"]) == 12, f"d04 ok {i}")
    for i in range(6, 11):
        k = creer_connaissance(f"D{i}", 0, 0, f"Opinion {i}.", "OPINION", "budget", 10 + i)
        check(f"D04.{i:02d}", k["statut_validation"] == "NON_PROMU", f"d04 np {i}")

    # D05 — Normalisation sans altération (10)
    for i in range(1, 11):
        check(f"D05.{i:02d}", normaliser_unite("euros") == "EUR" and normaliser_unite("litres") == "L", f"d05 {i}")

    # D06 — Contradictions réelles entre documents (10)
    for i in range(1, 11):
        k1 = creer_connaissance("D1", 0, 0, "Budget 100.", "FAIT_EXPLICITE", "budget", 100)
        k2 = creer_connaissance("D2", 0, 0, "Budget 200.", "FAIT_EXPLICITE", "budget", 200 + i)
        ctrs = detecter_contradictions([k1, k2])
        check(f"D06.{i:02d}", len(ctrs) == 1 and ctrs[0]["type"] == "CONTRADICTION_REELLE", f"d06 {i}")

    # D07 — Distinction contradiction réelle vs différence temporelle (10)
    for i in range(1, 11):
        k1 = creer_connaissance("D1", 0, 0, "Budget 2024.", "FAIT_EXPLICITE", "budget", 100, "2024")
        k2 = creer_connaissance("D2", 0, 0, "Budget 2025.", "FAIT_EXPLICITE", "budget", 120 + i, "2025")
        ctrs = detecter_contradictions([k1, k2])
        check(f"D07.{i:02d}", len(ctrs) == 1 and ctrs[0]["type"] == "DIFFERENCE_TEMPORELLE", f"d07 {i}")

    # D08 — Consolidation de documents complémentaires (10)
    for i in range(1, 11):
        k1 = creer_connaissance("D1", 0, 0, "A.", "FAIT_EXPLICITE", "budget", 100)
        k2 = creer_connaissance("D2", 0, 0, "B.", "FAIT_EXPLICITE", "duree", 10 + i)
        cmp_ = comparer_documents([k1, k2])
        check(f"D08.{i:02d}", cmp_["complementaires"] == ["budget", "duree"] and not cmp_["divergences"], f"d08 {i}")

    # D09 — Documents incomplets (10)
    for i in range(1, 11):
        doc = lire_document(f"VIDE_{i}", "   ")
        check(f"D09.{i:02d}", doc["statut"] == "INCOMPLET_VIDE", f"d09 {i}")

    # D10 — Raisonnement multi-documents (10)
    for i in range(1, 11):
        k1 = creer_connaissance("D1", 0, 0, f"Cout A {i}.", "FAIT_EXPLICITE", "a", i)
        k2 = creer_connaissance("D2", 0, 0, f"Cout B {i}.", "FAIT_EXPLICITE", "b", 10)
        ded = deduire_somme_sources([k1, k2], "a", "b")
        check(f"D10.{i:02d}", ded["statut"] == "DEDUIT" and ded["resultat"] == i + 10, f"d10 {i}")

    # D11 — Réponses justifiées, abstention et lacunes (10)
    for i in range(1, 6):
        k1 = creer_connaissance("D1", 0, 0, "Budget.", "FAIT_EXPLICITE", "budget", 50 + i)
        rep = repondre_avec_preuves("budget", [k1], [])
        check(f"D11.{i:02d}", rep["statut"] == "REPONSE_JUSTIFIEE", f"d11 ok {i}")
    for i in range(6, 11):
        lac = detecter_lacunes(["budget", "delai"], [])
        check(f"D11.{i:02d}", not lac["complet"] and len(lac["questions"]) == 2, f"d11 lac {i}")

    # D12 — Révision / consolidation et audit indépendant (10)
    for i in range(1, 11):
        mem = MemoireDocumentaireV55()
        k1 = creer_connaissance("D1", 0, 0, "Fait.", "FAIT_EXPLICITE", "x", i)
        mem.consolider([k1])
        aud = auditer_connaissances(mem.connaissances)
        check(f"D12.{i:02d}", aud["audit_ok"] and len(aud["sceau"]) == 64, f"d12 {i}")

    duree_ms = round((time.perf_counter() - debut) * 1000, 2)
    ok = sum(1 for c in checks if c["resultat"] == "REUSSI")
    tot = len(checks)
    out = {"ok": ok, "total": tot, "duree_ms": duree_ms, "checks": checks}
    with open(os.path.join(DOSSIER, "RESULTATS_V55.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"BILAN MEC-LLM V55 : {ok}/{tot} ({duree_ms} ms)")
    return out


if __name__ == "__main__":
    r = executer()
    sys.exit(0 if r["ok"] == r["total"] else 1)
