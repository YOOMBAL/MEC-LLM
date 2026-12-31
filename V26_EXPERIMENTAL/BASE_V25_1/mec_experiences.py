"""
mec_experiences.py — VERSION V25
================================
Execution reelle du protocole V25.

Produit :
  - JOURNAL_EXECUTION.txt
  - RESULTATS_V25.json

Etapes :
  1. Tests de corrections F1/F2/F3c/F5 (ensemble + individuel + redemarrage)
  2. Experiences d induction sur les 6 jeux de donnees
  3. Evaluation par l'evaluateur independant
  4. Verification independante (mec_verification.py)
"""

from __future__ import annotations

import json
import os
import platform
import sys
import time
import tracemalloc
from typing import Any, Callable

from mec_moteur_experimental import (
    JournalExecution,
    MoteurExperimental,
    ResultatExperience,
)
from mec_tests_corrections import executer as executer_tests_corrections
from mec_evaluateur_independant import EvaluateurIndependant, evaluer_jeu


DOSSIER = os.path.dirname(os.path.abspath(__file__))
DOSSIER_DONNEES = os.path.join(DOSSIER, "DONNEES")


def _maintenant() -> str:
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).isoformat()


def _mesurer(fonction: Callable[[], Any]) -> tuple[Any, float, float]:
    tracemalloc.start()
    depart = time.perf_counter()
    resultat = fonction()
    duree = time.perf_counter() - depart
    _, pic = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return resultat, duree, pic / (1024 * 1024)


def _verifie(res: ResultatExperience, condition: bool, libelle: str,
             journal: JournalExecution) -> bool:
    res.tests_realises += 1
    if condition:
        res.tests_reussis += 1
        journal.ecrire(f"  [REUSSI] {libelle}")
    else:
        res.tests_echoues += 1
        res.details.append({"test": libelle, "statut": "ECHOUE"})
        journal.ecrire(f"  [ECHOUE] {libelle}")
    return condition


def _conclure(res: ResultatExperience, attendu: int,
              journal: JournalExecution) -> None:
    res.resultat = ("REUSSI" if (res.tests_echoues == 0
                                 and res.tests_reussis >= attendu)
                    else "ECHOUE" if res.tests_echoues else "NON_CONCLUANT")
    journal.ecrire(
        f"  => {res.nom}: {res.resultat} ({res.tests_reussis}/"
        f"{res.tests_realises} reussis, {res.tests_echoues} echoues)")


def _charger_jeu(nom: str) -> dict[str, Any]:
    return json.load(open(os.path.join(DOSSIER_DONNEES, nom),
                          encoding="utf-8"))


def _preparer_moteur(jeu: dict[str, Any]) -> MoteurExperimental:
    """Enregistre la hierarchie (faits acquires) puis retourne le moteur."""
    m = MoteurExperimental()
    for sujet, relation, objet in jeu["hierarchie"]:
        try:
            m.apprendre(sujet, relation, objet, f"hierarchie_{jeu['id']}")
        except Exception:
            pass
    return m


# ==========================================================================
# ETAPE 1 — Tests de corrections
# ==========================================================================

