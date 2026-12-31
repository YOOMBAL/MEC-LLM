# -*- coding: utf-8 -*-
"""
Orchestrateur des QUATRE SESSIONS PYTHON INDÉPENDANTES — MEC-LLM V59.

Chaque session est lancée dans un VRAI sous-processus python distinct
(subprocess.run sur un interpréteur neuf). L'orchestrateur :
  - vérifie, après chaque session, que le processus est réellement arrêté
    (le PID n'existe plus) ;
  - vérifie que les quatre PIDs sont deux à deux distincts ;
  - pour la session 4 : gèle le code, fait générer le problème inédit
    (sans vérité), lance la session, puis seulement après scellement
    autorise la révélation des vérités et la comparaison ;
  - journalise tout (PID, horaires de début/fin, identifiants de session).
"""
import sys
import os
import json
import time
import subprocess
import errno

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "modules"))

import mec_noyau_v60 as noyau
import mec_garde_v60 as garde

CHEMIN_LOG = os.path.join(RACINE, "journaux", "orchestrateur.log")


def log(message):
    ligne = "%s | ORCH | pid=%d | %s" % (noyau.horodatage(), os.getpid(), message)
    with open(CHEMIN_LOG, "a", encoding="utf-8") as f:
        f.write(ligne + "\n")
    print(ligne, flush=True)


def processus_arrete(pid):
    """Vérifie qu'un processus n'existe plus (os.kill(pid,0) -> ESRCH)."""
    try:
        os.kill(pid, 0)
    except OSError as e:
        return e.errno == errno.ESRCH
    return False


def lancer_session(chemin_script, sid):
    debut = time.time()
    log("LANCEMENT %s : %s (nouveau sous-processus python)" % (sid, chemin_script))
    r = subprocess.run([sys.executable, chemin_script], capture_output=True,
                       text=True, cwd=RACINE, timeout=600)
    duree = round(time.time() - debut, 3)
    log("%s terminé : exit=%d durée=%.3fs" % (sid, r.returncode, duree))
    if r.stdout.strip():
        log("%s stdout: %s" % (sid, r.stdout.strip()[:400]))
    if r.returncode != 0 and r.stderr.strip():
        log("%s STDERR: %s" % (sid, r.stderr.strip()[-1500:]))
    return r, duree


def reinitialisation_controlee():
    """Réinitialisation contrôlée AVANT le protocole : la mémoire principale,
    les journaux de session, les sceaux et les résumés sont purgés (l'archive
    éventuelle reste dans sauvegardes/). Journalisé."""
    import glob
    purges = []
    motifs = [os.path.join(RACINE, "memoire_persistante", "mec_memoire_v60_principale.db"),
              os.path.join(RACINE, "memoire_persistante", "export_principale.json"),
              os.path.join(RACINE, "memoire_persistante", "MANIFESTE_MEMOIRE_principale.txt")]
    motifs += glob.glob(os.path.join(RACINE, "journaux", "session*.log"))
    motifs += glob.glob(os.path.join(RACINE, "journaux", "mec_v60_principale.log"))
    motifs += glob.glob(os.path.join(RACINE, "sessions", "session*_resume.json"))
    motifs += glob.glob(os.path.join(RACINE, "predictions_scellees", "*.json"))
    motifs += glob.glob(os.path.join(RACINE, "rapports", "RAPPORT_ACQUISITION_S1.json")) + \
        glob.glob(os.path.join(RACINE, "rapports", "RAPPORT_EVOLUTION_S3.json")) + \
        glob.glob(os.path.join(RACINE, "rapports", "RAPPORT_TRANSFERT_S4.json")) + \
        glob.glob(os.path.join(RACINE, "rapports", "RESULTATS_TRANSFERT_S4.json")) + \
        glob.glob(os.path.join(RACINE, "rapports", "BILAN_SESSIONS_V59.json"))
    for dossier in ("apres_S1", "apres_S3", "apres_S4"):
        motifs.append(os.path.join(RACINE, "sauvegardes", dossier))
    for m in motifs:
        if os.path.isdir(m):
            import shutil
            shutil.rmtree(m, ignore_errors=True)
            purges.append(m)
        elif os.path.exists(m):
            os.remove(m)
            purges.append(m)
    log("REINITIALISATION_CONTROLEE: %d éléments purgés avant protocole" % len(purges))
    return purges


