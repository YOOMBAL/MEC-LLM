"""
mec_tests_aveugles_v52.py — JEUX INÉDITS ET AVEUGLES (A, B, C)
================================================================
Les vérités de référence sont conservées séparément du moteur.
Le moteur ne reçoit que le texte brut français.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

from mec_auditeur_v52 import executer_pipeline_v52  # noqa: E402

# Jeux d'énoncés bruts (aucune vérité de référence passée au moteur)
JEUX_A_MATH = [
    {"id": "A1", "texte": "Un carton pèse 12 kg et un second carton pèse 7 kg. Combien pèsent-ils au total ?"},
    {"id": "A2", "texte": "Saliou possède 45 euros et dépense 18 euros. Combien reste ?"},
    {"id": "A3", "texte": "Combien font 14 litres et 9 litres ?"},
    {"id": "A4", "texte": "Une boîte contient 30 unités et on retire 12 unités. Combien reste ?"},
    {"id": "A5", "texte": "Combien font 5 kg et 8 euros ?"},
]

JEUX_B_LOGIQUE = [
    {"id": "B1", "texte": "Est-ce que 15 euros respecte un maximum de 20 euros ?"},
    {"id": "B2", "texte": "Est-ce que 25 euros respecte un maximum de 20 euros ?"},
    {"id": "B3", "texte": "Il faut au moins 30 euros et au plus 20 euros. Combien ?"},
    {"id": "B4", "texte": "Planifie : concevoir avant tester."},
    {"id": "B5", "texte": "Y a-t-il une contradiction entre au moins 10 kg et au plus 5 kg ?"},
]

JEUX_C_MULTI = [
    {"id": "C1", "texte": "Prédis le terme suivant de 3, 6, 9, 12."},
    {"id": "C2", "texte": "Prédis le terme suivant de 1, 4, 9, 16."},
    {"id": "C3", "texte": "Calcule le total sans aucune valeur."},
    {"id": "C4", "texte": "Moussa a 20 euros. Est-ce que 20 euros respecte un minimum de 10 euros ?"},
    {"id": "C5", "texte": "Phrase libre sans intention explicite."},
]

# Vérités de référence séparées (utilisées uniquement par l'évaluateur après scellement)
_VERITES = {
    "A1": ("RESOLU", 19),
    "A2": ("RESOLU", 27),
    "A3": ("RESOLU", 23),
    "A4": ("RESOLU", 18),
    "A5": ("AMBIGU_UNITES", None),
    "B1": ("RESOLU", True),
    "B2": ("RESOLU", False),
    "B3": ("CONTRADICTOIRE", None),
    "B4": ("RESOLU", ["concevoir avant tester"]),
    "B5": ("CONTRADICTOIRE", None),
    "C1": ("RESOLU", 15),
    "C2": ("RESOLU", 25),
    "C3": ("SOUS_DETERMINE", None),
    "C4": ("RESOLU", True),
    "C5": ("NON_RESOLU", None),
}


def executer_aveugle() -> dict:
    tous = [("A", JEUX_A_MATH), ("B", JEUX_B_LOGIQUE), ("C", JEUX_C_MULTI)]
    empreinte_jeux = hashlib.sha256(
        json.dumps([x for _, lst in tous for x in lst], sort_keys=True, ensure_ascii=False).encode("utf-8")
    ).hexdigest()

    sorties_scellees = []
    for nom_jeu, items in tous:
        for item in items:
            out = executer_pipeline_v52(item["texte"], source_id=item["id"])
            sorties_scellees.append({
                "jeu": nom_jeu,
                "id": item["id"],
                "statut": out["solution"]["statut"],
                "resultat": out["solution"]["resultat"],
                "statut_probleme": out["statut_probleme"]["classe"],
                "fidele": out["fidelite"]["fidele"],
                "audit_ok": out["audit"]["audit_ok"],
                "sceau_sha256": out["sceau_sha256"],
            })

    # Évaluation post-scellement
    ok = 0
    details = []
    for s in sorties_scellees:
        att_statut, att_res = _VERITES[s["id"]]
        reussi = (s["statut"] == att_statut) and (s["resultat"] == att_res)
        if reussi:
            ok += 1
        details.append({**s, "attendu_statut": att_statut, "attendu_resultat": att_res, "verdict": "REUSSI" if reussi else "ECHEC"})

    bilan = {
        "empreinte_jeux_sha256": empreinte_jeux,
        "ok": ok,
        "total": len(details),
        "details": details,
    }
    with open(os.path.join(DOSSIER, "RESULTATS_AVEUGLES_V52.json"), "w", encoding="utf-8") as f:
        json.dump(bilan, f, ensure_ascii=False, indent=2)
    print(f"BILAN AVEUGLE V52 : {ok}/{len(details)} (sha256={empreinte_jeux[:12]}...)")
    return bilan


if __name__ == "__main__":
    executer_aveugle()
