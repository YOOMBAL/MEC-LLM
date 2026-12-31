# -*- coding: utf-8 -*-
"""Protocole complet des jeux aveugles V59 :
1. vérifier le gel du code (le gel doit précéder la génération des cas) ;
2. pour chaque groupe (5 groupes × 50 cas) :
   a. génération des cas SANS vérités (processus séparé, sans moteur),
   b. réponses du moteur + SCELLEMENT des prédictions,
   c. écriture des vérités SEULEMENT après contrôle du sceau (processus séparé),
3. comparaison finale + ventilation par famille."""
import sys
import os
import json
import subprocess
import time

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "modules"))

import mec_noyau_v59 as noyau
import mec_garde_v59 as garde

CHEMIN_LOG = os.path.join(RACINE, "journaux", "protocole_aveugles.log")


def log(m):
    ligne = "%s | AVEUGLES | pid=%d | %s" % (noyau.horodatage(), os.getpid(), m)
    with open(CHEMIN_LOG, "a", encoding="utf-8") as f:
        f.write(ligne + "\n")
    print(ligne, flush=True)


def lancer(args):
    r = subprocess.run([sys.executable] + args, capture_output=True, text=True, cwd=RACINE)
    if r.returncode != 0:
        log("ERREUR %s: %s" % (" ".join(args[-2:]), r.stderr[-600:]))
    return r


def main():
    gel = garde.verifier_gel()
    if not gel["ok"]:
        log("BLOCAGE : gel du code invalide (%s) — ré-geler avant le protocole."
            % gel.get("divergences"))
        return 1
    horodatage_gel = os.path.getmtime(os.path.join(RACINE, "manifestes", "GEL_CODE_V59.txt"))
    log("GEL VERIFIE : %d fichiers ; horodatage=%s" %
        (len(json.load(open(os.path.join(RACINE, "manifestes", "GEL_CODE_V59.txt")))["modules"]),
         gel["horodatage_gel"]))
    for groupe in (1, 2, 3, 4, 5):
        rg = lancer([os.path.join(RACINE, "tests_aveugles", "mec_generateur_aveugles_v59.py"),
                     str(groupe)])
        log("G%d génération: %s" % (groupe, rg.stdout.strip()[:120]))
        rr = lancer([os.path.join(RACINE, "tests_aveugles", "mec_runner_aveugles_v59.py"),
                     str(groupe)])
        log("G%d réponses: %s" % (groupe, rr.stdout.strip()[:140]))
        rv = lancer([os.path.join(RACINE, "tests_aveugles", "mec_verites_aveugles_v59.py"),
                     str(groupe)])
        log("G%d vérités: %s" % (groupe, rv.stdout.strip()[:120]))
        # chronologie : mtime du sceau doit précéder mtime du fichier de vérités
        sceau = os.path.join(RACINE, "predictions_scellees",
                             "SCELLE_AVEUGLES_GROUPE%d.json" % groupe)
        verites = os.path.join(RACINE, "verites_reference", "verites_groupe_%d.json" % groupe)
        ok_chrono = os.path.getmtime(sceau) < os.path.getmtime(verites)
        log("G%d chronologie sceau<vérités: %s" % (groupe, ok_chrono))
        if not ok_chrono or rv.returncode != 0:
            log("BLOCAGE G%d : chronologie ou vérités invalides" % groupe)
            return 1
    rc = lancer([os.path.join(RACINE, "tests_aveugles", "mec_comparateur_aveugles_v59.py")])
    log("Comparaison: %s" % rc.stdout.strip()[:200])
    return rc.returncode


if __name__ == "__main__":
    sys.exit(main())
