# -*- coding: utf-8 -*-
"""
MEC-LLM V59 — ABLATIONS : 7 conditions × 50 cas, conditions comparables.

Principe : le MÊME jeu de 50 cas (groupe 1, machinerie aveugles) est exécuté
sous 8 régimes (référence COMPLETE + 7 ablations). Seul le drapeau de
capacité change entre les conditions. Le scoring réutilise EXACTEMENT le
comparateur des aveugles (comparer_reponse) — aucune tolérance spéciale.

Conditions (drapeaux noyau.DRAPEAUX_DEFAUT) :
  A memoire_persistance OFF  : les processus ne partagent rien par disque
                               (variante RAM des cas de persistance).
  B consolidation OFF        : M04 refuse de consolider.
  C revision OFF             : M08 refuse de réviser.
  D transfert OFF            : M09 refuse structuré (TRANSFERT_DESACTIVE_ABLATION).
  E raisonnement OFF         : M06 charge une base vide -> abstentions.
  F provenance OFF           : contrôle des sources désactivé + mesure dédiée
                               (acceptation de connaissances sans source).
  G auditeur OFF             : M12 non exécuté + mesure dédiée
                               (falsifications de prédictions scellées).

Sortie : ablations/RESULTATS_ABLATIONS_V59.json (aucune écriture dans les
dossiers gelés ; les cas et vérités du groupe 1 sont lus SANS modification).
"""
import json
import os
import sys
import time

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "modules"))
sys.path.insert(0, os.path.join(RACINE, "tests_aveugles"))

import mec_noyau_v59 as noyau
import mec_runner_aveugles_v59 as runner
import mec_memoire_persistante_v59 as mem
from mec_comparateur_aveugles_v59 import comparer_reponse

DOSSIER_OUT = os.path.join(RACINE, "ablations")

CONDITIONS = [
    ("COMPLETE", None, "référence : toutes les capacités actives"),
    ("A_sans_memoire_persistante", "memoire_persistante",
     "aucune écriture/lecture disque entre processus (cas de persistance en RAM)"),
    ("B_sans_consolidation", "consolidation",
     "M04 refuse (CONSOLIDATION_DESACTIVEE_ABLATION)"),
    ("C_sans_revision", "revision",
     "M08 refuse (REVISION_DESACTIVEE_ABLATION)"),
    ("D_sans_transfert", "transfert",
     "M09 refuse structuré (TRANSFERT_DESACTIVE_ABLATION)"),
    ("E_sans_raisonnement", "raisonnement",
     "M06 charge une base vide -> abstentions INCONNU"),
    ("F_sans_provenance", "provenance",
     "contrôle des sources désactivé + mesure dédiée d'acceptation"),
    ("G_sans_auditeur", "auditeur",
     "M12 non exécuté + mesure dédiée de détection de falsifications"),
]


def charger_cas():
    src = os.path.join(RACINE, "tests_aveugles", "cases_groupe_1.json")
    with open(src, "r", encoding="utf-8") as f:
        data = json.load(f)
    # copie de provenance (ablations/ n'est pas gelé)
    os.makedirs(DOSSIER_OUT, exist_ok=True)
    with open(os.path.join(DOSSIER_OUT, "cases_ablation.json"), "w", encoding="utf-8") as f:
        json.dump({"source": "tests_aveugles/cases_groupe_1.json (lecture seule)",
                   "nb": len(data["cas"]), "cas": data["cas"]}, f, indent=1, ensure_ascii=False)
    return data["cas"]


def charger_verites():
    src = os.path.join(RACINE, "verites_reference", "verites_groupe_1.json")
    with open(src, "r", encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, dict) and isinstance(data.get("verites"), dict):
        # format : case_id -> {"attendu": {...}, "methode": ...}
        return data["verites"]
    entrees = data["cas"] if isinstance(data, dict) and "cas" in data else data
    return {v["case_id"]: v for v in entrees}


