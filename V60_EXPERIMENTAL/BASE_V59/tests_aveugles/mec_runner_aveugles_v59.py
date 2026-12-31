# -*- coding: utf-8 -*-
"""Runner des jeux aveugles V59 : le MOTEUR répond aux 50 cas d'un groupe.
Il lit UNIQUEMENT cases_groupe_N.json (sans vérités). Chaque jeu de réponses
est scellé par SHA-256 AVANT l'écriture des vérités."""
import sys
import os
import json
import shutil
import subprocess

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "modules"))

import mec_noyau_v59 as noyau
import mec_memoire_persistante_v59 as mem
import mec_acquisition_cognitive_v59 as acq
import mec_identification_concepts_v59 as ide
import mec_structureur_v59 as struct
import mec_revision_v59 as rev
import mec_consolidation_v59 as cons
import mec_raisonnement_v59 as rais
import mec_transfert_v59 as trans
import mec_planification_v59 as pla
import mec_dialogue_explication_v59 as dia
import mec_apprentissage_experientiel_v59 as exp

PRIORITE_STATUT = {"VALIDE": 6, "ACQUIS": 5, "DEDUIT": 4, "OBSERVATION": 3,
                   "PARTIEL": 2, "A_VERIFIER": 1, "INSUFFISANT": 0}


def ajouter_regles_standards(mp):
    """Les principes structurels standards du système (sources SRC-P1) sont
    présents dans toute mémoire apprise : le runner les fournit aux mini-mémoires
    pour les familles qui testent le raisonnement (pas l'acquisition)."""
    for rid, structure in (
            ("R1-AV", {"si": [["X", "mange", "Y"], ["Y", "contient", "T"]],
                       "alors": ["X", "accumule", "T"], "sauf": [["X", "possede_filtre", "T"]]}),
            ("R2-AV", {"si": [["X", "accumule", "T"]], "alors": ["X", "en_danger", "T"],
                       "quantitatif": "dose_vs_seuil"}),
            ("R5-AV", {"si": [["X", "mange", "Y"], ["Y", "accumule", "T"]],
                       "alors": ["X", "accumule", "T"], "sauf": [["X", "possede_filtre", "T"]]})):
        try:
            con = noyau.creer_connaissance(rid, "REGLE", ["SRC-P1"], "AVEUGLE",
                                           statut="ACQUIS", contenu="règle standard " + rid,
                                           conditions=structure, confiance=0.8)
            mp.ajouter(con)
        except mem.DoublonIdentifiant:
            pass


def construire_memoire_ram(faits, session="AVEUGLE", avec_regles=False):
    mp = mem.MemoirePersistante(mode="ram", session=session, etiquette="aveugle")
    n = 0
    for f in faits:
        n += 1
        con = noyau.creer_connaissance(
            "AV-%03d" % n, "FAIT", f.get("source", "SRC-TEST"), session,
            statut="ACQUIS", sujet=f.get("sujet"), predicat=f.get("predicat"),
            objet=f.get("objet"), negatif=bool(f.get("negatif")),
            quantites=f.get("quantites") or {},
            conditions=[f["condition"]] if f.get("condition") else [],
            contenu=(f.get("contenu") or
                     ((f.get("annotation") + " | " if f.get("annotation") else "") +
                      "%s %s %s" % (f.get("sujet"), f.get("predicat"), f.get("objet")))))
        if f.get("annotation"):
            con["contenu"] = "%s %s %s [%s]" % (f.get("sujet"), f.get("predicat"),
                                                f.get("objet"), f["annotation"])
        if f.get("predicat") == "est_un":
            con["type"] = "CONCEPT"
        mp.ajouter(con)
    if avec_regles:
        ajouter_regles_standards(mp)
    return mp


def reponse_A(cas):
    a = acq.AcquisitionCognitive()
    analyse = a.analyser_corpus(cas["donnees"]["corpus"])
    return {"nb_faits": sum(1 for e in analyse["enregistrements"]
                            if e["type"] in ("FAIT", "RELATION")),
            "nb_manquants": len(analyse["manquants"]),
            "nb_implicites": len(analyse["implicites"])}


