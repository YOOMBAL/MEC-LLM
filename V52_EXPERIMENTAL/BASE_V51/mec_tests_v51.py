"""
mec_tests_v51.py — SUITE EXPERIMENTALE MEC-LLM V51 (120 expériences)
=====================================================================
12 familles (I01–I12) x 10 expériences = 120 tests.
"""
from __future__ import annotations

import json
import os
import sys
import time

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

from mec_auditeur_v51 import auditer_solution_contraintes, sceller_v51  # noqa: E402
from mec_concepts_v51 import ModeleConceptuelV51  # noqa: E402
from mec_explication_v51 import expliquer  # noqa: E402
from mec_incertitudes_v51 import evaluer_certitude  # noqa: E402
from mec_memoire_v51 import MemoireModelesV51  # noqa: E402
from mec_modeles_v51 import appliquer_induction_v50, appliquer_morphologie_v50, construire_modele_explicatif  # noqa: E402
from mec_resolution_v51 import resoudre_multi_contraintes  # noqa: E402
from mec_simulation_v51 import simuler_et_comparer  # noqa: E402


def executer() -> dict:
    debut = time.perf_counter()
    checks: list[dict] = []

    def check(code: str, ok: bool, detail: str) -> None:
        checks.append({"code": code, "resultat": "REUSSI" if ok else "ECHEC", "detail": detail})

    # I01–I02 — Concepts & relations (20)
    mc = ModeleConceptuelV51()
    for i in range(1, 11):
        mc.definir(f"c{i}", f"Concept {i}", {"p": i})
        mc.relier(f"c{i}", "depend_de", "energie", "doc")
        check(f"I01.{i:02d}", mc.concepts[f"c{i}"]["statut"] == "HYPOTHESE", f"i01 {i}")
        check(f"I02.{i:02d}", len(mc.relations) == i, f"i02 {i}")

    # I03 — Combinaison de règles V50 (10)
    for i in range(1, 11):
        lm = appliquer_induction_v50([i, i + 2, i + 4])
        pl = appliquer_morphologie_v50("cheval")
        check(f"I03.{i:02d}", lm["origine"] == "INDUITE_V50" and pl["pluriel"] == "chevaux", f"i03 {i}")

    # I04 — Modèles explicatifs & explication FR (10)
    for i in range(1, 11):
        me = construire_modele_explicatif(f"M{i}", ["f1", "f2"], "r1", "doc")
        txt = expliquer(f"Obj {i}", me["faits"], "OK", "perimetre limite")
        check(f"I04.{i:02d}", "Objectif :" in txt and "Limites :" in txt, f"i04 {i}")

    # I05–I06 — Mathématiques & causalité prudente (20)
    for i in range(1, 11):
        lm = appliquer_induction_v50([1, 4, 9, 16])
        check(f"I05.{i:02d}", lm["type"] == "QUADRATIQUE" and lm["prediction"] == 25, f"i05 {i}")
        check(f"I06.{i:02d}", construire_modele_explicatif(f"C{i}", ["f"], "r", "obs")["statut"] == "EXPLICATION_PROPOSEE", f"i06 {i}")

    # I07 — Résolution multi-contraintes (10)
    for i in range(1, 6):
        res = resoudre_multi_contraintes([{"cout": 5, "qualite": 0.9}, {"cout": 2, "qualite": 0.8}], 4, 0.7)
        check(f"I07.{i:02d}", res["statut"] == "RESOLU" and auditer_solution_contraintes(res["solution"], 4, 0.7), f"i07 ok {i}")
    for i in range(6, 11):
        res = resoudre_multi_contraintes([{"cout": 9, "qualite": 0.9}], 4, 0.7)
        check(f"I07.{i:02d}", res["statut"] == "AUCUNE_SOLUTION", f"i07 imp {i}")

    # I08–I09 — Simulation & prédiction (20)
    for i in range(1, 11):
        sc = simuler_et_comparer(10, 5, 15)
        check(f"I08.{i:02d}", sc["conforme"] is True, f"i08 {i}")
        sc_err = simuler_et_comparer(10, 5, 18)
        check(f"I09.{i:02d}", sc_err["conforme"] is False and sc_err["ecart"] == 3, f"i09 {i}")

    # I10 — Révision avec historique (10)
    mm = MemoireModelesV51()
    mm.enregistrer("k", 1, "s1")
    for i in range(1, 11):
        mm.enregistrer("k", i + 1, f"s{i+1}")
        check(f"I10.{i:02d}", len(mm.historique) == i, f"i10 {i}")

    # I11 — Incertitudes, contradictions & abstention (10)
    for i in range(1, 6):
        check(f"I11.{i:02d}", evaluer_certitude(["a", "b"], True)["statut"] == "CONTRADICTOIRE", f"i11 ctr {i}")
    for i in range(6, 11):
        check(f"I11.{i:02d}", evaluer_certitude(["a"], False)["statut"] == "ABSTENTION_INCOMPLET", f"i11 inc {i}")

    # I12 — Mission cognitive intégrée & scellement SHA-256 (10)
    for i in range(1, 11):
        res = resoudre_multi_contraintes([{"cout": 2, "qualite": 0.9}], 4, 0.7)
        sc = sceller_v51({"i": i, "res": res, "lm": appliquer_induction_v50([2, 4, 6])})
        check(f"I12.{i:02d}", res["statut"] == "RESOLU" and len(sc) == 64, f"i12 {i}")

    duree_ms = round((time.perf_counter() - debut) * 1000, 2)
    ok = sum(1 for c in checks if c["resultat"] == "REUSSI")
    tot = len(checks)
    out = {"ok": ok, "total": tot, "duree_ms": duree_ms, "checks": checks}
    with open(os.path.join(DOSSIER, "RESULTATS_V51.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"BILAN MEC-LLM V51 : {ok}/{tot} ({duree_ms} ms)")
    return out


if __name__ == "__main__":
    r = executer()
    sys.exit(0 if r["ok"] == r["total"] else 1)