def etape_corrections(journal: JournalExecution) -> dict[str, Any]:
    journal.ecrire("")
    journal.ecrire("=" * 78)
    journal.ecrire("ETAPE 1 — TESTS DE CORRECTIONS F1 / F2 / F3c / F5")
    journal.ecrire("=" * 78)

    # 1a. ensemble
    (ensemble, duree_e, pic_e) = _mesurer(
        lambda: executer_tests_corrections(None, journal))
    # 1b. individuels
    from mec_tests_corrections import REGISTRE
    (individuels, duree_i, pic_i) = _mesurer(lambda: [
        executer_tests_corrections(identifiant, journal)
        for identifiant, _, _, _ in REGISTRE
    ])

    # 1c. apres redemarrage : les tests F1.5, F3.5, G.9 impliquent des
    # sous-processus ; on les rejoue explicitement ici.
    (redemarrage, duree_r, _) = _mesurer(lambda: [
        executer_tests_corrections(i, journal)
        for i in ("F1.5", "F3.5", "G.9", "F5.6")
    ])

    bilan = ensemble["bilan"]
    resultat = {
        "ensemble": ensemble["bilan"],
        "individuels": individuels[-1]["bilan"] if individuels else {},
        "redemarrage": redemarrage[-1]["bilan"] if redemarrage else {},
        "temps_ensemble_s": round(duree_e, 6),
        "temps_individuels_s": round(duree_i, 6),
        "temps_redemarrage_s": round(duree_r, 6),
        "pic_memoire_mo": round(max(pic_e, pic_i), 3),
    }
    journal.ecrire(f"  Ensemble    : {ensemble['bilan']}")
    journal.ecrire(f"  Individuels : {resultat['individuels']}")
    journal.ecrire(f"  Redemarrage : {resultat['redemarrage']}")
    ok = (ensemble["bilan"].get("ECHOUE", 0) == 0
          and ensemble["bilan"].get("NON_CONCLUANT", 0) == 0
          and ensemble["bilan"].get("REUSSI", 0) == 35)
    journal.ecrire(f"  => TESTS CORRECTIONS : {'OK' if ok else 'ECHEC'}")
    return {"resultats": resultat, "ok": ok, "bilan": bilan}


# ==========================================================================
# ETAPE 2 — Experiences d induction
# ==========================================================================

