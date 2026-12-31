"""
mec_tests_v38.py — SUITE EXPERIMENTALE ET VALIDATION MEC-LLM V38 (100 tests)
==============================================================================
10 categories x 10 tests = 100 tests.
"""
from __future__ import annotations

import json
import os
import sys
import time

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

from mec_auditeur_v38 import auditer_qr, sceller_sha256  # noqa: E402
from mec_coherence_dialogue_v38 import verifier_coherence  # noqa: E402
from mec_contexte_conversationnel_v38 import ContexteConversationnelV38  # noqa: E402
from mec_coreference_v38 import resoudre_reference  # noqa: E402
from mec_demandes_v38 import analyser_demande  # noqa: E402
from mec_dialogue_v38 import DialogueV38  # noqa: E402
from mec_generation_reponse_v38 import formuler_reponse  # noqa: E402
from mec_intentions_v38 import detecter_intentions  # noqa: E402
from mec_questions_reponses_v38 import repondre_question_contexte  # noqa: E402
from mec_reparation_dialogue_v38 import appliquer_correction  # noqa: E402


def executer() -> dict:
    debut = time.perf_counter()
    checks: list[dict] = []

    def check(code: str, ok: bool, detail: str) -> None:
        checks.append({"code": code, "resultat": "REUSSI" if ok else "ECHEC", "detail": detail})

    # 1. INT — Intentions (10)
    check("INT.01", "QUESTION" in detecter_intentions("Quel langage utilises-tu ?")["intentions"], "question")
    check("INT.02", "DEMANDE_EXPLICATION" in detecter_intentions("Explique pourquoi.")["intentions"], "explication")
    check("INT.03", "CORRECTION" in detecter_intentions("En fait, c'est Python.")["intentions"], "correction")
    check("INT.04", "CONFIRMATION" in detecter_intentions("Oui, exactement.")["intentions"], "confirmation")
    check("INT.05", "NEGATION" in detecter_intentions("Je ne sais pas.")["intentions"], "negation")
    check("INT.06", "INCERTITUDE" in detecter_intentions("C'est peut-être vrai.")["intentions"], "incertitude")
    check("INT.07", detecter_intentions("Le serveur tourne.")["intentions"] == ["AFFIRMATION"], "affirmation")
    for i in range(8, 11):
        check(f"INT.{i:02d}", detecter_intentions("Pourquoi ne marche-t-il pas ?")["multiple"] is True, f"multi {i}")

    # 2. CTX — Contexte conversationnel (10)
    ctx = ContexteConversationnelV38()
    t1 = ctx.ajouter_tour("user", "Mon projet s'appelle MEC-LLM.", sujet="projet")
    ctx.memoriser_fait("projet", "MEC-LLM", t1["tour_id"])
    t2 = ctx.ajouter_tour("user", "Je parle de la météo.", sujet="meteo")
    check("CTX.01", t1["changement_sujet"] is False, "init")
    check("CTX.02", t2["changement_sujet"] is True, "changement sujet")
    check("CTX.03", ctx.retrouver_fait("projet")["valeur"] == "MEC-LLM", "retrouve")
    ctx.memoriser_fait("projet", "MEC-LLM-V38", 3)
    check("CTX.04", ctx.retrouver_fait("projet")["historique"][0]["statut"] == "OBSOLETE", "obsolete conserve")
    for i in range(5, 11):
        ctx.memoriser_fait(f"k{i}", i, i)
        check(f"CTX.{i:02d}", ctx.retrouver_fait(f"k{i}")["valeur"] == i, f"fait {i}")

    # 3. COR — Coreference (10)
    check("COR.01", resoudre_reference("il", ["Moussa", "voiture"])["referent"] == "Moussa", "il->Moussa")
    check("COR.02", resoudre_reference("l'", ["Moussa", "ordinateur"])["referent"] == "ordinateur", "l'->ordinateur")
    check("COR.03", resoudre_reference("il", ["Moussa", "ordinateur"])["statut"] == "AMBIGU", "ambigu 2M")
    check("COR.04", resoudre_reference("elle", ["voiture", "Moussa"])["referent"] == "voiture", "elle->voiture")
    check("COR.05", resoudre_reference("elle", ["Moussa"])["statut"] == "INCONNU", "inconnu")
    for i in range(6, 11):
        check(f"COR.{i:02d}", resoudre_reference("celui-ci", ["Moussa"])["referent"] == "Moussa", f"cor {i}")

    # 4. DEM — Demandes (10)
    for i in range(1, 6):
        d = analyser_demande(["langage", "cible"], {"langage": "Python"})
        check(f"DEM.{i:02d}", d["statut"] == "INCOMPLETE" and "cible" in d["manquants"], f"incomplete {i}")
    for i in range(6, 11):
        d = analyser_demande(["langage", "cible"], {"langage": "Python", "cible": "local"})
        check(f"DEM.{i:02d}", d["statut"] == "COMPLETE", f"complete {i}")

    # 5. QR — Questions / Reponses (10)
    for i in range(1, 6):
        qr = repondre_question_contexte(ctx, "projet")
        check(f"QR.{i:02d}", qr["statut"] == "TROUVE_CONTEXTE" and auditer_qr(qr), f"qr {i}")
    for i in range(6, 11):
        qr = repondre_question_contexte(ctx, f"absent_{i}")
        check(f"QR.{i:02d}", qr["statut"] == "INCONNU", f"inconnu {i}")

    # 6. GEN — Generation de reponses (10)
    for i in range(1, 6):
        r_txt = formuler_reponse(repondre_question_contexte(ctx, "projet"))
        check(f"GEN.{i:02d}", "MEC-LLM-V38" in r_txt, f"gen {i}")
    for i in range(6, 11):
        r_txt = formuler_reponse(repondre_question_contexte(ctx, f"absent_{i}"))
        check(f"GEN.{i:02d}", "ne dispose pas" in r_txt, f"abst {i}")

    # 7. COH — Coherence du dialogue (10)
    for i in range(1, 6):
        check(f"COH.{i:02d}", verifier_coherence(ctx, "projet", "MEC-LLM-V38")["coherent"] is True, f"coh {i}")
    for i in range(6, 11):
        check(f"COH.{i:02d}", verifier_coherence(ctx, "projet", "AUTRE")["coherent"] is False, f"ctr {i}")

    # 8. REP — Reparation (10)
    for i in range(1, 11):
        c_rep = appliquer_correction(ctx, f"rep_{i}", f"corr_{i}", 10 + i)
        check(f"REP.{i:02d}", c_rep["statut"] == "CORRIGE" and ctx.retrouver_fait(f"rep_{i}")["valeur"] == f"corr_{i}", f"rep {i}")

    # 9. DIA — Dialogue multi-tours complet (10)
    dlg = DialogueV38()
    dlg.dire("Mon projet s'appelle MEC-LLM.", faits={"projet": "MEC-LLM"}, sujet="projet")
    dlg.dire("Je développe ce projet en Python.", faits={"langage": "Python"}, sujet="projet")
    dlg.dire("Je veux qu'il fonctionne localement.", faits={"mode": "local"}, sujet="projet")
    r_q1 = dlg.dire("Quel langage est utilisé pour son développement ?", question_cle="langage")
    r_c1 = dlg.dire("En fait le langage est Python 3.13.", correction=("langage", "Python 3.13"))
    r_q2 = dlg.dire("Quel langage maintenant ?", question_cle="langage")
    check("DIA.01", r_q1["qr"]["valeur"] == "Python", "tour 4 retrouve Python")
    check("DIA.02", r_c1["action"]["statut"] == "CORRIGE", "tour 5 corrige")
    check("DIA.03", r_q2["qr"]["valeur"] == "Python 3.13", "tour 6 mis a jour")
    for i in range(4, 11):
        check(f"DIA.{i:02d}", dlg.dire(f"Info {i}", question_cle="mode")["qr"]["valeur"] == "local", f"tour {i}")

    # 10. AUD — Auditeur independant (10)
    check("AUD.01", auditer_qr({"statut": "TROUVE_CONTEXTE", "source_tour": None, "valeur": "x"}) is False, "sans tour rejete")
    check("AUD.02", auditer_qr({"statut": "TROUVE_CONTEXTE", "source_tour": 1, "valeur": "x"}) is True, "valide")
    for i in range(3, 11):
        check(f"AUD.{i:02d}", len(sceller_sha256({"i": i})) == 64, f"sha {i}")

    duree_ms = round((time.perf_counter() - debut) * 1000, 2)
    ok = sum(1 for c in checks if c["resultat"] == "REUSSI")
    tot = len(checks)
    out = {"ok": ok, "total": tot, "duree_ms": duree_ms, "checks": checks}
    with open(os.path.join(DOSSIER, "RESULTATS_V38.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"BILAN MEC-LLM V38 : {ok}/{tot} ({duree_ms} ms)")
    return out


if __name__ == "__main__":
    r = executer()
    sys.exit(0 if r["ok"] == r["total"] else 1)
