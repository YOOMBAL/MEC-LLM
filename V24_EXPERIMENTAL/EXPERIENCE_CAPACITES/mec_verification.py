"""
mec_verification.py
===================
VERIFICATION INDEPENDANTE des resultats MEC-LLM.

Ce programme ne reutilise AUCUN code du moteur (pas d'import de
mec_memoire, mec_raisonnement, mec_contradictions, mec_moteur_experimental,
mec_experiences). Il lit uniquement le fichier RESULTATS_EXPERIMENTAUX.json
produit par l'execution, puis recalcule les agrégats avec des instructions
Python elementaires et les compare aux chiffres declares.

Fichier complementaire (non prevu dans la liste initiale des livrables,
ajoute par necessite de la phase 6 du protocole, documente dans
LIMITES_ET_ANOMALIES.md).

Usage :  python3 mec_verification.py
"""

from __future__ import annotations

import json
import re
import sys
from typing import Any


def _lire_json(chemin: str) -> dict[str, Any]:
    with open(chemin, "r", encoding="utf-8") as descripteur:
        return json.load(descripteur)


def _compter_marqueurs(chemin_journal: str) -> dict[str, int]:
    """Recompte les marqueurs [REUSSI]/[ECHOUE]/[NON_CONCLUANT] du journal."""
    compte = {"REUSSI": 0, "ECHOUE": 0, "NON_CONCLUANT": 0}
    with open(chemin_journal, "r", encoding="utf-8") as descripteur:
        for ligne in descripteur:
            for marqueur in compte:
                if f"[{marqueur}]" in ligne:
                    compte[marqueur] += 1
    return compte