def experience_induction(jeu: dict[str, Any], journal: JournalExecution
                         ) -> tuple[ResultatExperience, list[dict[str, Any]], dict]:
    res = ResultatExperience(f"EXP_{jeu['id']}")
    journal.ecrire("")
    journal.ecrire("=" * 78)
    journal.ecrire(f"EXPERIENCE INDUCTION — {jeu['id']} : {jeu['description']}")
    journal.ecrire("=" * 78)

    moteur = _preparer_moteur(jeu)
    (candidates, duree, pic) = _mesurer(
        lambda: moteur.proposer_regles(jeu["observations"],
                                       origine=f"jeu_{jeu['id']}"))

    journal.ecrire(f"  Observations : {len(jeu['observations'])}")
    journal.ecrire(f"  Candidates   : {len(candidates)}")
    for c in candidates:
        journal.ecrire(
            f"    {c.id} [{c.statut}] {c.classe} --{c.relation}--> {c.objet} "
            f"| support={c.support} couverture={c.couverture} "
            f"precision={c.precision:.2f} contre-exemples={c.contre_exemples}")

    # --- test sur donnees inconnues (AVANT les verifications specifiques) ---
    # Les observations de test sont enregistrees comme faits observes :
    # c'est la realite contre laquelle les candidates sont mesurees.
    test_resultat = {}
    if jeu.get("observations_test"):
        obs_test = jeu["observations_test"]
        # enregistrer la hierarchie de test (nouveaux sujets)
        for obs in obs_test:
            if obs["relation"] == "est_un":
                try:
                    moteur.apprendre(obs["sujet"], obs["relation"],
                                     obs["objet"], f"test_{jeu['id']}")
                except Exception:
                    pass
        for c in candidates:
            if c.statut in ("HYPOTHESE", "PARTIELLE"):
                test_resultat[c.id] = moteur.tester_candidate(c.id, obs_test)
                journal.ecrire(
                    f"    TEST {c.id}: {test_resultat[c.id]['metriques']}")

    # --- tests sur les candidats ---
    attendu = jeu.get("attendu", {})
    statuts = [c.statut for c in candidates]

    if jeu["id"] == "J1":
        _verifie(res, len(candidates) >= 1, "au moins une candidate", journal)
        meilleures = [c for c in candidates if c.objet == "poil"]
        _verifie(res, len(meilleures) == 1, "une candidate pour 'poil'", journal)
        if meilleures:
            c = meilleures[0]
            _verifie(res, c.statut == "HYPOTHESE",
                     f"candidate poil = {c.statut}", journal)
            _verifie(res, c.classe == "mammifère",
                     f"classe = {c.classe}", journal)
            _verifie(res, c.precision == 1.0,
                     f"precision = {c.precision}", journal)
        _verifie(res, all(c.statut != "VALIDE" for c in candidates),
                 "aucune candidate auto-validee", journal)

    if jeu["id"] == "J2":
        _verifie(res, len(candidates) >= 1, "candidate presente", journal)
        if candidates:
            c = candidates[0]
            _verifie(res, c.statut in ("PARTIELLE", "REFUTEE"),
                     f"statut avec exception = {c.statut}", journal)
            _verifie(res, len(c.contre_exemples) >= 1,
                     f"contre-exemple detecte: {c.contre_exemples}", journal)

    if jeu["id"] == "J3":
        diags = moteur.diagnostics()
        _verifie(res, len(diags) >= 1,
                 f"contradiction detectee: {len(diags)}", journal)
        _verifie(res, any(c.statut in ("PARTIELLE", "REFUTEE")
                          for c in candidates),
                 "candidate non certaine malgre repetitions", journal)

    if jeu["id"] == "J4":
        _verifie(res, len(candidates) >= 1, "candidates produites", journal)
        _verifie(res, all(c.statut in ("INSUFFISANT", "A_VERIFIER")
                          for c in candidates),
                 f"statuts {statuts} (aucune hypothese certaine)", journal)

    if jeu["id"] == "J5":
        _verifie(res, len(candidates) == 1, "une seule candidate", journal)
        if candidates:
            _verifie(res, candidates[0].statut == "INSUFFISANT",
                     f"statut = {candidates[0].statut}", journal)

    if jeu["id"] == "J6":
        _verifie(res, len(candidates) >= 1, "candidate produite", journal)
        if candidates:
            c = candidates[0]
            _verifie(res, c.statut == "HYPOTHESE",
                     f"candidate = {c.statut}", journal)
            _verifie(res, c.classe == "canide", f"classe = {c.classe}", journal)
        # le test sur donnees inconnues doit etre mesure
        if candidates and candidates[0].id in test_resultat:
            metriques = test_resultat[candidates[0].id]["metriques"]
            journal.ecrire(f"    METRIQUES TEST: {metriques}")
            _verifie(res, metriques["faux_positifs"] == 0,
                     f"faux positifs = {metriques['faux_positifs']}",
                     journal)
            _verifie(res, metriques["vrais_positifs"] >= 1,
                     f"vrais positifs = {metriques['vrais_positifs']}",
                     journal)
        # la negation de test cree une contradiction detectable
        diags = moteur.diagnostics()
        _verifie(res, len(diags) >= 1,
                 f"contradiction de test detectee: {len(diags)}", journal)

    res.mesures = {
        "jeu": jeu["id"],
        "observations": len(jeu["observations"]),
        "candidates": [c.en_dict() for c in candidates],
        "statuts": statuts,
        "temps_s": round(duree, 6),
        "pic_memoire_mo": round(pic, 3),
        "test": test_resultat,
        "etat_memoire": moteur.etat(),
    }
    _conclure(res, 1, journal)
    return res, [c.en_dict() for c in candidates], moteur.etat()


