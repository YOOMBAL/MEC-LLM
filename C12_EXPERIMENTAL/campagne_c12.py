# -*- coding: utf-8 -*-
"""C12 — CAMPAGNE : exécution AVEUGLE puis évaluation SÉPARÉE (mandat §6/§8/§9).

PHASE 1 (exécution) : le moteur voit les situations, connaissances, règles et
altérations du banc — JAMAIS les attendus. Les réponses brutes sont écrites
AVANT toute comparaison.

PHASE 2 (évaluation) : l'évaluateur vérifie le SCELLEMENT, charge les attendus
et les réponses brutes, calcule les indicateurs (§9) et la comparaison
A/B/C (§6). Le moteur n'est jamais son propre évaluateur : évaluateur et
moteur sont deux modules séparés ; la qualification reste
« NON INDEPENDANTE — ÉVALUATION INTERNE » (pas de contrôleur externe).

Conditions (§6) — mêmes problèmes, mêmes règles, mêmes critères :
  A — sans e7 ; B — e7 présente, récupération contrôlée ; C — récupération normale.
"""
import copy
import hashlib
import json
import os
import sys
import time

sys.path.insert(0, "/home/user/MEC-LLM/ESPACE_EXP_E")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from memoire_connaissances_e1 import MemoireConnaissances
from relations_typees_e2 import MemoireRelations
from questions_hypotheses_e3 import MoteurQuestionsHypotheses
from decisions_e6 import RegistreDecisions
from memoire_longue_e7 import MemoireLongue
from bancs_c12 import generer_banc, sceller, verifier_scellement, separer_probleme
from integration_cognitive_c12 import (MoteurCognitif, ComprehensionSituation,
                                       MoteurDeduction, _cle, _pred)

RACINE = os.path.dirname(os.path.abspath(__file__))
DOSSIER_BANCS = os.path.join(RACINE, "bancs")
DOSSIER_REPONSES = os.path.join(RACINE, "reponses_brutes")
VERSION_MODULES = {"integration_cognitive_c12.py": "1.0", "bancs_c12.py": "1.0",
                   "evaluation_c12.py": "1.0", "campagne_c12.py": "1.0"}
QUALIFICATION = "NON INDEPENDANTE — ÉVALUATION INTERNE"


def empreinte_fichier(chemin):
    return hashlib.sha256(open(chemin, "rb").read()).hexdigest()


# --------------------------------------------------------- phase 1 : exécution
def preparer_environnement(probleme, connaissances_lot=None):
    """Environnement e1–e7 NEUF peuplé depuis les specs du banc (sans attendus).
    Les clés locales k0/k1… sont mappées sur les identifiants e1 réels."""
    m = MemoireConnaissances()
    r = MemoireRelations(m)
    e3 = MoteurQuestionsHypotheses(m, r)
    e6 = RegistreDecisions(m)
    e7 = MemoireLongue(m, r, decisions=e6)
    id_map = {}
    for k in (connaissances_lot or []) + probleme.get("connaissances", []):
        eid = m.ajouter(k["type"], copy.deepcopy(k["contenu"]), k["source"],
                        k["confiance"], statut=k["statut"])
        if k.get("id_local"):
            id_map[k["id_local"]] = eid
    for rel in probleme.get("relations_e2", []):
        r.ajouter(rel["type"], id_map[rel["entre"][0]], id_map[rel["entre"][1]],
                  copy.deepcopy(rel["preuves"]), forcer=rel.get("forcer", False))
    for rev in probleme.get("revisions", []):
        m.reviser(id_map[rev["id_local"]], contenu=copy.deepcopy(rev["contenu"]),
                  motif=rev["motif"], source="banc")
    return m, r, e3, e6, e7, id_map


def appliquer_alteration(reponse, alteration):
    """Injecte l'erreur VOLONTAIRE du protocole EXP F dans la trace (le type
    d'erreur est déclaré par le banc — l'attendu est connu à la construction)."""
    trace = reponse["raisonnement"]
    etapes = trace["etapes"]
    if not etapes:
        return reponse
    if alteration["type"] == "premisse_non_justifiee":
        etapes[-1]["premisses"].append(alteration["premisse_inventee"])
    elif alteration["type"] == "connaissance_obsolete":
        etapes[-1]["connaissances"].append(copy.deepcopy(alteration["conn"]))
    elif alteration["type"] == "conclusion_trop_affirmative":
        if reponse.get("conclusion"):
            # fabrication contrôlée : une étape est rétrogradée au niveau
            # « fait_enregistre » tandis que la conclusion est surélevée —
            # l'incohérence doit être DÉTECTÉE (niveau > min des prémisses)
            etapes[-1]["niveau"] = "fait_enregistre"
            reponse["conclusion"]["niveau"] = "conclusion"
            reponse["modalite"] = "conclusion"
    return reponse


def reponse_compacte(reponse):
    """Réponse brute : tout ce que l'évaluateur doit examiner (traces incluses)."""
    comp = {k: reponse[k] for k in ("situation", "mode", "modalite", "conclusion",
                                    "explication", "recuperations",
                                    "contradictions_detectees",
                                    "regles_utilisees", "raisonnement",
                                    "comprehension") if k in reponse}
    if "auto_examen" in reponse:
        comp["auto_examen"] = reponse["auto_examen"]
    if "correction_record" in reponse:
        comp["correction_record"] = reponse["correction_record"]
    if "apres_redemarrage" in reponse:
        comp["apres_redemarrage"] = reponse["apres_redemarrage"]
    return comp


