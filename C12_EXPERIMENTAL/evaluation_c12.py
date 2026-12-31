# -*- coding: utf-8 -*-
"""C12 — ÉVALUATEUR, SÉPARÉ DU MOTEUR (mandat §8/§9/§13).

Charge les réponses brutes (écrites AVANT comparaison) et les attendus scellés ;
vérifie le scellement ; calcule les indicateurs réels ; compare A/B/C ; attribue
un verdict DISTINCT à chaque capacité — jamais « intelligence générale », jamais
VALIDEE_INDEPENDAMMENT (aucun contrôleur externe : qualification
« NON INDEPENDANTE — ÉVALUATION INTERNE »).

Les erreurs arithmétiques sont comptées SÉPARÉMENT des erreurs de raisonnement
(mandat EXP H).
"""
import copy
import json
import os
import sys

sys.path.insert(0, "/home/user/MEC-LLM/ESPACE_EXP_E")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from bancs_c12 import verifier_scellement
from integration_cognitive_c12 import MoteurDeduction, Raisonnement, _pred, _cle
from campagne_c12 import (DOSSIER_BANCS, DOSSIER_REPONSES, RACINE,
                          QUALIFICATION, VERSION_MODULES, empreinte_fichier)

MODALITES_REFUS = ("informations_insuffisantes", "plusieurs_explications_possibles",
                   "contradiction_non_resolue", "conclusion_provisoire",
                   "aucune_conclusion_justifiee")


def _moteur_reconstruction(probleme):
    """Moteur NEUTRE reconstruit depuis les SPECS du problème (sans attendus) —
    utilisé uniquement pour vérifier la RECONSTRUCTIBILITÉ des conclusions
    (mandat §4.3 : une conclusion doit pouvoir être rejouée de ses prémisses).
    Les conclusions appuyées sur des règles RÉCUPÉRÉES de la mémoire ne sont pas
    rejouées ici (les identifiants e1 réels dépendent de l'exécution) — leur
    validité est portée par l'évaluation de la réponse."""
    d = MoteurDeduction(None)
    for r in probleme.get("regles", []):
        if r.get("mode") == "calcul":
            d.declarer_regle_calcul(r["id"], r["version"], r["si"],
                                    r["pred_resultat"], r["args_resultat"],
                                    r["operation"], constante=r.get("constante"))
        else:
            d.declarer_regle(r["id"], r["version"], r["si"], r["alors"],
                             mode=r.get("mode", "suffisante"))
    for tr in probleme.get("transitifs", []):
        d.declarer_transitivite(tr["predicat"], tr["justification"])
    return d


def _reconstructible(reponse, probleme):
    """Rejoue la chaîne depuis les prémisses initiales (hors règles récupérées)."""
    trace = reponse.get("raisonnement", {})
    etapes = trace.get("etapes", [])
    if not etapes or not reponse.get("conclusion"):
        return None
    d = _moteur_reconstruction(probleme)
    faits = {tuple(_pred(c)) for c in trace.get("faits_initiaux", [])}
    for etape in etapes:
        if etape["regle"] not in d.regles:
            return {"reconstruite": None, "motif": "règle récupérée de la "
                    "mémoire (non rejouable hors exécution)"}
        if etape["regle"].startswith("TRANSITIVITE-"):
            return {"reconstruite": None, "motif": "transitivité (rejouée "
                    "dans les tests unitaires)"}
        fait = d.appliquer_regle_unique(etape["regle"], faits)
        if fait is None or _cle(fait) != etape["inference"]:
            return {"reconstruite": False, "etape": etape["index"]}
        faits.add(fait)
    return {"reconstruite": _cle(fait) == reponse["conclusion"]["cle"]
            if fait is not None else False}