def experience_validation_humaine(journal: JournalExecution) -> ResultatExperience:
    """E7 — une candidate n est utilisable qu apres validation humaine."""
    res = ResultatExperience("EXP_VALIDATION_HUMAINE")
    journal.ecrire("")
    journal.ecrire("=" * 78)
    journal.ecrire("EXPERIENCE — VALIDATION HUMAINE (aucune validation automatique)")
    journal.ecrire("=" * 78)

    jeu = _charger_jeu("J6_test_generalisation.json")
    moteur = _preparer_moteur(jeu)
    candidates = moteur.proposer_regles(jeu["observations"],
                                        origine="jeu_J6")
    candidate = candidates[0]
    journal.ecrire(f"  Candidate {candidate.id}: {candidate.classe} "
                   f"--{candidate.relation}--> {candidate.objet} "
                   f"[{candidate.statut}]")

    # 1. sans validation : la regle ne doit PAS etre utilisable
    regles_avant = len(moteur.raisonnement.regles)
    p_avant = moteur.questionner("chien", "est_un", "canide")
    _verifie(res, len(moteur.raisonnement.regles) == regles_avant,
             "aucune regle creee sans validation", journal)

    # 2. tentative de validation automatique impossible
    _verifie(res, candidate.statut != "VALIDE",
             "candidate jamais auto-validee", journal)

    # 3. validation humaine explicite
    decision = moteur.valider_candidate(candidate.id, decideur="humain_V25",
                                         decision="VALIDE")
    journal.ecrire(f"  Decision: {decision}")
    regles_apres = len(moteur.raisonnement.regles)
    _verifie(res, regles_apres == regles_avant + 1,
             "regle creee apres validation humaine", journal)
    _verifie(res, candidate.validation_humaine is not None,
             "decision humaine tracee", journal)

    # 4. la regle est desormais utilisable
    #    (le fait 'chien est_un canide' doit exister : c'est l'observation
    #     qui permet d'appliquer la regle)
    moteur.apprendre("chien", "est_un", "canide", "observation_test_V25")
    regle_id = decision.get("regle_creée")
    _verifie(res, regle_id is not None, "identifiant de regle retourne", journal)
    if regle_id:
        p = moteur.raisonnement.appliquer_regle(regle_id, "chien")
        _verifie(res, p.statut == "DEDUIT",
                 f"application de la regle apres validation: {p.statut}", journal)

    # 5. une candidate refusée ne doit pas devenir une regle
    (d2, _, _) = _mesurer(lambda: moteur.valider_candidate(
        candidate.id, decideur="humain_V25", decision="REJETEE"))
    _verifie(res, d2.get("regle_creée") is None,
             "candidate rejetee sans creation de regle", journal)

    res.mesures = {"decision": decision,
                   "statut_final_candidate": candidate.statut}
    _conclure(res, 6, journal)
    return res


# ==========================================================================
# ETAPE 3 — Evaluateur independant
# ==========================================================================

def etape_evaluateur(journal: JournalExecution,
                     candidates_par_jeu: dict[str, list[dict[str, Any]]]
                     ) -> dict[str, Any]:
    journal.ecrire("")
    journal.ecrire("=" * 78)
    journal.ecrire("ETAPE 3 — EVALUATEUR INDEPENDANT")
    journal.ecrire("=" * 78)
    resultats = {}
    total_conformes = 0
    total_ecarts = 0
    for jeu_id, candidates in candidates_par_jeu.items():
        if not candidates:
            continue
        chemin = os.path.join(DOSSIER_DONNEES, f"{jeu_id}_"
                              + {"J1": "regularites_simples",
                                 "J2": "exceptions",
                                 "J3": "contradictoires",
                                 "J4": "sans_regularite",
                                 "J5": "insuffisant",
                                 "J6": "test_generalisation"}[jeu_id] + ".json")
        evaluation = evaluer_jeu(chemin, candidates)
        resultats[jeu_id] = evaluation
        total_conformes += evaluation["conformes"]
        total_ecarts += evaluation["ecarts"]
        journal.ecrire(f"  {jeu_id}: {evaluation['conformes']} conforme(s), "
                       f"{evaluation['ecarts']} ecart(s)")
        for ev in evaluation["evaluations"]:
            if ev["ecarts"]:
                journal.ecrire(f"    ECART {ev['candidate']}: {ev['ecarts']}")
    journal.ecrire(f"  TOTAL: {total_conformes} conforme(s), "
                   f"{total_ecarts} ecart(s)")
    return {"par_jeu": resultats, "conformes": total_conformes,
            "ecarts": total_ecarts}


# ==========================================================================
# Programme principal
# ==========================================================================