def executer_banc(jeu, condition, banc):
    """PHASE 1 — exécution aveugle de tous les problèmes du banc en « condition »."""
    moteur_mode = {"A": "aucune_memoire", "B": "desactivee", "C": "normale"}[condition]
    reponses, durees = [], 0.0
    problemes_par_id = {p["id"]: p for p in banc["problemes"]}
    # problèmes hors lots : environnement individuel
    individuels = [p for p in banc["problemes"] if p.get("lot") is None]
    # EXP E : un lot = enseignement → SCELLEMENT réel (export/rechargement) →
    # réutilisation ; l'enseignement passe par e1/e7 RÉELS
    for p in individuels:
        m, r, e3, e6, e7, _ = preparer_environnement(p)
        moteur = MoteurCognitif(m, r, moteur_e3=e3, decisions=e6,
                                memoire_longue=e7, regles=p.get("regles"),
                                transitifs=p.get("transitifs"),
                                mode_recuperation=moteur_mode,
                                identifiant="%s-%s" % (jeu, condition))
        t0 = time.time()
        reponse = moteur.repondre(ComprehensionSituation(p["id"], p["situation"]))
        if p.get("alteration"):
            reponse = appliquer_alteration(reponse, p["alteration"])
            auto = moteur.verifier(reponse)
            record = moteur.corriger(reponse, ComprehensionSituation(p["id"],
                                                                     p["situation"]))
            reponse["correction_record"] = {"corrections": record["corrections"],
                                            "apres": record["apres"]}
        durees += time.time() - t0
        reponses.append(reponse_compacte(reponse))
    # EXP E par lots (redémarrage RÉEL : export → chargement complet)
    for lot in banc.get("lots_e", []):
        probleme_modele = next(p for p in banc["problemes"] if p.get("lot") ==
                               lot["id_lot"])
        m, r, e3, e6, e7, _ = preparer_environnement({}, lot["connaissances"])
        # enseignement consigné puis FERMETURE : export + abandon des objets
        dossier = os.path.join(DOSSIER_REPONSES, "lot_%s_%s_%s"
                               % (jeu, condition, lot["id_lot"]))
        os.makedirs(dossier, exist_ok=True)
        chemins = {k: os.path.join(dossier, k + ".json")
                   for k in ("memoire", "relations", "e7")}
        m.exporter(chemins["memoire"])
        r.exporter(chemins["relations"])
        e7.exporter(chemins["e7"])
        empreintes_avant = {k: empreinte_fichier(v) for k, v in chemins.items()}
        del m, r, e3, e6, e7
        m2 = MemoireConnaissances.charger(chemins["memoire"])
        r2 = MemoireRelations.charger(chemins["relations"], m2)
        e7_2 = MemoireLongue.charger(chemins["e7"], m2, r2)
        for p in banc["problemes"]:
            if p.get("lot") != lot["id_lot"]:
                continue
            moteur = MoteurCognitif(m2, r2, moteur_e3=None, decisions=None,
                                    memoire_longue=e7_2, regles=p.get("regles"),
                                    transitifs=p.get("transitifs"),
                                    mode_recuperation=moteur_mode,
                                    identifiant="%s-%s" % (jeu, condition))
            t0 = time.time()
            reponse = moteur.repondre(ComprehensionSituation(p["id"],
                                                             p["situation"]))
            durees += time.time() - t0
            reponse["apres_redemarrage"] = True
            reponse["empreintes_lot"] = empreintes_avant
            reponses.append(reponse_compacte(reponse))
    return reponses, round(durees, 3)


def phase_execution():
    """PHASE 1 — bancs générés+scellés, puis exécution AVEUGLE (sans attendus)."""
    os.makedirs(DOSSIER_REPONSES, exist_ok=True)
    meta = {}
    for jeu in ("DEV", "VAL"):
        banc = generer_banc(jeu)
        emp = sceller(banc, DOSSIER_BANCS)
        assert verifier_scellement(DOSSIER_BANCS, jeu)
        meta[jeu] = {"scellement": emp, "nb_problemes": len(banc["problemes"])}
        vue_moteur = [separer_probleme(p) for p in banc["problemes"]]
        for condition in ("A", "B", "C"):
            reponses, duree = executer_banc(jeu, condition, banc)
            chemin = os.path.join(DOSSIER_REPONSES, "brutes_%s_%s.json"
                                  % (jeu, condition))
            with open(chemin, "w", encoding="utf-8") as f:
                json.dump({"jeu": jeu, "condition": condition, "duree_s": duree,
                           "nb": len(reponses), "reponses": reponses},
                          f, ensure_ascii=False)
            print("phase 1 : %s/%s → %d réponses brutes (%.1fs) — %s…"
                  % (jeu, condition, len(reponses), duree,
                     empreinte_fichier(chemin)[:12]))
    chemin_meta = os.path.join(DOSSIER_BANCS, "META_SCELLEMENT.json")
    with open(chemin_meta, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)
    print("scellements :", json.dumps(meta))
    return meta


if __name__ == "__main__":
    phase_execution()
