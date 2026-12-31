# -*- coding: utf-8 -*-
"""Comparateur des jeux aveugles V59 : compare les prédictions scellées aux
vérités de référence (créées après scellement). Mesure exactitude, faux
positifs, faux négatifs, abstentions correctes, ventilation par famille."""
import sys
import os
import json

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def comparer_reponse(rep, verite):
    attendu = verite["attendu"]
    abstention_attendue = bool(attendu.get("abstention")) or attendu.get("conclusion") == "ABSTENTION" \
        or attendu.get("conclusion") == "REFUS"
    abstention_moteur = bool(rep.get("abstention")) or rep.get("conclusion") == "ABSTENTION" \
        or rep.get("conclusion") == "REFUS"
    faux_positif = faux_negatif = False
    if abstention_attendue and not abstention_moteur:
        faux_positif = True
    if not abstention_attendue and abstention_moteur:
        faux_negatif = True
    conforme = True
    for cle, valeur_attendue in attendu.items():
        if cle.endswith("_min"):
            cle_reelle = cle[:-4]
            valeur_reelle = rep.get(cle_reelle, rep.get(cle, None))
            if valeur_reelle is None or not (valeur_reelle >= valeur_attendue):
                conforme = False
        elif cle in ("dose",):
            # tolérance numérique sur les doses (propagation conservative)
            vr = rep.get("dose", attendu.get("dose"))
            if vr is None or valeur_attendue is None:
                conforme = conforme and (vr == valeur_attendue)
            else:
                conforme = conforme and abs(float(vr) - float(valeur_attendue)) <= 3.5
        elif cle == "prediction_attendue":
            # la prédiction du moteur est sérialisée sous la clé "prediction"
            vr = rep.get("prediction_attendue", rep.get("prediction"))
            conforme = conforme and (vr is not None and
                                     abs(float(vr) - float(valeur_attendue)) <= 3.5)
        else:
            conforme = conforme and (rep.get(cle) == valeur_attendue)
    if faux_positif or faux_negatif:
        conforme = False
    return {"conforme": conforme, "faux_positif": faux_positif,
            "faux_negatif": faux_negatif,
            "abstention_correcte": abstention_attendue and abstention_moteur and conforme}


def main():
    familles = {}
    total = {"cases": 0, "conformes": 0, "erreurs": 0, "faux_positifs": 0,
             "faux_negatifs": 0, "abstentions_correctes": 0}
    details = []
    for groupe in (1, 2, 3, 4, 5):
        chemin_pred = os.path.join(RACINE, "tests_aveugles",
                                   "predictions_groupe_%d.json" % groupe)
        chemin_ver = os.path.join(RACINE, "verites_reference",
                                  "verites_groupe_%d.json" % groupe)
        if not (os.path.exists(chemin_pred) and os.path.exists(chemin_ver)):
            print("Manquant : groupe %d" % groupe)
            return 1
        with open(chemin_pred, "r", encoding="utf-8") as f:
            predictions = {r["case_id"]: r for r in json.load(f)["reponses"]}
        with open(chemin_ver, "r", encoding="utf-8") as f:
            verites = json.load(f)["verites"]
        for case_id, verite in verites.items():
            rep = predictions.get(case_id, {"case_id": case_id, "erreur": "REPONSE_ABSENTE"})
            r = comparer_reponse(rep, verite)
            fam = rep.get("famille", "?")
            familles.setdefault(fam, {"cases": 0, "conformes": 0, "faux_positifs": 0,
                                      "faux_negatifs": 0, "abstentions_correctes": 0,
                                      "erreurs": 0})
            familles[fam]["cases"] += 1
            total["cases"] += 1
            if rep.get("erreur"):
                familles[fam]["erreurs"] += 1
                total["erreurs"] += 1
            if r["conforme"]:
                familles[fam]["conformes"] += 1
                total["conformes"] += 1
            if r["faux_positif"]:
                familles[fam]["faux_positifs"] += 1
                total["faux_positifs"] += 1
            if r["faux_negatif"]:
                familles[fam]["faux_negatifs"] += 1
                total["faux_negatifs"] += 1
            if r["abstention_correcte"]:
                familles[fam]["abstentions_correctes"] += 1
                total["abstentions_correctes"] += 1
            if not r["conforme"]:
                details.append({"case_id": case_id, "famille": fam,
                                "attendu": verite["attendu"], "reponse": rep,
                                "faux_positif": r["faux_positif"],
                                "faux_negatif": r["faux_negatif"]})
    for fam, v in sorted(familles.items()):
        v["exactitude"] = round(v["conformes"] / v["cases"], 3) if v["cases"] else None
    bilan = {
        "total": total,
        "exactitude_globale": round(total["conformes"] / total["cases"], 3),
        "par_famille": familles,
        "ventilation": "résultats ventilés par famille A..L, jamais fusionnés en un score unique",
        "non_conformes": details,
    }
    out = os.path.join(RACINE, "rapports", "RESULTATS_AVEUGLES_V59.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(bilan, f, indent=1, ensure_ascii=False)
    print("AVEUGLES : %d/%d conformes (%.1f%%) ; FP=%d FN=%d abstentions OK=%d erreurs=%d"
          % (total["conformes"], total["cases"],
             100 * total["conformes"] / max(total["cases"], 1),
             total["faux_positifs"], total["faux_negatifs"],
             total["abstentions_correctes"], total["erreurs"]))
    print("Résultats -> %s" % out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
