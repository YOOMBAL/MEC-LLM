"""
mec_tests_v31.py — SUITE EXPERIMENTALE ET VALIDATION MEC-LLM V31 (60 experiences)
==================================================================================
Execute 60 verifications / experiences a l'aveugle scellees SHA-256.
"""
from __future__ import annotations

import json
import os
import sys
import time

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

from mec_auditeur_v31 import auditer_experience  # noqa: E402
from mec_environnement_v31 import (  # noqa: E402
    creer_env_conditionnel,
    creer_env_exception,
    creer_env_simple,
    creer_env_transfert_incompatible,
)
from mec_exceptions_v31 import detecter_exception  # noqa: E402
from mec_experimentation_v31 import executer_experience_scellee  # noqa: E402
from mec_memoire_apprentissage_v31 import MemoireApprentissageV31  # noqa: E402
from mec_observation_v31 import JournalObservationsV31  # noqa: E402
from mec_questions_actives_v31 import choisir_experience_discriminante  # noqa: E402
from mec_transfert_environnement_v31 import tester_transfert_env  # noqa: E402


def executer() -> dict:
    debut = time.perf_counter()
    checks: list[dict] = []
    mem = MemoireApprentissageV31()
    journal = JournalObservationsV31()

    def check(code: str, ok: bool, detail: str) -> None:
        checks.append({"code": code, "resultat": "REUSSI" if ok else "ECHEC", "detail": detail})

    # 1. Boite noire simple — 15 experiences scellees
    env_s = creer_env_simple()
    h_bois = lambda e: e.get("materiau") == "bois"
    for i in range(15):
        mat = "bois" if i % 2 == 0 else "metal"
        exp = executer_experience_scellee(env_s, "H_BOIS", h_bois, {"materiau": mat, "id": i})
        mem.enregistrer_experience(exp)
        aud = auditer_experience(exp)
        check(f"SIMPLE.{i+1:02d}", exp["confirmee"] and aud["conforme"], f"mat={mat} sha_ok={aud['conforme']}")

    # 2. Questions actives discriminantes — 5 tests
    h1 = lambda e: e.get("materiau") == "bois"
    h2 = lambda e: e.get("materiau") in ("bois", "liege")
    for i in range(5):
        q = choisir_experience_discriminante(h1, h2, [{"materiau": "bois"}, {"materiau": "liege", "i": i}])
        check(f"QACT.{i+1:02d}", q is not None and q["entree"]["materiau"] == "liege", f"disc={q['discriminante']}")

    # 3. Boite noire exception — 15 observations + detection d'exception
    env_e = creer_env_exception()
    for i in range(15):
        pl = (i % 3 == 0)
        obs = env_e.observer({"classe": "oiseau", "poids_lourd": pl, "id": i})
        journal.enregistrer(obs)
        check(f"EXC_OBS.{i+1:02d}", obs["sortie"] == (not pl), f"poids_lourd={pl} sortie={obs['sortie']}")
    det = detecter_exception(journal.observations, "poids_lourd")
    check("EXC_DET.01", det["statut"] == "EXCEPTION_IDENTIFIEE", f"{det}")

    # 4. Boite noire conditionnelle — 10 experiences scellees
    env_c = creer_env_conditionnel()
    h_cond = lambda e: bool(e.get("metal", False)) and not bool(e.get("sec", True))
    for i in range(10):
        ent = {"metal": i % 2 == 0, "sec": i % 3 == 0, "id": i}
        exp = executer_experience_scellee(env_c, "H_COND", h_cond, ent)
        aud = auditer_experience(exp)
        check(f"COND.{i+1:02d}", exp["confirmee"] and aud["conforme"], f"ent={ent}")

    # 5. Transfert vers environnement incompatible (doit refuter) — 10 experiences
    env_i = creer_env_transfert_incompatible()
    tr = tester_transfert_env(
        env_i, "H_BOIS", h_bois,
        [{"materiau": "bois", "id": i} if i % 2 == 0 else {"materiau": "liege", "id": i} for i in range(10)],
    )
    check("TRF.01", tr["verdict"] == "TRANSFERT_REFUTE" and tr["reussies"] == 0,
          f"verdict={tr['verdict']} taux={tr['taux']}")
    for i, x in enumerate(tr["experiences"][:9], start=1):
        check(f"TRF_REF.{i:02d}", x["decision"] == "REJETEE", f"mat={x['entree']['materiau']}")

    # 6. Memoire (pas de promotion universelle) + audit prive boite noire — 4 checks
    r_m = mem.enregistrer_regle("H_BOIS", "CONFIRMEE_PERIMETRE", "ENV_SIMPLE")
    check("MEM.01", r_m["universelle"] is False, "universelle=False")
    check("MEM.02", len(mem.experiences) == 15, f"nb={len(mem.experiences)}")
    check("AUD.01", not hasattr(env_s, "regle_cachee"), "regle_cachee non exposee publiquement")
    check("AUD.02", env_s.nb_appels() == 15, f"appels={env_s.nb_appels()}")

    duree_ms = round((time.perf_counter() - debut) * 1000, 2)
    ok = sum(1 for c in checks if c["resultat"] == "REUSSI")
    tot = len(checks)
    out = {"ok": ok, "total": tot, "duree_ms": duree_ms, "checks": checks}
    with open(os.path.join(DOSSIER, "RESULTATS_V31.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"BILAN MEC-LLM V31 : {ok}/{tot} ({duree_ms} ms)")
    return out


if __name__ == "__main__":
    r = executer()
    sys.exit(0 if r["ok"] == r["total"] else 1)
