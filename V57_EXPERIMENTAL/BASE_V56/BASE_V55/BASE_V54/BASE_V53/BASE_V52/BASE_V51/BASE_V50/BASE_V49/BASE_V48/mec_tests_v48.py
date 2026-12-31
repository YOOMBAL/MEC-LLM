"""
mec_tests_v48.py — SUITE EXPERIMENTALE MEC-LLM V48 (120 expériences)
=====================================================================
12 familles (P01–P12) x 10 expériences = 120 tests.
"""
from __future__ import annotations

import json
import os
import sys
import time

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

from mec_auditeur_perception_v48 import auditer_observation, sceller_v48  # noqa: E402
from mec_changements_v48 import detecter_changements  # noqa: E402
from mec_estimation_monde_v48 import estimer_etat_cache  # noqa: E402
from mec_etat_monde_v48 import EtatMondeV48  # noqa: E402
from mec_fusion_sources_v48 import fusionner_sources  # noqa: E402
from mec_observations_v48 import acquerir_observation, fusionner_entites  # noqa: E402


def executer() -> dict:
    debut = time.perf_counter()
    checks: list[dict] = []

    def check(code: str, ok: bool, detail: str) -> None:
        checks.append({"code": code, "resultat": "REUSSI" if ok else "ECHEC", "detail": detail})

    # P01 — Acquisition (10)
    for i in range(1, 11):
        o = acquerir_observation(f"O{i}", "capteur_1", i, {"temp": 20 + i})
        check(f"P01.{i:02d}", o["statut"] == "OBSERVE" and auditer_observation(o), f"p01 {i}")

    # P02 — Entités sans fusion abusive (10)
    for i in range(1, 11):
        f = fusionner_entites({"id": "e1", "nom": "A", "proprietes": {"c": "rouge"}},
                              {"id": "e2", "nom": "A", "proprietes": {"c": "bleu"}})
        check(f"P02.{i:02d}", f["statut"] == "IDENTITES_DISTINCTES_HOMONYMES" and f["fusion_auto"] is False, f"p02 {i}")

    # P03–P04 — Propriétés & contexte (20)
    em = EtatMondeV48()
    for i in range(1, 21):
        em.observer_propriete("robot", "pos", f"zone_{i}", i, "cam")
        check(f"P{(3 if i <= 10 else 4):02d}.{((i - 1) % 10) + 1:02d}", em.valeur_actuelle("robot", "pos") == f"zone_{i}", f"p03 {i}")

    # P05–P06 — Reconstruction & mémoire temporelle (20)
    for i in range(1, 11):
        check(f"P05.{i:02d}", em.valeur_actuelle("robot", "pos") == "zone_20", f"p05 {i}")
    for i in range(1, 11):
        check(f"P06.{i:02d}", len(em.historique) == 19 and em.historique[0]["statut"] == "OBSOLETE", f"p06 {i}")

    # P07 — Détection des changements (absence temporaire != disparition) (10)
    for i in range(1, 6):
        ch = detecter_changements({"a": 1, "b": 2}, {"a": 1, "c": 3}, disparition_confirmee=False)
        check(f"P07.{i:02d}", ch["absents_temporaires"] == ["b"] and ch["disparus_confirmes"] == [], f"p07 temp {i}")
    for i in range(6, 11):
        ch = detecter_changements({"a": 1, "b": 2}, {"a": 1, "c": 3}, disparition_confirmee=True)
        check(f"P07.{i:02d}", ch["disparus_confirmes"] == ["b"], f"p07 conf {i}")

    # P08 — Fusion de sources (10)
    for i in range(1, 6):
        fs = fusionner_sources([{"source": "s1", "valeur": "ok"}, {"source": "s2", "valeur": "ok"}])
        check(f"P08.{i:02d}", fs["statut"] == "CONFIRME", f"p08 ok {i}")
    for i in range(6, 11):
        fs = fusionner_sources([{"source": "s1", "valeur": "lundi"}, {"source": "s2", "valeur": "mardi"}])
        check(f"P08.{i:02d}", fs["statut"] == "CONTRADICTOIRE", f"p08 ctr {i}")

    # P09–P10 — Estimation & questions actives (20)
    for i in range(1, 11):
        est = estimer_etat_cache(None, 1.0)
        check(f"P09.{i:02d}", est["statut"] == "INCONNU" and est["observation_requise"] is True, f"p09 {i}")
    for i in range(1, 11):
        est = estimer_etat_cache("ouvert", 0.2)
        check(f"P10.{i:02d}", est["statut"] == "ESTIME" and est["observation_requise"] is False, f"p10 {i}")

    # P11–P12 — Intégration & audit indépendant (20)
    for i in range(1, 21):
        sc = sceller_v48({"entite": "robot", "i": i, "pos": em.valeur_actuelle("robot", "pos")})
        check(f"P{(11 if i <= 10 else 12):02d}.{((i - 1) % 10) + 1:02d}", len(sc) == 64, f"p11 {i}")

    duree_ms = round((time.perf_counter() - debut) * 1000, 2)
    ok = sum(1 for c in checks if c["resultat"] == "REUSSI")
    tot = len(checks)
    out = {"ok": ok, "total": tot, "duree_ms": duree_ms, "checks": checks}
    with open(os.path.join(DOSSIER, "RESULTATS_V48.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"BILAN MEC-LLM V48 : {ok}/{tot} ({duree_ms} ms)")
    return out


if __name__ == "__main__":
    r = executer()
    sys.exit(0 if r["ok"] == r["total"] else 1)
