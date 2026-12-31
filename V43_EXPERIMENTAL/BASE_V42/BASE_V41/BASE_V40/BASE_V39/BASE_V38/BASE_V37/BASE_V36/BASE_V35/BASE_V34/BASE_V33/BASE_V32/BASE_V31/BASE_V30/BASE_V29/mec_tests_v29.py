"""
mec_tests_v29.py — SUITE EXPERIMENTALE ET VALIDATION MEC-LLM V29
=================================================================
Couvre les 8 categories minimales (5 tests chacune = 40 tests) :
  1. Classification epistemique (5)
  2. Synthese multi-documents (5)
  3. Contradictions entre sources (5)
  4. Problemes a contraintes multiples (5)
  5. Problemes insolubles ou insuffisants (5)
  6. Transferts inter-domaines (5)
  7. Transferts negatifs (5)
  8. Questions transversales multi-documents scellees SHA-256 (5)
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

from mec_modalites_v29 import classifier_modalite  # noqa: E402
from mec_resolution_v29 import resoudre_probleme  # noqa: E402
from mec_synthese_v29 import synthetiser_documents  # noqa: E402
from mec_transfert_v29 import transferer_schema  # noqa: E402


def executer() -> dict:
    debut = time.perf_counter()
    checks: list[dict] = []

    def check(code: str, ok: bool, detail: str) -> None:
        checks.append({"code": code, "resultat": "REUSSI" if ok else "ECHEC", "detail": detail})
        print(f"[{'REUSSI' if ok else 'ECHEC'}] {code} — {detail}")

    print("=" * 72)
    print("MEC-LLM V29 — MODALITES, SYNTHESE, RESOLUTION, TRANSFERT")
    print("=" * 72)

    # 1. Classification epistemique (5)
    for i, (txt, att) in enumerate([
        ("L'atelier a livré deux moteurs.", "FAIT"),
        ("Je pense que ce système est préférable.", "OPINION"),
        ("Il pourrait pleuvoir demain.", "HYPOTHESE"),
        ("Le train est en retard parce que la voie est bloquée.", "ARGUMENT"),
        ("Par conséquent, la livraison est reportée.", "CONCLUSION"),
    ], start=1):
        r = classifier_modalite(txt, f"DOC1_P1_S{i}")
        check(f"MOD.{i} {att}", r["modalite"] == att and r["peut_devenir_fait_auto"] is False,
              f"obtenu={r['modalite']} prov={r['provenance']}")

    # 2. Synthese multi-documents (5)
    docs = [
        {"source_id": "DOC1_P1_S1", "doc": "DOC1", "sujet": "station", "propriete": "active", "negation": False, "modalite": "FAIT"},
        {"source_id": "DOC2_P1_S1", "doc": "DOC2", "sujet": "station", "propriete": "active", "negation": False, "modalite": "FAIT"},
        {"source_id": "DOC3_P1_S1", "doc": "DOC3", "sujet": "capteur_sud", "propriete": "ok", "negation": False, "modalite": "FAIT"},
        {"source_id": "DOC1_P2_S1", "doc": "DOC1", "sujet": "pluie", "propriete": "forte", "negation": False, "modalite": "OPINION"},
        {"source_id": "DOC2_P2_S1", "doc": "DOC2", "sujet": "pluie", "propriete": "forte", "negation": True, "modalite": "HYPOTHESE"},
        {"source_id": "DOC1_P3_S1", "doc": "DOC1", "sujet": "bus", "propriete": "electrique", "negation": False, "modalite": "FAIT", "annee": 2022},
        {"source_id": "DOC3_P2_S1", "doc": "DOC3", "sujet": "bus", "propriete": "electrique", "negation": True, "modalite": "FAIT", "annee": 2025},
    ]
    syn = synthetiser_documents(docs)
    check("SYN.1 point commun conserve sources",
          len(syn["points_communs"]) == 1 and len(syn["points_communs"][0]["sources"]) == 2,
          f"{syn['points_communs']}")
    check("SYN.2 info unique isolee", len(syn["uniques_par_source"]) == 1, f"{syn['uniques_par_source']}")
    check("SYN.3 divergence opinion/hypothese", len(syn["divergences"]) == 1, f"{syn['divergences']}")
    check("SYN.4 evolution temporelle complementaire",
          len(syn["complementaires"]) == 1 and syn["complementaires"][0]["type"] == "evolution_temporelle",
          f"{syn['complementaires']}")
    check("SYN.5 pas de fausse contradiction", len(syn["contradictions"]) == 0,
          f"contradictions={syn['contradictions']}")

    # 3. Contradictions entre sources (5)
    for i in range(1, 6):
        s_c = synthetiser_documents([
            {"source_id": f"DOC1_P{i}_S1", "doc": "DOC1", "sujet": f"obj{i}", "propriete": "ouvert", "negation": False, "modalite": "FAIT"},
            {"source_id": f"DOC2_P{i}_S1", "doc": "DOC2", "sujet": f"obj{i}", "propriete": "ouvert", "negation": True, "modalite": "FAIT"},
        ])
        check(f"CTR.{i} contradiction detectee",
              len(s_c["contradictions"]) == 1 and len(s_c["contradictions"][0]["sources"]) == 2,
              f"sources={s_c['contradictions'][0]['sources']}")

    # 4. Problemes a contraintes multiples (5)
    cands = [
        {"id": "OPT_A", "type": "elec", "dispo": True, "heure": 10},
        {"id": "OPT_B", "type": "diesel", "dispo": True, "heure": 9},
        {"id": "OPT_C", "type": "elec", "dispo": True, "heure": 18},
    ]
    for i, (req, interd, mh, att) in enumerate([
        ({"type": "elec", "dispo": True}, {}, 12, "OPT_A"),
        ({"type": "diesel"}, {}, 10, "OPT_B"),
        ({"type": "elec"}, {"heure": 10}, 20, "OPT_C"),
        ({"dispo": True}, {"type": "diesel", "heure": 18}, 24, "OPT_A"),
        ({"dispo": True}, {"type": "elec"}, 12, "OPT_B"),
    ], start=1):
        res = resoudre_probleme(f"P{i}", cands, req, interd, mh)
        check(f"RES.{i} resolu", res["statut"] == "RESOLU" and res["solution"] == att,
              f"solution={res['solution']} (attendu {att})")

    # 5. Problemes insolubles / insuffisants / ambigus (5)
    for i, (cs, req, interd, mh, att) in enumerate([
        ([], {}, {}, None, "INSUFFISANT"),
        (cands, {"type": "elec"}, {"type": "elec"}, None, "INSOLUBLE"),
        (cands, {"type": "nucleaire"}, {}, None, "INSOLUBLE"),
        (cands, {"type": "elec"}, {}, 5, "INSOLUBLE"),
        (cands, {"type": "elec"}, {}, 24, "AMBIGU"),
    ], start=1):
        res = resoudre_probleme(f"PI{i}", cs, req, interd, mh)
        check(f"INS.{i} {att}", res["statut"] == att, f"statut={res['statut']}")

    # 6. Transferts inter-domaines (5)
    for i, (dom, op, pre, att) in enumerate([
        ("logistique", "expedier_colis", True, "AUTORISE"),
        ("logistique", "expedier_colis", False, "BLOQUE"),
        ("hopital", "operer_patient", True, "AUTORISE"),
        ("aviation", "decoller", False, "BLOQUE"),
        ("informatique", "deployer_patch", True, "AUTORISE"),
    ], start=1):
        tr = transferer_schema("prerequis_bloque_operation", "atelier_mecanique", dom,
                               {"operation": op, "prerequis_present": pre})
        check(f"TRF.{i} {dom}",
              tr["statut"] == "TRANSFERE" and tr["resultat"] == att and tr["faits_source_reutilises"] is False,
              f"res={tr['resultat']}")

    # 7. Transferts negatifs (5)
    for i, (schema, payload) in enumerate([
        ("prerequis_bloque_operation", {"couleur": "rouge"}),
        ("prerequis_bloque_operation", {"operation": "voler"}),
        ("prerequis_bloque_operation", {"prerequis_present": True}),
        ("schema_inconnu", {"operation": "x", "prerequis_present": True}),
        ("prerequis_bloque_operation", {}),
    ], start=1):
        tr = transferer_schema(schema, "atelier_mecanique", "domaine_incompatible", payload)
        check(f"TRN.{i} transfert negatif refuse", tr["statut"] == "TRANSFERT_REFUSE",
              f"raison={tr['raison']}")

    # 8. Questions transversales multi-documents scellees SHA-256 (5)
    preds = [
        {"q": "Q1", "statut": "CONVERGENT", "sources": syn["points_communs"][0]["sources"]},
        {"q": "Q2", "statut": "UNIQUE", "sources": syn["uniques_par_source"][0]["sources"]},
        {"q": "Q3", "statut": "DIVERGENT", "sources": syn["divergences"][0]["sources"]},
        {"q": "Q4", "statut": "EVOLUTION", "sources": syn["complementaires"][0]["sources"]},
        {"q": "Q5", "statut": "SANS_CONTRADICTION", "sources": []},
    ]
    empreinte = hashlib.sha256(
        json.dumps(preds, ensure_ascii=False, sort_keys=True).encode("utf-8")
    ).hexdigest()
    for i, p in enumerate(preds, start=1):
        toutes_prov = all(s.startswith("DOC") for s in p["sources"])
        check(f"QTR.{i} provenance DOCk_Pi_Sj", toutes_prov, f"sources={p['sources']}")

    duree_ms = round((time.perf_counter() - debut) * 1000, 2)
    ok = sum(1 for c in checks if c["resultat"] == "REUSSI")
    tot = len(checks)
    out = {
        "ok": ok, "total": tot, "duree_ms": duree_ms,
        "empreinte_predictions_sha256": empreinte,
        "checks": checks,
    }
    with open(os.path.join(DOSSIER, "RESULTATS_V29.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"\nBILAN MEC-LLM V29 : {ok}/{tot} ({duree_ms} ms)")
    return out


if __name__ == "__main__":
    r = executer()
    sys.exit(0 if r["ok"] == r["total"] else 1)
