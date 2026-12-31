# -*- coding: utf-8 -*-
"""
V60 — PROTOCOLE DES 500 CAS AVEUGLES INTERNES.

Chaîne imposée :
  1. Vérifier le GEL du code (BLOCAGE sinon).
  2. Générer les 500 cas (le générateur écrit les vérités dans un fichier
     EN ATTENTE, jamais lu par le moteur).
  3. Exécuter le runner par famille (5 x 100) — prédictions SCELLÉES SHA-256.
  4. Contrôler chaque sceau (recalcul), PUIS publier les vérités dans
     verites_reference/ (chronologie sceau < vérités vérifiée par mtime).
  5. Comparer réponses ↔ vérités ; ventilation complète ; échecs conservés.
"""
import json
import os
import subprocess
import sys
import time

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "modules"))
sys.path.insert(0, os.path.join(RACINE, "tests_aveugles"))

import mec_noyau_v60 as noyau
import mec_garde_v60 as garde
from mec_comparateur_500_v60 import comparer_reponse

FAMILLES = ["GEN", "DOC", "LNG", "MUL", "TRA"]


def log(msg):
    print("%s | 500 | pid=%d | %s" % (noyau.horodatage(), noyau.pid(), msg))


def verifier_gel_strict():
    g = garde.verifier_gel()
    if not g["ok"]:
        log("BLOCAGE : gel invalide — %s" % str(g.get("divergences"))[:300])
        return False
    log("gel vérifié : %s (%d modules)" % (g.get("horodatage_gel"), g.get("nb_modules", -1)))
    return True


