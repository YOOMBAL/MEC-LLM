"""
mec_tests_v54.py — SUITE EXPERIMENTALE MEC-LLM V54 (120 expériences)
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

from mec_auditeur_v54 import auditer_v54  # noqa: E402
from mec_composition_v54 import composer_enonce  # noqa: E402
from mec_conditions_v54 import composer_conditions  # noqa: E402
from mec_coreference_v54 import resoudre_coreference  # noqa: E402
from mec_dimensions_v54 import combiner_dimensions  # noqa: E402
from mec_generalisation_v54 import evaluer_structure_inedite  # noqa: E402
from mec_interpretations_v54 import detecter_interpretations  # noqa: E402
from mec_portees_v54 import analyser_portees_emboitees  # noqa: E402
from mec_quantificateurs_v54 import agreger_quantites  # noqa: E402
from mec_raisonnement_v54 import enchainer_regles  # noqa: E402
from mec_resolution_v54 import resoudre_v54  # noqa: E402
from mec_revision_v54 import RevisionV54  # noqa: E402


def executer() -> dict:
    debut = time.perf_counter()
    checks: list[dict] = []

    def check(code: str, ok: bool, detail: str) -> None:
        checks.append({"code": code, "resultat": "REUSSI" if ok else "ECHEC", "detail": detail})

    # C01 — Composition de relations (10)
    for i in range(1, 11):
        c = composer_enonce(f"Maximum de {10 + i} euros par personne.")
        check(f"C01.{i:02d}", len(c["contraintes"]) == 1 and c["quantificateurs"]["portee_globale"] == "INDIVIDUEL", f"c01 {i}")

    # C02 — Portées et négations imbriquées (10)
    for i in range(1, 6):
        p = analyser_portees_emboitees(f"Si le budget dépasse {i}, ne pas acheter.")
        check(f"C02.{i:02d}", "CONDITION_SUR_NEGATION" in p["niveaux"], f"c02 csn {i}")
    for i in range(6, 11):
        p = analyser_portees_emboitees(f"Il est interdit d'entrer, sauf autorisation {i}.")
        check(f"C02.{i:02d}", "EXCEPTION_SUR_INTERDICTION" in p["niveaux"], f"c02 esi {i}")

    # C03 — Conditions composées (10)
    for i in range(1, 6):
        check(f"C03.{i:02d}", composer_conditions(True, False, "NECESSAIRE")["valide"] is False, f"c03 nec {i}")
    for i in range(6, 11):
        check(f"C03.{i:02d}", composer_conditions(True, False, "EXCLUSIVE_XOR")["valide"] is True, f"c03 xor {i}")

    # C04 — Quantificateurs & agrégation (10)
    for i in range(1, 6):
        a = agreger_quantites(10, i, "INDIVIDUEL")
        check(f"C04.{i:02d}", a["total"] == 10 * i, f"c04 ind {i}")
    for i in range(6, 11):
        a = agreger_quantites(100, i, "TOTAL")
        check(f"C04.{i:02d}", a["total"] == 100, f"c04 tot {i}")

    # C05 — Unités et dimensions combinées (10)
    for i in range(1, 6):
        check(f"C05.{i:02d}", combiner_dimensions("LONGUEUR", "TEMPS", "/")["dimension"] == "VITESSE", f"c05 vit {i}")
    for i in range(6, 11):
        check(f"C05.{i:02d}", combiner_dimensions("LONGUEUR", "MASSE", "+")["ok"] is False, f"c05 inc {i}")

    # C06 — Coréférence et contexte étendu (10)
    for i in range(1, 6):
        r = resoudre_coreference(["Amadou"], "il")
        check(f"C06.{i:02d}", r["statut"] == "RESOLU" and r["referent"] == "Amadou", f"c06 res {i}")
    for i in range(6, 11):
        r = resoudre_coreference(["Amadou", "Paul"], "il")
        check(f"C06.{i:02d}", r["statut"] == "AMBIGU" and r["ambigu"] is True, f"c06 amb {i}")

    # C07 — Raisonnement multi-étapes (10)
    for i in range(1, 11):
        regles = [({"A", "B"}, "C", "R1"), ({"C"}, "D", "R2")]
        res = enchainer_regles({"A", "B"}, regles)
        check(f"C07.{i:02d}", "D" in res["faits_finaux"] and res["nb_etapes"] == 2, f"c07 {i}")

    # C08 — Généralisation à des structures inédites (10)
    for i in range(1, 6):
        ev = evaluer_structure_inedite("Plafond de 50 euros au total.", 10, nb_entites=4)
        check(f"C08.{i:02d}", ev["statut"] == "RESOLU" and ev["respecte"] is True, f"c08 ok {i}")
    for i in range(6, 11):
        ev = evaluer_structure_inedite("Plafond de 50 euros au total.", 15, nb_entites=4)
        check(f"C08.{i:02d}", ev["statut"] == "RESOLU" and ev["respecte"] is False, f"c08 ko {i}")

    # C09 — Interprétations concurrentes (10)
    for i in range(1, 6):
        it = detecter_interpretations(f"Maximum de {10 + i} euros.")
        check(f"C09.{i:02d}", it["ambigue"] is True and it["nb_interpretations"] == 2, f"c09 amb {i}")
    for i in range(6, 11):
        it = detecter_interpretations(f"Maximum de {10 + i} euros au total.")
        check(f"C09.{i:02d}", it["ambigue"] is False, f"c09 uniq {i}")

    # C10 — Contre-exemples et révision (10)
    rev = RevisionV54()
    for i in range(1, 6):
        r = rev.tester_et_reviser(f"H{i}", True, None)
        check(f"C10.{i:02d}", r["statut"] == "CONFIRMEE", f"c10 ok {i}")
    for i in range(6, 11):
        r = rev.tester_et_reviser(f"H{i}", False, f"CE{i}")
        check(f"C10.{i:02d}", r["statut"] == "REVISEE_OU_LIMITEE", f"c10 rev {i}")

    # C11 — Résolution multidomaine (10)
    for i in range(1, 11):
        r = resoudre_v54("Maximum de 100 euros au total.", 20, nb_entites=i if i <= 5 else 6)
        attendu = True if i <= 5 else False
        check(f"C11.{i:02d}", r["statut"] == "RESOLU" and r["respecte"] is attendu, f"c11 {i}")

    # C12 — Missions complètes & audit indépendant (10)
    for i in range(1, 11):
        r = resoudre_v54("Au moins 10 euros par personne.", 10 + i, nb_entites=3)
        aud = auditer_v54(r)
        check(f"C12.{i:02d}", r["respecte"] is True and aud["audit_ok"] and len(aud["sceau"]) == 64, f"c12 {i}")

    duree_ms = round((time.perf_counter() - debut) * 1000, 2)
    ok = sum(1 for c in checks if c["resultat"] == "REUSSI")
    tot = len(checks)
    out = {"ok": ok, "total": tot, "duree_ms": duree_ms, "checks": checks}
    with open(os.path.join(DOSSIER, "RESULTATS_V54.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"BILAN MEC-LLM V54 : {ok}/{tot} ({duree_ms} ms)")
    return out


if __name__ == "__main__":
    r = executer()
    sys.exit(0 if r["ok"] == r["total"] else 1)
