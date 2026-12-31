# -*- coding: utf-8 -*-
"""
MEC-LLM V61 — Garde de l'espace expérimental V61.

Protections :
- écritures autorisées UNIQUEMENT sous V61_EXPERIMENTAL ;
- V24..V59_EXPERIMENTAL, V59_EXPERIMENTAL, V60_EXPERIMENTAL et BASE_V60 sont
  INTERDITS en écriture (protection absolue de la mission V61) ;
- gel du code V61 (modules, scripts, tests) avec horodatage et empreintes.

Aucune reprise du code garde V60 : fichier distinct, règles plus strictes
(la garde V60 n'interdit pas explicitement le patrimoine hors sa racine).
"""
import os
import time
import json

import mec_noyau_v61 as noyau

RACINE_V61 = noyau.RACINE
INTERDITS = tuple(
    os.path.join(noyau.RACINE_MEC, nom)
    for nom in ("V24..V59_EXPERIMENTAL", "V59_EXPERIMENTAL", "V60_EXPERIMENTAL")
)
INTERDITS += (os.path.join(RACINE_V61, "BASE_V60"),)
DOSSIERS_GEL_V61 = ("modules", "scripts", "tests")


def assert_ecriture_autorisee(chemin):
    """N'autorise l'écriture que sous V61_EXPERIMENTAL, hors BASE_V60."""
    chemin_abs = os.path.abspath(chemin)
    if not chemin_abs.startswith(RACINE_V61 + os.sep):
        raise PermissionError("ECRITURE_INTERDITE_HORS_V61: %s" % chemin_abs)
    for interdit in INTERDITS:
        if chemin_abs.startswith(interdit):
            raise PermissionError("PROTECTION_ABSOLUE (patrimoine/BASE_V60): %s" % chemin_abs)
    return True


def geler_code_v61(liste_modules=None):
    """Fige le code V61 : empreinte SHA-256 de chaque fichier + horodatage."""
    empreintes = {}
    for dossier in DOSSIERS_GEL_V61:
        racine_d = os.path.join(RACINE_V61, dossier)
        if not os.path.isdir(racine_d):
            continue
        for rac, _, fichiers in os.walk(racine_d):
            if "__pycache__" in rac:
                continue
            for f in fichiers:
                if not f.endswith(".py"):
                    continue
                p = os.path.join(rac, f)
                rel = os.path.relpath(p, RACINE_V61)
                empreintes[rel] = noyau.sha256_fichier(p)
    dossier_gel = os.path.join(RACINE_V61, "manifestes")
    os.makedirs(dossier_gel, exist_ok=True)
    gel = {"horodatage_gel": noyau.horodatage(), "empreintes": empreintes,
           "nb_fichiers": len(empreintes)}
    with open(os.path.join(dossier_gel, "GEL_CODE_V61.json"), "w", encoding="utf-8") as f:
        json.dump(gel, f, indent=1, ensure_ascii=False)
    return gel


def verifier_gel_v61():
    """Vérifie le gel courant : tout écart = code modifié après le gel."""
    chemin = os.path.join(RACINE_V61, "manifestes", "GEL_CODE_V61.json")
    if not os.path.exists(chemin):
        return {"ok": False, "anomalies": ["GEL_ABSENT"]}
    gel = json.load(open(chemin, encoding="utf-8"))
    anomalies = []
    for rel, empreinte in gel["empreintes"].items():
        p = os.path.join(RACINE_V61, rel)
        if not os.path.exists(p):
            anomalies.append({"fichier": rel, "anomalie": "FICHIER_ABSENT"})
        elif noyau.sha256_fichier(p) != empreinte:
            anomalies.append({"fichier": rel, "anomalie": "FICHIER_MODIFIE"})
    return {"ok": not anomalies, "anomalies": anomalies,
            "horodatage_gel": gel["horodatage_gel"], "nb_fichiers": gel["nb_fichiers"]}