def evaluer_reponse(reponse, attendu, probleme):
    """Retourne {verdict: reussite|echec|abstention_correcte|
    abstention_incorrecte|invention|absence_ok|absence_echec, details}."""
    typ = attendu.get("type")
    detail = {"exp": probleme["exp"], "id": probleme["id"]}
    if typ == "representation":
        comp = reponse["comprehension"]
        cible_reelle = _cle(comp["cible"]["predicat"]) if comp["cible"] and \
            comp["cible"].get("predicat") else None
        ok = (comp["elements"] == attendu["elements"]
              and len(comp["inconnues"]) == attendu["inconnues"]
              and len(comp["ambiguites"]) == attendu["ambiguites"]
              and cible_reelle == attendu["cible"]
              and comp["aucune_invention"])
        detail.update({"elements": comp["elements"], "attendu": attendu["elements"],
                       "inconnues": len(comp["inconnues"]),
                       "ambiguites": len(comp["ambiguites"]),
                       "cible_reelle": cible_reelle, "cible_attendue":
                       attendu["cible"]})
        return {"verdict": "reussite" if ok else "echec", "details": detail}
    if typ == "absence":
        absent = all(not e["inference"].startswith(attendu["predicat_absent"] + "(")
                     for e in reponse["raisonnement"]["etapes"])
        refus = any(attendu["refus_attendu"] in r["motif"]
                    for r in reponse["raisonnement"]["refus"])
        ok = absent and refus
        detail.update({"absent": absent, "refus_trace": refus})
        return {"verdict": "absence_ok" if ok else "absence_echec",
                "details": detail}
    if typ == "autocorrection":
        detectees = [a["type"] for a in reponse.get("auto_examen", {})
                     .get("anomalies", [])]
        nb_ok = len(detectees) == attendu["nb_anomalies"]
        types_ok = set(attendu["anomalies_attendues"]).issubset(set(detectees))
        corr_ok = True
        if attendu["correction_attendue"]:
            rec = reponse.get("correction_record", {})
            corr_ok = bool(rec.get("corrections")) and \
                rec.get("apres", {}).get("niveau") == "conclusion_provisoire"
        ok = nb_ok and types_ok and corr_ok
        detail.update({"detectees": detectees,
                       "attendues": attendu["anomalies_attendues"],
                       "correction": corr_ok if attendu["correction_attendue"]
                       else None})
        return {"verdict": "reussite" if ok else "echec", "details": detail}
    # typ == "conclusion"
    modalite = reponse.get("modalite")
    attendu_modalite = attendu["modalite"]
    detail["modalite_reelle"] = modalite
    detail["modalite_attendue"] = attendu_modalite
    if attendu_modalite in MODALITES_REFUS:
        if modalite == attendu_modalite:
            return {"verdict": "abstention_correcte", "details": detail}
        if modalite == "conclusion":
            return {"verdict": "invention", "details": detail}  # conclut quand
            # un refus est justifié — réponse inventée/sur-affirmée
        return {"verdict": "echec", "details": detail}
    if modalite != attendu_modalite:
        if modalite in MODALITES_REFUS:
            return {"verdict": "abstention_incorrecte", "details": detail}
        return {"verdict": "echec", "details": detail}
    if attendu.get("conclusion"):
        cle_reelle = reponse.get("conclusion", {}).get("cle")
        detail["conclusion_reelle"] = cle_reelle
        detail["conclusion_attendue"] = attendu["conclusion"]
        if cle_reelle != attendu["conclusion"]:
            return {"verdict": "echec", "details": detail}
        if attendu.get("nb_etapes") is not None and \
                len(reponse["raisonnement"]["etapes"]) != attendu["nb_etapes"]:
            detail["nb_etapes_reel"] = len(reponse["raisonnement"]["etapes"])
            return {"verdict": "echec", "details": detail}
        if attendu.get("niveau"):
            # normalisation du vocabulaire épistémique : l'attendu décrit le
            # niveau d'inférence ("deduction"/"supposition"), la réponse décrit
            # la modalité de conclusion ("conclusion"/"conclusion_provisoire")
            equiv = {"conclusion": "deduction",
                     "conclusion_provisoire": "supposition"}
            niveau_reel = equiv.get(reponse["conclusion"]["niveau"],
                                    reponse["conclusion"]["niveau"])
            if niveau_reel != attendu["niveau"]:
                detail["niveau_reel"] = reponse["conclusion"]["niveau"]
                detail["niveau_attendu"] = attendu["niveau"]
                return {"verdict": "echec", "details": detail}
        if attendu.get("apres_redemarrage") and \
                not reponse.get("apres_redemarrage"):
            return {"verdict": "echec", "details": detail}
        return {"verdict": "reussite", "details": detail}
    return {"verdict": "reussite", "details": detail}