def executer(chemin_journal: str, chemin_json: str) -> dict[str, Any]:
    journal = JournalExecution(chemin_journal, mode="w")
    journal.ecrire("#" * 78)
    journal.ecrire("# MEC-LLM V25 — JOURNAL D'EXECUTION REEL")
    journal.ecrire(f"# Date (UTC) : {_maintenant()}")
    journal.ecrire(f"# Python     : {sys.version.split()[0]}")
    journal.ecrire(f"# Plateforme : {platform.platform()}")
    journal.ecrire(f"# Repertoire : {DOSSIER}")
    journal.ecrire("#" * 78)

    # --- etape 1 ---
    corrections = etape_corrections(journal)

    # --- etape 2 ---
    noms_jeux = ["J1_regularites_simples", "J2_exceptions",
                 "J3_contradictoires", "J4_sans_regularite",
                 "J5_insuffisant", "J6_test_generalisation"]
    experiences: dict[str, Any] = {}
    candidates_par_jeu: dict[str, list[dict[str, Any]]] = {}
    for nom in noms_jeux:
        jeu = _charger_jeu(f"{nom}.json")
        res, candidates, _ = experience_induction(jeu, journal)
        experiences[res.nom] = res.en_dict()
        candidates_par_jeu[jeu["id"]] = candidates

    res_val = experience_validation_humaine(journal)
    experiences[res_val.nom] = res_val.en_dict()

    # --- etape 3 ---
    evaluateur = etape_evaluateur(journal, candidates_par_jeu)

    # --- ecriture intermediaire (l etape 4 lit le fichier) ---
    intermediaire = {
        "version": "V25", "date_execution": _maintenant(),
        "environnement": {"python": sys.version.split()[0],
                         "plateforme": platform.platform(),
                         "systeme": platform.system(), "repertoire": DOSSIER,
                         "interprete": sys.executable},
        "corrections": corrections, "experiences": experiences,
        "evaluateur": evaluateur, "verification": None, "synthese": {},
    }
    with open(chemin_json, "w", encoding="utf-8") as descripteur:
        json.dump(intermediaire, descripteur, ensure_ascii=False, indent=2)

    # --- etape 4 : verification independante ---
    journal.ecrire("")
    journal.ecrire("=" * 78)
    journal.ecrire("ETAPE 4 — VERIFICATION INDEPENDANTE")
    journal.ecrire("=" * 78)
    from mec_verification import verifier as verifier_resultats
    verification = verifier_resultats(DOSSIER)
    for controle in verification["controles"]:
        journal.ecrire(f"  [{controle['resultat']}] {controle['controle']} "
                       f"— {controle['detail']}")
    journal.ecrire(f"  CONTROLES OK : {verification['controles_ok']}/"
                   f"{verification['nombre_controles']}")
    journal.ecrire(f"  VERDICT      : {verification['verdict']}")

    # --- synthese ---
    synthese = {
        "corrections_ok": corrections["ok"],
        "tests_corrections": corrections["bilan"],
        "experiences_reussies": sum(
            1 for e in experiences.values() if e["resultat"] == "REUSSI"),
        "experiences_echouees": sum(
            1 for e in experiences.values() if e["resultat"] == "ECHOUE"),
        "evaluateur_conformes": evaluateur["conformes"],
        "evaluateur_ecarts": evaluateur["ecarts"],
        "verification_ok": verification["controles_ok"],
        "verification_total": verification["nombre_controles"],
        "verification_verdict": verification["verdict"],
    }
    journal.ecrire("")
    journal.ecrire("#" * 78)
    journal.ecrire(f"# SYNTHESE : {synthese}")
    journal.ecrire("#" * 78)

    resultats = {
        "version": "V25",
        "date_execution": _maintenant(),
        "environnement": intermediaire["environnement"],
        "corrections": corrections,
        "experiences": experiences,
        "evaluateur": evaluateur,
        "verification": verification,
        "synthese": synthese,
    }
    with open(chemin_json, "w", encoding="utf-8") as descripteur:
        json.dump(resultats, descripteur, ensure_ascii=False, indent=2)
    return resultats


if __name__ == "__main__":
    resultats = executer(os.path.join(DOSSIER, "JOURNAL_EXECUTION.txt"),
                         os.path.join(DOSSIER, "RESULTATS_V25.json"))
    print(json.dumps(resultats["synthese"], ensure_ascii=False, indent=2))
    print("Journal  :", os.path.join(DOSSIER, "JOURNAL_EXECUTION.txt"))
    print("Resultats:", os.path.join(DOSSIER, "RESULTATS_V25.json"))