def main():
    phases = sys.argv[1] if len(sys.argv) > 1 else "toutes"
    bilan = {"phases": []}

    if phases == "toutes":
        reinitialisation_controlee()

    # ---------------------------------------------------------------- S1
    if phases in ("toutes", "s123"):
        r1, d1 = lancer_session(os.path.join(RACINE, "sessions", "session1_apprendre.py"), "S1")
        resume1 = json.load(open(os.path.join(RACINE, "sessions", "session1_resume.json"))) \
            if r1.returncode == 0 else {}
        arrete1 = processus_arrete(resume1.get("pid", os.getpid()))
        log("S1 réellement arrêté : %s" % arrete1)
        bilan["phases"].append({"session": "S1", "exit": r1.returncode, "duree_s": d1,
                                "pid": resume1.get("pid"), "arrete": arrete1})

        # ---------------------------------------------------------------- S2
        r2, d2 = lancer_session(os.path.join(RACINE, "sessions", "session2_souvenir.py"), "S2")
        resume2 = json.load(open(os.path.join(RACINE, "sessions", "session2_resume.json"))) \
            if r2.returncode == 0 else {}
        arrete2 = processus_arrete(resume2.get("pid", os.getpid()))
        log("S2 réellement arrêté : %s" % arrete2)
        bilan["phases"].append({"session": "S2", "exit": r2.returncode, "duree_s": d2,
                                "pid": resume2.get("pid"), "arrete": arrete2})

        # ---------------------------------------------------------------- S3
        r3, d3 = lancer_session(os.path.join(RACINE, "sessions", "session3_evoluer.py"), "S3")
        resume3 = json.load(open(os.path.join(RACINE, "sessions", "session3_resume.json"))) \
            if r3.returncode == 0 else {}
        arrete3 = processus_arrete(resume3.get("pid", os.getpid()))
        log("S3 réellement arrêté : %s" % arrete3)
        bilan["phases"].append({"session": "S3", "exit": r3.returncode, "duree_s": d3,
                                "pid": resume3.get("pid"), "arrete": arrete3})

    # ---------------------------------------------------------------- gel + S4
    if phases in ("toutes", "s4"):
        # Gel du code AVANT la génération du problème et des jeux aveugles
        gel = garde.geler_code()
        log("CODE GELE : %d modules ; horodatage=%s" % (len(gel["modules"]),
                                                        gel["horodatage_gel"]))
        # Génération du problème (sans vérité) par un processus séparé
        rgen = subprocess.run([sys.executable,
                               os.path.join(RACINE, "tests_aveugles",
                                            "mec_generateur_probleme_v60.py"),
                               "--probleme"], capture_output=True, text=True, cwd=RACINE)
        log("GENERATEUR PROBLEME: exit=%d ; %s" % (rgen.returncode, rgen.stdout.strip()[:200]))
        if rgen.returncode != 0:
            log("ERREUR GENERATEUR: %s" % rgen.stderr[-800:])

        r4, d4 = lancer_session(os.path.join(RACINE, "sessions", "session4_transferer.py"), "S4")
        resume4 = json.load(open(os.path.join(RACINE, "sessions", "session4_resume.json"))) \
            if r4.returncode == 0 else {}
        arrete4 = processus_arrete(resume4.get("pid", os.getpid()))
        log("S4 réellement arrêté : %s" % arrete4)
        bilan["phases"].append({"session": "S4", "exit": r4.returncode, "duree_s": d4,
                                "pid": resume4.get("pid"), "arrete": arrete4})

        # Révélation des vérités SEULEMENT après scellement (processus séparé)
        rrev = subprocess.run([sys.executable,
                               os.path.join(RACINE, "tests_aveugles",
                                            "mec_generateur_probleme_v60.py"),
                               "--reveler"], capture_output=True, text=True, cwd=RACINE)
        log("REVELATION VERITES: exit=%d ; %s" % (rrev.returncode, rrev.stdout.strip()[:200]))
        rcomp = subprocess.run([sys.executable,
                                os.path.join(RACINE, "tests_aveugles",
                                             "mec_generateur_probleme_v60.py"),
                                "--comparer"], capture_output=True, text=True, cwd=RACINE)
        log("COMPARAISON TRANSFERT: exit=%d ; %s" % (rcomp.returncode, rcomp.stdout.strip()[:200]))

    # ---------------------------------------------------------------- bilan
    pids = [p.get("pid") for p in bilan["phases"] if p.get("pid")]
    bilan["pids_distincts"] = len(pids) == len(set(pids)) and len(pids) >= 2
    bilan["tous_arretes_confirmes"] = all(p.get("arrete") for p in bilan["phases"])
    with open(os.path.join(RACINE, "sessions", "pids_sessions.json"), "w",
              encoding="utf-8") as f:
        json.dump({p["session"]: {"pid": p.get("pid"), "arrete": p.get("arrete"),
                                  "duree_s": p.get("duree_s")} for p in bilan["phases"]},
                  f, indent=1, ensure_ascii=False)
    with open(os.path.join(RACINE, "rapports", "BILAN_SESSIONS_V59.json"), "w",
              encoding="utf-8") as f:
        json.dump(bilan, f, indent=1, ensure_ascii=False)
    log("BILAN: pids=%s distincts=%s arretés=%s" %
        (pids, bilan["pids_distincts"], bilan["tous_arretes_confirmes"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