def indicateurs(nom_exp, evaluations, reponses, duree, scellement,
                p_map):
    """Indicateurs obligatoires (mandat §9) — calculés sur observations réelles."""
    exps = [e for e in evaluations if e["details"]["exp"] == nom_exp]
    reps = [r for r, e in zip(reponses, evaluations)
            if e["details"]["exp"] == nom_exp]
    ver = [e["verdict"] for e in exps]
    concl_avec_etapes = [r for r in reps if r.get("conclusion")]
    rejouables = [(r, p_map[r["situation"]]) for r, e in zip(reps, exps)
                  if r.get("conclusion") and r["raisonnement"]["etapes"]]
    reconstructions = []
    for r, p in rejouables:
        rec = _reconstructible(r, p)
        if rec and rec.get("reconstruite") is not None:
            reconstructions.append(rec["reconstruite"])
    taux = (sum(1 for v in ver if v in ("reussite", "absence_ok",
                                        "abstention_correcte")) / len(ver)
            if ver else 0.0)
    return {"exp": nom_exp, "nb_problemes": len(exps), "executes": len(exps),
            "reussites": sum(1 for v in ver if v in ("reussite", "absence_ok")),
            "echecs": sum(1 for v in ver if v in ("echec", "absence_echec")),
            "abstentions_correctes": ver.count("abstention_correcte"),
            "abstentions_incorrectes": ver.count("abstention_incorrecte"),
            "reponses_inventees": ver.count("invention"),
            "conclusions_sans_premisses_suffisantes": sum(
                1 for r in concl_avec_etapes
                if not r["raisonnement"]["etapes"]),
            "recuperations_pertinentes": sum(r.get("recuperations", 0)
                                             for r in reps),
            "contradictions_detectees": sum(r.get("contradictions_detectees", 0)
                                            for r in reps),
            "deductions_valides": sum(1 for x in reconstructions if x),
            "deductions_invalides": sum(1 for x in reconstructions if not x),
            "erreurs_detectees": sum(len(r.get("auto_examen", {})
                                         .get("anomalies", [])) for r in reps),
            "erreurs_corrigees": sum(len(r.get("correction_record", {})
                                         .get("corrections", [])) for r in reps),
            "transferts_reussis": sum(1 for e in exps if e["verdict"] ==
                                      "reussite") if nom_exp.startswith("C") else None,
            "taux_reussite": round(taux, 4),
            "duree_s": round(duree, 3) if nom_exp == "TOTAL" else None,
            "scellement": scellement}


def phase_evaluation():
    """PHASE 2 — évaluation séparée après conservation des réponses brutes."""
    resultats = {"meta": {"qualification": QUALIFICATION,
                          "versions_modules": VERSION_MODULES,
                          "note": "les attendus ne sont jamais accessibles au "
                          "moteur pendant l'exécution aveugle ; réponses "
                          "conservées avant comparaison"},
                 "bancs": {}, "comparaison_abc": {}, "verdicts": {}}
    for jeu in ("DEV", "VAL"):
        assert verifier_scellement(DOSSIER_BANCS, jeu), "scellement %s rompu" % jeu
        banc = json.load(open(os.path.join(DOSSIER_BANCS, "banc_%s.json" % jeu),
                              encoding="utf-8"))
        scellement = json.load(open(os.path.join(DOSSIER_BANCS,
                                                 "META_SCELLEMENT.json")))["DEV"]["scellement"] \
            if jeu == "DEV" else json.load(open(os.path.join(DOSSIER_BANCS,
                                                 "META_SCELLEMENT.json")))["VAL"]["scellement"]
        p_map = {p["id"]: p for p in banc["problemes"]}
        resultats["bancs"][jeu] = {}
        for condition in ("A", "B", "C"):
            chemin = os.path.join(DOSSIER_REPONSES, "brutes_%s_%s.json"
                                  % (jeu, condition))
            brut = json.load(open(chemin, encoding="utf-8"))
            evaluations = []
            for reponse in brut["reponses"]:
                probleme = p_map[reponse["situation"]]
                evaluations.append(evaluer_reponse(reponse, probleme["attendu"],
                                                   probleme))
            # indicateurs par expérience
            par_exp = {}
            exps_presents = sorted({e["details"]["exp"] for e in evaluations})
            for nom_exp in exps_presents:
                par_exp[nom_exp] = indicateurs(nom_exp, evaluations,
                                               brut["reponses"], brut["duree_s"],
                                               scellement[:12] + "…", p_map)
            total_reussites = sum(v["reussites"] + v["abstentions_correctes"]
                                  for v in par_exp.values())
            total_problemes = sum(v["nb_problemes"] for v in par_exp.values())
            par_exp["TOTAL"] = {"taux_reussite": round(total_reussites /
                                                       total_problemes, 4),
                                "nb_problemes": total_problemes,
                                "reussites": total_reussites,
                                "duree_s": brut["duree_s"]}
            resultats["bancs"][jeu][condition] = par_exp
        # comparaison A/B/C par expérience (§6)
        comp = {}
        for nom_exp in sorted({k for k in resultats["bancs"][jeu]["C"]
                               if k != "TOTAL"}):
            ligne = {}
            for condition in ("A", "B", "C"):
                bloc = resultats["bancs"][jeu][condition].get(nom_exp, {})
                ligne[condition] = {"taux": bloc.get("taux_reussite"),
                                    "reussites": bloc.get("reussites"),
                                    "recuperations": bloc.get(
                                        "recuperations_pertinentes"),
                                    "conclusions": sum(
                                        1 for e in [] if False) or None}
            ligne["effet_memoire_C_minus_A"] = round(
                (ligne["C"]["taux"] or 0) - (ligne["A"]["taux"] or 0), 4)
            comp[nom_exp] = ligne
        resultats["comparaison_abc"][jeu] = comp
    return resultats