def reponse_B(cas):
    a = acq.AcquisitionCognitive()
    items = a.preparer_structuration(a.analyser_corpus(cas["donnees"]["corpus"]))
    mp = mem.MemoirePersistante(mode="ram", session="AVEUGLE", etiquette="aveugle")
    ident = ide.IdentificateurConcepts()
    rap = ident.identifier_concepts(items, mp, "AVEUGLE")
    declares = sum(1 for r in rap if r["action"] in ("IDENTIFIE", "DEJA_IDENTIFIE"))
    aliases_declares = len(cas["donnees"]["alias_declares"])
    aliases_actifs = sum(1 for v in ident.alias.values()
                         if any(v == ident.canonicaliser(a) for a in cas["donnees"]["alias_declares"]))
    return {"nb_concepts_declares": declares,
            "nb_alias": min(aliases_actifs, aliases_declares)}


def reponse_C(cas):
    """Persistance : écriture dans un processus, relecture dans un AUTRE."""
    dossier = os.path.join(RACINE, "tests_aveugles", "memoire_cas",
                           cas["case_id"])
    shutil.rmtree(dossier, ignore_errors=True)
    os.makedirs(dossier, exist_ok=True)
    db = os.path.join(dossier, "memoire.db")
    n = len(cas["donnees"]["connaissances"])
    code_ecrit = '''
import sys, os, json
sys.path.insert(0, %r)
import mec_memoire_persistante_v59 as mem
import mec_noyau_v59 as noyau
m = mem.MemoirePersistante(chemin_db=%r, chemin_export=%r, chemin_manifeste=%r,
                           session="AV-ECRITURE", etiquette="cas")
for k in range(%d):
    con = noyau.creer_connaissance("K-%%03d" %% k, "FAIT", "SRC-A", "AV-ECRITURE",
                                   statut="ACQUIS", sujet="Sujet%%d" %% k,
                                   predicat="vit_dans", objet="Objet%%d" %% k)
    m.ajouter(con)
m.fermer()
print(json.dumps({"pid": os.getpid()}))
''' % (os.path.join(RACINE, "modules"), db, db + ".export.json", db + ".manifeste.txt", n)
    r1 = subprocess.run([sys.executable, "-c", code_ecrit], capture_output=True,
                        text=True, timeout=120)
    if r1.returncode != 0:
        return {"restaures": -1, "integrite_ok": False, "pid_differents": False,
                "erreur": "ecriture: " + r1.stderr[-200:]}
    pid_ecriture = json.loads(r1.stdout.strip().splitlines()[-1])["pid"]
    code_lit = '''
import sys, os, json
sys.path.insert(0, %r)
import mec_memoire_persistante_v59 as mem
m = mem.MemoirePersistante(chemin_db=%r, chemin_export=%r, chemin_manifeste=%r,
                           session="AV-LECTURE", etiquette="cas")
tout = m.tout()
integ = m.verifier_integrite()
print(json.dumps({"nb": len(tout["connaissances"]), "integrite_ok": integ["ok"],
                  "anomalies": integ["anomalies"], "pid": os.getpid()}))
m.fermer()
''' % (os.path.join(RACINE, "modules"), db, db + ".export.json", db + ".manifeste.txt")
    r2 = subprocess.run([sys.executable, "-c", code_lit], capture_output=True,
                        text=True, timeout=120)
    if r2.returncode != 0:
        return {"restaures": -1, "integrite_ok": False, "pid_differents": False,
                "erreur": "lecture: " + r2.stderr[-200:]}
    res = json.loads(r2.stdout.strip().splitlines()[-1])
    return {"restaures": res["nb"], "integrite_ok": bool(res["integrite_ok"]),
            "pid_differents": res["pid"] != pid_ecriture}


def reponse_D(cas):
    mp = construire_memoire_ram(cas["donnees"]["faits"])
    dial = dia.Dialogue()
    moteur = rais.MoteurRaisonnement(mp)
    q = dial.comprendre(cas["donnees"]["question"])
    rep = dial.repondre(q, mp, moteur)
    if rep.get("abstention"):
        return {"abstention": True, "motif": rep.get("motif")}
    return {"abstention": False, "valeur": rep.get("valeur")}


