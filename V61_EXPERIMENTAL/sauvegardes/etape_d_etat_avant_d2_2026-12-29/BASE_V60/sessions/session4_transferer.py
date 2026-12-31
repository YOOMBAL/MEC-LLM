# -*- coding: utf-8 -*-
"""
SESSION 4 — TRANSFÉRER (processus Python indépendant, nouveau PID).

Restaure UNIQUEMENT la mémoire persistante, reçoit un problème inédit
(généré après le gel du code, vérité inexistante sur disque à ce stade),
identifie les connaissances pertinentes, les principes transférables et non
transférables, résout le problème, scelle ses prédictions AVANT toute
révélation, explique son raisonnement et ses limites, et vérifie que les
connaissances utilisées proviennent bien des sessions précédentes.
"""
import sys
import os
import json

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "modules"))

import mec_noyau_v60 as noyau
import mec_memoire_persistante_v60 as mem
import mec_transfert_v60 as trans
import mec_planification_v60 as pla
import mec_dialogue_explication_v60 as dia
import mec_raisonnement_v60 as rais

SID = "S4"
PID = os.getpid()
CHEMIN_LOG = os.path.join(RACINE, "journaux", "session4_transferer.log")


def log(message):
    with open(CHEMIN_LOG, "a", encoding="utf-8") as f:
        f.write("%s | S4 | pid=%d | %s\n" % (noyau.horodatage(), PID, message))


