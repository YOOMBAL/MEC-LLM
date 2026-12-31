"""
mec_tests_v43.py — SUITE EXPERIMENTALE MEC-LLM V43 (100 tests)
===============================================================
10 familles (A01–A10) x 10 tests = 100 tests.
"""
from __future__ import annotations

import json
import os
import sys
import time

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

from mec_acquisition_active_v43 import acquerir_depuis_environnement  # noqa: E402
from mec_analyse_distributionnelle_v43 import similarite_contextes  # noqa: E402
from mec_apprentissage_actif_v43 import MemoireActiveV43  # noqa: E402
from mec_apprentissage_multidomaine_v43 import DOMAINES, MemoireMultidomaineV43  # noqa: E402
from mec_auto_evaluation_v43 import evaluer_connaissance  # noqa: E402
from mec_boucle_cognitive_active_v43 import executer_boucle_active  # noqa: E402
from mec_comparaison_apprentissage_v43 import comparer_actif_passif  # noqa: E402
from mec_detection_lacunes_v43 import detecter_lacunes  # noqa: E402
from mec_evaluation_aveugle_v43 import evaluer_predictions, sceller_predictions  # noqa: E402
from mec_questionnement_actif_v43 import generer_questions  # noqa: E402
from mec_valeur_information_v43 import selectionner_meilleure  # noqa: E402


def executer() -> dict:
    debut = time.perf_counter()
    checks: list[dict] = []

    def check(code: str, ok: bool, detail: str) -> None:
        checks.append({"code": code, "resultat": "REUSSI" if ok else "ECHEC", "detail": detail})

    # A01 — Auto-évaluation (10)
    base = {
        "k_ok": {"definition": "ok"},
        "k_inc": {},
        "k_hyp": {"statut": "HYPOTHESE"},
        "k_ctr": {"contradiction": True},
    }
    check("A01.01", evaluer_connaissance(base, "k_ok")["statut"] == "CONNU_ET_JUSTIFIE", "ok")
    check("A01.02", evaluer_connaissance(base, "k_inc")["statut"] == "CONNU_MAIS_INCOMPLET", "incomplet")
    check("A01.03", evaluer_connaissance(base, "k_hyp")["statut"] == "HYPOTHESE", "hypothese")
    check("A01.04", evaluer_connaissance(base, "k_ctr")["statut"] == "CONTRADICTOIRE", "contradictoire")
    for i in range(5, 11):
        r = evaluer_connaissance(base, f"absent_{i}")
        check(f"A01.{i:02d}", r["statut"] == "INCONNU" and r["est_faux"] is False, f"absent {i}")

    # A02 — Détection de lacunes (10)
    for i in range(1, 11):
        l = detecter_lacunes(["nature", "protection", "etat"], {"nature": "domestique"})
        check(f"A02.{i:02d}", l["manquantes"] == ["protection", "etat"] and not l["complet"], f"lac {i}")

    # A03 — Questionnement actif (10)
    for i in range(1, 11):
        qs = generer_questions(["protection", "etat"], deja_posees={"protection"})
        check(f"A03.{i:02d}", len(qs) == 1 and qs[0]["cible"] == "etat", f"q {i}")

    # A04 — Valeur de l'information (10)
    for i in range(1, 11):
        m = selectionner_meilleure([
            {"id": "q_faible", "gain": 0.2, "cout": 0.1},
            {"id": "q_forte", "gain": 0.9, "cout": 0.2},
        ])
        check(f"A04.{i:02d}", m is not None and m["id"] == "q_forte", f"val {i}")

    # A05 — Acquisition active (10)
    env = {f"p{i}": f"v{i}" for i in range(1, 11)}
    for i in range(1, 11):
        ac = acquerir_depuis_environnement(env, f"p{i}", f"Q{i}")
        check(f"A05.{i:02d}", ac["statut"] == "ACQUIS_PROVISOIRE" and ac["valeur"] == f"v{i}", f"acq {i}")

    # A06 — Révision & mémoire active (10)
    ma = MemoireActiveV43()
    ma.mettre_a_jour("x", 1, "s1")
    for i in range(1, 11):
        st = ma.mettre_a_jour("x", i + 1, f"s{i+1}")
        check(f"A06.{i:02d}", st == "REVISE" and len(ma.historique) == i, f"rev {i}")

    # A07 — Comparaison actif / passif (10)
    sources = [
        {"cle": "bruit1", "gain": 0.1, "cout": 0.2},
        {"cle": "bruit2", "gain": 0.1, "cout": 0.2},
        {"cle": "cle_utile1", "gain": 0.9, "cout": 0.1},
        {"cle": "cle_utile2", "gain": 0.8, "cout": 0.1},
    ]
    for i in range(1, 11):
        cmp = comparer_actif_passif(sources, {"cle_utile1", "cle_utile2"}, budget=2)
        check(f"A07.{i:02d}", cmp["score_actif"] > cmp["score_passif"], f"cmp {i}")

    # A08 — Apprentissage multidomaine (10)
    mm = MemoireMultidomaineV43()
    for i, d in enumerate(DOMAINES, start=1):
        mm.ajouter(d, "k", f"val_{d}")
        check(f"A08.{i:02d}", mm.lire(d, "k") == f"val_{d}", f"dom {d}")

    # A09 — Analyse distributionnelle (10)
    for i in range(1, 6):
        s = similarite_contextes({"roue", "route", "moteur"}, {"roue", "route", "frein"})
        check(f"A09.{i:02d}", s["statut"] == "PROXIMITÉ_SEMANTIQUE" and s["fusion_auto"] is False, f"sim {i}")
    for i in range(6, 11):
        s = similarite_contextes({"electrique", "batterie"}, {"thermique", "essence"})
        check(f"A09.{i:02d}", s["statut"] == "CONCEPTS_DISTINCTS", f"dist {i}")

    # A10 — Boucle cognitive active & évaluation scellée (10)
    for i in range(1, 11):
        mem_b = MemoireActiveV43()
        res = executer_boucle_active(["a", "b"], {"a": 1, "b": 2}, mem_b, budget=2)
        scel = sceller_predictions({"a": mem_b.faits["a"]["valeur"], "b": mem_b.faits["b"]["valeur"]})
        ev = evaluer_predictions({"a": 1, "b": 2}, {"a": 1, "b": 2})
        check(f"A10.{i:02d}", res["resolu"] is True and len(scel) == 64 and ev["exact"] == 2, f"a10 {i}")

    duree_ms = round((time.perf_counter() - debut) * 1000, 2)
    ok = sum(1 for c in checks if c["resultat"] == "REUSSI")
    tot = len(checks)
    out = {"ok": ok, "total": tot, "duree_ms": duree_ms, "checks": checks}
    with open(os.path.join(DOSSIER, "RESULTATS_V43.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"BILAN MEC-LLM V43 : {ok}/{tot} ({duree_ms} ms)")
    return out


if __name__ == "__main__":
    r = executer()
    sys.exit(0 if r["ok"] == r["total"] else 1)
