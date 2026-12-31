"""
mec_sens_contextuel_v27.py — MEC-LLM V27 : Polysémie contextuelle
==================================================================
Désambiguïse un mot polysémique à l'aide d'indices lexicaux du contexte.
Si aucun indice ou plusieurs sens à égalité : retourne AMBIGU (ne devine pas).
"""
from __future__ import annotations

import re
from typing import Any

LEXIQUE_POLYSEMIQUE: dict[str, dict[str, set[str]]] = {
    "avocat": {
        "avocat_metier": {"tribunal", "procès", "proces", "client", "juge", "droit", "plaide", "plaidoyer", "loi"},
        "avocat_fruit": {"manger", "mange", "salade", "fruit", "noyau", "mûr", "mur", "cuisine", "marché", "marche", "vert"},
    },
    "souris": {
        "souris_animal": {"chat", "fromage", "rongeur", "queue", "mange", "trou", "animal"},
        "souris_informatique": {"ordinateur", "écran", "ecran", "clic", "cliquer", "curseur", "usb", "clavier"},
    },
    "banque": {
        "banque_finance": {"argent", "compte", "crédit", "credit", "virement", "prêt", "pret", "euro", "banquier"},
        "banque_donnees": {"données", "donnees", "images", "base", "serveur", "archives", "fichiers"},
    },
}


def desambiguiser(mot: str, contexte: str) -> dict[str, Any]:
    """Sélectionne le sens compatible avec le contexte ou retourne AMBIGU."""
    m = mot.strip().lower()
    if m not in LEXIQUE_POLYSEMIQUE:
        return {"mot": m, "statut": "INCONNU", "sens": None, "indices": {}}

    jetons = set(re.findall(r"[a-zàâçéèêëîïôùûüÿœæ]+", contexte.lower()))
    scores: dict[str, list[str]] = {}
    for sens, indices in LEXIQUE_POLYSEMIQUE[m].items():
        trouves = sorted(jetons & indices)
        if trouves:
            scores[sens] = trouves

    if not scores:
        return {"mot": m, "statut": "AMBIGU", "sens": None, "raison": "aucun indice contextuel", "indices": {}}

    max_score = max(len(v) for v in scores.values())
    gagnants = [s for s, v in scores.items() if len(v) == max_score]
    if len(gagnants) > 1:
        return {
            "mot": m,
            "statut": "AMBIGU",
            "sens": None,
            "candidats": gagnants,
            "indices": scores,
            "raison": "egalite d'indices entre plusieurs sens",
        }

    sens_choisi = gagnants[0]
    return {
        "mot": m,
        "statut": "DESAMBIGUISE",
        "sens": sens_choisi,
        "indices": scores[sens_choisi],
    }
