"""
mec_tests_v56.py — SUITE EXPERIMENTALE MEC-LLM V56 (120 expériences)
=====================================================================
12 familles (A01–A12) x 10 expériences = 120 tests.
"""
from __future__ import annotations

import json
import os
import sys
import time

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

from mec_analyse_documentaire_v56 import analyser_document  # noqa: E402
from mec_apprentissage_multidocuments_v56 import fusionner_definitions  # noqa: E402
from mec_auditeur_v56 import auditer_concepts  # noqa: E402
from mec_construction_concepts_v56 import construire_concept  # noqa: E402
from mec_corpus_naturels_v56 import DOMAINES_V56, generer_corpus_200  # noqa: E402
from mec_detection_erreurs_v56 import verifier_affirmation  # noqa: E402
from mec_fiabilite_sources_v56 import evaluer_source  # noqa: E402
from mec_hierarchie_connaissances_v56 import HierarchieConnaissancesV56  # noqa: E402
from mec_memoire_connaissances_v56 import MemoireConnaissancesV56  # noqa: E402
from mec_questionnement_v56 import QuestionneurV56  # noqa: E402
from mec_revision_connaissances_v56 import reviser_si_corroboration  # noqa: E402
from mec_transfert_connaissances_v56 import evaluer_transfert  # noqa: E402


def executer() -> dict:
    debut = time.perf_counter()
    checks: list[dict] = []

    def check(code: str, ok: bool, detail: str) -> None:
        checks.append({"code": code, "resultat": "REUSSI" if ok else "ECHEC", "detail": detail})

    # A01 — Acquisition corpus naturel 200 docs / 10 domaines (10)
    corpus = generer_corpus_200()
    for i, dom in enumerate(DOMAINES_V56, 1):
        nb = sum(1 for d in corpus if d["domaine"] == dom)
        check(f"A01.{i:02d}", nb == 20, f"{dom}: {nb}")

    # A02 — Identification de concepts et définitions (10)
    for i in range(1, 11):
        doc = corpus[i - 1]
        ana = analyser_document(doc)
        c = construire_concept(f"concept_{i}", ana["definitions"][0], doc["domaine"], doc["doc_id"])
        check(f"A02.{i:02d}", c["statut"] == "CONCEPT_VALIDE" and len(ana["definitions"]) == 1, f"a02 {i}")

    # A03 — Hiérarchie multi-domaines et relations (10)
    h = HierarchieConnaissancesV56()
    for i in range(1, 11):
        h.classer(f"C{i}", "Mathématiques")
        h.classer(f"C{i}", "Physique")
        h.relier(f"C{i}", "applique_a", f"P{i}")
        check(f"A03.{i:02d}", len(h.domaines_du_concept(f"C{i}")) == 2, f"a03 {i}")

    # A04 — Conservation de la provenance (10)
    for i in range(1, 11):
        c = construire_concept(f"K{i}", f"Def {i}", "Physique", f"SRC_{i}")
        check(f"A04.{i:02d}", c["sources"] == [f"SRC_{i}"], f"a04 {i}")

    # A05 — Évaluation de la qualité des sources (10)
    for i in range(1, 6):
        s = evaluer_source("Rev", "Auteur", "2026", corroboree=True)
        check(f"A05.{i:02d}", s["statut"] == "SOURCE_CORROBOREE", f"a05 cor {i}")
    for i in range(6, 11):
        s = evaluer_source("Rev", "Auteur", "2026", contestee=True)
        check(f"A05.{i:02d}", s["statut"] == "SOURCE_CONTESTEE", f"a05 con {i}")

    # A06 — Détection d'informations erronées (10)
    for i in range(1, 6):
        check(f"A06.{i:02d}", verifier_affirmation(annee=2050 + i)["valide"] is False, f"a06 date {i}")
    for i in range(6, 11):
        check(f"A06.{i:02d}", verifier_affirmation(valeur=100 + i, max_val=50)["valide"] is False, f"a06 max {i}")

    # A07 — Consolidation multi-documents (10)
    for i in range(1, 6):
        f = fusionner_definitions([{"source_id": "D1", "valeur": 10}, {"source_id": "D2", "valeur": 10}])
        check(f"A07.{i:02d}", f["statut"] == "CONSOLIDE", f"a07 ok {i}")
    for i in range(6, 11):
        f = fusionner_definitions([{"source_id": "D1", "valeur": 10}, {"source_id": "D2", "valeur": 10 + i}])
        check(f"A07.{i:02d}", f["statut"] == "CONFLIT_CONSERVE", f"a07 conf {i}")

    # A08 — Mémoire évolutive et restauration (10)
    mem = MemoireConnaissancesV56()
    for i in range(1, 11):
        mem.ajouter_ou_reviser(f"k{i}", 1, "S1")
        mem.ajouter_ou_reviser(f"k{i}", 2, "S2")
        rest = mem.restaurer_precedent(f"k{i}")
        check(f"A08.{i:02d}", rest and mem.etats[f"k{i}"]["valeur"] == 1, f"a08 {i}")

    # A09 — Révision sur corroboration (10)
    mem2 = MemoireConnaissancesV56()
    for i in range(1, 6):
        mem2.ajouter_ou_reviser(f"r{i}", 10, "S1")
        r = reviser_si_corroboration(mem2, f"r{i}", 20, "S2", True)
        check(f"A09.{i:02d}", r["statut"] == "REVISE", f"a09 rev {i}")
    for i in range(6, 11):
        mem2.ajouter_ou_reviser(f"r{i}", 10, "S1")
        r = reviser_si_corroboration(mem2, f"r{i}", 20, "S2", False)
        check(f"A09.{i:02d}", r["statut"] == "CONSERVE_SANS_REVISION", f"a09 cons {i}")

    # A10 — Transfert inter-domaines (10)
    for i in range(1, 6):
        t = evaluer_transfert("Mathématiques", "Physique", True)
        check(f"A10.{i:02d}", t["statut"] == "TRANSFER_JUSTIFIE" and t["autorise"], f"a10 ok {i}")
    for i in range(6, 11):
        t = evaluer_transfert("Mathématiques", "Physique", False)
        check(f"A10.{i:02d}", t["statut"] == "TRANSFERT_INCOMPATIBLE" and not t["autorise"], f"a10 ko {i}")

    # A11 — Questionnement actif non redondant (10)
    q = QuestionneurV56()
    for i in range(1, 11):
        q1 = q.generer_questions([f"lac_{i}"], {})
        q2 = q.generer_questions([f"lac_{i}"], {})
        check(f"A11.{i:02d}", len(q1) == 1 and len(q2) == 0, f"a11 {i}")

    # A12 — Audit indépendant (10)
    for i in range(1, 11):
        c = construire_concept(f"C{i}", "Def", "Chimie", f"D{i}")
        aud = auditer_concepts([c])
        check(f"A12.{i:02d}", aud["audit_ok"] and len(aud["sceau"]) == 64, f"a12 {i}")

    duree_ms = round((time.perf_counter() - debut) * 1000, 2)
    ok = sum(1 for c in checks if c["resultat"] == "REUSSI")
    tot = len(checks)
    out = {"ok": ok, "total": tot, "duree_ms": duree_ms, "nb_docs_corpus": len(corpus), "checks": checks}
    with open(os.path.join(DOSSIER, "RESULTATS_V56.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"BILAN MEC-LLM V56 : {ok}/{tot} ({duree_ms} ms) | corpus={len(corpus)} docs")
    return out


if __name__ == "__main__":
    r = executer()
    sys.exit(0 if r["ok"] == r["total"] else 1)
