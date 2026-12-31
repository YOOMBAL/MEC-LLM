# -*- coding: utf-8 -*-
"""
MEC-LLM — ESPACE EXPÉRIMENTAL E · pilote C08 : PROTOCOLE D'EXÉCUTION DES SCÉNARIOS
==================================================================================
Lit les jeux de données (jeux_experimentaux/DEV_scenarios.json et
jeux_experimentaux/VAL_scenarios.json) et conduit le moteur e5 par ses méthodes
publiques, dans un ORDRE FIXÉ : observations → analyse (e3) → planification du
cycle (règles figées) → planification des expériences (AVANT tout résultat) →
conflits (e2) → création des entrées « experience » + enregistrement des
résultats → relations (e2) → décision → clôture (mémoire e1 + e2 + e4).

SÉPARATION DES RÔLES : ce pilote interprète les DONNÉES ; le moteur (e5)
détient les RÈGLES figées ; les RÉSULTATS sont produits par la décision et
consignés sans les verdicts attendus (les « attendu » des JSON ne sont lus
que par les tests, jamais par le moteur ni par le pilote).
"""
import json, os, tempfile

from memoire_connaissances_e1 import MemoireConnaissances
from relations_typees_e2 import MemoireRelations
from questions_hypotheses_e3 import MoteurQuestionsHypotheses
from boucle_experimentale_e5 import BoucleExperimentale

JEU_DEV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "jeux_experimentaux",
                       "DEV_scenarios.json")
JEU_VAL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "jeux_experimentaux",
                       "VAL_scenarios.json")


def charger_jeu(chemin):
    return json.load(open(chemin, encoding="utf-8"))["scenarios"]


def executer_scenario(scenario, autoeval=None):
    """Exécute un scénario sur un espace NEUF et renvoie le résultat réel
    (sans aucune donnée « attendue »)."""
    b = BoucleExperimentale(autoeval=autoeval)
    refs = {}
    for obs in scenario["observations"]:
        refs[obs["ref"]] = b.enregistrer_observation(
            obs["type"], obs["contenu"], obs["source"], obs["confiance"],
            statut=obs.get("statut", "hypothese"))
    analyse = b.analyser_etat()
    obs_ancrage = [refs[o["ref"]] for o in scenario["observations"] if o["type"] == "fait"]
    hypotheses = [{"enonce": h["enonce"], "predictions": h.get("predictions", []),
                   "preuves_pour": h.get("preuves_pour", []),
                   "preuves_contre": h.get("preuves_contre", [])}
                  for h in scenario["hypotheses"]]
    cid = b.planifier_cycle(scenario["id"], obs_ancrage, hypotheses,
                            regles=scenario.get("regles"))
    xp_par_prediction = {}
    for plan in scenario.get("experiences_planifiees", []):
        xp_id = b.planifier_experience(cid, plan["prediction"])
        xp_par_prediction[plan["prediction"]] = xp_id
    for conflit in scenario.get("conflits", []):
        b.declarer_conflit(cid, refs[conflit["a"]], refs[conflit["b"]], conflit["preuve"])
    for res in scenario.get("resultats", []):
        if res.get("observation_ref"):  # une même expérience répond à 2 prédictions
            obs_id = refs[res["observation_ref"]]
        else:
            obs_id = b.enregistrer_observation("experience", res["observation"]["contenu"],
                                               res["observation"]["source"],
                                               res["observation"]["confiance"])
            refs[res["ref"]] = obs_id
        b.enregistrer_experience(cid, xp_par_prediction[res["prediction"]], obs_id,
                                 res["resultat"])
    relations_crees = []
    for rel in scenario.get("relations", []):
        rid = b.relations.ajouter(rel["type"], refs[rel["source"]], refs[rel["cible"]],
                                  rel["preuves"], mecanisme=rel.get("mecanisme"))
        validee = False
        if rel.get("valider"):
            b.relations.valider(rid, rel["valider"]["motif"], rel["valider"]["source"])
            validee = True
        relations_crees.append({"id": rid, "type": rel["type"], "validee": validee})
    decision = b.appliquer_regles_decision(cid)
    rapport = b.clore_cycle(cid)
    rejouage = b.rejouer(cid)
    return {"scenario": scenario["id"], "domaine": scenario.get("domaine"),
            "cycle": cid, "verdict": decision["verdict"],
            "raisons": decision["raisons"],
            "eliminations": [e["hypothese"] for e in decision["eliminations"]],
            "conclusion": decision["conclusion"],
            "vivante": (decision["conclusion"]["hypothese"] if decision["conclusion"] else None),
            "entree_decision": rapport["entree_decision"],
            "questions_analyse": {t: sum(1 for q in analyse["questions"] if q["type"] == t)
                                  for t in sorted({q["type"] for q in analyse["questions"]})},
            "relations": relations_crees, "rejouer": rejouage,
            "stats": b.stats(), "_boucle": b}