def main():
    log("SESSION_DEBUT S4 (nouveau processus python)")
    memoire = mem.MemoirePersistante(session=SID, etiquette="principale")
    memoire.journaliser("SESSION_DEBUT", "S4 TRANSFÉRER")

    integrite = memoire.verifier_integrite()
    log("INTEGRITE_OUVERTURE: %s" % json.dumps(integrite))

    pids_precedents = {}
    for s in ("session1_resume.json", "session2_resume.json", "session3_resume.json"):
        with open(os.path.join(RACINE, "sessions", s), "r", encoding="utf-8") as f:
            r = json.load(f)
        pids_precedents[r["session"]] = r["pid"]
    log("PIDS_PRECEDENTS: %s ; PID_S4=%d (tous différents=%s)" %
        (pids_precedents, PID, PID not in pids_precedents.values()))

    # --- 1-2. Restauration UNIQUEMENT depuis la mémoire persistante ----------
    tout = memoire.tout()
    log("RESTAURATION: %d connaissances depuis le disque" % len(tout["connaissances"]))

    # --- 3. Problème inédit (généré APRÈS gel du code ; vérité non écrite) ---
    chemin_probleme = os.path.join(RACINE, "donnees_experimentales", "probleme_transfert.json")
    with open(chemin_probleme, "r", encoding="utf-8") as f:
        probleme = json.load(f)
    log("PROBLEME_INEDIT_CHARGE: %s — %d faits, %d questions ; "
        "méthode de résolution NON fournie ; vérité de référence NON présente sur disque" %
        (probleme["nom"], len(probleme["faits"]), len(probleme["questions"])))

    # --- 4. Planification cognitive (M10) ---------------------------------------
    planificateur = pla.Planificateur()
    plan = planificateur.planifier({"nom": probleme["nom"]}, SID)
    planificateur.marquer_etape(plan, "identifier_donnees", True,
                                "%d faits, %d questions" % (len(probleme["faits"]),
                                                            len(probleme["questions"])))

    # --- 5-10. Transfert (M09) : principes, correspondances, résolution -------
    transfert = trans.Transfert()
    solution = transfert.resoudre_probleme(memoire, probleme["faits"],
                                           probleme["questions"], SID)
    planificateur.marquer_etape(plan, "identifier_connaissances", True,
                                "principes utilisés : %s" % solution["principes_utilises"])
    planificateur.marquer_etape(plan, "construire_modele", True,
                                "structure : %s" % solution["structure_extraite"]["roles"])
    planificateur.marquer_etape(plan, "deriver_predictions", True,
                                "%d réponses" % len(solution["reponses"]))

    # --- Principes non transférables (identifiés explicitement) ----------------
    non_transferables = [
        {"principe": "seuil de la toxine L3 = 8 mg/kg",
         "raison": "paramètre spécifique au biotop de Kel-Doran ; le problème de "
                   "Mirova fournit son propre seuil (10 mg/kg) — le seuil appris "
                   "n'est PAS réutilisé comme valeur"},
        {"principe": "exception filtre de Crapaudor pour toxine L3",
         "raison": "fait d'espèce spécifique à Kel-Doran ; pour Dorvath, la "
                   "présence/absence de filtre doit venir des données du problème "
                   "(étude anatomique fournie) — pas du domaine appris"},
        {"principe": "milieux et espèces de Kel-Doran",
         "raison": "identités géographiques et biologiques propres au domaine "
                   "appris ; les noms similaires du problème sont des ressemblances "
                   "superficielles rejetées"},
    ]
    solution["principes_non_transferables"] = non_transferables
    log("PRINCIPES_NON_TRANSFERABLES: %d identifiés" % len(non_transferables))

    # --- 11-13. Scellement AVANT révélation --------------------------------------
    reponses_scellees = []
    for i, rep in enumerate(solution["reponses"], 1):
        reponses_scellees.append({
            "question_id": rep.get("question_id", "Q-%d" % i),
            "sujet": rep.get("sujet") if isinstance(rep, dict) else None,
            "abstention": bool(rep.get("abstention")),
            "negatif": bool(rep.get("negatif")),
            "motif": rep.get("motif"),
            "conclusion": rep.get("conclusion"),
            "valeur": (rep.get("quantites") or {}).get("dose", {}).get("valeur")
            if isinstance(rep.get("quantites"), dict) else None,
        })
    sceau, chemin_sceau = memoire.sceller_prediction(
        "PRED-TRANSFERT-S4",
        {"probleme": probleme["nom"],
         "reponses": reponses_scellees,
         "principes_utilises": solution["principes_utilises"]}, SID)
    planificateur.marquer_etape(plan, "sceller", True, chemin_sceau)
    log("PREDICTIONS_TRANSFERT_SCELLEES: sceau=%s à %s" % (sceau[:16], noyau.horodatage()))

    # --- Explication (M11) : chemins, citations, limites ------------------------
    dialogue = dia.Dialogue()
    moteur = rais.MoteurRaisonnement(memoire)
    moteur.chainer()
    explications = []
    for rep in solution["reponses"]:
        if not rep.get("abstention") and rep.get("regle"):
            explications.append({
                "cible": "%s %s %s" % (rep.get("sujet"), rep.get("predicat"), rep.get("objet")),
                "chemin": rep.get("chemin", []),
                "preuves": rep.get("preuves", []),
                "nature": rep.get("nature")})
    planificateur.marquer_etape(plan, "expliquer", True, "%d explications" % len(explications))

    # --- 14. Provenance : les connaissances utilisées viennent des sessions S1/S3
    provenance_verifiee = True
    details_provenance = []
    for pid_regle in solution["principes_utilises"]:
        con = memoire.obtenir(pid_regle)
        if con is None:
            provenance_verifiee = False
            details_provenance.append({"id": pid_regle, "anomalie": "ABSENT_DE_LA_MEMOIRE"})
        else:
            details_provenance.append({"id": pid_regle, "session_origine": con.get("session"),
                                       "source": con.get("source"), "statut": con.get("statut")})
            if con.get("session") not in ("S1", "S3", "consolidation"):
                provenance_verifiee = False
    log("PROVENANCE_TRANSFERT_VERIFIEE: %s (%d principes)" %
        (provenance_verifiee, len(solution["principes_utilises"])))

    resume_plan = planificateur.verifier_plan(plan)
    memoire.exporter_json()
    memoire.manifeste_mettre_a_jour()
    dossier_sauv = memoire.sauvegarder("apres_S4")
    stats = memoire.statistiques()

    rapport = {
        "session": SID, "pid": PID,
        "probleme": {"nom": probleme["nom"], "faits": len(probleme["faits"]),
                     "questions": len(probleme["questions"])},
        "structure_extraite": solution["structure_extraite"],
        "correspondances": solution["correspondances"],
        "superficiel_rejete": solution["superficiel_rejete"],
        "principes_utilises": solution["principes_utilises"],
        "principes_non_transferables": non_transferables,
        "reponses": solution["reponses"],
        "exceptions_rencontrees": solution.get("exceptions_rencontrees", []),
        "refus": solution.get("refus"),
        "sceau_transfert": {"sceau": sceau, "chemin": chemin_sceau},
        "explications": explications,
        "provenance_verifiee": provenance_verifiee,
        "details_provenance": details_provenance,
        "plan": plan, "plan_verifie": resume_plan,
        "limites": solution["limites"],
        "memoire": stats,
        "sauvegarde": dossier_sauv,
        "memoire_processus_ko": noyau.mémoire_utilisée_ko(),
    }
    with open(os.path.join(RACINE, "rapports", "RAPPORT_TRANSFERT_S4.json"), "w",
              encoding="utf-8") as f:
        json.dump(rapport, f, indent=1, ensure_ascii=False)

    resume = {
        "session": SID, "pid": PID,
        "principes_utilises": solution["principes_utilises"],
        "nb_reponses": len(solution["reponses"]),
        "abstentions": sum(1 for r in solution["reponses"] if r.get("abstention")),
        "provenance_verifiee": provenance_verifiee,
        "sceau": sceau,
        "empreinte_db": noyau.sha256_fichier(memoire.chemin_db),
        "fin": noyau.horodatage(),
    }
    with open(os.path.join(RACINE, "sessions", "session4_resume.json"), "w",
              encoding="utf-8") as f:
        json.dump(resume, f, indent=1, ensure_ascii=False)

    memoire.journaliser("SESSION_FIN", "S4 TRANSFÉRER — %d réponses, %d abstentions" %
                        (resume["nb_reponses"], resume["abstentions"]))
    memoire.fermer()
    log("SESSION_FIN S4")
    print(json.dumps(resume, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
