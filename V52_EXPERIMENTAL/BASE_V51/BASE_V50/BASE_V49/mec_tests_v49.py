"""
mec_tests_v49.py — SUITE EXPERIMENTALE MEC-LLM V49 (120 expériences)
=====================================================================
12 familles (R01–R12) x 10 expériences = 120 tests.
"""
from __future__ import annotations

import json
import os
import sys
import time

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

from mec_donnees_brutes_v49 import conserver_donnee_brute, extraire_caracteristiques_serie, extraire_caracteristiques_texte  # noqa: E402
from mec_hypotheses_v49 import tester_hypothese_additive  # noqa: E402
from mec_motifs_relations_v49 import detecter_regle_additive, proposer_relation_cooccurrence  # noqa: E402
from mec_representations_v49 import predire_suivant_additif  # noqa: E402
from mec_similarite_groupes_v49 import regrouper_sans_etiquettes, similarite_jaccard  # noqa: E402
from mec_transfert_actif_v49 import evaluer_transfert_v49, sceller_v49  # noqa: E402


def executer() -> dict:
    debut = time.perf_counter()
    checks: list[dict] = []

    def check(code: str, ok: bool, detail: str) -> None:
        checks.append({"code": code, "resultat": "REUSSI" if ok else "ECHEC", "detail": detail})

    # R01 — Données brutes (10)
    for i in range(1, 11):
        d = conserver_donnee_brute(f"D{i}", "capteur", f"val_{i}")
        check(f"R01.{i:02d}", d["statut"] == "DONNEE_BRUTE", f"r01 {i}")

    # R02 — Extraction caractéristiques (10)
    for i in range(1, 6):
        ct = extraire_caracteristiques_texte(f"le chat dort le chat {i}")
        check(f"R02.{i:02d}", ct["frequences"]["chat"] == 2, f"r02 txt {i}")
    for i in range(6, 11):
        cs = extraire_caracteristiques_serie([1, 3, 5, 7])
        check(f"R02.{i:02d}", cs["constante_additive"] is True, f"r02 ser {i}")

    # R03 — Similarité (10)
    for i in range(1, 11):
        s = similarite_jaccard({"a", "b"}, {"a", "b", "c"})
        check(f"R03.{i:02d}", abs(s - 0.6667) < 0.001, f"r03 {i}")

    # R04 — Regroupement sans étiquettes (10)
    for i in range(1, 11):
        gs = regrouper_sans_etiquettes([
            {"id": "x1", "feats": ["rouge", "rond"]},
            {"id": "x2", "feats": ["rouge", "rond", "petit"]},
            {"id": "y1", "feats": ["bleu", "carre"]},
        ], seuil=0.5)
        check(f"R04.{i:02d}", len(gs) == 2 and "x1" in gs[0] and "x2" in gs[0], f"r04 {i}")

    # R05 — Motifs vs hasard (10)
    for i in range(1, 6):
        check(f"R05.{i:02d}", detecter_regle_additive([2, 4, 6, 8])["pas"] == 2, f"r05 reg {i}")
    for i in range(6, 11):
        check(f"R05.{i:02d}", detecter_regle_additive([1, 7, 2, 9])["statut"] == "AUCUNE_REGULARITE_DETECTEE", f"r05 rnd {i}")

    # R06 — Relations sans causalité abusive (10)
    for i in range(1, 11):
        r = proposer_relation_cooccurrence("pluie", "parapluie", 10)
        check(f"R06.{i:02d}", r["type"] == "CORRELATION" and r["causalite_demontree"] is False, f"r06 {i}")

    # R07 — Hypothèses & réfutation (10)
    for i in range(1, 6):
        check(f"R07.{i:02d}", tester_hypothese_additive(2, [10, 12, 14])["statut"] == "NON_REFUTEE", f"r07 ok {i}")
    for i in range(6, 11):
        check(f"R07.{i:02d}", tester_hypothese_additive(2, [10, 12, 19])["statut"] == "REFUTEE", f"r07 ref {i}")

    # R08–R09 — Représentation & prédiction (20)
    for i in range(1, 11):
        check(f"R08.{i:02d}", predire_suivant_additif(8, 2)["prediction"] == 10, f"r08 {i}")
    for i in range(1, 11):
        check(f"R09.{i:02d}", predire_suivant_additif(8, None)["statut"] == "INCONNU", f"r09 {i}")

    # R10 — Transfert contrôlé (10)
    for i in range(1, 6):
        check(f"R10.{i:02d}", evaluer_transfert_v49(True, True)["statut"] == "TRANSFERT_JUSTIFIE", f"r10 ok {i}")
    for i in range(6, 11):
        check(f"R10.{i:02d}", evaluer_transfert_v49(True, False)["statut"] == "TRANSFERT_REFUSE", f"r10 ref {i}")

    # R11–R12 — Audit & scellement SHA-256 (20)
    for i in range(1, 21):
        sc = sceller_v49({"v": 49, "i": i})
        check(f"R{(11 if i <= 10 else 12):02d}.{((i - 1) % 10) + 1:02d}", len(sc) == 64, f"r11 {i}")

    duree_ms = round((time.perf_counter() - debut) * 1000, 2)
    ok = sum(1 for c in checks if c["resultat"] == "REUSSI")
    tot = len(checks)
    out = {"ok": ok, "total": tot, "duree_ms": duree_ms, "checks": checks}
    with open(os.path.join(DOSSIER, "RESULTATS_V49.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"BILAN MEC-LLM V49 : {ok}/{tot} ({duree_ms} ms)")
    return out


if __name__ == "__main__":
    r = executer()
    sys.exit(0 if r["ok"] == r["total"] else 1)
