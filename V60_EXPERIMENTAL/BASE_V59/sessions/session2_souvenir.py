# -*- coding: utf-8 -*-
"""
SESSION 2 — SE SOUVENIR (processus Python indépendant, nouveau PID).

Vérifie que MEC-LLM retrouve ses connaissances après extinction complète
du processus S1 :
  - PID différent de S1 (vérifié) ;
  - initialisation SANS mémoire temporaire héritée : la seule source est la
    mémoire persistante sur disque ;
  - vérification des empreintes du manifeste ;
  - restauration des concepts, faits, relations, règles ;
  - réponses à des questions inédites avec citations (ids + sources) ;
  - identification des informations inconnues ;
  - refus des réponses non démontrables.
Aucune connaissance de S1 n'est réinjectée par le code de test.
"""
import sys
import os
import json

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "modules"))

import mec_noyau_v59 as noyau
import mec_memoire_persistante_v59 as mem
import mec_raisonnement_v59 as rais
import mec_dialogue_explication_v59 as dia

SID = "S2"
PID = os.getpid()
CHEMIN_LOG = os.path.join(RACINE, "journaux", "session2_souvenir.log")


def log(message):
    with open(CHEMIN_LOG, "a", encoding="utf-8") as f:
        f.write("%s | S2 | pid=%d | %s\n" % (noyau.horodatage(), PID, message))


def main():
    log("SESSION_DEBUT S2 (nouveau processus python, mémoire RAM vide héritée : aucune)")
    memoire = mem.MemoirePersistante(session=SID, etiquette="principale")
    memoire.journaliser("SESSION_DEBUT", "S2 SE SOUVENIR")

    # --- 1-4. Nouveau processus + chargement EXCLUSIF depuis le disque -------
    integrite = memoire.verifier_integrite()
    log("INTEGRITE_OUVERTURE: %s" % json.dumps(integrite))
    if not integrite["ok"]:
        log("INCIDENT: intégrité mémoire KO à l'ouverture")
        print(json.dumps({"session": SID, "pid": PID, "incident": integrite}))
        return 2

    with open(os.path.join(RACINE, "sessions", "session1_resume.json"), "r",
              encoding="utf-8") as f:
        resume1 = json.load(f)
    pid_s1 = resume1["pid"]
    log("PID_S1=%d ; PID_S2=%d ; different=%s" % (pid_s1, PID, pid_s1 != PID))
    if pid_s1 == PID:
        log("INCIDENT: PID identique à S1 — violation du protocole")
        return 3

    # --- 5-9. Restauration depuis la mémoire persistante ---------------------
    tout = memoire.tout()
    par_type = {}
    for c in tout["connaissances"]:
        par_type[c["type"]] = par_type.get(c["type"], 0) + 1
    log("RESTAURATION: %d connaissances (%s)" % (len(tout["connaissances"]), par_type))
    log("RESTAURATION: historique=%d contradictions=%d" %
        (len(tout["historique"]), len(tout["contradictions"])))
    restauration_conforme = (len(tout["connaissances"]) == resume1["connaissances"])
    log("RESTAURATION_CONFORME_A_S1: %s (%d/%d)" %
        (restauration_conforme, len(tout["connaissances"]), resume1["connaissances"]))
    # L'empreinte du CONTENU restauré doit correspondre à celle enregistrée par S1
    empreinte_contenu_actuelle = noyau.sha256_texte(noyau.canon(memoire.tout()))
    log("EMPREINTE_CONTENU_VERIFIEE_CONTRE_S1: %s" %
        (empreinte_contenu_actuelle == resume1.get("empreinte_contenu")))

    # --- 10-13. Questions inédites, citations, inconnus, refus ----------------
    chemin_questions = os.path.join(RACINE, "donnees_experimentales", "questions_session2.json")
    with open(chemin_questions, "r", encoding="utf-8") as f:
        questions = json.load(f)
    dialogue = dia.Dialogue()
    moteur = rais.MoteurRaisonnement(memoire)
    moteur.chainer()
    log("CHAIGNAGE: %d dérivation(s)" % len(moteur.derives))

    reponses = []
    for qs in questions["questions_structurees"]:
        rep = dialogue.repondre(qs, memoire, moteur)
        rep["question_id"] = qs["id"]
        reponses.append(rep)
        if rep.get("abstention"):
            log("REFUS: %s motif=%s" % (qs["id"], rep.get("motif")))
        else:
            log("REPONSE: %s -> %s (nature=%s)" % (qs["id"], rep.get("reponse"), rep.get("nature")))
    # questions texte libre (compréhension structurée)
    reponses_texte = []
    for texte in questions["questions_texte"]:
        q = dialogue.comprendre(texte)
        rep = dialogue.repondre(q, memoire, moteur)
        rep["question_texte"] = texte
        reponses_texte.append({"question_texte": texte, "type": q.get("type"),
                               "reponse": rep.get("reponse"),
                               "abstention": rep.get("abstention"),
                               "motif": rep.get("motif"),
                               "citations": [c["id"] for c in rep.get("citations", [])]})
    inconnues = [r["question_id"] for r in reponses if r.get("abstention")]
    log("INFORMATIONS_INCONNUES: %s" % inconnues)

    resume = {
        "session": SID, "pid": PID,
        "pid_s1": pid_s1, "pid_different": pid_s1 != PID,
        "integrite_ouverture": integrite,
        "source_unique": "memoire_persistante (aucune réinjection par code)",
        "restauration": {"connaissances": len(tout["connaissances"]),
                         "par_type": par_type,
                         "historique": len(tout["historique"]),
                         "contradictions": len(tout["contradictions"]),
                         "conforme_s1": restauration_conforme,
                         "empreinte_contenu_verifiee":
                             empreinte_contenu_actuelle == resume1.get("empreinte_contenu")},
        "reponses_structurees": reponses,
        "reponses_texte_libre": reponses_texte,
        "informations_inconnues": inconnues,
        "memoire_processus_ko": noyau.mémoire_utilisée_ko(),
        "fin": noyau.horodatage(),
    }
    with open(os.path.join(RACINE, "sessions", "session2_resume.json"), "w",
              encoding="utf-8") as f:
        json.dump(resume, f, indent=1, ensure_ascii=False)

    memoire.journaliser("SESSION_FIN", "S2 SE SOUVENIR — %d questions, %d refus motivés" %
                        (len(reponses), len(inconnues)))
    memoire.fermer()
    log("SESSION_FIN S2 — processus sur le point de se terminer complètement")
    print(json.dumps({"session": SID, "pid": PID, "connaissances_restaurées":
                      len(tout["connaissances"]), "refus": len(inconnues)},
                     ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
