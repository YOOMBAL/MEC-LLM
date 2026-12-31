# -*- coding: utf-8 -*-
"""
MEC-LLM V59 — NON-RÉGRESSION : 3 cycles complets × 34 versions (V25.1 → V58).

Contrainte §13 : les versions historiques V24→V58 et leurs fichiers de
référence ne sont JAMAIS modifiés. Méthode :
  1. Le dossier complet de chaque version est COPIÉ vers
     non_regression/copies/<VER>/ (espace de travail V59) ;
  2. Le testeur historique est exécuté DEPUIS LA COPIE (3 cycles) — toutes
     ses écritures (résultats JSON, mémoires de test) atterrissent dans la
     copie, jamais dans la version historique ;
  3. L'empreinte SHA-256 du testeur source est enregistrée et confrontée à
     celle de la copie exécutée (identité) ;
  4. La baseline historique (6 621 fichiers) est revérifiée APRÈS tous les
     cycles : 0 modifié + 0 manquant exigé, sinon incident.

Sortie : rapports/RESULTATS_NON_REGRESSION_V59.json
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import time

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEC = os.path.dirname(RACINE)
sys.path.insert(0, os.path.join(RACINE, "modules"))

import mec_noyau_v59 as noyau
import mec_garde_v59 as garde

SCRATCH = os.path.join(RACINE, "non_regression", "copies")
CYCLES = 3
TIMEOUT_PAR_RUN = 240


def versions_avec_testeur():
    """Les 34 versions V25.1→V58 possédant un testeur (V24/V25 : aucun)."""
    resultat = []
    dirs = sorted(glob.glob(os.path.join(MEC, "V*_EXPERIMENTAL")))
    for d in dirs:
        ver = os.path.basename(d).replace("_EXPERIMENTAL", "")
        if ver in ("V24", "V25", "V59"):
            continue
        candidats = sorted(glob.glob(os.path.join(d, "mec_tests*.py")))
        if not candidats:
            continue
        # priorité : testeur principal de la version (mec_tests_vXX.py) puis variantes
        principal = [c for c in candidats
                     if os.path.basename(c) == "mec_tests_v%s.py" % ver.replace("V", "").replace("_", ".")]
        testeur = (principal or candidats)[0]
        resultat.append((ver, d, testeur))
    return resultat


def parse_resultat(stdout, dossier_scratch):
    """Récupère (reussis, total) du testeur : ligne 'X/Y' ou RESULTATS*.json."""
    m = None
    for m in re.finditer(r"(\d+)\s*/\s*(\d+)", stdout):
        pass
    if m and int(m.group(2)) > 0:
        return int(m.group(1)), int(m.group(2))
    # fallback : fichiers de résultats écrits DANS la copie
    for f in sorted(glob.glob(os.path.join(dossier_scratch, "RESULTATS*.json"))):
        try:
            d = json.load(open(f, encoding="utf-8"))
            total = d.get("total")
            ok = d.get("ok", d.get("reussis"))
            if isinstance(total, int) and isinstance(ok, int):
                return ok, total
        except Exception:
            continue
    return None, None


def main():
    versions = versions_avec_testeur()
    print("Versions avec testeur : %d" % len(versions))
    rapport = {"protocole": "3 cycles x 34 versions (V25.1→V58), copies exécutées hors historique",
               "baseline_avant": None, "baseline_apres": None, "versions": [],
               "horodatage_debut": noyau.horodatage()}
    t_debut = time.time()

    bl_avant = garde.verifier_historique(nouveaux_autorises=True)
    rapport["baseline_avant"] = {"ok": bl_avant["ok"], "modifies": len(bl_avant["modifies"]),
                                 "manquants": len(bl_avant["manquants"])}
    if not bl_avant["ok"]:
        rapport["incident"] = "BASELINE_DEJA_MODIFIEE avant exécution : " + \
            str(bl_avant["modifies"][:5])
        with open(os.path.join(RACINE, "rapports", "RESULTATS_NON_REGRESSION_V59.json"),
                  "w", encoding="utf-8") as f:
            json.dump(rapport, f, indent=1, ensure_ascii=False)
        return 1

    shutil.rmtree(SCRATCH, ignore_errors=True)
    os.makedirs(SCRATCH, exist_ok=True)
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")

    for ver, dossier, testeur in versions:
        entree = {"version": ver, "testeur": os.path.basename(testeur),
                  "empreinte_testeur_source": noyau.sha256_fichier(testeur),
                  "cycles": []}
        copie = os.path.join(SCRATCH, ver)
        shutil.rmtree(copie, ignore_errors=True)
        shutil.copytree(dossier, copie,
                        ignore=shutil.ignore_patterns("__pycache__"))
        testeur_copie = os.path.join(copie, os.path.basename(testeur))
        entree["empreinte_testeur_copie"] = noyau.sha256_fichier(testeur_copie)
        entree["copie_identique"] = (entree["empreinte_testeur_source"] ==
                                     entree["empreinte_testeur_copie"])
        for cycle in range(1, CYCLES + 1):
            t0 = time.time()
            try:
                r = subprocess.run([sys.executable, testeur_copie], cwd=copie,
                                   capture_output=True, text=True, timeout=TIMEOUT_PAR_RUN,
                                   env=env)
                duree = round(time.time() - t0, 2)
                reussis, total = parse_resultat(r.stdout, copie)
                echecs = (total - reussis) if (reussis is not None and total is not None) else None
                anomalie = None if (r.returncode == 0 and reussis is not None) \
                    else ("timeout" if r.returncode is None else
                          "exit=%d %s" % (r.returncode, (r.stderr or "")[-120:]))
                entree["cycles"].append({"cycle": cycle, "returncode": r.returncode,
                                         "reussis": reussis, "total": total,
                                         "echecs": echecs, "anomalie": anomalie,
                                         "duree_s": duree})
            except subprocess.TimeoutExpired:
                entree["cycles"].append({"cycle": cycle, "anomalie": "TIMEOUT %ds" % TIMEOUT_PAR_RUN,
                                         "duree_s": round(time.time() - t0, 2)})
        print("%-6s %-34s : %s" % (ver, entree["testeur"],
                                   " | ".join("%s/%s%s" % (
                                       c.get("reussis"), c.get("total"),
                                       "" if not c.get("anomalie") else " [%s]" % c["anomalie"])
                                       for c in entree["cycles"])))
        rapport["versions"].append(entree)

    bl_apres = garde.verifier_historique(nouveaux_autorises=True)
    rapport["baseline_apres"] = {"ok": bl_apres["ok"], "modifies": bl_apres["modifies"],
                                 "manquants": bl_apres["manquants"],
                                 "nb_fichiers_baseline": bl_apres["nb_fichiers_baseline"]}
    rapport["duree_totale_s"] = round(time.time() - t_debut, 1)
    rapport["horodatage_fin"] = noyau.horodatage()
    n_versions = len(rapport["versions"])
    n_anomalies = sum(1 for v in rapport["versions"] for c in v["cycles"] if c.get("anomalie"))
    rapport["bilan"] = {"versions": n_versions, "cycles_par_version": CYCLES,
                        "runs_totaux": n_versions * CYCLES, "anomalies_execution": n_anomalies,
                        "historique_intact": bl_apres["ok"]}
    out = os.path.join(RACINE, "rapports", "RESULTATS_NON_REGRESSION_V59.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(rapport, f, indent=1, ensure_ascii=False)
    print("BILAN : %d versions × %d cycles = %d runs ; anomalies=%d ; historique intact=%s"
          % (n_versions, CYCLES, n_versions * CYCLES, n_anomalies, bl_apres["ok"]))
    print("Résultats ->", out)
    return 0 if bl_apres["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
