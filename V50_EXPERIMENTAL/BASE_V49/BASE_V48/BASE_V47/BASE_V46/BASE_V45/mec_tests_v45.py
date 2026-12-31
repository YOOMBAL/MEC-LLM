"""
mec_tests_v45.py — SUITE EXPERIMENTALE MEC-LLM V45 (120 expériences)
=====================================================================
12 familles (C01–C12) x 10 expériences = 120 tests.
"""
from __future__ import annotations

import json
import os
import sys
import time

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

from mec_apprentissage_estimateur_v45 import ApprentissageEstimateurV45  # noqa: E402
from mec_apprentissage_modeles_v45 import apprendre_depuis_corpus  # noqa: E402
from mec_comparaison_modeles_v45 import comparer_approches  # noqa: E402
from mec_decouverte_structures_v45 import decouvrir_structure  # noqa: E402
from mec_estimateur_contextuel_v45 import estimer_contexte  # noqa: E402
from mec_evaluation_aveugle_v45 import sceller_v45, statut_externe_v45  # noqa: E402
from mec_modelisation_abstraite_v45 import RegistreModelesV45  # noqa: E402
from mec_orchestrateur_v45 import executer_pipeline_v45  # noqa: E402
from mec_test_refutation_modeles_v45 import tester_refutation  # noqa: E402
from mec_transfert_abstrait_v45 import evaluer_transfert_abstrait  # noqa: E402