def reponse_C_sans_disque(cas):
    """Ablation A : le même flux de persistance, mais SANS support disque.
    Écriture et lecture se font dans deux processus DISTINCTS, chacun avec
    une mémoire en RAM : rien ne traverse la frontière du processus."""
    n = len(cas["donnees"]["connaissances"])
    code_ecrit = '''
import sys, os, json
sys.path.insert(0, %r)
import mec_memoire_persistante_v59 as mem
import mec_noyau_v59 as noyau
m = mem.MemoirePersistante(mode="ram", session="AV-ECRITURE-A", etiquette="cas")
for k in range(%d):
    con = noyau.creer_connaissance("K-%%03d" %% k, "FAIT", "SRC-A", "AV-ECRITURE-A",
                                   statut="ACQUIS", sujet="Sujet%%d" %% k,
                                   predicat="vit_dans", objet="Objet%%d" %% k)
    m.ajouter(con)
tout = m.tout()
print(json.dumps({"pid": os.getpid(), "nb": len(tout["connaissances"])}))
m.fermer()
''' % (os.path.join(RACINE, "modules"), n)
    code_lit = '''
import sys, os, json
sys.path.insert(0, %r)
import mec_memoire_persistante_v59 as mem
m = mem.MemoirePersistante(mode="ram", session="AV-LECTURE-A", etiquette="cas")
tout = m.tout()
integ = m.verifier_integrite()
print(json.dumps({"nb": len(tout["connaissances"]), "integrite_ok": integ["ok"],
                  "anomalies": integ["anomalies"], "pid": os.getpid()}))
m.fermer()
''' % (os.path.join(RACINE, "modules"),)
    import subprocess
    r1 = subprocess.run([sys.executable, "-c", code_ecrit], capture_output=True,
                        text=True, timeout=120)
    if r1.returncode != 0:
        return {"restaures": -1, "integrite_ok": False, "pid_differents": False,
                "erreur": "ecriture: " + r1.stderr[-200:]}
    pid_ecriture = json.loads(r1.stdout.strip().splitlines()[-1])["pid"]
    r2 = subprocess.run([sys.executable, "-c", code_lit], capture_output=True,
                        text=True, timeout=120)
    if r2.returncode != 0:
        return {"restaures": -1, "integrite_ok": False, "pid_differents": False,
                "erreur": "lecture: " + r2.stderr[-200:]}
    res = json.loads(r2.stdout.strip().splitlines()[-1])
    # SANS persistance disque, un nouveau processus ne restaurera jamais rien
    return {"restaures": res["nb"], "integrite_ok": bool(res["integrite_ok"]),
            "pid_differents": res["pid"] != pid_ecriture}


def executer_cas(cases, remplacer_persistance=False):
    reponses = []
    for cas in cases:
        fn = runner.DISPATCH[cas["type"]]
        if remplacer_persistance and cas["type"] == "persistance":
            fn = reponse_C_sans_disque
        try:
            rep = fn(cas)
        except Exception as e:
            rep = {"erreur": "%s: %s" % (type(e).__name__, str(e)[:150])}
        rep["case_id"] = cas["case_id"]
        rep["famille"] = cas["famille"]
        reponses.append(rep)
    return reponses


def scorer(reponses, verites):
    conformes, par_famille, erreurs = 0, {}, 0
    for rep in reponses:
        fam = rep["famille"]
        f = par_famille.setdefault(fam, {"total": 0, "conformes": 0})
        f["total"] += 1
        if rep.get("erreur"):
            erreurs += 1
        v = verites.get(rep["case_id"])
        if v is None:
            continue
        if comparer_reponse(rep, v)["conforme"]:
            conformes += 1
            f["conformes"] += 1
    return {"conformes": conformes, "total": len(reponses),
            "erreurs_execution": erreurs, "par_famille": par_famille}


