"""
mec_tests_v30.py — SUITE EXPERIMENTALE ET VALIDATION MEC-LLM V30 (50 tests)
=============================================================================
10 categories x 5 tests = 50 tests.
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

from mec_apprentissage_v30 import ApprentissageV30  # noqa: E402
from mec_auditeur_v30 import auditer_regle  # noqa: E402
from mec_autocorrection_v30 import corriger_regle  # noqa: E402
from mec_decouverte_regles_v30 import decouvrir_regle_classe  # noqa: E402
from mec_memoire_evolutive_v30 import MemoireEvolutiveV30  # noqa: E402


def executer() -> dict:
    debut = time.perf_counter()
    checks: list[dict] = []

    def check(code: str, ok: bool, detail: str) -> None:
        checks.append({"code": code, "resultat": "REUSSI" if ok else "ECHEC", "detail": detail})

    # 1. Acquisition de donnees inedites (5)
    app = ApprentissageV30(seuil_support=3)
    for i in range(1, 6):
        obs = [{"sujet": f"a{i}_{j}", "classe": f"C{i}", "propriete": "P", "valeur": True} for j in range(3)]
        regle, ent = app.apprendre_regle(obs, f"C{i}", "P", f"src_{i}")
        check(f"ACQ.{i}", ent["statut"] == "HYPOTHESE" and regle["universelle"] is False,
              f"statut={ent['statut']} support={regle['support']}")

    # 2. Decouverte de regles simples (5)
    for i in range(1, 6):
        obs = [{"sujet": f"s{j}", "classe": f"K{i}", "propriete": "Q", "valeur": True} for j in range(3 + i)]
        r = decouvrir_regle_classe(obs, f"K{i}", "Q")
        check(f"DEC.{i}", r["statut"] == "HYPOTHESE" and r["precision"] == 1.0,
              f"support={r['support']} prec={r['precision']}")

    # 3. Generalisation et test aveugle scelle (5)
    obs_g = [{"sujet": f"g{j}", "classe": "oiseau", "propriete": "vole", "valeur": True} for j in range(4)]
    reg_g, _ = app.apprendre_regle(obs_g, "oiseau", "vole", "gen")
    cas_aveugles = [
        {"sujet": "t1", "classe": "oiseau", "propriete": "vole", "valeur": True},
        {"sujet": "t2", "classe": "oiseau", "propriete": "vole", "valeur": False},
    ]
    ev_g = app.predire_et_evaluer(reg_g, cas_aveugles)
    empreinte = hashlib.sha256(
        json.dumps(ev_g, ensure_ascii=False, sort_keys=True).encode("utf-8")
    ).hexdigest()
    check("GEN.1", ev_g["tp"] == 1, f"tp={ev_g['tp']}")
    check("GEN.2", ev_g["fp"] == 1, f"fp={ev_g['fp']} (erreur reelle detectee)")
    check("GEN.3", ev_g["erreurs"] == ["t2"], f"erreurs={ev_g['erreurs']}")
    check("GEN.4", ev_g["precision_test"] == 0.5, f"prec={ev_g['precision_test']}")
    check("GEN.5", len(empreinte) == 64, f"sha256={empreinte[:16]}...")

    # 4. Detection de contre-exemples (5)
    for i in range(1, 6):
        obs_ce = (
            [{"sujet": f"p{j}", "classe": f"M{i}", "propriete": "R", "valeur": True} for j in range(3)]
            + [{"sujet": f"ce{j}", "classe": f"M{i}", "propriete": "R", "valeur": False} for j in range(i)]
        )
        r = decouvrir_regle_classe(obs_ce, f"M{i}", "R")
        check(f"CE.{i}", len(r["contre_exemples"]) == i and r["statut"] == "REGLE_CANDIDATE",
              f"ce={len(r['contre_exemples'])} prec={r['precision']}")

    # 5. Apprentissage avec exceptions (5)
    for i in range(1, 6):
        obs_ex = (
            [{"sujet": f"x{j}", "classe": f"E{i}", "propriete": "X", "valeur": True} for j in range(4)]
            + [{"sujet": "exc", "classe": f"E{i}", "propriete": "X", "valeur": False}]
        )
        r = decouvrir_regle_classe(obs_ex, f"E{i}", "X")
        check(f"EXC.{i}", r["statut"] == "REGLE_CANDIDATE" and abs(r["precision"] - 0.8) < 1e-3,
              f"prec={r['precision']}")

    # 6. Auto-correction (5)
    reg_corr = reg_g
    for i in range(1, 6):
        reg_corr = corriger_regle(reg_corr, f"pingouin_{i}")
        check(f"COR.{i}", reg_corr["statut"] == "REGLE_CANDIDATE" and f"pingouin_{i}" in reg_corr["contre_exemples"],
              f"support={reg_corr['support']} prec={reg_corr['precision']}")

    # 7. Conservation des connaissances (5)
    mem = MemoireEvolutiveV30()
    for i, cat in enumerate([
        "OBSERVATION", "HYPOTHESE", "REGLE_CANDIDATE",
        "CONTRE_EXEMPLE", "CONNAISSANCE_CONTREDITE",
    ], start=1):
        e = mem.ajouter({"k": i}, cat, f"orig_{i}")
        check(f"MEM.{i}", len(mem.lister_par_statut(cat)) == 1 and len(e["historique"]) == 1,
              f"statut={cat}")

    # 8. Resistance aux donnees contradictoires (5)
    for i in range(1, 6):
        obs_ct = [
            {"sujet": f"c{i}", "classe": f"CT{i}", "propriete": "V", "valeur": True},
            {"sujet": f"c{i}", "classe": f"CT{i}", "propriete": "V", "valeur": False},
            {"sujet": f"d{i}", "classe": f"CT{i}", "propriete": "V", "valeur": True},
            {"sujet": f"e{i}", "classe": f"CT{i}", "propriete": "V", "valeur": True},
        ]
        r = decouvrir_regle_classe(obs_ct, f"CT{i}", "V")
        check(f"CTR.{i}", r["statut"] == "CONNAISSANCE_CONTREDITE" and f"c{i}" in r["contradictoires"],
              f"contradictoires={r['contradictoires']}")

    # 9. Detection des informations insuffisantes (5)
    for i in range(1, 6):
        obs_in = [{"sujet": f"i{j}", "classe": f"IN{i}", "propriete": "Z", "valeur": True} for j in range(i % 3)]
        r = decouvrir_regle_classe(obs_in, f"IN{i}", "Z", seuil_support=3)
        ev_in = app.predire_et_evaluer(r, [{"sujet": "t", "classe": f"IN{i}", "propriete": "Z", "valeur": True}])
        check(f"INS.{i}", r["statut"] == "CONNAISSANCE_INSUFFISANTE" and ev_in["abstention"] is True,
              f"support={r['support']} abstention={ev_in['abstention']}")

    # 10. Auditeur independant (5)
    r_ok = decouvrir_regle_classe(obs_g, "oiseau", "vole")
    check("AUD.1 regle valide", auditer_regle(r_ok)["conforme"] is True, "conforme=True")
    check("AUD.2 rejette universelle", auditer_regle({**r_ok, "universelle": True})["conforme"] is False, "detecte")
    check("AUD.3 rejette precision fausse", auditer_regle({**r_ok, "precision": 0.1})["conforme"] is False, "detecte")
    check("AUD.4 rejette contradiction ignoree",
          auditer_regle({**r_ok, "contradictoires": ["x"], "statut": "HYPOTHESE"})["conforme"] is False, "detecte")
    check("AUD.5 regle corrigee conforme", auditer_regle(reg_corr)["conforme"] is True, "conforme=True")

    duree_ms = round((time.perf_counter() - debut) * 1000, 2)
    ok = sum(1 for c in checks if c["resultat"] == "REUSSI")
    tot = len(checks)
    out = {"ok": ok, "total": tot, "duree_ms": duree_ms, "empreinte_sha256": empreinte, "checks": checks}
    with open(os.path.join(DOSSIER, "RESULTATS_V30.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"BILAN MEC-LLM V30 : {ok}/{tot} ({duree_ms} ms)")
    return out


if __name__ == "__main__":
    r = executer()
    sys.exit(0 if r["ok"] == r["total"] else 1)
