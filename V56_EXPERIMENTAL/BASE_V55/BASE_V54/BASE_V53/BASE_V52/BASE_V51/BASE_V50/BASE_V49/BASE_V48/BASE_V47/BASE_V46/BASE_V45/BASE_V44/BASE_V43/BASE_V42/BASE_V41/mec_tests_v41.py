"""
mec_tests_v41.py — SUITE EXPERIMENTALE MEC-LLM V41 (100 tests)
===============================================================
"""
from __future__ import annotations

import json
import os
import sys
import time

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

from mec_comprehension_discours_v41 import analyser_discours  # noqa: E402
from mec_contradictions_documents_v41 import detecter_contradictions  # noqa: E402
from mec_coreference_documents_v41 import resoudre_anaphore  # noqa: E402
from mec_lecteur_textes_v41 import lire_document  # noqa: E402
from mec_memoire_documentaire_v41 import MemoireDocumentaireV41  # noqa: E402
from mec_raisonnement_documents_v41 import repondre_multi_passages  # noqa: E402


def executer() -> dict:
    debut = time.perf_counter()
    checks: list[dict] = []

    def check(code: str, ok: bool, detail: str) -> None:
        checks.append({"code": code, "resultat": "REUSSI" if ok else "ECHEC", "detail": detail})

    texte_multi = (
        "Le projet a commencé en mars.\n\n"
        "Les travaux ont duré quatre mois.\n\n"
        "La réception a eu lieu après la fin des travaux."
    )
    doc = lire_document("D1", texte_multi, titre="Projet")
    check("DOC.01", len(doc.phrases) == 3, "3 phrases / 3 paragraphes")
    check("DOC.02", doc.phrases[0].localisation == "D1:P1:S1", "loc P1S1")
    check("DOC.03", doc.phrases[2].localisation == "D1:P3:S1", "loc P3S1")
    check("DOC.04", doc.localiser("travaux") == ["D1:P2:S1", "D1:P3:S1"], "localisation travaux")
    for i in range(5, 11):
        d = lire_document(f"DX{i}", f"Le robot analyse le signal{i}.")
        check(f"DOC.{i:02d}", len(d.phrases) == 1 and d.phrases[0].analyse["statut"] == "COMPOSE", f"doc {i}")

    # Discours (15)
    d_panne = lire_document("D2", "Le moteur était en panne. L'équipe a donc interrompu la production.")
    rels = analyser_discours(d_panne)
    check("DIS.01", len(rels) == 1 and rels[0]["relation"] == "CONSEQUENCE", "consequence explicite")
    d_jux = lire_document("D3", "Le ciel est bleu. Le serveur démarre.")
    check("DIS.02", analyser_discours(d_jux) == [], "pas de causalite inventee")
    for i in range(3, 16):
        di = lire_document(f"DI{i}", f"Phrase une. Cependant le module{i} répond.")
        check(f"DIS.{i:02d}", analyser_discours(di)[0]["relation"] == "OPPOSITION", f"opp {i}")

    # Coreference documents (15)
    check("COR.01", resoudre_anaphore("cette dernière", ["Fatou", "Awa"])["referent"] == "Awa", "cette derniere -> Awa")
    check("COR.02", resoudre_anaphore("la première", ["Fatou", "Awa"])["referent"] == "Fatou", "premiere -> Fatou")
    check("COR.03", resoudre_anaphore("elle", ["Fatou", "Awa"])["statut"] == "AMBIGU", "ambigu")
    for i in range(4, 16):
        check(f"COR.{i:02d}", resoudre_anaphore("ce dernier", ["Paul", f"Marc{i}"])["referent"] == f"Marc{i}", f"cor {i}")

    # Memoire & multi-passages (30)
    mem = MemoireDocumentaireV41()
    mem.ajouter_document(doc)
    mem.ajouter_document(d_panne)
    for i in range(1, 16):
        r = repondre_multi_passages(mem, ["mars", "réception"])
        check(f"MEM.{i:02d}", r["statut"] == "TROUVE" and r["nb_passages"] == 2, f"multi {i}")
    for i in range(1, 16):
        r = repondre_multi_passages(mem, [f"inexistant_{i}"])
        check(f"ABS.{i:02d}", r["statut"] == "INCONNU", f"absent {i}")

    # Contradictions inter-documents (30)
    for i in range(1, 16):
        cs = detecter_contradictions([
            {"cle": f"reunion_{i}", "valeur": "lundi", "source": "DocA"},
            {"cle": f"reunion_{i}", "valeur": "mardi", "source": "DocB"},
        ])
        check(f"CTR.{i:02d}", len(cs) == 1 and cs[0]["doc_a"] == "DocA" and cs[0]["doc_b"] == "DocB", f"ctr {i}")
    for i in range(16, 31):
        cs = detecter_contradictions([
            {"cle": f"reunion_{i}", "valeur": "lundi", "source": "DocA"},
            {"cle": f"reunion_{i}", "valeur": "lundi", "source": "DocB"},
        ])
        check(f"CTR.{i:02d}", len(cs) == 0, f"coh {i}")

    duree_ms = round((time.perf_counter() - debut) * 1000, 2)
    ok = sum(1 for c in checks if c["resultat"] == "REUSSI")
    tot = len(checks)
    out = {"ok": ok, "total": tot, "duree_ms": duree_ms, "checks": checks}
    with open(os.path.join(DOSSIER, "RESULTATS_V41.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"BILAN MEC-LLM V41 : {ok}/{tot} ({duree_ms} ms)")
    return out


if __name__ == "__main__":
    r = executer()
    sys.exit(0 if r["ok"] == r["total"] else 1)
