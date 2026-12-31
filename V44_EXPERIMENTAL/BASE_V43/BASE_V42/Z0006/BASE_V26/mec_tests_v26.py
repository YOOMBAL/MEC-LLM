"""
mec_tests_v26.py — SUITE EXPERIMENTALE ET VALIDATION MEC-LLM V26
=================================================================
Execute les 5 experiences A, B, C, D, E sur le domaine francais,
mesure les metriques et produit les registres JSON.
"""
from __future__ import annotations

import json
import os
import sys
import time

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

from mec_acquisition_v26 import AcquisitionV26  # noqa: E402
from mec_comprehension_v26 import analyser_phrase_fr  # noqa: E402
from mec_explications_v26 import verifier_explication  # noqa: E402
from mec_generalisation_v26 import executer_protocole_d  # noqa: E402
from mec_questions_v26 import RepondeurV26  # noqa: E402


def executer_tout() -> dict:
    debut = time.perf_counter()
    resultats: dict = {"experiences": {}}
    checks: list[dict] = []

    def check(code: str, ok: bool, detail: str) -> None:
        checks.append({"code": code, "resultat": "REUSSI" if ok else "ECHEC", "detail": detail})
        print(f"[{'REUSSI' if ok else 'ECHEC'}] {code} — {detail}")

    print("=" * 72)
    print("MEC-LLM V26 — EXPERIENCES A, B, C, D, E (DOMAINE FRANCAIS)")
    print("=" * 72)

    # ------------------------------------------------------------------
    # EXPERIENCE A — ACQUISITION
    # ------------------------------------------------------------------
    print("\n--- Experience A : Acquisition ---")
    acq = AcquisitionV26()
    acq.acquerir_mot("avocat", "avocat_metier", "nom", "professionnel du droit", "lexique_fr")
    acq.acquerir_mot("avocat", "avocat_fruit", "nom", "fruit tropical comestible", "lexique_fr")
    acq.acquerir_mot("avocat", "avocat_metier", "nom", "professionnel du droit", "lexique_fr_dup")
    acq.acquerir_mot("", "sans_mot", "nom", "incomplet", "test_incomplet")
    acq.acquerir_mot("test_refus", "c_refus", "nom", "def", "test", statut="MAGIQUE")

    acq.acquerir_fait("chat", "est_un", "felin", "corpus_fr")
    acq.acquerir_fait("felin", "est_un", "mammifere", "corpus_fr")
    acq.acquerir_fait("mammifere", "possede_propriete", "sang_chaud", "corpus_fr")
    acq.acquerir_fait("tigre", "est_un", "felin", "corpus_fr")
    acq.acquerir_fait("tigre", "possede_propriete", "rayures", "corpus_fr")
    acq.acquerir_fait("chauve_souris", "est_un", "mammifere", "corpus_fr")
    acq.acquerir_fait("chauve_souris", "possede_propriete", "vole", "corpus_fr")
    acq.acquerir_fait("baleine", "est_un", "mammifere", "corpus_fr")
    acq.acquerir_fait("baleine", "ne_possede_pas_propriete", "poils_abondants", "corpus_fr")
    acq.acquerir_fait("mammifere", "possede_propriete", "poils_abondants", "corpus_fr")
    # Hypothese explicite (ne doit jamais devenir ACQUIS)
    h = acq.acquerir_fait("licorne", "est_un", "mammifere", "hypothese_fr", statut="HYPOTHESE")
    # Contradiction directe
    acq.acquerir_fait("pingouin", "possede_propriete", "vole", "src1")
    acq.acquerir_fait("pingouin", "ne_possede_pas_propriete", "vole", "src2")

    reg_conn, reg_rel = acq.exporter()
    with open(os.path.join(DOSSIER, "REGISTRE_CONNAISSANCES_V26.json"), "w", encoding="utf-8") as f:
        json.dump(reg_conn, f, ensure_ascii=False, indent=2)
    with open(os.path.join(DOSSIER, "REGISTRE_RELATIONS_V26.json"), "w", encoding="utf-8") as f:
        json.dump(reg_rel, f, ensure_ascii=False, indent=2)

    check("EXP_A.1 polysemie non fusionnee", len(acq.sens_par_mot["avocat"]) == 2,
          f"sens={acq.sens_par_mot['avocat']}")
    check("EXP_A.2 doublon detecte", acq.stats["doublons"] == 1, f"doublons={acq.stats['doublons']}")
    check("EXP_A.3 contradiction detectee", acq.stats["contradictions"] == 1,
          f"contradictions={acq.stats['contradictions']}")
    check("EXP_A.4 incomplete et refusee comptees",
          acq.stats["incompletes"] == 1 and acq.stats["refusees"] == 1,
          f"incompletes={acq.stats['incompletes']} refusees={acq.stats['refusees']}")
    check("EXP_A.5 hypothese jamais promue en ACQUIS", h["statut"] == "HYPOTHESE",
          f"statut={h['statut']}")
    resultats["experiences"]["A"] = acq.stats

    # ------------------------------------------------------------------
    # EXPERIENCE B — COMPREHENSION STRUCTUREE (FRANCAIS)
    # ------------------------------------------------------------------
    print("\n--- Experience B : Comprehension structuree ---")
    corpus_b = [
        ("Le chat est un felin.", {"relation": "est_un", "sujet": "chat", "objet": "felin", "negation": False}),
        ("Le tigre possède des rayures.", {"relation": "possede_propriete", "sujet": "tigre", "objet": "rayures", "negation": False}),
        ("La baleine ne possède pas de poils.", {"relation": "ne_possede_pas_propriete", "sujet": "baleine", "objet": "poils", "negation": True}),
        ("La foudre provoque un incendie.", {"relation": "cause", "sujet": "foudre", "objet": "incendie", "negation": False}),
        ("Si il pleut, alors le sol possède de l'eau.", {"relation": "implication", "condition": "il pleut"}),
        ("Tous les chats possèdent des griffes.", {"quantificateur": "tous les", "relation": "possede_propriete"}),
        ("Le soleil brille fortement.", {"inconnu": True}),
    ]
    b_ok = 0
    details_b = []
    for phrase, attendu in corpus_b:
        obtenu = analyser_phrase_fr(phrase)
        bon = all(obtenu.get(k) == v for k, v in attendu.items())
        if bon:
            b_ok += 1
        details_b.append({"phrase": phrase, "ok": bon, "attendu": attendu, "obtenu": obtenu})
    check("EXP_B.1 extraction structuree francais", b_ok == len(corpus_b),
          f"{b_ok}/{len(corpus_b)} phrases conformes")
    resultats["experiences"]["B"] = {"ok": b_ok, "total": len(corpus_b), "details": details_b}

    # ------------------------------------------------------------------
    # EXPERIENCE C — QUESTIONS INEDITES
    # ------------------------------------------------------------------
    print("\n--- Experience C : Questions inedites ---")
    rep = RepondeurV26(acq)
    questions = [
        ("C1_directe", ("tigre", "possede_propriete", "rayures"), "ACQUIS"),
        ("C2_relation", ("chat", "est_un", "mammifere"), "DEDUIT"),
        ("C3_multi_sauts", ("chat", "possede_propriete", "sang_chaud"), "DEDUIT"),
        ("C4_negation_bloquee", ("baleine", "possede_propriete", "poils_abondants"), "CONTREDIT"),
        ("C5_contradiction", ("pingouin", "possede_propriete", "vole"), "CONTREDIT"),
        ("C6_ambigue", ("avocat", "possede_propriete", "noyau"), "AMBIGU"),
        ("C7_inconnue", ("poisson", "possede_propriete", "plumes"), "INCONNU"),
    ]
    c_reponses = []
    for code, (s, r, o), attendu in questions:
        r_q = rep.questionner(s, r, o)
        exp = verifier_explication(acq, r_q)
        c_reponses.append({"code": code, "reponse": r_q, "explication_audit": exp})
        check(f"EXP_C.{code}", r_q["statut"] == attendu and exp["valide"],
              f"statut={r_q['statut']} (attendu {attendu}) preuve_ok={exp['valide']}")
    resultats["experiences"]["C"] = c_reponses

    # ------------------------------------------------------------------
    # EXPERIENCE D — GENERALISATION SCELLEE
    # ------------------------------------------------------------------
    print("\n--- Experience D : Generalisation scellee ---")
    faits_app = [
        ("poodle", "est_un", "chien"),
        ("chien", "est_un", "canide"),
        ("canide", "possede_propriete", "crocs"),
        ("chien_sans_crocs", "est_un", "chien"),
        ("chien_sans_crocs", "ne_possede_pas_propriete", "crocs"),
    ]
    req_test = [
        ("poodle", "possede_propriete", "crocs"),
        ("chien_sans_crocs", "possede_propriete", "crocs"),
        ("robot", "possede_propriete", "crocs"),
    ]
    verites = {
        ("poodle", "possede_propriete", "crocs"): "VRAI",
        ("chien_sans_crocs", "possede_propriete", "crocs"): "FAUX",
        ("robot", "possede_propriete", "crocs"): "INCONNU",
    }
    res_d1 = executer_protocole_d(faits_app, req_test, verites)
    res_d2 = executer_protocole_d(list(reversed(faits_app)), req_test, verites)
    check("EXP_D.1 memoire fermee intacte", res_d1["memoire_intacte"],
          f"sha256={res_d1['empreinte_predictions_sha256'][:16]}...")
    check("EXP_D.2 0 faux positif", res_d1["metriques"]["faux_positifs"] == 0,
          f"metriques={res_d1['metriques']}")
    check("EXP_D.3 invariance permutation ordre",
          res_d1["metriques"] == res_d2["metriques"],
          f"normal={res_d1['metriques']['precision']} inverse={res_d2['metriques']['precision']}")
    resultats["experiences"]["D"] = res_d1

    # ------------------------------------------------------------------
    # EXPERIENCE E — EXPLICATIONS VERIFIABLES (test negatif)
    # ------------------------------------------------------------------
    print("\n--- Experience E : Auditeur d'explications ---")
    fausse_rep = {
        "statut": "DEDUIT",
        "regle": "REGLE_INVENTEE",
        "premices": ["FAIT_INEXISTANT_999"],
    }
    audit_faux = verifier_explication(acq, fausse_rep)
    check("EXP_E.1 rejet preuve inventee",
          audit_faux["valide"] is False and len(audit_faux["anomalies"]) == 2,
          f"anomalies={audit_faux['anomalies']}")
    resultats["experiences"]["E"] = {"test_negatif_preuve_inventee": audit_faux}

    # ------------------------------------------------------------------
    # BILAN
    # ------------------------------------------------------------------
    duree_ms = round((time.perf_counter() - debut) * 1000, 2)
    ok = sum(1 for c in checks if c["resultat"] == "REUSSI")
    tot = len(checks)
    resultats["checks"] = checks
    resultats["ok"] = ok
    resultats["total"] = tot
    resultats["duree_ms"] = duree_ms
    with open(os.path.join(DOSSIER, "RESULTATS_EXPERIMENTAUX_V26.json"), "w", encoding="utf-8") as f:
        json.dump(resultats, f, ensure_ascii=False, indent=2)
    print(f"\nBILAN MEC-LLM V26 : {ok}/{tot} ({duree_ms} ms)")
    return resultats


if __name__ == "__main__":
    r = executer_tout()
    sys.exit(0 if r["ok"] == r["total"] else 1)