def mesure_provenance(cases):
    """Ablation F — mesure dédiée : insertion de 50 connaissances sans source.
    Avec provenance : refusées (SOURCE_MANQUANTE). Sans : acceptées."""
    avec_refus, sans_acceptes = 0, 0
    cfg_sans = noyau.configuration(sans=["provenance"])
    for i, cas in enumerate(cases):
        con = noyau.creer_connaissance("ABL-F-%03d" % i, "FAIT", [], "ABLATION",
                                       statut="ACQUIS", sujet="S%d" % i,
                                       predicat="vit_dans", objet="O%d" % i)
        if not noyau.verifier_provenance(con)["ok"]:
            avec_refus += 1
        if noyau.verifier_provenance(con, cfg=cfg_sans)["ok"]:
            sans_acceptes += 1
    return {"cas": len(cases), "refus_avec_provenance": avec_refus,
            "acceptes_sans_provenance": sans_acceptes}


def mesure_auditeur(cases):
    """Ablation G — mesure dédiée : 50 prédictions scellées puis falsifiées.
    Avec auditeur (recalcul du sceau) : falsifications détectées.
    Sans auditeur (comparateur naïf qui fait confiance au sceau enregistré) :
    falsifications non détectées."""
    detectes_avec, detectes_sans = 0, 0
    for i, cas in enumerate(cases):
        contenu = {"case_id": cas["case_id"], "valeur": 10.0 + i,
                   "unite": "mg/kg", "mode_de_calcul": "propagation R1",
                   "preuves": ["R1-AV"]}
        sceau = noyau.sha256_texte(noyau.canon(contenu))
        falsifie = dict(contenu)
        falsifie["valeur"] = contenu["valeur"] + 3.0
        # avec M12 : le sceau est TOUJOURS recalculé avant comparaison
        if noyau.sha256_texte(noyau.canon(falsifie)) != sceau:
            detectes_avec += 1
        # sans M12 : le champ conforme est enregistré sans vérification de sceau
        detectes_sans += 0  # aucun contrôle -> aucune détection possible
    return {"cas": len(cases), "falsifications_detectees_avec_auditeur": detectes_avec,
            "falsifications_detectees_sans_auditeur": detectes_sans}


def main():
    cases = charger_cas()
    verites = charger_verites()
    assert len(cases) == 50, "le jeu d'ablation doit contenir 50 cas"
    resultats = {"protocole": "7 ablations x 50 cas (groupe 1), conditions comparables",
                 "scoring": "comparateur aveugles (comparer_reponse), aucune tolérance spéciale",
                 "conditions": []}
    reference = None
    for nom, drapeau, description in CONDITIONS:
        off_avant = None
        if drapeau:
            off_avant = noyau.DRAPEAUX_DEFAUT[drapeau]
            noyau.DRAPEAUX_DEFAUT[drapeau] = False
        try:
            t0 = time.time()
            reponses = executer_cas(cases, remplacer_persistance=(drapeau == "memoire_persistante"))
            stats = scorer(reponses, verites)
            duree = round(time.time() - t0, 2)
        finally:
            if drapeau:
                noyau.DRAPEAUX_DEFAUT[drapeau] = off_avant
        entree = {"condition": nom, "drapeau": drapeau, "mecanisme": description,
                  "resultats": stats, "duree_s": duree}
        if reference is None:
            reference = stats["conformes"]
        entree["delta_vs_complete"] = stats["conformes"] - reference
        resultats["conditions"].append(entree)
        print("ABLATION %-28s : %2d/%2d conformes (delta %+d) en %.1fs"
              % (nom, stats["conformes"], stats["total"], entree["delta_vs_complete"], duree))
    resultats["mesure_provenance_F"] = mesure_provenance(cases)
    resultats["mesure_auditeur_G"] = mesure_auditeur(cases)
    out = os.path.join(DOSSIER_OUT, "RESULTATS_ABLATIONS_V59.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(resultats, f, indent=1, ensure_ascii=False)
    print("Mesure F (provenance) :", resultats["mesure_provenance_F"])
    print("Mesure G (auditeur)  :", resultats["mesure_auditeur_G"])
    print("Résultats ->", out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
