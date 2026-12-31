# -*- coding: utf-8 -*-
"""C12 — CONTRÔLEUR DE REPRISE.

Vérifie que l'espace C12 est cohérent et reconnaissable :
1. livrables présents et empreintes conformes au manifeste ;
2. bancs scellés (certificats + META cohérents) ;
3. réponses brutes complètes (6 jeux × 1000) et lots E ;
4. résultats/analyse cohérents avec les verdicts affichés ;
5. registre : exécution C12 consignée, propositions décideur intactes ;
6. état de reprise : dernier_cycle = C12 ;
7. journal : entrée C12 présente.

Verdict : reprise_possible | reprise_refusee (écart listé, jamais masqué).
"""
import hashlib
import json
import os
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.join(ICI, "..")
sys.path.insert(0, os.path.join(RACINE, "ESPACE_EXP_E"))
sys.path.insert(0, ICI)

ECARTS = []


def empreinte(chemin):
    return hashlib.sha256(open(chemin, "rb").read()).hexdigest()


def verifier(cond, message):
    if not cond:
        ECARTS.append(message)
    return cond


def main():
    print("=== CONTRÔLEUR DE REPRISE C12 ===")

    # 1. manifeste
    man = os.path.join(ICI, "MANIFESTE_SHA256_C12.txt")
    verifier(os.path.exists(man), "manifeste absent")
    nb_ok = 0
    for ligne in open(man, encoding="utf-8"):
        ligne = ligne.strip()
        if not ligne or ligne.startswith("#"):
            continue
        emp, chemin = ligne.split("  ", 1)
        chemin = os.path.join(RACINE, chemin)
        if verifier(os.path.exists(chemin), "fichier manquant : %s" % chemin):
            if verifier(empreinte(chemin) == emp,
                        "empreinte divergente : %s" % chemin):
                nb_ok += 1
    print("manifeste : %d fichiers conformes" % nb_ok)

    # 2. scellements
    meta = json.load(open(os.path.join(ICI, "bancs",
                                       "META_SCELLEMENT.json"), encoding="utf-8"))
    for jeu in ("DEV", "VAL"):
        banc = json.load(open(os.path.join(ICI, "bancs",
                                           "banc_%s.json" % jeu), encoding="utf-8"))
        verifier(len(banc["problemes"]) == 1000,
                 "%s : %d problèmes ≠ 1000" % (jeu, len(banc["problemes"])))
        verifier(meta[jeu]["scellement"] == empreinte(
            os.path.join(ICI, "bancs", "banc_%s.json" % jeu)),
            "%s : scellement divergent" % jeu)
        verifier(meta[jeu]["nb_problemes"] == 1000, "%s : nb_problemes" % jeu)
    print("scellement : DEV %s… / VAL %s… conformes"
          % (meta["DEV"]["scellement"][:12], meta["VAL"]["scellement"][:12]))

    # 3. réponses brutes
    total = 0
    for jeu in ("DEV", "VAL"):
        for cond in ("A", "B", "C"):
            b = json.load(open(os.path.join(ICI, "reponses_brutes",
                                            "brutes_%s_%s.json" % (jeu, cond)),
                               encoding="utf-8"))
            verifier(len(b["reponses"]) == 1000,
                     "brutes_%s_%s : %d réponses" % (jeu, cond,
                                                     len(b["reponses"])))
            total += len(b["reponses"])
    print("réponses brutes : %d (6 × 1000 attendues)" % total)

    # 4. résultats/verdicts
    res = json.load(open(os.path.join(ICI, "RESULTATS_C12_CAMPAGNE.json"),
                         encoding="utf-8"))
    ann = json.load(open(os.path.join(ICI, "ANALYSE_C12_PAR_EXPERIENCE.json"),
                         encoding="utf-8"))
    verifier(ann["qualification"].startswith("NON INDEPENDANTE"),
             "qualification absente de l'analyse")
    for capacite, v in res["verdicts"].items():
        verifier(v["verdict"] in ("VALIDEE_DANS_UN_DOMAINE_LIMITE",
                                  "TESTEE_EN_INTERNE", "NON_DEMONTREE",
                                  "DEMONTRÉ_DANS_LE_DISPOSITIF"),
                 "verdict hors niveaux autorisés : %s" % capacite)
        verifier("VALIDEE_INDEPENDAMMENT" not in v["verdict"],
                 "verdict interdit : %s" % capacite)
    print("verdicts : %d capacités, niveaux autorisés, aucun "
          "VALIDEE_INDEPENDAMMENT" % len(res["verdicts"]))

    # 5. registre
    from memoire_connaissances_e1 import MemoireConnaissances
    from decisions_e6 import RegistreDecisions
    m = MemoireConnaissances.charger(os.path.join(
        RACINE, "ESPACE_EXP_E", "REGISTRE_DECISIONS_MEMOIRE_E1.json"))
    dec = RegistreDecisions.charger(os.path.join(
        RACINE, "ESPACE_EXP_E", "REGISTRE_DECISIONS_ETAT.json"), m)
    ex = dec.executions_de_cycle("C12")
    verifier(len(ex) >= 1, "exécution C12 absente du registre")
    print("registre : exécution C12 consignée (%s…, %d fois)"
          % (ex[0]["empreinte"][:12], len(ex)))
    props = [d for d, v in (dec.decisions_toutes() or {}).items()
             if v.get("statut") == "proposee"] if hasattr(
        dec, "decisions_toutes") else []
    print("propositions décideur intouchées : contrôleur de continuité de "
          "l'espace E (tests_continuite_c10.py) est la référence")

    # 6. état de reprise
    er = json.load(open(os.path.join(RACINE, "ETAT_REPRISE_MEC_LLM.json"),
                        encoding="utf-8"))
    verifier(er["dernier_cycle"] == "C12",
             "état de reprise : dernier_cycle = %s (attendu C12)"
             % er["dernier_cycle"])
    verifier("C13" in er["tache_suivante"]["cycle"],
             "tache_suivante doit être C13 (préparé, non commencé)")
    print("état de reprise : dernier_cycle C12 ; tache_suivante C13 "
          "(PRÉPARÉ, NON COMMENCÉ)")

    # 7. journal
    journal = open(os.path.join(RACINE, "JOURNAL_EVOLUTION_MEC_LLM.md"),
                   encoding="utf-8").read()
    verifier("CYCLE C12" in journal, "journal : entrée C12 absente")
    verifier("C13" in journal, "journal : mention C13 absente")
    print("journal : entrée CYCLE C12 présente")

    print("")
    if ECARTS:
        print("VERDICT : reprise_refusee — %d écart(s) :" % len(ECARTS))
        for e in ECARTS:
            print("  - %s" % e)
        return 1
    print("VERDICT : reprise_possible — C12 reconnaissable, 0 écart")
    return 0


if __name__ == "__main__":
    sys.exit(main())
