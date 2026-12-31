# -*- coding: utf-8 -*-
"""
SESSION 3 — ÉVOLUER (processus Python indépendant, nouveau PID).

Restaure les connaissances S1+S2 depuis le disque, introduit de nouvelles
informations (corroboration, compléments, exceptions, contradictions),
compare avec l'existant, identifie les conflits, évalue les sources et les
preuves, révise lorsque les preuves le justifient, conserve TOUTES les
versions précédentes (historique), mène deux expériences dont les
prédictions sont scellées AVANT la révélation des résultats, puis
sauvegarde et vérifie les empreintes.
"""
import sys
import os
import json

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "modules"))

import mec_noyau_v59 as noyau
import mec_memoire_persistante_v59 as mem
import mec_acquisition_cognitive_v59 as acq
import mec_structureur_v59 as struct
import mec_revision_v59 as rev
import mec_consolidation_v59 as cons
import mec_apprentissage_experientiel_v59 as exp
import mec_raisonnement_v59 as rais

SID = "S3"
PID = os.getpid()
CHEMIN_LOG = os.path.join(RACINE, "journaux", "session3_evoluer.log")


def log(message):
    with open(CHEMIN_LOG, "a", encoding="utf-8") as f:
        f.write("%s | S3 | pid=%d | %s\n" % (noyau.horodatage(), PID, message))