def executer() -> dict:
    debut = time.perf_counter()
    checks: list[dict] = []

    def check(code: str, ok: bool, detail: str) -> None:
        checks.append({"code": code, "resultat": "REUSSI" if ok else "ECHEC", "detail": detail})

    # C01 — Estimateur contextuel multivariable (10)
    for i in range(1, 6):
        e = estimer_contexte({"incertitude": 0.8, "qualite_source": 0.9, "nb_preuves": 3, "complexite": 0.2})
        check(f"C01.{i:02d}", e["statut"] == "ESTIME" and e["fiable"] is True, f"c01 est {i}")
    for i in range(6, 11):
        e = estimer_contexte({"hors_distribution": True})
        check(f"C01.{i:02d}", e["statut"] == "HORS_DISTRIBUTION" and e["fiable"] is False, f"c01 ood {i}")

    # C02 — Apprentissage à partir de résultats réels (10)
    ap = ApprentissageEstimateurV45()
    for i in range(1, 11):
        sc = ap.predire_et_sceller(0.8)
        ap.mettre_a_jour(0.8, 0.3)
        check(f"C02.{i:02d}", len(sc["sha256"]) == 64 and len(ap.journal) == i, f"c02 {i}")

    # C03 — Découverte de structures communes (10)
    sits = [
        {"domaine": "physique", "roles": ["etat_initial", "evolution", "entree", "etat_final"]},
        {"domaine": "electricite", "roles": ["etat_initial", "evolution", "entree", "etat_final"]},
        {"domaine": "biologie", "roles": ["etat_initial", "evolution", "etat_final"]},
    ]
    for i in range(1, 6):
        st = decouvrir_structure(sits)
        check(f"C03.{i:02d}", st["statut"] == "STRUCTURE_CANDIDATE" and "etat_initial" in st["roles_communs"], f"c03 pos {i}")
    for i in range(6, 11):
        st = decouvrir_structure([{"roles": ["a"]}, {"roles": ["b"]}])
        check(f"C03.{i:02d}", st["statut"] == "AUCUNE_STRUCTURE_COMMUNE", f"c03 neg {i}")

    # C04 — Modèles abstraits & historique (10)
    rm = RegistreModelesV45()
    for i in range(1, 11):
        rm.enregistrer(f"M{i}", "EXPLICATIF", ["etat_initial", "evolution"], ["conditions_normales"])
        check(f"C04.{i:02d}", rm.modeles[f"M{i}"]["statut"] == "PROVISOIRE", f"c04 {i}")

    # C05 — Transfert abstrait (10)
    check("C05.01", evaluer_transfert_abstrait({"a", "b"}, {"a", "b", "c"})["statut"] == "TRANSFERT_JUSTIFIE", "justifie")
    check("C05.02", evaluer_transfert_abstrait({"a", "b", "c"}, {"a", "b"})["statut"] == "TRANSFERT_CONDITIONNEL", "conditionnel")
    check("C05.03", evaluer_transfert_abstrait({"a", "b", "c"}, {"a"})["statut"] == "TRANSFERT_INSUFFISANT", "insuffisant")
    check("C05.04", evaluer_transfert_abstrait({"a", "b"}, {"a", "b"}, ["ce1"])["statut"] == "TRANSFERT_REFUSE", "refuse ce")
    for i in range(5, 11):
        check(f"C05.{i:02d}", evaluer_transfert_abstrait({"a"}, {"x"})["statut"] == "TRANSFERT_REFUSE", f"ref {i}")

    # C06 — Apprentissage depuis corpus (10)
    for i in range(1, 11):
        res = apprendre_depuis_corpus([
            {"source": "d1", "roles": ["etat_initial", "evolution"]},
            {"source": "d2", "roles": ["etat_initial", "evolution"]},
        ])
        check(f"C06.{i:02d}", res["nb_documents"] == 2 and res["structure"]["statut"] == "STRUCTURE_CANDIDATE", f"c06 {i}")

    # C07 — Réfutation & contre-exemples (10)
    for i in range(1, 6):
        check(f"C07.{i:02d}", tester_refutation("ok", ["ok", "ok"])["statut"] == "ABSENCE_DE_CONTRADICTION", f"c07 ok {i}")
    for i in range(6, 11):
        check(f"C07.{i:02d}", tester_refutation("ok", ["ok", "non"])["statut"] == "REFUTE", f"c07 ref {i}")

    # C08 — Types de modèles (10)
    for i, t in enumerate(["DESCRIPTIF", "EXPLICATIF", "PREDICTIF", "HYPOTHETIQUE"] * 2 + ["DESCRIPTIF", "EXPLICATIF"], start=1):
        rm.enregistrer(f"T{i}", t, ["a"], [])
        check(f"C08.{i:02d}", rm.modeles[f"T{i}"]["type"] == t, f"c08 {i}")

    # C09 — Comparaison des stratégies (10)
    for i in range(1, 11):
        cmp = comparer_approches({"A_passif": 0.4, "B_actif": 0.6, "C_v44": 0.75, "D_v45": 0.85})
        check(f"C09.{i:02d}", cmp["meilleure"] == "D_v45", f"c09 {i}")

    # C10 — Évaluation à l'aveugle & statut externe (10)
    ext = statut_externe_v45()
    for i in range(1, 11):
        check(f"C10.{i:02d}", len(sceller_v45({"c": i})) == 64 and ext["evaluation_externe"] == "NON_REALISEE", f"c10 {i}")

    # C11 — Multidomaine (10)
    for i in range(1, 11):
        res = executer_pipeline_v45(
            {"incertitude": 0.7, "qualite_source": 0.8, "nb_preuves": 2, "complexite": 0.3},
            sits, {"etat_initial", "evolution", "etat_final"},
        )
        check(f"C11.{i:02d}", res["transfert"]["statut"] == "TRANSFERT_JUSTIFIE", f"c11 {i}")

    # C12 — Mission cognitive complète (10)
    for i in range(1, 11):
        res = executer_pipeline_v45(
            {"incertitude": 0.7, "qualite_source": 0.8, "nb_preuves": 2, "complexite": 0.3},
            sits, {"etat_initial", "evolution", "etat_final"}, contre_exemples=["exception"] if i % 2 == 0 else None,
        )
        attendu = "TRANSFERT_REFUSE" if i % 2 == 0 else "TRANSFERT_JUSTIFIE"
        check(f"C12.{i:02d}", res["transfert"]["statut"] == attendu, f"c12 {i}")

    duree_ms = round((time.perf_counter() - debut) * 1000, 2)
    ok = sum(1 for c in checks if c["resultat"] == "REUSSI")
    tot = len(checks)
    out = {"ok": ok, "total": tot, "duree_ms": duree_ms, "checks": checks}
    with open(os.path.join(DOSSIER, "RESULTATS_V45.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"BILAN MEC-LLM V45 : {ok}/{tot} ({duree_ms} ms)")
    return out


if __name__ == "__main__":
    r = executer()
    sys.exit(0 if r["ok"] == r["total"] else 1)