def main():
    if not verifier_gel_strict():
        return 1
    # 2. génération
    r = subprocess.run([sys.executable, os.path.join(RACINE, "tests_aveugles",
                                                     "mec_generateur_500_v60.py")],
                       capture_output=True, text=True, timeout=300)
    if r.returncode != 0:
        log("GENERATION ECHEC : %s" % r.stderr[-400:])
        return 1
    log("GENERATION OK : %s" % r.stdout.strip().splitlines()[-1])
    staging = os.path.join(RACINE, "tests_aveugles", "verites500_en_attente.json")
    with open(staging, encoding="utf-8") as f:
        verites_staging = json.load(f)["familles"]

    # 3. exécution + scellement par famille
    for fam in FAMILLES:
        r = subprocess.run([sys.executable,
                            os.path.join(RACINE, "tests_aveugles", "mec_runner_500_v60.py"),
                            fam],
                           capture_output=True, text=True, timeout=900)
        if r.returncode != 0:
            log("RUNNER %s ECHEC : %s" % (fam, r.stderr[-400:]))
            return 1
        log("réponses %s : %s" % (fam, r.stdout.strip().splitlines()[-1][:120]))

    # 4. contrôle des sceaux PUIS publication des vérités
    chronologie_ok = True
    for fam in FAMILLES:
        chemin_predictions = os.path.join(RACINE, "tests_aveugles", "predictions500_%s.json" % fam)
        chemin_sceau = os.path.join(RACINE, "predictions_scellees", "SCELLE_500_%s.json" % fam)
        sceau = json.load(open(chemin_sceau, encoding="utf-8"))
        recalcul = noyau.sha256_fichier(chemin_predictions)
        if recalcul != sceau["sceau"]:
            log("SCEAU INVALIDE pour %s — les vérités ne sont PAS publiées" % fam)
            return 1
        chemin_verites = os.path.join(RACINE, "verites_reference", "verites500_%s.json" % fam)
        with open(chemin_verites, "w", encoding="utf-8") as f:
            json.dump({"famille": fam, "verites": verites_staging[fam],
                       "methode": "modèle analytique indépendant du moteur",
                       "publiees_apres_sceau": sceau["horodatage_scellement"]},
                      f, indent=1, ensure_ascii=False)
        ok_chrono = os.path.getmtime(chemin_sceau) < os.path.getmtime(chemin_verites)
        chronologie_ok = chronologie_ok and ok_chrono
        log("%s : sceau contrôlé, vérités publiées, chronologie sceau<vérités : %s"
            % (fam, ok_chrono))
    log("chronologie globale sceaux<vérités : %s" % chronologie_ok)

    # 5. comparaison + ventilation
    resultats = {"total": 0, "conformes": 0, "faux_positifs": 0, "faux_negatifs": 0,
                 "abstentions_correctes": 0, "erreurs_execution": 0,
                 "par_famille": {}, "par_difficulte": {}, "non_conformes": [],
                 "chronologie": chronologie_ok}
    lng_classes = {}
    for fam in FAMILLES:
        preds = json.load(open(os.path.join(RACINE, "tests_aveugles",
                                            "predictions500_%s.json" % fam), encoding="utf-8"))["reponses"]
        verites = {v["case_id"]: v for v in json.load(
            open(os.path.join(RACINE, "verites_reference", "verites500_%s.json" % fam),
                 encoding="utf-8"))["verites"]}
        for fam_key in (fam, "TOTAL"):
            pass
        for rep in preds:
            f_ = resultats["par_famille"].setdefault(
                rep["famille"], {"cases": 0, "conformes": 0, "fp": 0, "fn": 0, "ab_ok": 0, "erreurs": 0})
            d_ = resultats["par_difficulte"].setdefault(
                str(rep["difficulte"]), {"cases": 0, "conformes": 0})
            f_["cases"] += 1
            d_["cases"] += 1
            resultats["total"] += 1
            if rep.get("erreur"):
                resultats["erreurs_execution"] += 1
                f_["erreurs"] += 1
            if rep["famille"] == "LNG":
                classe = rep.get("classe", "erreur")
                lng_classes[classe] = lng_classes.get(classe, 0) + 1
            v = verites.get(rep["case_id"])
            if v is None:
                continue
            res = comparer_reponse(rep, v)
            if res["conforme"]:
                resultats["conformes"] += 1
                f_["conformes"] += 1
                d_["conformes"] += 1
            resultats["faux_positifs"] += res["faux_positif"]
            resultats["faux_negatifs"] += res["faux_negatif"]
            f_["fp"] += res["faux_positif"]
            f_["fn"] += res["faux_negatif"]
            resultats["abstentions_correctes"] += res["abstention_correcte"]
            f_["ab_ok"] += res["abstention_correcte"]
            if not res["conforme"]:
                resultats["non_conformes"].append(
                    {"case_id": rep["case_id"], "famille": rep["famille"],
                     "difficulte": rep["difficulte"], "attendu": v["attendu"], "reponse": rep})
    resultats["lng_classes"] = lng_classes
    out = os.path.join(RACINE, "rapports", "RESULTATS_500_V60.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(resultats, f, indent=1, ensure_ascii=False)
    # conservation : chaque run laisse aussi une copie horodatée (les runs
    # intermédiaires de la campagne initiale ont été écrasés — limitation
    # enregistrée dans rapports/HISTORIQUE_RUNS_500_V60.md)
    copie = os.path.join(RACINE, "rapports", "RESULTATS_500_V60_%s.json"
                         % time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()))
    with open(copie, "w", encoding="utf-8") as f:
        json.dump(resultats, f, indent=1, ensure_ascii=False)
    log("COMPARAISON : %d/%d conformes (%.1f%%) ; FP=%d FN=%d ; ab_OK=%d ; erreurs=%d"
        % (resultats["conformes"], resultats["total"],
           100 * resultats["conformes"] / max(resultats["total"], 1),
           resultats["faux_positifs"], resultats["faux_negatifs"],
           resultats["abstentions_correctes"], resultats["erreurs_execution"]))
    for fam, f_ in sorted(resultats["par_famille"].items()):
        log("  %s : %d/%d (fp=%d fn=%d abOK=%d erreurs=%d)"
            % (fam, f_["conformes"], f_["cases"], f_["fp"], f_["fn"], f_["ab_ok"], f_["erreurs"]))
    log("classes LNG : %s" % json.dumps(lng_classes))
    log("Résultats -> %s" % out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