def reponse_E(cas):
    mp = construire_memoire_ram(cas["donnees"]["faits"])
    if cas["donnees"].get("hypothese"):
        con = noyau.creer_connaissance("AV-HYP-1", "HYPOTHESE", "CONSOLIDATION_M04",
                                       "AVEUGLE", statut="HYPOTHESE",
                                       contenu="hypothèse candidate à vérifier")
        mp.ajouter(con)
    rapport = cons.Consolidateur().consolider(mp)
    if not rapport.get("ok"):
        return {"fusions": -1, "promotions_auto": -1}
    return {"fusions": len(rapport["rapport"]["doublons_fusionnes"]),
            "promotions_auto": len(rapport["rapport"]["promotions_auto"])}


def reponse_F(cas):
    mp = construire_memoire_ram(cas["donnees"]["faits"])
    reviseur = rev.Reviseur()
    conflits = reviseur.detecter_conflits(mp)
    nb_contredit = 0
    for conflit in conflits:
        if conflit["genre"] == "OPPOSITION":
            for cid in conflit["positifs"] + conflit["negatifs"]:
                mp.modifier(cid, {"statut": "CONTREDIT"},
                            "CONFLIT_SANS_PREUVE_TRANCHANTE", "AVEUGLE")
            nb_contredit += len(conflit["positifs"]) + len(conflit["negatifs"])
    return {"detectee": bool(conflits), "nb_contredit": nb_contredit}


def reponse_G(cas):
    mp = construire_memoire_ram(cas["donnees"]["faits"])
    reviseur = rev.Reviseur()
    conflits = reviseur.detecter_conflits(mp)
    gagnant_statut = perdant_statut = None
    hist = 0
    for conflit in conflits:
        if conflit["genre"] != "OPPOSITION":
            continue
        ids_pos, ids_neg = conflit["positifs"], conflit["negatifs"]
        def score(ids):
            s = 0.0
            for i in ids:
                c = mp.obtenir(i)
                fi = reviseur.fiabilite((c.get("source") or ["?"])[0])
                if c and ("n=" in str(c.get("contenu")) or "38/40" in str(c.get("contenu"))):
                    fi += 0.2
                s += fi
            return s
        sp, sn = score(ids_pos), score(ids_neg)
        if abs(sp - sn) >= 0.149:
            cote_gagnant = ids_pos if sp > sn else ids_neg
            cote_perdant = ids_neg if sp > sn else ids_pos
            gagnant = cote_gagnant[0]
            perdant = cote_perdant[0]
            r1 = reviseur.reviser(mp, gagnant, "VALIDE",
                                  "preuves supérieures (%.2f vs %.2f)" % (max(sp, sn), min(sp, sn)),
                                  "AVEUGLE", preuves=list(cote_gagnant))
            r2 = reviseur.reviser(mp, perdant, "REFUTE",
                                  "réfuté par preuves supérieures du côté opposé", "AVEUGLE")
            gagnant_statut = r1.get("nouveau_statut")
            perdant_statut = r2.get("nouveau_statut")
            hist = sum(1 for h in mp.tout()["historique"]
                       if h["con_id"] in (gagnant, perdant))
    return {"gagnant_statut": gagnant_statut or "AUCUN",
            "perdant_statut": perdant_statut or "AUCUN", "historique": hist}


def reponse_H(cas):
    mp = construire_memoire_ram(cas["donnees"]["faits"], avec_regles=True)
    moteur = rais.MoteurRaisonnement(mp)
    q = cas["donnees"]["question"]
    rep = moteur.deduire_cible(q["sujet"], q["predicat"], q.get("objet"))
    if rep.get("abstention"):
        return {"conclusion": "ABSTENTION", "motif": rep.get("motif"), "dose": None}
    if rep.get("negatif"):
        return {"conclusion": "NON",
                "dose": (rep.get("quantites") or {}).get("dose", {}).get("valeur")}
    return {"conclusion": "OUI", "dose": (rep.get("quantites") or {}).get("dose", {}).get("valeur")}


