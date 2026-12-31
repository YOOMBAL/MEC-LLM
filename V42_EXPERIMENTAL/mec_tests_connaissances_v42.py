"""
mec_tests_connaissances_v42.py — SUITE EXPERIMENTALE MEC-LLM V42 (100 tests)
=============================================================================
10 familles (K01–K10) x 10 scénarios = 100 tests.
"""
from __future__ import annotations

import json
import os
import sys
import time

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

from mec_acquisition_connaissances_v42 import acquerir_connaissance  # noqa: E402
from mec_apprentissage_connaissances_v42 import reviser_connaissance  # noqa: E402
from mec_audit_connaissances_v42 import auditer_base  # noqa: E402
from mec_base_connaissances_v42 import BaseConnaissancesV42  # noqa: E402
from mec_decouverte_relations_v42 import proposer_relation  # noqa: E402
from mec_identification_concepts_v42 import comparer_concepts  # noqa: E402
from mec_modeles_connaissances_v42 import construire_modele  # noqa: E402
from mec_orchestrateur_connaissances_v42 import OrchestrateurConnaissancesV42  # noqa: E402
from mec_organisation_connaissances_v42 import construire_domaine  # noqa: E402
from mec_sources_connaissances_v42 import comparer_sources  # noqa: E402
from mec_transfert_connaissances_v42 import evaluer_transfert  # noqa: E402


def executer() -> dict:
    debut = time.perf_counter()
    checks: list[dict] = []

    def check(code: str, ok: bool, detail: str) -> None:
        checks.append({"code": code, "resultat": "REUSSI" if ok else "ECHEC", "detail": detail})

    # K01 — Acquisition (10)
    for i in range(1, 11):
        k = acquerir_connaissance(f"k{i}", f"Fait {i}", "fait", f"doc_{i}")
        check(f"K01.{i:02d}", k["statut"] == "PROVISOIRE" and k["source"] == f"doc_{i}", f"k01 {i}")

    # K02 — Identification des concepts (10)
    check("K02.01", comparer_concepts("voiture", "automobile")["statut"] == "SYNONYMIE_PROBABLE", "syn probable")
    check("K02.02", comparer_concepts("voiture", "automobile")["fusion_auto"] is False, "pas de fusion auto")
    check("K02.03", comparer_concepts("chat", "chat")["statut"] == "IDENTITE_CERTAINE", "identite")
    for i in range(4, 11):
        check(f"K02.{i:02d}", comparer_concepts(f"a{i}", f"b{i}")["statut"] == "CONCEPTS_DIFFERENTS", f"diff {i}")

    # K03 — Base 7 niveaux & définitions (10)
    base = BaseConnaissancesV42()
    for i in range(1, 11):
        base.ajouter("definitions", f"c{i}", {"texte": f"def {i}"})
        check(f"K03.{i:02d}", base.obtenir("definitions", f"c{i}")["texte"] == f"def {i}", f"def {i}")

    # K04 — Relations (10)
    for i in range(1, 6):
        r = proposer_relation("circuit", "permet", "courant", "doc", preuve=None)
        check(f"K04.{i:02d}", r["statut"] == "PROVISOIRE", f"prov {i}")
    for i in range(6, 11):
        r = proposer_relation("circuit", "permet", "courant", "doc", preuve="exp_validee")
        check(f"K04.{i:02d}", r["statut"] == "VALIDE", f"val {i}")

    # K05 — Organisation par domaine (10)
    for i in range(1, 11):
        dom = construire_domaine("ELECTRICITE", ["source", "circuit", "isole"], [{"source": "source", "cible": "circuit"}])
        check(f"K05.{i:02d}", dom["concepts_isoles"] == ["isole"], f"dom {i}")

    # K06 — Modèles explicatifs (10)
    for i in range(1, 11):
        m = construire_modele(f"m{i}", ["source", "circuit"], [{"source": "source", "cible": "circuit"}], ["circuit ferme"])
        check(f"K06.{i:02d}", m["statut"] == "COHERENT", f"mod {i}")

    # K07 — Contradictions & lacunes (10)
    b_lac = BaseConnaissancesV42()
    b_lac.ajouter("identites", "moteur_electrique", {"id": "m1"})
    aud = auditer_base(b_lac)
    check("K07.01", "moteur_electrique" in aud["concepts_sans_definition"], "lacune detectee")
    for i in range(2, 11):
        cs = comparer_sources([{"valeur": "lundi"}, {"valeur": "mardi"}])
        check(f"K07.{i:02d}", cs["statut"] == "CONFLIT", f"conflit {i}")

    # K08 — Apprentissage évolutif avec historique (10)
    b_ev = BaseConnaissancesV42()
    reviser_connaissance(b_ev, "proprietes", "tension", {"val": 12})
    for i in range(1, 11):
        rev = reviser_connaissance(b_ev, "proprietes", "tension", {"val": 12 + i})
        check(f"K08.{i:02d}", rev["action"] == "REVISION" and rev["nb_versions_historiques"] == i, f"ev {i}")

    # K09 — Transfert conditionnel (10)
    for i in range(1, 6):
        tr = evaluer_transfert({"electrique", "bobine"}, {"thermique", "piston"})
        check(f"K09.{i:02d}", tr["transfert_autorise"] is False, f"refus {i}")
    for i in range(6, 11):
        tr = evaluer_transfert({"electrique"}, {"electrique", "bobine"})
        check(f"K09.{i:02d}", tr["transfert_autorise"] is True, f"autorise {i}")

    # K10 — Mission intégrée (10)
    orch = OrchestrateurConnaissancesV42()
    for i in range(1, 11):
        res = orch.integrer_document(
            f"id{i}", f"composant_{i}", f"Info {i}", "manuel",
            definition=f"Def {i}", relation=("depend_de", "energie"), preuve="doc_ref",
        )
        check(f"K10.{i:02d}", res["relation"]["statut"] == "VALIDE" and res["audit"]["conforme"], f"k10 {i}")

    duree_ms = round((time.perf_counter() - debut) * 1000, 2)
    ok = sum(1 for c in checks if c["resultat"] == "REUSSI")
    tot = len(checks)
    out = {"ok": ok, "total": tot, "duree_ms": duree_ms, "checks": checks}
    with open(os.path.join(DOSSIER, "RESULTATS_V42.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"BILAN MEC-LLM V42 : {ok}/{tot} ({duree_ms} ms)")
    return out


if __name__ == "__main__":
    r = executer()
    sys.exit(0 if r["ok"] == r["total"] else 1)
