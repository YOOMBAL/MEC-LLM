# -*- coding: utf-8 -*-
"""
MEC-LLM V59 — Garde de protection des versions historiques et gel du code.

Responsabilités :
  1. Comparer systématiquement les empreintes SHA-256 de l'historique
     (V24 à V58) avant et après chaque phase majeure.
  2. Bloquer toute écriture hors de V59_EXPERIMENTAL.
  3. Geler le code des modules avant la création des jeux aveugles
     et vérifier que le gel est intact pendant les protocoles.
  4. Produire un rapport d'incident et interrompre l'expérience si une
     empreinte historique change.
"""
import os
import json
import time

import mec_noyau_v59 as noyau

EXTENSIONS = (".py", ".txt", ".md", ".json")
BASELINE = os.path.join(noyau.RACINE, "manifestes", "BASELINE_HISTORIQUE_V59.json")
GEL = os.path.join(noyau.RACINE, "manifestes", "GEL_CODE_V59.txt")


def empreinte_arborescence(racine, exclure=None):
    """Empreinte SHA-256 de tous les fichiers suivis d'une arborescence."""
    empreintes = {}
    for rac, dirs, files in os.walk(racine):
        if "__pycache__" in rac:
            continue
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        for f in sorted(files):
            if f.endswith(EXTENSIONS):
                p = os.path.join(rac, f)
                rel = os.path.relpath(p, racine)
                if exclure and rel.startswith(exclure):
                    continue
                empreintes[rel] = noyau.sha256_fichier(p)
    return empreintes


def charger_baseline():
    with open(BASELINE, "r", encoding="utf-8") as f:
        return json.load(f)


def verifier_historique(baseline=None, nouveaux_autorises=False):
    """Compare l'état actuel de l'historique (V24→V58) à la baseline.

    Retourne un rapport. Toute modification d'un fichier suivi est une
    anomalie bloquante (incident). Les fichiers nouveaux sont signalés
    séparément (non bloquants si nouveaux_autorises).
    """
    baseline = baseline or charger_baseline()
    actuel = empreinte_arborescence(noyau.RACINE_MEC)
    modifies, manquants, nouveaux = [], [], []
    for chemin, empreinte in baseline["empreintes"].items():
        if chemin not in actuel:
            manquants.append(chemin)
        elif actuel[chemin] != empreinte:
            modifies.append(chemin)
    if nouveaux_autorises is False:
        for chemin in actuel:
            if chemin not in baseline["empreintes"]:
                nouveaux.append(chemin)
    ok = not modifies and not manquants
    return {
        "ok": ok,
        "nb_fichiers_baseline": len(baseline["empreintes"]),
        "modifies": modifies,
        "manquants": manquants,
        "nouveaux": nouveaux,
        "horodatage": noyau.horodatage(),
    }


def assert_ecriture_autorisee(chemin):
    """Interdit toute écriture hors de V59_EXPERIMENTAL."""
    chemin_abs = os.path.abspath(chemin)
    if not chemin_abs.startswith(noyau.RACINE + os.sep):
        raise PermissionError("ECRITURE_INTERDITE_HORS_V59: %s" % chemin_abs)
    return True


DOSSIERS_GEL = ("modules", "sessions", "scripts", "tests", "tests_aveugles")


def geler_code(liste_modules=None):
    """Fige TOUT le code V59 (modules, sessions, scripts, tests, aveugles) :
    empreinte SHA-256 de chaque fichier + horodatage."""
    empreintes = {}
    for dossier in DOSSIERS_GEL:
        racine_d = os.path.join(noyau.RACINE, dossier)
        if not os.path.isdir(racine_d):
            continue
        for rac, _, files in os.walk(racine_d):
            if "__pycache__" in rac or "memoire_cas" in rac:
                continue
            for f in sorted(files):
                if f.endswith(".py") and not f.startswith("aide_"):
                    p = os.path.join(rac, f)
                    rel = os.path.relpath(p, noyau.RACINE)
                    empreintes[rel] = noyau.sha256_fichier(p)
    contenu = {
        "horodatage_gel": noyau.horodatage(),
        "pid": noyau.pid(),
        "modules": empreintes,
    }
    with open(GEL, "w", encoding="utf-8") as f:
        json.dump(contenu, f, indent=1, ensure_ascii=False)
    return contenu


def verifier_gel():
    """Vérifie que le gel du code est intact (aucun fichier gelé modifié)."""
    if not os.path.exists(GEL):
        return {"ok": False, "anomalie": "GEL_ABSENT"}
    with open(GEL, "r", encoding="utf-8") as f:
        gel = json.load(f)
    divergences = []
    for rel, empreinte in gel["modules"].items():
        p = os.path.join(noyau.RACINE, rel)
        if not os.path.exists(p):
            divergences.append({"module": rel, "anomalie": "FICHIER_SUPPRIME"})
        elif noyau.sha256_fichier(p) != empreinte:
            divergences.append({"module": rel, "anomalie": "FICHIER_MODIFIE"})
    # nouveaux fichiers .py non gelés
    ajoutes = []
    for dossier in DOSSIERS_GEL:
        racine_d = os.path.join(noyau.RACINE, dossier)
        if not os.path.isdir(racine_d):
            continue
        for rac, _, files in os.walk(racine_d):
            if "__pycache__" in rac or "memoire_cas" in rac:
                continue
            for f in files:
                if f.endswith(".py"):
                    rel = os.path.relpath(os.path.join(rac, f), noyau.RACINE)
                    if rel not in gel["modules"]:
                        ajoutes.append(rel)
    ok = not divergences and not ajoutes
    return {"ok": ok, "divergences": divergences, "modules_ajoutes": ajoutes,
            "horodatage_gel": gel["horodatage_gel"]}


def produire_rapport_incident(raison, details, destination=None):
    """Rapport d'incident (mission §2 : arrêt immédiat si empreinte changée)."""
    destination = destination or os.path.join(
        noyau.RACINE, "rapports", "RAPPORT_INCIDENT_%s.md" % time.strftime("%H%M%S")
    )
    with open(destination, "w", encoding="utf-8") as f:
        f.write("# RAPPORT D'INCIDENT — MEC-LLM V59\n\n")
        f.write("- Horodatage : %s\n" % noyau.horodatage())
        f.write("- PID : %s\n" % noyau.pid())
        f.write("- Raison : %s\n\n" % raison)
        f.write("## Détails\n\n```json\n%s\n```\n" % json.dumps(details, indent=1, ensure_ascii=False))
    return destination