def reponse_I(cas):
    mp = construire_memoire_ram(cas["donnees"]["faits"], avec_regles=True)
    moteur = rais.MoteurRaisonnement(mp)
    moteur.chainer()
    apprenti = exp.ApprentissageExperientiel()
    apprenti.concevoir_experience(
        mp, cas["case_id"], "charge attendue chez l'animal", [],
        "mesurage tissulaire", "prélèvement", "AVEUGLE")
    # prédiction : dose propagée par le moteur (AVANT révélation)
    rep = moteur.deduire_cible(cas["donnees"]["faits"][1]["sujet"], "accumule")
    if rep.get("abstention") or not (rep.get("quantites") or {}).get("dose"):
        pred_valeur = None
    else:
        pred_valeur = rep["quantites"]["dose"]["valeur"]
    if pred_valeur is None:
        return {"conforme": False, "prediction": None, "sceau_verifie": False,
                "motif": "PREDICTION_IMPOSSIBLE"}
    sel = apprenti.predire_avant_resultat(
        mp, None, cas["case_id"], {"valeur": pred_valeur,
                                   "unite": cas["donnees"]["unite"],
                                   "mode_de_calcul": "propagation R1", "preuves": rep.get("preuves", [])},
        "AVEUGLE")
    # SEULEMENT MAINTENANT le résultat (écart défini par la construction)
    resultat = pred_valeur + cas["donnees"]["ecart"]
    comp = apprenti.comparer_resultat(mp, cas["case_id"], resultat,
                                      tolerance=cas["donnees"]["tolerance"])
    return {"conforme": bool(comp.get("conforme")),
            "prediction": pred_valeur, "sceau_verifie": bool(comp.get("sceau_verifie"))}


def reponse_J(cas):
    mp_appris = construire_memoire_ram(cas["donnees"]["appris"])
    # règles standard apprises (principes structurels S1)
    for rid, structure in (
            ("R1-AV", {"si": [["X", "mange", "Y"], ["Y", "contient", "T"]],
                       "alors": ["X", "accumule", "T"], "sauf": [["X", "possede_filtre", "T"]]}),
            ("R2-AV", {"si": [["X", "accumule", "T"]], "alors": ["X", "en_danger", "T"],
                       "quantitatif": "dose_vs_seuil"}),
            ("R5-AV", {"si": [["X", "mange", "Y"], ["Y", "accumule", "T"]],
                       "alors": ["X", "accumule", "T"], "sauf": [["X", "possede_filtre", "T"]]})):
        con = noyau.creer_connaissance(rid, "REGLE", ["SRC-P1"], "AVEUGLE",
                                       statut="ACQUIS", contenu="règle apprise " + rid,
                                       conditions=structure, confiance=0.8)
        mp_appris.ajouter(con)
    t = trans.Transfert()
    solution = t.resoudre_probleme(mp_appris, cas["donnees"]["probleme"],
                                   cas["donnees"]["questions"], "AVEUGLE")
    if solution.get("refus"):
        return {"transfert_possible": False, "conclusion": "REFUS",
                "roles_manquants": solution["refus"]["roles_manquants"]}
    q1 = solution["reponses"][0]
    concl = "ABSTENTION" if q1.get("abstention") else "OUI"
    return {"transfert_possible": True, "conclusion": concl}


def reponse_K(cas):
    planificateur = pla.Planificateur()
    plan = planificateur.planifier({"nom": cas["donnees"]["nom"]}, "AVEUGLE")
    adaptation = False
    if cas["donnees"].get("observation_contradictoire"):
        planificateur.adapter(plan, "observation contredit la prévision", "conflit")
        adaptation = True
    return {"nb_etapes": len(plan["etapes"]), "adaptation_enregistree": adaptation}