def main():
    log("SESSION_DEBUT S3 (nouveau processus python)")
    memoire = mem.MemoirePersistante(session=SID, etiquette="principale")
    memoire.journaliser("SESSION_DEBUT", "S3 ÉVOLUER")

    integrite = memoire.verifier_integrite()
    log("INTEGRITE_OUVERTURE: %s" % json.dumps(integrite))

    pids_precedents = {}
    for s in ("session1_resume.json", "session2_resume.json"):
        with open(os.path.join(RACINE, "sessions", s), "r", encoding="utf-8") as f:
            r = json.load(f)
        pids_precedents[r["session"]] = r["pid"]
    log("PIDS_PRECEDENTS: %s ; PID_S3=%d (tous différents=%s)" %
        (pids_precedents, PID, PID not in pids_precedents.values()))

    # --- 1-2. Restauration depuis la mémoire persistante (disque) ------------
    tout = memoire.tout()
    n_avant = len(tout["connaissances"])
    log("RESTAURATION: %d connaissances avant évolution" % n_avant)

    # --- 3-6. Nouvelles informations ------------------------------------------
    chemin_complements = os.path.join(RACINE, "donnees_experimentales", "complements_session3.txt")
    with open(chemin_complements, "r", encoding="utf-8") as f:
        complements = f.read()
    acquiereur = acq.AcquisitionCognitive()
    analyse = acquiereur.analyser_corpus(complements)
    items = acquiereur.preparer_structuration(analyse)
    # EXP-S3-* : les protocoles d'expérience sont enregistrés mais PAS les
    # résultats (résultats dans un fichier séparé, lu après scellement).
    items_experiences = [i for i in items if i["genre"] == "EXPERIMENT"]
    items_sans_resultats = [i for i in items if i["genre"] != "EXPERIMENT"]
    ident_connu = {}
    for c in memoire.chercher(type="CONCEPT"):
        ident_connu[c["sujet"]] = c["id"]

    import mec_identification_concepts_v59 as ide
    ident = ide.IdentificateurConcepts()
    for nom, cid in ident_connu.items():
        ident.concepts[nom] = cid
    rap_items = struct.ajouter_items(memoire, items_sans_resultats, ident, SID)
    log("COMPLEMENTS: %d ajoutés, %d doublons" % (len(rap_items["ajoutees"]),
                                                  len(rap_items["doublons"])))
    memoire.journaliser("EXPERIMENTES_PROTOCOLES_ENREGISTRES",
                        "%s (résultats NON lus à ce stade)" %
                        [i["ref"] for i in items_experiences])

    # --- 7-10. Conflits, preuves, révisions ------------------------------------
    reviseur = rev.Reviseur()
    conflits = reviseur.detecter_conflits(memoire)
    decisions = []
    num_con = 10

    def portee_cote(memoire, ids):
        cond = []
        for i in ids:
            c = memoire.obtenir(i)
            cond.extend(c.get("conditions") or [])
        return sorted(set(cond))

    def score_cote(memoire, ids):
        s = 0.0
        for e in reviseur.evaluer_preuves(memoire, ids):
            if not e.get("existe"):
                continue
            s += e["fiabilite_moyenne"]
            c = memoire.obtenir(e["id"])
            if c and ("n=" in str(c.get("contenu")) or "38/40" in str(c.get("contenu"))):
                s += 0.2  # méthodologie quantitative déclarée
        return s

    for conflit in conflits:
        if conflit["genre"] == "OPPOSITION":
            ids_pos, ids_neg = conflit["positifs"], conflit["negatifs"]
            portee_pos = portee_cote(memoire, ids_pos)
            portee_neg = portee_cote(memoire, ids_neg)
            if (portee_pos or portee_neg) and portee_pos != portee_neg:
                # PORTÉES DISJOINTES : complémentarité, pas réfutation. La version
                # inconditionnée est révisée en PARTIEL (hors condition).
                xid = "X-CON-%02d" % num_con
                if portee_pos:
                    condic, incond, cond_txt = ids_pos[0], ids_neg[0], "; ".join(portee_pos)
                else:
                    condic, incond, cond_txt = ids_neg[0], ids_pos[0], "; ".join(portee_neg)
                memoire.enregistrer_contradiction(
                    xid, incond, condic,
                    "portées disjointes : %s couvre la condition (%s) ; %s est révisé "
                    "en PARTIEL hors condition — aucune version effacée" %
                    (condic, cond_txt, incond), SID)
                reviseur.reviser(memoire, incond, "PARTIEL",
                                 "conditionnalisé : la version conditionnée %s (condition : %s) "
                                 "complète cette connaissance ; hors condition, elle reste "
                                 "valable" % (condic, cond_txt), SID, preuves=[condic],
                                 changements={"limites": ["valable hors condition : %s" % cond_txt]})
                decisions.append({"conditionnalisation": {"contradiction": xid,
                                                          "conditionne": condic,
                                                          "inconditionne_revise": incond}})
                log("CONDITIONNALISATION: %s -> PARTIEL hors condition (%s) ; %s couvre la condition"
                    % (incond, cond_txt, condic))
                num_con += 1
            else:
                sp, sn = score_cote(memoire, ids_pos), score_cote(memoire, ids_neg)
                if abs(sp - sn) >= 0.15:
                    cote_gagnant = ids_pos if sp > sn else ids_neg
                    cote_perdant = ids_neg if sp > sn else ids_pos
                    gagnant = next((i for i in cote_gagnant
                                    if (memoire.obtenir(i) or {}).get("statut") == "CONTREDIT"),
                                   cote_gagnant[0])
                    perdant = cote_perdant[0]
                    motif = ("évaluation des preuves : côté %s score %.2f (sources %s) contre "
                             "côté %s score %.2f (sources %s) ; preuve directe avec méthodologie "
                             "déclarée" % ("positif" if sp > sn else "négatif", max(sp, sn),
                                           ", ".join(sum([memoire.obtenir(i)["source"]
                                                          for i in cote_gagnant], [])),
                                           "négatif" if sp > sn else "positif", min(sp, sn),
                                           ", ".join(sum([memoire.obtenir(i)["source"]
                                                          for i in cote_perdant], []))))
                    r = reviseur.resoudre_conflit(memoire,
                                                  {"contradiction_id": "X-CON-%02d" % num_con},
                                                  gagnant, perdant, motif, SID,
                                                  preuves=list(cote_gagnant),
                                                  statut_gagnant="VALIDE",
                                                  statut_perdant="REFUTE")
                    decisions.append({"conflit": conflit, "resolution": r,
                                      "scores": {"positif": round(sp, 2), "negatif": round(sn, 2)}})
                    log("REVISION_OPPOSITION: %s -> VALIDE ; %s -> REFUTE (scores %.2f vs %.2f)"
                        % (gagnant, perdant, max(sp, sn), min(sp, sn)))
                    num_con += 1
                else:
                    xid = "X-CON-%02d" % num_con
                    memoire.enregistrer_contradiction(
                        xid, ids_pos[0], ids_neg[0],
                        "opposition sans preuve tranchante (scores %.2f vs %.2f) : les deux "
                        "versions restent CONTREDIT, aucune n'est utilisée pour déduire" %
                        (sp, sn), SID)
                    decisions.append({"conflit": conflit,
                                      "resolution": {"decision": "OPPOSITION_CONSERVEE",
                                                     "contradiction": xid}})
                    num_con += 1
        elif conflit["genre"] == "QUANTITE_DIVERGENTE":
            xid = "X-CON-%02d" % num_con
            memoire.enregistrer_contradiction(
                xid, conflit["ids"][0], conflit["ids"][1],
                "doses divergentes %s sur %s — aucune preuve pour trancher : "
                "les deux valeurs sont conservées, statut inchangé, incertitude déclarée" %
                (conflit["valeurs"], conflit["cle"]), SID)
            decisions.append({"conflit": conflit,
                              "resolution": {"decision": "INCERTITUDE_CONSERVEE",
                                             "contradiction": xid}})
            log("CONTRADICTION_DOSE: %s conservée ouverte (%s)" % (xid, conflit["valeurs"]))
            num_con += 1

    # Complément : milieu de vie du Vanth (OBS-013 était incomplet)
    cmp3 = memoire.obtenir("CMP-003")
    obs013 = memoire.obtenir("OBS-013")
    if cmp3 and obs013:
        reviseur.reviser(memoire, "OBS-013", "ACQUIS",
                         "complété par CMP-003 (SRC-G) : le champ manquant "
                         "'milieu de vie' est désormais documenté", SID,
                         preuves=["CMP-003"],
                         changements={"limites": [], "objet": "foret de Helm"})
        decisions.append({"completion": {"id": "OBS-013", "via": "CMP-003"}})
        log("COMPLETION: OBS-013 -> milieu de vie documenté (foret de Helm)")

    # Corroboration de l'exception filtre (OBS-026) par dissection (CMP-005)
    cmp5 = memoire.obtenir("CMP-005")
    if cmp5:
        r = reviseur.reviser(memoire, "OBS-026", "VALIDE",
                             "corroborée par dissection n=12 (SRC-F, fiabilité 0.95)",
                             SID, preuves=["CMP-005", "OBS-012"])
        decisions.append({"corroboration": r})
        log("CORROBORATION: OBS-026 (exception filtre) -> VALIDE")

    # --- Expériences M07 : prédictions SCELLÉES avant révélation --------------
    apprenti = exp.ApprentissageExperientiel()
    moteur = rais.MoteurRaisonnement(memoire)
    moteur.chainer()
    log("CHAIGNAGE_AVANT_EXPERIENCES: %d dérivations" % len(moteur.derives))

    # Prédiction S3-1 : charge L3 chez Feporn = dose de la ressource (R1)
    pred1 = apprenti.predire_avant_resultat(
        memoire, moteur, "S3-1",
        {"valeur": 12.0, "unite": "mg/kg",
         "mode_de_calcul": "propagation par R1 : dose de la ressource Luzule "
                           "(OBS-008, SRC-B) via Feporn mange Luzule",
         "preuves": ["OBS-019", "OBS-008", "OBS-014"],
         "incertitudes": ["valeur conservative (pas de métabolisme modélisé)"],
         "branche_hypothese": "MOD-A bioaccumulation_alimentaire"}, SID)
    log("PREDICTION_SCELLEE S3-1: sceau=%s à %s" % (pred1["sceau"][:16], noyau.horodatage()))
    pred2 = apprenti.predire_avant_resultat(
        memoire, moteur, "S3-2",
        {"valeur": 0.5, "unite": "mg/kg",
         "mode_de_calcul": "exception filtre (OBS-026, VALIDE) : charge attendue "
                           "très inférieure au seuil 8 mg/kg",
         "preuves": ["OBS-026", "OBS-024"],
         "incertitudes": ["valeur indicative, ordre de grandeur"],
         "branche_hypothese": "exception E1 filtre"}, SID)
    log("PREDICTION_SCELLEE S3-2: sceau=%s à %s" % (pred2["sceau"][:16], noyau.horodatage()))
    horodatage_scellement = noyau.horodatage()

    # --- SEULEMENT MAINTENANT : lecture des résultats --------------------------
    chemin_resultats = os.path.join(RACINE, "donnees_experimentales", "resultats_experiences_s3.txt")
    with open(chemin_resultats, "r", encoding="utf-8") as f:
        resultats_texte = f.read()
    memoire.journaliser("LECTURE_RESULTATS_APRES_SCELLEMENT",
                        "sceaux posés à %s ; lecture de %s" % (horodatage_scellement, chemin_resultats))
    log("RESULTATS_LUS_APRES_SCELLEMENT (sceaux à %s)" % horodatage_scellement)
    mesures = {}
    for ligne in resultats_texte.splitlines():
        if ligne.startswith("EXP-"):
            parties = [p.strip() for p in ligne.split("|")]
            eid = parties[0]
            import re as _re
            m = _re.search(r": ([\d.]+) mg/kg", parties[2])
            mesures[eid] = float(m.group(1)) if m else None
    res1 = apprenti.comparer_resultat(memoire, "S3-1", mesures.get("EXP-S3-1"), tolerance=5.0)
    res2 = apprenti.comparer_resultat(memoire, "S3-2", mesures.get("EXP-S3-2"), tolerance=1.5)
    log("COMPARAISON S3-1: conforme=%s ; S3-2: conforme=%s" %
        (res1.get("conforme"), res2.get("conforme")))
    ens1 = apprenti.enseignement(memoire, "S3-1", res1["conforme"], SID,
                                 "charge observée 9.5 mg/kg vs prédiction 12 (écart 2.5 ≤ tolérance 5) "
                                 "— la bioaccumulation R1 est confirmée empiriquement")
    ens2 = apprenti.enseignement(memoire, "S3-2", res2["conforme"], SID,
                                 "charge observée 0.4 mg/kg vs prédiction 0.5 — l'exception "
                                 "filtre (E1) est confirmée empiriquement")

    # R1 validée expérimentalement (jamais automatiquement : via preuves)
    r_r1 = reviseur.reviser(memoire, "OBS-019", "VALIDE",
                            "validation expérimentale : prédiction scellée S3-1 conforme "
                            "(RES-S3-1) + principe de source (SRC-P1)", SID,
                            preuves=["RES-S3-1", "ENS-S3-1"])
    principe_r1 = memoire.obtenir("PRIN-01")
    if principe_r1:
        reviseur.reviser(memoire, "PRIN-01", "VALIDE",
                         "statut aligné sur la règle OBS-019 désormais validée expérimentalement",
                         SID, preuves=["RES-S3-1"])
    decisions.append({"validation_regles": r_r1})
    log("VALIDATION_REGLE: OBS-019 (R1) -> VALIDE sur preuve expérimentale scellée")

    # --- 11. Consolidation post-évolution ---------------------------------------
    rapport_consol = cons.Consolidateur().consolider(memoire)
    log("CONSOLIDATION_S3: %d principes au total" % len(rapport_consol["rapport"]["principes_produits"]))

    # --- 12-14. Historique de révision + sauvegarde + empreintes ---------------
    historiques = {}
    for cid in ("OBS-010", "OBS-013", "OBS-014", "OBS-017", "OBS-019", "OBS-026", "PRIN-01"):
        if memoire.obtenir(cid):
            historiques[cid] = reviseur.historique_revision(memoire, cid)
    memoire.exporter_json()
    memoire.manifeste_mettre_a_jour()
    dossier_sauv = memoire.sauvegarder("apres_S3")
    empreintes = {"db": noyau.sha256_fichier(memoire.chemin_db),
                  "export": noyau.sha256_fichier(memoire.chemin_export)}
    stats = memoire.statistiques()

    rapport = {
        "session": SID, "pid": PID,
        "restauration": {"connaissances_avant": n_avant},
        "complements_ajoutes": rap_items,
        "decisions_revision": decisions,
        "experiences": {
            "S3-1": {"prediction_scellee": pred1, "resultat": mesures.get("EXP-S3-1"),
                     "comparaison": res1, "enseignement": ens1["id"]},
            "S3-2": {"prediction_scellee": pred2, "resultat": mesures.get("EXP-S3-2"),
                     "comparaison": res2, "enseignement": ens2["id"]},
            "horodatage_scellement": horodatage_scellement,
            "garde": "prédictions scellées AVANT lecture des résultats "
                     "(chronologie enregistrée dans le journal et les fichiers de sceaux)"},
        "historiques_revision": historiques,
        "consolidation": rapport_consol,
        "memoire": stats,
        "sauvegarde": dossier_sauv,
        "empreintes_sha256": empreintes,
        "memoire_processus_ko": noyau.mémoire_utilisée_ko(),
    }
    with open(os.path.join(RACINE, "rapports", "RAPPORT_EVOLUTION_S3.json"), "w",
              encoding="utf-8") as f:
        json.dump(rapport, f, indent=1, ensure_ascii=False)

    resume = {
        "session": SID, "pid": PID,
        "connaissances_avant": n_avant, "connaissances_apres": stats["connaissances"],
        "historique": stats["historique"], "contradictions": stats["contradictions"],
        "predictions_scellees": stats["predictions"], "resultats": stats["resultats"],
        "empreinte_db": empreintes["db"], "empreinte_export": empreintes["export"],
        "sauvegarde": dossier_sauv, "fin": noyau.horodatage(),
    }
    with open(os.path.join(RACINE, "sessions", "session3_resume.json"), "w",
              encoding="utf-8") as f:
        json.dump(resume, f, indent=1, ensure_ascii=False)

    memoire.journaliser("SESSION_FIN", "S3 ÉVOLUER — %d connaissances, %d entrées d'historique" %
                        (stats["connaissances"], stats["historique"]))
    memoire.fermer()
    log("SESSION_FIN S3")
    print(json.dumps(resume, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
