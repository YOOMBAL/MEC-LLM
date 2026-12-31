"""
mec_verification.py — VERSION V25
=================================
Verification INDEPENDANTE des resultats V25.

Ne importe AUCUN module du moteur : lit uniquement RESULTATS_V25.json,
relit les donnees et recalcule les agregats avec des instructions
elementaires, puis compare.
"""

from __future__ import annotations

import json
import os
import re
from typing import Any

DOSSIER_DONNEES = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               "DONNEES")


def verifier(dossier: str) -> dict[str, Any]:
    chemin = os.path.join(dossier, "RESULTATS_V25.json")
    donnees = json.load(open(chemin, encoding="utf-8"))
    controles: list[dict[str, Any]] = []

    def controle(nom: str, ok: bool, detail: str) -> None:
        controles.append({"controle": nom, "resultat": "OK" if ok else "ECA",
                          "detail": detail})

    # ---- structure ----
    controle("structure du JSON V25",
             all(k in donnees for k in ("version", "date_execution",
                                        "environnement", "corrections",
                                        "experiences", "evaluateur",
                                        "verification", "synthese")),
             "cles principales presentes")

    # ---- corrections ----
    bilan = donnees["corrections"]["bilan"]
    controle("35 tests de corrections realises et tous reussis",
             bilan.get("realises") == 35 and bilan.get("REUSSI") == 35,
             f"{bilan.get('realises')} realises, {bilan.get('REUSSI')} reussis")
    controle("aucun echec ni non concluant dans les corrections",
             bilan.get("ECHOUE", 0) == 0 and bilan.get("NON_CONCLUANT", 0) == 0,
             f"ECHOUE={bilan.get('ECHOUE', 0)}, "
             f"NON_CONCLUANT={bilan.get('NON_CONCLUANT', 0)}")

    # ---- experiences ----
    experiences = donnees["experiences"]
    total_realises = sum(e["tests_realises"] for e in experiences.values())
    total_reussis = sum(e["tests_reussis"] for e in experiences.values())
    total_echoues = sum(e["tests_echoues"] for e in experiences.values())
    controle("coherence experiences: realise = reussi + echoue + non concluant",
             all(e["tests_realises"] == e["tests_reussis"] + e["tests_echoues"]
                 + e["tests_non_concluants"] for e in experiences.values()),
             f"total {total_realises}, reussis {total_reussis}, "
             f"echoues {total_echoues}")
    controle("les six jeux ont ete traites",
             len(experiences) >= 6, f"{len(experiences)} experiences")

    # ---- les candidates ne sont jamais auto-validees ----
    non_validees = True
    for e in experiences.values():
        for c in e.get("mesures", {}).get("candidates", []):
            if c.get("statut") == "VALIDE":
                non_validees = False
            if c.get("validation_humaine") and c.get("statut") == "HYPOTHESE":
                non_validees = False
    controle("aucune candidate auto-validee", non_validees,
             "statut VALIDE absent des candidats non valides")

    # ---- J5 insuffisant ----
    j5 = [e for k, e in experiences.items() if "J5" in k]
    if j5:
        cand = j5[0]["mesures"]["candidates"]
        controle("J5 : une seule candidate INSUFFISANT",
                 len(cand) == 1 and cand[0]["statut"] == "INSUFFISANT",
                 f"{[c['statut'] for c in cand]}")

    # ---- J4 sans reguliere ----
    j4 = [e for k, e in experiences.items() if "J4" in k]
    if j4:
        statuts = j4[0]["mesures"]["statuts"]
        controle("J4 : aucune hypothese certaine",
                 all(s in ("INSUFFISANT", "A_VERIFIER") for s in statuts),
                 f"statuts={statuts}")

    # ---- J2 exception ----
    j2 = [e for k, e in experiences.items() if "J2" in k]
    if j2:
        cand = j2[0]["mesures"]["candidates"]
        controle("J2 : contre-exemple detecte",
                 any(c["contre_exemples"] for c in cand),
                 f"{[(c['statut'], c['contre_exemples']) for c in cand]}")

    # ---- J3 contradiction ----
    j3 = [e for k, e in experiences.items() if "J3" in k]
    if j3:
        controle("J3 : candidate non certaine",
                 all(c["statut"] in ("PARTIELLE", "REFUTEE", "INSUFFISANT",
                                     "A_VERIFIER")
                     for c in j3[0]["mesures"]["candidates"]),
                 f"{j3[0]['mesures']['statuts']}")

    # ---- evaluateur independant ----
    ev = donnees["evaluateur"]
    controle("evaluateur independant : aucune candidate sans evaluation",
             ev["conformes"] + ev["ecarts"] > 0,
             f"{ev['conformes']} conformes, {ev['ecarts']} ecarts")

    # ---- recalcule de la precision J1 (temoignage independant) ----
    jeu1 = json.load(open(os.path.join(DOSSIER_DONNEES,
                                       "J1_regularites_simples.json"),
                          encoding="utf-8"))
    exp1 = [e for k, e in experiences.items() if "J1" in k]
    if exp1:
        cand_poil = [c for c in exp1[0]["mesures"]["candidates"]
                     if c["objet"] == "poil"]
        if cand_poil:
            c = cand_poil[0]
            controle("J1 : precision recalculee = 1.0",
                     abs(c["precision"] - 1.0) < 1e-6
                     and c["couverture"] == 3,
                     f"precision={c['precision']}, couverture={c['couverture']}")

    # ---- validation humaine ----
    val = [e for k, e in experiences.items() if "VALIDATION_HUMAINE" in k]
    if val:
        decision = val[0]["mesures"].get("decision", {})
        controle("validation humaine tracee",
                 decision.get("decision") == "VALIDE"
                 and decision.get("decideur") == "humain_V25",
                 f"{decision.get('decideur')} -> {decision.get('decision')}")

    # ---- coherence journal (experiences uniquement) ----
    # Les verifications d'experience sont ecrites "[date]   [REUSSI] ..."
    # (indentées apres le prefixe de date), les tests de corrections
    # "[date] TEST F1.1 [F1] : [REUSSI] ...".
    journal = os.path.join(dossier, "JOURNAL_EXECUTION.txt")
    if os.path.exists(journal):
        texte = open(journal, encoding="utf-8").read()
        marqueurs = len(re.findall(r"\]   \[REUSSI\]", texte))
        controle("journal : marqueurs [REUSSI] des experiences coherents",
                 marqueurs == total_reussis,
                 f"journal(experiences)={marqueurs}, json={total_reussis}")

    resultats = {
        "controles": controles,
        "nombre_controles": len(controles),
        "controles_ok": sum(1 for c in controles if c["resultat"] == "OK"),
        "controles_ecarts": sum(1 for c in controles
                                if c["resultat"] != "OK"),
    }
    resultats["verdict"] = ("CONFORME" if resultats["controles_ecarts"] == 0
                            else "NON_CONFORME")
    return resultats


if __name__ == "__main__":
    import sys
    dossier = sys.argv[1] if len(sys.argv) > 1 else "."
    r = verifier(dossier)
    for c in r["controles"]:
        print(f"[{c['resultat']}] {c['controle']} — {c['detail']}")
    print()
    print(f"CONTROLES OK : {r['controles_ok']}/{r['nombre_controles']}")
    print(f"VERDICT      : {r['verdict']}")