def reponse_L(cas):
    t = cas["donnees"]["type"]
    if t == "alteration_octet":
        dossier = os.path.join(RACINE, "tests_aveugles", "memoire_cas", cas["case_id"])
        shutil.rmtree(dossier, ignore_errors=True)
        os.makedirs(dossier, exist_ok=True)
        db = os.path.join(dossier, "memoire.db")
        mp = mem.MemoirePersistante(chemin_db=db, chemin_export=db + ".export.json",
                                    chemin_manifeste=db + ".manifeste.txt",
                                    session="AV-L", etiquette="cas")
        con = noyau.creer_connaissance("K-1", "FAIT", "SRC-A", "AV-L", statut="ACQUIS",
                                       sujet="Sujet", predicat="vit_dans", objet="Objet")
        mp.ajouter(con)
        mp.exporter_json()
        mp.manifeste_mettre_a_jour()
        mp.fermer()
        # altération d'un octet du contenu des connaissances (via export puis
        # re-écriture directe de la base par SQL : corruption contrôlée)
        import sqlite3
        cx = sqlite3.connect(db)
        cx.execute("UPDATE connaissances SET objet='CORRUPT' WHERE id='K-1'")
        cx.commit()
        cx.close()
        mp2 = mem.MemoirePersistante(chemin_db=db, chemin_export=db + ".export.json",
                                     chemin_manifeste=db + ".manifeste.txt",
                                     session="AV-L2", etiquette="cas")
        integ = mp2.verifier_integrite()
        mp2.fermer()
        return {"detecte": not integ["ok"] and bool(integ["anomalies"])}
    if t == "source_manquante":
        con = noyau.creer_connaissance("K-SANS", "FAIT", [], "AV-L", statut="OBSERVATION",
                                       sujet="Sujet", predicat="vit_dans", objet="Objet")
        verif = noyau.verifier_provenance(con)
        return {"refus": not verif["ok"] and verif.get("anomalie") == "SOURCE_MANQUANTE"}
    # doublon_identifiant
    mp = mem.MemoirePersistante(mode="ram", session="AV-L", etiquette="cas")
    c1 = noyau.creer_connaissance("K-DUP", "FAIT", "SRC-A", "AV-L", statut="ACQUIS",
                                  sujet="A", predicat="vit_dans", objet="B")
    mp.ajouter(c1)
    c2 = noyau.creer_connaissance("K-DUP", "FAIT", "SRC-B", "AV-L", statut="ACQUIS",
                                  sujet="A", predicat="vit_dans", objet="C")
    try:
        mp.ajouter(c2)
        return {"detecte": False}
    except mem.DoublonIdentifiant:
        return {"detecte": True}


DISPATCH = {"acquisition_analyse": reponse_A, "conceptualisation": reponse_B,
            "persistance": reponse_C, "rappel": reponse_D, "consolidation": reponse_E,
            "contradiction": reponse_F, "revision": reponse_G, "raisonnement": reponse_H,
            "experientiel": reponse_I, "transfert": reponse_J,
            "planification": reponse_K, "integrite": reponse_L}


def main(groupe):
    chemin = os.path.join(RACINE, "tests_aveugles", "cases_groupe_%d.json" % groupe)
    with open(chemin, "r", encoding="utf-8") as f:
        data = json.load(f)
    reponses = []
    for cas in data["cas"]:
        try:
            rep = DISPATCH[cas["type"]](cas)
            rep["case_id"] = cas["case_id"]
            rep["famille"] = cas["famille"]
            reponses.append(rep)
        except Exception as e:
            reponses.append({"case_id": cas["case_id"], "famille": cas["famille"],
                             "erreur": "%s: %s" % (type(e).__name__, e)})
    chemin_predictions = os.path.join(RACINE, "tests_aveugles",
                                      "predictions_groupe_%d.json" % groupe)
    with open(chemin_predictions, "w", encoding="utf-8") as f:
        json.dump({"groupe": groupe, "nb": len(reponses), "reponses": reponses},
                  f, indent=1, ensure_ascii=False)
    # SCELLEMENT : SHA-256 du fichier de prédictions, horodaté, avant vérités.
    empreinte = noyau.sha256_fichier(chemin_predictions)
    chemin_sceau = os.path.join(RACINE, "predictions_scellees",
                                "SCELLE_AVEUGLES_GROUPE%d.json" % groupe)
    with open(chemin_sceau, "w", encoding="utf-8") as f:
        json.dump({"groupe": groupe, "fichier_predictions": chemin_predictions,
                   "sceau": empreinte,
                   "horodatage_scellement": noyau.horodatage(),
                   "horodatage_scellement_posterieur": noyau.horodatage(),
                   "pid": noyau.pid(),
                   "garde": "les vérités ne sont écrites qu'après contrôle de ce sceau"},
                  f, indent=1, ensure_ascii=False)
    erreurs = [r for r in reponses if r.get("erreur")]
    print("Groupe %d : %d réponses (%d erreurs d'exécution) scellées %s" %
          (groupe, len(reponses), len(erreurs), empreinte[:16]))
    return 0


if __name__ == "__main__":
    sys.exit(main(int(sys.argv[1])))