def verifier(dossier: str) -> dict[str, Any]:
    chemin_json = f"{dossier}/RESULTATS_EXPERIMENTAUX.json"
    chemin_journal = f"{dossier}/JOURNAL_EXECUTION.txt"
    donnees = _lire_json(chemin_json)

    controles: list[dict[str, Any]] = []

    def controle(nom: str, condition: bool, detail: str) -> None:
        controles.append({"controle": nom, "resultat": "OK" if condition else "KO",
                          "detail": detail})

    experiences = donnees["experiences"]
    synthese = donnees["synthese"]
    unite = donnees["tests_unite"]["bilan"]
    robustesse = donnees["tests_robustesse"]["bilan"]

    # 1. structure
    controle("JSON lisible et structure complete",
             all(k in donnees for k in
                 ("projet", "date_execution", "environnement",
                  "experiences", "tests_unite", "tests_robustesse", "synthese")),
             "cles principales presentes" if all(k in donnees for k in
                                                ("projet", "date_execution",
                                                 "environnement", "experiences",
                                                 "tests_unite",
                                                 "tests_robustesse", "synthese"))
             else "cles manquantes")

    # 2. agregats recalcules
    total_reussis = sum(e["tests_reussis"] for e in experiences.values())
    total_echoues = sum(e["tests_echoues"] for e in experiences.values())
    total_realises = sum(e["tests_realises"] for e in experiences.values())
    controle("coherence interne: realise = reussi + echoue + non concluant",
             all(e["tests_realises"] == e["tests_reussis"] + e["tests_echoues"]
                 + e["tests_non_concluants"] for e in experiences.values()),
             f"total realise={total_realises}, reussi={total_reussis}, "
             f"echoue={total_echoues}")

    # 3. synthese vs sections
    controle("synthese: nombre d'experiences reussies",
             synthese["experiences_reussies"] ==
             sum(1 for e in experiences.values() if e["resultat"] == "REUSSI"),
             f"{synthese['experiences_reussies']}")
    controle("synthese: tests unitaires reussis",
             synthese["tests_unite_reussis"] == unite["reussis"],
             f"{synthese['tests_unite_reussis']} vs {unite['reussis']}")
    controle("synthese: tests robustesse reussis",
             synthese["tests_robustesse_reussis"] == robustesse["reussis"],
             f"{synthese['tests_robustesse_reussis']} vs {robustesse['reussis']}")
    controle("bilans unitaires: realise = reussi + echoue + non concluant",
             unite["realises"] == unite["reussis"] + unite["echoues"]
             + unite["non_concluants"],
             str(unite))
    controle("bilans robustesse: realise = reussi + echoue + non concluant",
             robustesse["realises"] == robustesse["reussis"] + robustesse["echoues"]
             + robustesse["non_concluants"],
             str(robustesse))

    # 4. experience 1 : taux recalcule
    exp1 = experiences["EXP1_MEMOIRE_ET_CONSERVATION"]["mesures"]
    taux_recalcule = (exp1["faits_retrouves"] / exp1["faits_enregistres"]) * 100.0
    controle("EXP1: taux de recuperation recalcule",
             abs(taux_recalcule - exp1["taux_recuperation_pct"]) < 0.01,
             f"{taux_recalcule:.2f} vs declare {exp1['taux_recuperation_pct']}")
    controle("EXP1: 100 enregistres / 100 retrouves / 0 perdu / 0 doublon",
             exp1["faits_enregistres"] == 100 and exp1["faits_retrouves"] == 100
             and exp1["faits_perdus"] == 0 and exp1["doublons"] == 0,
             f"{exp1['faits_enregistres']}/{exp1['faits_retrouves']}/"
             f"{exp1['faits_perdus']}/{exp1['doublons']}")
    controle("EXP1: temps positifs et plausibles",
             0 < exp1["temps_enregistrement_s"] < 60
             and 0 < exp1["temps_recuperation_s"] < 60,
             f"enreg={exp1['temps_enregistrement_s']}s "
             f"recup={exp1['temps_recuperation_s']}s")

    # 5. experience 2
    exp2 = experiences["EXP2_RAISONNEMENT_ET_DEDUCTION"]["mesures"]
    controle("EXP2: deductions correctes = attendues",
             exp2["deductions_correctes"] == exp2["deductions_attendues"],
             f"{exp2['deductions_correctes']}/{exp2['deductions_attendues']}")
    controle("EXP2: toutes les preuves ont des premices",
             all(len(p["preuve"]["premices"]) >= 1
                 for p in exp2["preuves"].values()),
             "premices non vides" if all(len(p["preuve"]["premices"]) >= 1
                                         for p in exp2["preuves"].values())
             else "premices vides")
    controle("EXP2: controles negatifs tous corrects",
             exp2["controles_negatifs_ok"] == exp2["controles_negatifs"],
             f"{exp2['controles_negatifs_ok']}/{exp2['controles_negatifs']}")

    # 6. experience 3
    exp3 = experiences["EXP3_GENERALISATION"]["mesures"]
    controle("EXP3: regle appliquee (statut DEDUIT)",
             exp3["apres_regle"]["statut"] == "DEDUIT"
             and exp3["apres_regle"]["regle"] == "R3_INSTANCIATION_REGLE_EXPLICITE",
             f"{exp3['apres_regle']['statut']} via "
             f"{exp3['apres_regle']['regle']}")

    # 7. experience 4 : conservation
    exp4 = experiences["EXP4_APPRENTISSAGE_CONTINU"]["mesures"]
    controle("EXP4: aucune connaissance perdue",
             exp4["connaissances_perdues"] == 0,
             f"perdues={exp4['connaissances_perdues']}")
    controle("EXP4: total = initiales + nouvelles + deductions",
             exp4["total_connaissances"] ==
             exp4["connaissances_initiales"] + exp4["nouvelles_connaissances"] + 1,
             f"{exp4['total_connaissances']} = "
             f"{exp4['connaissances_initiales']} + "
             f"{exp4['nouvelles_connaissances']} + 1")
    controle("EXP4: anciennes connaissances intactes",
             exp4["anciens_accessibles"] and exp4["anciens_contenus_intacts"],
             f"accessibles={exp4['anciens_accessibles']}, "
             f"intactes={exp4['anciens_contenus_intacts']}")
    controle("EXP4: conclusions conservees apres apprentissage",
             exp4["conclusions_conservees"] == exp4["conclusions_rejouees"],
             f"{exp4['conclusions_conservees']}/{exp4['conclusions_rejouees']}")
    controle("EXP4: l'empreinte a change (nouvelles connaissances)",
             exp4["empreinte_initiale"] != exp4["empreinte_finale"],
             "empreinte differente")

    # 8. experience 5
    exp5 = experiences["EXP5_DETECTION_CONTRADICTIONS"]["mesures"]
    controle("EXP5: contradictions construites = detectees",
             exp5["contradictions_construites"] == exp5["contradictions_detectees"],
             f"{exp5['contradictions_detectees']}/"
             f"{exp5['contradictions_construites']}")
    controle("EXP5: aucun faux positif",
             exp5["faux_positifs"] == 0,
             f"faux positifs={exp5['faux_positifs']}")
    controle("EXP5: les 3 types attendus sont presents",
             set(exp5["types_detectes"]) ==
             {"PROPRIETE_OPPOSEE", "IDENTITE_OPPOSEE",
              "CLASSE_NON_APPARTENANCE"},
             str(exp5["types_detectes"]))
    controle("EXP5: pas de perte lors de la resolution",
             exp5["faits_apres_detection"] == 6,
             f"faits={exp5['faits_apres_detection']}")

    # 9. experience 6
    exp6 = experiences["EXP6_RECUPERATION_ET_TRACABILITE"]["mesures"]
    controle("EXP6: reproductibilite sur 10 rejeux",
             exp6["reproductibilite"] is True,
             f"reproductibilite={exp6['reproductibilite']}")

    # 10. coherence journal <-> JSON
    marqueurs = _compter_marqueurs(chemin_journal)
    marqueurs_json = total_reussis + unite["reussis"] + robustesse["reussis"]
    controle("journal: nombre de [REUSSI] coherent avec le JSON",
             marqueurs["REUSSI"] == marqueurs_json,
             f"journal={marqueurs['REUSSI']} json={marqueurs_json}")
    controle("journal: aucun [ECHOUE]",
             marqueurs["ECHOUE"] == 0,
             f"[ECHOUE]={marqueurs['ECHOUE']}")

    # 11. environnements
    env = donnees["environnement"]
    controle("environnement: Python declare",
             env["python"].startswith("3."),
             f"python={env['python']}, plateforme={env['plateforme']}")

    # 12. determinisme des temps
    temps = [exp1["temps_enregistrement_s"], exp1["temps_recuperation_s"],
             exp3["temps_avant_s"], exp3["temps_apres_s"]]
    controle("temps tous strictement positifs",
             all(t > 0 for t in temps), str(temps))

    resultats = {
        "controles": controles,
        "nombre_controles": len(controles),
        "controles_ok": sum(1 for c in controles if c["resultat"] == "OK"),
        "controles_ko": sum(1 for c in controles if c["resultat"] == "KO"),
        "marqueurs_journal": marqueurs,
    }
    resultats["verdict"] = ("CONFORME" if resultats["controles_ko"] == 0
                            else "NON_CONFORME")
    return resultats


if __name__ == "__main__":
    dossier = sys.argv[1] if len(sys.argv) > 1 else "."
    resultats = verifier(dossier)
    for c in resultats["controles"]:
        print(f"[{c['resultat']}] {c['controle']} — {c['detail']}")
    print()
    print(f"CONTROLES OK : {resultats['controles_ok']}/{resultats['nombre_controles']}")
    print(f"VERDICT      : {resultats['verdict']}")
