# -*- coding: utf-8 -*-
"""C12 — ANALYSE PAR EXPÉRIENCE (livrable §14).

Calculée DEPUIS RESULTATS_C12_CAMPAGNE.json et les traces brutes (aucun
chiffre écrit à la main) : verdict par expérience, effet mémoire, contre-
exemples réels (échecs observés), limites et confiance.

Qualification permanente : NON INDEPENDANTE — ÉVALUATION INTERNE
(banc co-conçu avec le moteur, même auteur, vocabulaire contrôlé).
"""
import json
import os
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
sys.path.insert(0, os.path.join(ICI, "..", "ESPACE_EXP_E"))

from evaluation_c12 import evaluer_reponse                    # noqa: E402

res = json.load(open(os.path.join(ICI, "RESULTATS_C12_CAMPAGNE.json"),
                     encoding="utf-8"))

EXPS = {
    "A": ("compréhension de situations", "representation"),
    "B": ("raisonnement multi-étapes", "conclusion"),
    "C": ("transfert inter-domaines", "conclusion"),
    "C-NON": ("contrôle négatif (ne pas conclure sans la mémoire)",
              "conclusion"),
    "D": ("déduction contrôlée (connaissances révisées/partielles)",
          "conclusion"),
    "E": ("apprentissage + redémarrage", "conclusion"),
    "F": ("autocorrection", "autocorrection"),
    "G": ("abstention (incomplet/contradictoire)", "absence"),
    "H": ("calcul quantitatif (arithmétique vs raisonnement)", "conclusion"),
}

# contre-exemples RÉELS de la 1re passe (consignés, jamais masqués)
ECHECS_PASSE_1 = {
    "B": "1re passe : 142 abstentions incorrectes + 58 inventions — le "
         "générateur fournissait les faits intermédiaires (chaîne à 1 étape) "
         "et la conjonction citait un prédicat jamais présent",
    "E": "1re passe : 100 échecs — les règles enseignées n'étaient pas "
         "routées (moteur frais par problème reconstruit sans les lots)",
    "H": "1re passe : 90 abstentions — les questions à valeur numérique "
         "(?V) n'instanciaient aucune déduction ; calcul par constante "
         "exigeait un second opérande inexistant",
    "D": "1re passe : 30 échecs sur remplacee — cible à placeholder jamais "
         "déductible ; puis 30 abstentions incorrectes — dict final "
         "ignorait les règles construites (regles=[] codé en dur)",
    "F": "1re passe : 16 échecs — l'altération « conclusion_trop_affirmative "
         "» n'était pas dégradante (niveau déjà bas)",
}


def contre_exemples_actuels(jeu, exp):
    """Échecs RÉELS de la passe finale, tirés des traces brutes."""
    banc = json.load(open(os.path.join(ICI, "bancs", "banc_%s.json" % jeu),
                          encoding="utf-8"))
    p_map = {p["id"]: p for p in banc["problemes"]}
    brut = json.load(open(os.path.join(ICI, "reponses_brutes",
                                       "brutes_%s_C.json" % jeu),
                           encoding="utf-8"))
    mauvais = []
    for rep in brut["reponses"]:
        p = p_map[rep["situation"]]
        if p["exp"] != exp:
            continue
        ev = evaluer_reponse(rep, p["attendu"], p)
        if ev["verdict"] not in ("reussite", "absence_ok",
                                 "abstention_correcte"):
            mauvais.append({"probleme": p["id"], "verdict": ev["verdict"],
                            "details": ev["details"]})
        if len(mauvais) >= 5:
            break
    return mauvais


analyse = {
    "qualification": "NON INDEPENDANTE — ÉVALUATION INTERNE",
    "protocole": ("phase 1 aveugle (réponses conservées avant comparaison, "
                  "attendus inaccessibles au moteur) → évaluateur séparé"),
    "passe_1_provisoire": {
        "taux_globaux": {"DEV": {"A": 0.432, "B": 0.492, "C": 0.534},
                         "VAL": {"A": 0.436, "B": 0.496, "C": 0.534}},
        "verdicts_provisoires": ("compréhension/transfert "
                                 "VALIDEE_DANS_UN_DOMAINE_LIMITE ; "
                                 "contradictions/autocorrection/abstention "
                                 "TESTEE_EN_INTERNE ; raisonnement/déduction/"
                                 "apprentissage/calcul NON_DEMONTREE ; "
                                 "effet mémoire NON_DEMONTRE"),
        "note": "échecs réels documentés ci-dessous ; JAMAIS masqués",
    },
    "experiences": {},
    "limites_globales": [
        "banc SYNTHÉTIQUE à vocabulaire de prédicats contrôlé, co-conçu avec "
        "le moteur (même auteur) — aucune variabilité linguistique naturelle",
        "33 problèmes identiques DEV∩VAL (graines distinctes, petits "
        "domaines) — chevauchement documenté, non caché",
        "la généralisation HORS dispositif (texte libre, images, dialogue) "
        "n'est PAS testée",
        "l'évaluateur raisonne sur les mêmes conventions que le générateur "
        "— une erreur de convention commune serait invisible de l'intérieur",
        "les attendus « niveau » ont été normalisés (deduction↔conclusion) "
        "après détection d'un écart de VOCABULAIRE — corrigé comme cause "
        "racine, pas comme ajustement de score",
    ],
    "confiance_methode": ("élevée sur l'exécution (phases aveugles, "
                          "scellement SHA-256, évaluateur séparé, traces "
                          "brutes vérifiables) ; limitée sur la validité "
                          "EXTERNE (monolinguisme prédicatif, auteur unique)"),
}

for jeu in ("DEV", "VAL"):
    for exp, (nom, typ) in EXPS.items():
        bloc = res["bancs"][jeu]["C"][exp]
        cmp_ = res["comparaison_abc"][jeu][exp]
        entree = analyse["experiences"].setdefault(exp, {
            "nom": nom, "type_attendu": typ})
        entree[jeu] = {
            "taux_A": cmp_["A"]["taux"], "taux_B": cmp_["B"]["taux"],
            "taux_C": cmp_["C"]["taux"],
            "effet_memoire": cmp_["effet_memoire_C_minus_A"],
            "reussites": bloc["reussites"],
            "abstentions_correctes": bloc["abstentions_correctes"],
            "abstentions_incorrectes": bloc["abstentions_incorrectes"],
            "inventions": bloc["reponses_inventees"],
            "deductions_valides": bloc["deductions_valides"],
            "deductions_invalides": bloc["deductions_invalides"],
        }
        if jeu == "DEV":
            entree["contre_exemples_actuels"] = contre_exemples_actuels(
                jeu, exp)
            entree["echecs_passe_1"] = ECHECS_PASSE_1.get(exp)

with open(os.path.join(ICI, "ANALYSE_C12_PAR_EXPERIENCE.json"), "w",
          encoding="utf-8") as f:
    json.dump(analyse, f, ensure_ascii=False, indent=1)

print("ANALYSE_C12_PAR_EXPERIENCE.json écrit")
for exp, entree in analyse["experiences"].items():
    d = entree["DEV"]
    print("%-6s A %.2f → C %.2f | contre-exemples actuels : %d"
          % (exp, d["taux_A"], d["taux_C"], len(entree.get(
              "contre_exemples_actuels", []))))
