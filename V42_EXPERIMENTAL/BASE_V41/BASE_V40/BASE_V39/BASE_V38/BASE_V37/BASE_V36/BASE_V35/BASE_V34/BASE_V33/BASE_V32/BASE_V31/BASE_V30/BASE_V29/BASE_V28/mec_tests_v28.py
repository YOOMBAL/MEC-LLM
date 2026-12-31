"""
mec_tests_v28.py — SUITE EXPERIMENTALE ET VALIDATION MEC-LLM V28
=================================================================
Couvre separement les Axes A -> H sur 2 domaines distincts :
  - Domaine 1 : Vie quotidienne / atelier mecanique
  - Domaine 2 : Sciences naturelles / station meteo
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

from mec_coherence_v28 import comparer_faits  # noqa: E402
from mec_coref_longue_v28 import CorefLongueV28  # noqa: E402
from mec_questions_v28 import repondre_multi_passages  # noqa: E402
from mec_syntaxe_v28 import analyser_phrase_complexe  # noqa: E402
from mec_texte_v28 import segmenter_document  # noqa: E402


def executer() -> dict:
    debut = time.perf_counter()
    checks: list[dict] = []

    def check(code: str, ok: bool, detail: str) -> None:
        checks.append({"code": code, "resultat": "REUSSI" if ok else "ECHEC", "detail": detail})
        print(f"[{'REUSSI' if ok else 'ECHEC'}] {code} — {detail}")

    print("=" * 72)
    print("MEC-LLM V28 — TEXTES LONGS, COMPLEXES ET MULTI-PASSAGES")
    print("=" * 72)

    # --- Axe A : Segmentation (2 domaines distincts) ---
    print("\n--- Axe A : Segmentation ---")
    doc1 = (
        "En 2022, l'atelier possède une voiture électrique. Elle est utilisée chaque jour.\n\n"
        "Si la batterie surchauffe, alors le système coupe le moteur.\n\n"
        "En 2024, l'atelier ne possède plus de voiture électrique."
    )
    doc2 = (
        "La station météo mesure la pluie parce que les capteurs sont actifs. "
        "Tous les capteurs fonctionnent sauf le capteur nord.\n\n"
        "Le directeur observe les données. Il note une hausse depuis 2023."
    )
    s1 = segmenter_document("DOC1", doc1)
    s2 = segmenter_document("DOC2", doc2)
    check("AXE_A.1 doc1 paragraphes/phrases",
          s1["nb_paragraphes"] == 3 and s1["nb_phrases"] == 4
          and doc1[s1["phrases"][0]["debut"]:s1["phrases"][0]["fin"]] == s1["phrases"][0]["texte"],
          f"P={s1['nb_paragraphes']} S={s1['nb_phrases']} offset_exact=True")
    check("AXE_A.2 doc2 paragraphes/phrases",
          s2["nb_paragraphes"] == 2 and s2["nb_phrases"] == 4,
          f"P={s2['nb_paragraphes']} S={s2['nb_phrases']}")

    # --- Axe B, E, F : Syntaxe complexe, temps, conditions ---
    print("\n--- Axes B/E/F : Syntaxe, temps, conditions ---")
    a_cond = analyser_phrase_complexe("Si la batterie surchauffe, alors le système coupe le moteur.", "DOC1_P2_S1")
    a_cause = analyser_phrase_complexe("La station météo mesure la pluie parce que les capteurs sont actifs.", "DOC2_P1_S1")
    a_exc = analyser_phrase_complexe("Tous les capteurs fonctionnent sauf le capteur nord.", "DOC2_P1_S2")
    a_temp = analyser_phrase_complexe("En 2024, l'atelier ne possède plus de voiture électrique.", "DOC1_P3_S1")
    a_rel = analyser_phrase_complexe("Le chercheur qui dirige la station publie un rapport.", "X1")
    check("AXE_B.1 conditionnelle non promue",
          a_cond["statut_epistemique"] == "CONDITIONNEL" and a_cond["condition"] is not None,
          f"statut={a_cond['statut_epistemique']} cond={a_cond['condition']}")
    check("AXE_B.2 causale (parce que)", a_cause["cause"] == "les capteurs sont actifs",
          f"cause={a_cause['cause']}")
    check("AXE_B.3 exception (sauf)", a_exc["exception"] == "le capteur nord",
          f"exception={a_exc['exception']}")
    check("AXE_B.4 relative (qui)", a_rel["relative"] is not None and a_rel["relative"]["pronom"] == "qui",
          f"relative={a_rel['relative']}")
    check("AXE_E.1 negation + annee", a_temp["negation"] is True and a_temp["annee"] == 2024,
          f"neg={a_temp['negation']} annee={a_temp['annee']}")

    # --- Axe C : Coreference longue distance ---
    print("\n--- Axe C : Coreference longue distance ---")
    c1 = CorefLongueV28()
    c1.enregistrer("directeur", "DOC2_P2_S1")
    c1.enregistrer("station", "DOC2_P1_S1")
    rc1 = c1.resoudre("il", "DOC2_P2_S2")
    rc2 = c1.resoudre("elle", "DOC2_P2_S3")
    c2 = CorefLongueV28()
    c2.enregistrer("mécanicien", "D_P1_S1")
    c2.enregistrer("client", "D_P2_S1")
    rc3 = c2.resoudre("il", "D_P3_S1")
    check("AXE_C.1 resolution unique inter-paragraphes",
          rc1["statut"] == "RESOLU" and rc1["referent"] == "directeur"
          and rc2["statut"] == "RESOLU" and rc2["referent"] == "station",
          f"il->{rc1['referent']} elle->{rc2['referent']}")
    check("AXE_C.2 ambiguite inter-paragraphes signalee", rc3["statut"] == "AMBIGU",
          f"statut={rc3['statut']} candidats={rc3['candidats']}")

    # --- Axe D : Coherence globale ---
    print("\n--- Axe D : Coherence globale ---")
    f_2022 = {"phrase_id": "DOC1_P1_S1", "sujet": "atelier", "propriete": "voiture_electrique",
              "negation": False, "annee": 2022, "statut_epistemique": "AFFIRME"}
    f_2024 = {"phrase_id": "DOC1_P3_S1", "sujet": "atelier", "propriete": "voiture_electrique",
              "negation": True, "annee": 2024, "statut_epistemique": "AFFIRME"}
    f_2024_bis = {"phrase_id": "DOC1_P3_S2", "sujet": "atelier", "propriete": "voiture_electrique",
                  "negation": False, "annee": 2024, "statut_epistemique": "AFFIRME"}
    f_cond = {"phrase_id": "DOC1_P2_S1", "sujet": "atelier", "propriete": "voiture_electrique",
              "negation": True, "annee": 2022, "statut_epistemique": "CONDITIONNEL"}
    check("AXE_D.1 evolution temporelle (2022 vs 2024)",
          comparer_faits(f_2022, f_2024)["type"] == "evolution_temporelle",
          "2022 != 2024 -> evolution temporelle, pas contradiction")
    check("AXE_D.2 contradiction reelle (meme annee 2024)",
          comparer_faits(f_2024, f_2024_bis)["type"] == "contradiction_reelle",
          "opposition directe en 2024")
    check("AXE_D.3 conditionnel non contradictoire",
          comparer_faits(f_2022, f_cond)["type"] == "conditionnel_non_contradictoire",
          "conditionnel != affirmation")

    # --- Axe G & H : Questions multi-passages scellees SHA-256 ---
    print("\n--- Axes G/H : Questions multi-passages scellees ---")
    faits_test = [f_2022, f_2024]
    preds = [
        repondre_multi_passages(faits_test, "atelier", "voiture_electrique", annee=2022),
        repondre_multi_passages(faits_test, "atelier", "voiture_electrique", annee=2024),
        repondre_multi_passages(faits_test, "atelier", "voiture_electrique"),
        repondre_multi_passages([f_cond], "atelier", "voiture_electrique"),
        repondre_multi_passages([f_2024, f_2024_bis], "atelier", "voiture_electrique"),
        repondre_multi_passages(faits_test, "station", "fusee"),
    ]
    empreinte = hashlib.sha256(
        json.dumps(preds, ensure_ascii=False, sort_keys=True).encode("utf-8")
    ).hexdigest()

    attendus = [
        ("ECRIT", True),
        ("ECRIT", False),
        ("DEDUIT", False),
        ("INCONNU", None),
        ("CONTREDIT", None),
        ("INCONNU", None),
    ]
    ok_q = sum(1 for p, (st, res) in zip(preds, attendus) if p["statut"] == st and p["resultat"] == res)
    check("AXE_G.1 questions multi-passages scellees",
          ok_q == len(attendus), f"{ok_q}/{len(attendus)} conformes sha256={empreinte[:16]}...")

    # Invariance a l'ordre des faits
    preds_inv = [
        repondre_multi_passages(list(reversed(faits_test)), "atelier", "voiture_electrique"),
    ]
    check("AXE_H.1 invariance a l'ordre des passages",
          preds_inv[0]["resultat"] == preds[2]["resultat"]
          and preds_inv[0]["statut"] == preds[2]["statut"],
          f"normal={preds[2]['resultat']} inverse={preds_inv[0]['resultat']}")

    duree_ms = round((time.perf_counter() - debut) * 1000, 2)
    ok = sum(1 for c in checks if c["resultat"] == "REUSSI")
    tot = len(checks)
    out = {
        "ok": ok,
        "total": tot,
        "duree_ms": duree_ms,
        "empreinte_predictions_sha256": empreinte,
        "checks": checks,
        "predictions_multi_passages": preds,
    }
    with open(os.path.join(DOSSIER, "RESULTATS_V28.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"\nBILAN MEC-LLM V28 : {ok}/{tot} ({duree_ms} ms)")
    return out


if __name__ == "__main__":
    r = executer()
    sys.exit(0 if r["ok"] == r["total"] else 1)