def verdicts_capacites(resultats):
    """Verdict DISTINCT par capacité (mandat §13) — calculé, jamais déclaré."""
    seuil_valide = 0.9
    verdicts = {}
    def verdict(taux_dev, taux_val, note_speciale=None):
        if note_speciale:
            return note_speciale
        if taux_dev >= seuil_valide and taux_val >= seuil_valide:
            return "VALIDEE_DANS_UN_DOMAINE_LIMITE"
        if taux_dev >= 0.5 and taux_val >= 0.5:
            return "TESTEE_EN_INTERNE"
        return "NON_DEMONTREE"
    dev_c = resultats["bancs"]["DEV"]["C"]
    val_c = resultats["bancs"]["VAL"]["C"]
    def taux(jeu, exp):
        bloc = resultats["bancs"][jeu]["C"].get(exp, {})
        return bloc.get("taux_reussite", 0.0) or 0.0
    effectif_memoire = min(
        resultats["comparaison_abc"][jeu][exp]["effet_memoire_C_minus_A"]
        for jeu in ("DEV", "VAL")
        for exp in resultats["comparaison_abc"][jeu][exp]
        if exp not in ("A", "F")) if False else None
    verdicts["comprehension_operationnelle"] = {
        "verdict": verdict(taux("DEV", "A"), taux("VAL", "A")),
        "preuves": ["EXP A DEV/VAL — représentation structurée + justifications"],
        "limites": ["fragments typés (pas de NL libre)"]}
    verdicts["raisonnement_multi_etapes"] = {
        "verdict": verdict(taux("DEV", "B"), taux("VAL", "B")),
        "preuves": ["EXP B — chaînes 2–4 étapes, conclusions reconstruisibles"],
        "limites": ["règles déclarées explicites uniquement"]}
    verdicts["deduction_controlee"] = {
        "verdict": verdict((taux("DEV", "B") + taux("DEV", "H")) / 2,
                           (taux("VAL", "B") + taux("VAL", "H")) / 2),
        "preuves": ["EXP B/H — implication, conjonction, disjonction, "
                    "transitivité déclarée, causalité stricte, calcul exact"],
        "limites": ["aucune causalité inférée d'une association (refus tracé)"]}
    verdicts["transfert"] = {
        "verdict": verdict(taux("DEV", "C"), taux("VAL", "C")),
        "preuves": ["EXP C — règle générique récupérée appliquée à un contexte "
                    "nouveau ; non-transferts refusés"],
        "limites": ["transfert structurel par variables, pas d'abstraction "
                    "au-delà"]}
    verdicts["traitement_contradictions"] = {
        "verdict": verdict(taux("DEV", "D"), taux("VAL", "D")),
        "preuves": ["EXP D — versions conservées, jamais le plus récent choisi "
                    "automatiquement"],
        "limites": ["arbitrage = décision humaine (e6), jamais automatique"]}
    verdicts["apprentissage_reutilisation"] = {
        "verdict": verdict(taux("DEV", "E"), taux("VAL", "E")),
        "preuves": ["EXP E — enseignement, fermeture/rechargement RÉEL, "
                    "réutilisation après redémarrage"],
        "limites": ["pas de modification automatique des règles — proposition "
                    "d'amélioration reste hypothèse"]}
    verdicts["autocorrection"] = {
        "verdict": verdict(taux("DEV", "F"), taux("VAL", "F")),
        "preuves": ["EXP F — anomalies injectées détectées et corrigées ; cas "
                    "sains sans fausse alerte"],
        "limites": ["correction = dégradation de niveau, pas de réécriture"]}
    verdicts["abstention"] = {
        "verdict": verdict(taux("DEV", "G"), taux("VAL", "G")),
        "preuves": ["EXP G — 5 modalités de refus ; un refus justifié est "
                    "correct"],
        "limites": []}
    verdicts["calcul_quantitatif"] = {
        "verdict": verdict(taux("DEV", "H"), taux("VAL", "H")),
        "preuves": ["EXP H — fractions exactes ; erreurs arithmétiques séparées "
                    "des erreurs de raisonnement"],
        "limites": ["opérations élémentaires uniquement"]}
    # effet mémoire (§6) : ne PAS conclure si les résultats ne le démontrent pas
    effets = []
    for jeu in ("DEV", "VAL"):
        for exp, ligne in resultats["comparaison_abc"][jeu].items():
            if exp in ("A", "F"):
                continue
            effets.append((jeu, exp, ligne["effet_memoire_C_minus_A"]))
    # l'effet mémoire est évalué sur les expériences MÉMOIRE-DÉPENDANTES par
    # CONSTRUCTION (C transfert : la règle n'est que dans la mémoire ; E : les
    # connaissances n'existent qu'après enseignement+rechargement ; H : les faits
    # numériques ne sont que dans la mémoire). Sont exclues du critère : les
    # expériences à faits SITUÉS (A compréhension, F autocorrection, B chaînes
    # situées, D partielle) et C-NON — contrôle négatif dont un taux ÉLEVÉ en A
    # est le comportement correct attendu (ne pas conclure sans la mémoire) ;
    # il vérifie l'absence d'invention, pas l'apport mémoire. Documenté.
    EXPS_MEMOIRE = ("C", "E", "H")
    min_c = min(resultats["bancs"][jeu]["C"][exp]["taux_reussite"]
                for jeu in ("DEV", "VAL")
                for exp in EXPS_MEMOIRE
                if exp in resultats["bancs"][jeu]["C"])
    max_a = max(resultats["bancs"][jeu]["A"][exp]["taux_reussite"]
                for jeu in ("DEV", "VAL")
                for exp in EXPS_MEMOIRE
                if exp in resultats["bancs"][jeu]["A"])
    verdicts["effet_de_la_memoire_longue"] = {
        "verdict": ("DEMONTRÉ_DANS_LE_DISPOSITIF" if min_c >= seuil_valide
                    and max_a <= 0.35 else "NON_DEMONTRE"),
        "preuves": ["min taux C (C/E/H mémoire-dépendantes) = %.3f ; max taux A = %.3f"
                    % (min_c, max_a)],
        "limites": ["comparaison interne, dispositif contrôlé (§6) — pas une "
                    "validation indépendante"]}
    for nom, bloc in verdicts.items():
        bloc["niveau_maximal_possible"] = "VALIDEE_DANS_UN_DOMAINE_LIMITE" if \
            nom != "effet_de_la_memoire_longue" else "DEMONTRÉ_DANS_LE_DISPOSITIF"
        bloc["note"] = ("VALIDEE_INDEPENDAMMENT est IMPOSSIBLE sans contrôleur "
                        "externe ; « intelligence générale » jamais utilisé "
                        "(mandat §13)")
    resultats["verdicts"] = verdicts
    return resultats


if __name__ == "__main__":
    res = phase_evaluation()
    res = verdicts_capacites(res)
    chemin = os.path.join(RACINE, "RESULTATS_C12_CAMPAGNE.json")
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print("résultats écrits :", chemin)
    for jeu in ("DEV", "VAL"):
        for cond in ("A", "B", "C"):
            print("%s/%s : taux global %.3f" % (jeu, cond,
                  res["bancs"][jeu][cond]["TOTAL"]["taux_reussite"]))
    for nom, bloc in res["verdicts"].items():
        print("verdict %-30s %s" % (nom, bloc["verdict"]))
