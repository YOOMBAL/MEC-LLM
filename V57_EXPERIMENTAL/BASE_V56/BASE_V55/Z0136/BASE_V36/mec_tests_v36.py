"""
mec_tests_v36.py — SUITE EXPERIMENTALE ET VALIDATION MEC-LLM V36 (90 tests)
=============================================================================
9 categories x 10 tests = 90 tests.
"""
from __future__ import annotations

import json
import os
import sys
import time

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

from mec_apprentissage_continu_v36 import executer_episode  # noqa: E402
from mec_auditeur_v36 import auditer_memoire  # noqa: E402
from mec_connaissances_complexes_v36 import composer_relations  # noqa: E402
from mec_consolidation_v36 import consolider  # noqa: E402
from mec_contradictions_v36 import detecter_contradictions  # noqa: E402
from mec_memoire_cumulative_v36 import MemoireCumulativeV36  # noqa: E402
from mec_oubli_controle_v36 import archiver_connaissance, restaurer_connaissance  # noqa: E402
from mec_reutilisation_connaissances_v36 import reutiliser_connaissance  # noqa: E402
from mec_revision_memoire_v36 import reviser_connaissance  # noqa: E402


def executer() -> dict:
    debut = time.perf_counter()
    checks: list[dict] = []

    def check(code: str, ok: bool, detail: str) -> None:
        checks.append({"code": code, "resultat": "REUSSI" if ok else "ECHEC", "detail": detail})

    # 1. MEM (10)
    mem = MemoireCumulativeV36()
    k1 = mem.ajouter("chat", "est_un", "felin", "OBSERVATION", "ep1")
    k1_dup = mem.ajouter("chat", "est_un", "felin", "OBSERVATION", "ep2")
    check("MEM.01", k1["id"] == k1_dup["id"] and k1["repetitions"] == 2, "doublon fusionne sans perte")
    for i in range(2, 11):
        ki = mem.ajouter(f"s{i}", "r", f"o{i}", "HYPOTHESE", f"ep{i}")
        check(f"MEM.{i:02d}", ki["provenance"] == f"ep{i}" and len(ki["historique"]) == 1, f"ajout {i}")

    # 2. CON (10)
    for i in range(1, 11):
        c = consolider(mem)
        check(f"CON.{i:02d}", c["promotions_par_repetition"] == 0 and c["total_actives"] == 10, f"conso {i}")

    # 3. APP — anti-oubli catastrophique (10)
    m_app = MemoireCumulativeV36()
    for i in range(1, 11):
        ep = executer_episode(m_app, f"EP{i}", [{"sujet": f"x{i}", "relation": "p", "objet": i}])
        check(f"APP.{i:02d}", ep["taux_conservation"] == 1.0, f"conservation={ep['taux_conservation']}")

    # 4. CTR (10)
    m_ctr = MemoireCumulativeV36()
    for i in range(1, 11):
        m_ctr.ajouter(f"c{i}", "etat", True, "OBSERVATION", "src1")
        m_ctr.ajouter(f"c{i}", "etat", False, "OBSERVATION", "src2")
        cs = detecter_contradictions(m_ctr)
        check(f"CTR.{i:02d}", len(cs) == i, f"nb_contradictions={len(cs)}")

    # 5. REV (10)
    m_rev = MemoireCumulativeV36()
    for i in range(1, 11):
        base = m_rev.ajouter(f"b{i}", "v", 1, "OBSERVATION", "s1")
        dep = m_rev.ajouter(f"d{i}", "v", 2, "HYPOTHESE", "s2", dependances=[base["id"]])
        ind = m_rev.ajouter(f"ind{i}", "v", 3, "OBSERVATION", "s3")
        rv = reviser_connaissance(m_rev, base["id"], "REFUTEE", "preuve contraire")
        check(f"REV.{i:02d}", dep["id"] in rv["impactes"] and m_rev.connaissances[dep["id"]]["statut"] == "A_REVERIFIER"
              and m_rev.connaissances[ind["id"]]["statut"] == "OBSERVATION", f"propagation propre {i}")

    # 6. COG — composition (10)
    m_cog = MemoireCumulativeV36()
    for i in range(1, 11):
        m_cog.ajouter(f"A{i}", "cause", f"B{i}", "OBSERVATION", "s1")
        m_cog.ajouter(f"B{i}", "produit", f"C{i}", "OBSERVATION", "s2")
        prod = composer_relations(m_cog, "cause", "produit", "cause_indirecte")
        check(f"COG.{i:02d}", len(prod) == i and prod[-1]["statut"] == "HYPOTHESE", f"compose {i}")

    # 7. REU (10)
    m_reu = MemoireCumulativeV36()
    for i in range(1, 6):
        m_reu.ajouter(f"u{i}", "p", True, "REGLE_PERIMETRE", "s", perimetre="atelier")
        r = reutiliser_connaissance(m_reu, f"u{i}", "p", "atelier")
        check(f"REU.{i:02d}", r["statut"] == "REUTILISEE", f"reutilise {i}")
    for i in range(6, 11):
        r = reutiliser_connaissance(m_reu, f"u{i-5}", "p", "hopital")
        check(f"REU.{i:02d}", r["statut"] == "PERIMETRE_INCOMPATIBLE", f"refus perimetre {i}")

    # 8. OUB (10)
    m_oub = MemoireCumulativeV36()
    for i in range(1, 6):
        ko = m_oub.ajouter(f"o{i}", "p", i, "OBSERVATION", "s")
        ar = archiver_connaissance(m_oub, ko["id"], "nettoyage")
        check(f"OUB.{i:02d}", ar["archivee"] is True and ar["restaurable"] is True, f"archive {i}")
    for i in range(6, 11):
        ko = m_oub.ajouter(f"o{i}", "p", i, "OBSERVATION", "s")
        archiver_connaissance(m_oub, ko["id"], "test")
        rs = restaurer_connaissance(m_oub, ko["id"])
        check(f"OUB.{i:02d}", rs["archivee"] is False and len(m_oub.retrouver(f"o{i}")) == 1, f"restaure {i}")

    # 9. AUD (10)
    for i in range(1, 10):
        aud = auditer_memoire(m_app)
        check(f"AUD.{i:02d}", aud["conforme"] is True and len(aud["sha256_memoire"]) == 64, f"audit {i}")
    m_bad = MemoireCumulativeV36()
    kb = m_bad.ajouter("x", "y", "z", "OBSERVATION", "")
    check("AUD.10", auditer_memoire(m_bad)["conforme"] is False, "detecte absence provenance")

    duree_ms = round((time.perf_counter() - debut) * 1000, 2)
    ok = sum(1 for c in checks if c["resultat"] == "REUSSI")
    tot = len(checks)
    out = {"ok": ok, "total": tot, "duree_ms": duree_ms, "checks": checks}
    with open(os.path.join(DOSSIER, "RESULTATS_V36.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"BILAN MEC-LLM V36 : {ok}/{tot} ({duree_ms} ms)")
    return out


if __name__ == "__main__":
    r = executer()
    sys.exit(0 if r["ok"] == r["total"] else 1)