# ---------- reproductibilité : paquet complet e1+e2+e3+e5 ----------
def exporter_bundle(boucle, chemin):
    """Exporte un espace complet (mémoire, relations, moteur, cycles) dans un
    seul fichier vérifiable — permet à un tiers de rejouer chaque cycle."""
    with tempfile.TemporaryDirectory() as d:
        p1 = os.path.join(d, "e1.json")
        p2 = os.path.join(d, "e2.json")
        p3 = os.path.join(d, "e3.json")
        p5 = os.path.join(d, "e5.json")
        boucle.memoire.exporter(p1)
        boucle.relations.exporter(p2)
        boucle.moteur.exporter(p3)
        boucle.exporter(p5)
        bundle = {"format": "MEC-LLM-reproductibilite-E/1.0",
                  "e1": json.load(open(p1, encoding="utf-8")),
                  "e2": json.load(open(p2, encoding="utf-8")),
                  "e3": json.load(open(p3, encoding="utf-8")),
                  "e5": json.load(open(p5, encoding="utf-8"))}
    import hashlib
    empreinte = hashlib.sha256(json.dumps(
        {k: bundle[k] for k in ("e1", "e2", "e3", "e5")}, sort_keys=True,
        ensure_ascii=False).encode("utf-8")).hexdigest()
    bundle["empreinte_globale"] = empreinte
    dossier = os.path.dirname(chemin)
    if dossier:
        os.makedirs(dossier, exist_ok=True)
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(bundle, f, ensure_ascii=False, indent=1)
    return empreinte


def charger_bundle(chemin, autoeval=None):
    """Reconstruit un espace complet depuis un paquet de reproductibilité."""
    import hashlib
    bundle = json.load(open(chemin, encoding="utf-8"))
    if bundle.get("format") != "MEC-LLM-reproductibilite-E/1.0":
        raise ValueError("format de paquet inattendu : %r" % bundle.get("format"))
    empreinte = hashlib.sha256(json.dumps(
        {k: bundle[k] for k in ("e1", "e2", "e3", "e5")}, sort_keys=True,
        ensure_ascii=False).encode("utf-8")).hexdigest()
    if empreinte != bundle.get("empreinte_globale"):
        raise ValueError("empreinte globale divergente — paquet altéré")
    with tempfile.TemporaryDirectory() as d:
        p1 = os.path.join(d, "e1.json")
        p2 = os.path.join(d, "e2.json")
        p3 = os.path.join(d, "e3.json")
        p5 = os.path.join(d, "e5.json")
        for cible, cle in ((p1, "e1"), (p2, "e2"), (p3, "e3"), (p5, "e5")):
            json.dump(bundle[cle], open(cible, "w", encoding="utf-8"),
                      ensure_ascii=False)
        memoire = MemoireConnaissances.charger(p1)
        relations = MemoireRelations.charger(p2, memoire)
        moteur = MoteurQuestionsHypotheses.charger(p3, memoire, relations)
        return BoucleExperimentale.charger(p5, memoire=memoire, relations=relations,
                                           moteur=moteur, autoeval=autoeval)


def main():
    """Session C08 : exécute DEV + VAL, écrit les résultats réels et les
    paquets de reproductibilité (sans jamais lire les « attendu »)."""
    autoeval = None
    from autoevaluation_e4 import AutoEvaluation
    chemin_ae = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                             "AUTOEVALUATION_ETAT.json")
    if os.path.isfile(chemin_ae):
        autoeval = AutoEvaluation.charger(chemin_ae)
    resultats = []
    for chemin, jeu in ((JEU_DEV, "DEV"), (JEU_VAL, "VAL")):
        for scenario in charger_jeu(chemin):
            sortie = executer_scenario(scenario, autoeval=autoeval)
            b = sortie.pop("_boucle")
            repertoire = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                      "reproductibilite")
            paquet = os.path.join(repertoire, sortie["scenario"] + ".json")
            sortie["bundle_empreinte"] = exporter_bundle(b, paquet)
            sortie["bundle"] = os.path.basename(paquet)
            resultats.append(sortie)
            print("%-6s verdict=%-22s éliminées=%s vivante=%s rejouer=%s"
                  % (sortie["scenario"], sortie["verdict"], sortie["eliminations"],
                     sortie["vivante"], sortie["rejouer"]["conforme"]))
    chemin_sortie = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                 "RESULTATS_C08_SCENARIOS.json")
    doc = {"format": "MEC-LLM-resultats-C08/1.0", "resultats": resultats,
           "note": "résultats réels produits par le moteur e5 ; aucun verdict attendu"}
    with open(chemin_sortie, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
    if autoeval is not None:
        autoeval.exporter(chemin_ae)
    print("résultats écrits :", chemin_sortie)


if __name__ == "__main__":
    main()
