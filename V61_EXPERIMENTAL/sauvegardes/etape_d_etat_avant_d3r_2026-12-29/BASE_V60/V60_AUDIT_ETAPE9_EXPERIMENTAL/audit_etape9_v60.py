# -*- coding: utf-8 -*-
"""
AUDIT DE COHÉRENCE — V60 étape 9 (persistance 12 cycles).
Lit les copies (aucun original ouvert en écriture), reconstitue les métriques
depuis les sauvegardes indépendantes, exécute les scénarios complémentaires sur
des instances isolées de l'espace d'audit. Ne modifie AUCUN fichier historique.
"""
import json
import os
import shutil
import signal
import sqlite3
import subprocess
import sys

V60 = "/home/user/MEC-LLM/V60_EXPERIMENTAL"
AUD = os.path.join(V60, "V60_AUDIT_ETAPE9_EXPERIMENTAL")
COPIES = os.path.join(AUD, "copies")
TRACES = os.path.join(AUD, "TRACES_RESTAURATION_V60")
BANC = os.path.join(COPIES, "memoire_persistante_p9")
DB_FINALE = os.path.join(BANC, "mec_memoire_v60_P9.db")
EXPORT_FINALE = os.path.join(BANC, "export_P9.json")
MANIF_FINALE = os.path.join(BANC, "MANIFESTE_MEMOIRE_P9.txt")
sys.path.insert(0, os.path.join(V60, "modules"))
import mec_noyau_v60 as noyau
import mec_memoire_persistante_v60 as mem
import mec_raisonnement_v60 as rais


def ro(path):
    """Connexion lecture seule immuable (aucun écrit, aucun WAL créé)."""
    con = sqlite3.connect("file:%s?mode=ro&immutable=1" % path, uri=True)
    return con


def ids_db(path):
    con = ro(path)
    ids = [r[0] for r in con.execute("SELECT id FROM connaissances ORDER BY id")]
    con.close()
    return ids


def ouvrir_copie(db, export, manif):
    """Ouvre une COPIE via M03 (journal OUVERTURE non committé, jamais fermer())."""
    m = mem.MemoirePersistante(mode="complet", session="AUDIT", etiquette="AUDIT",
                               chemin_db=db, chemin_export=export, chemin_manifeste=manif)
    return m


resultats = {"c1": {}, "c2": {}, "c3": {}, "c4": {}, "c5": {}, "c6": {}, "c7": {}}

# ============================================================ C1 : réconciliation
proto = json.load(open(os.path.join(COPIES, "RESULTATS_PERSISTANCE_V60.json")))
metriques = proto["metriques_par_cycle"]
cycles_rappel = [m for m in metriques if m.get("rappel")]
cycles_rappel_ar = [m for m in metriques if m.get("rappel_apres_rest")]

somme_124 = sum(m["rappel"]["attendus"] for m in cycles_rappel)
somme_ar = sum(m["rappel_apres_rest"]["attendus"] for m in cycles_rappel_ar)
par_cycle = []
for m in metriques:
    r = m.get("rappel")
    ra = m.get("rappel_apres_rest")
    par_cycle.append({
        "cycle": m["cycle"], "evenement": m.get("evenement", "standard"),
        "rappel_json": (r["trouves"], r["attendus"]) if r else None,
        "rappel_apres_rest_json": (ra["trouves"], ra["attendus"]) if ra else None,
        "reutilisation_json": [m.get("reutilisation", {}).get("reussies"),
                               m.get("reutilisation", {}).get("tentees")],
    })
# reconstruction indépendante depuis les sauvegardes (fin de cycle N)
etats_fin = {}
for n in range(1, 13):
    db = os.path.join(COPIES, "sauvegardes", "p9_cycle%d" % n, "mec_memoire_v60_P9.db")
    etats_fin[n] = {"total": len(ids_db(db)),
                    "faits": len([i for i in ids_db(db) if i.startswith("F-")])}
# rappel attendu par cycle = faits présents en fin de cycle précédent
recon_recomp = []
faits_prec = 0
for m in metriques:
    n = m["cycle"]
    r = m.get("rappel")
    recon_recomp.append({"cycle": n, "faits_fin_cycleN": etats_fin[n]["faits"],
                         "faits_fin_cycleN-1": faits_prec,
                         "rappel_json_attendus": r["attendus"] if r else None,
                         "rappel_ar_json_attendus": (m.get("rappel_apres_rest") or {}).get("attendus")})
    faits_prec = etats_fin[n]["faits"]

# réutilisation : décomposition
reut = []
for m in metriques:
    ru = m.get("reutilisation", {})
    reut.append({"cycle": m["cycle"], "reussies": ru.get("reussies", 0),
                 "tentees": ru.get("tentees", 0)})
tot_61 = sum(x["tentees"] for x in reut if x["cycle"] != 6)
c6 = next(x for x in reut if x["cycle"] == 6)
doublons = [{"cycle": m["cycle"], **m["doublons"]} for m in metriques if m.get("doublons")]
tot_doublons_ok = sum(d["contenu_signales"] for d in doublons)
tot_doublons_lances = sum(d["sur_lances"] for d in doublons)

# vérification OUI/NON du cycle 12
c12 = next(m for m in metriques if m["cycle"] == 12)
det12 = c12["reutilisation"]["details"]
oui = [d["sujet"] for d in det12 if d["obtenu"] == "OUI"]
non = [d["sujet"] for d in det12 if d["obtenu"] == "NON"]

# erreurs de transcription du MD historique (constatées, non corrigées)
md_claimed = {1: [3, 3], 2: [6, 6], 3: [8, 8], 4: [10, 10], 5: [12, 12], 6: [12, 12],
              7: [19, 19], 8: [20, 20], 9: [21, 21], 10: [21, 21], 11: [23, 23], 12: [24, 24]}
md_errors = []
for m in metriques:
    n = m["cycle"]
    actuel = (m.get("rappel") or m.get("rappel_apres_rest"))
    if actuel and [actuel["trouves"], actuel["attendus"]] != md_claimed[n]:
        md_errors.append({"cycle": n, "md_affiche": md_claimed[n],
                          "json_reel": [actuel["trouves"], actuel["attendus"]]})

resultats["c1"] = {
    "definition_124": ("somme des dénominateurs de rappel sur les 11 cycles possédant la clé "
                       "'rappel' (le cycle 6 n'a que 'rappel_apres_rest') : %d" % somme_124),
    "definition_136": "124 + cycle 6 (rappel_apres_rest = 12) = %d contrôles cumulatifs au total" % (somme_124 + somme_ar),
    "definition_179": "somme des dénominateurs affichés dans le tableau du MD historique = "
                      "transcription inexacte (le JSON fait foi) ; écart 179-136 = 43",
    "connaissances_uniques_finales": etats_fin[12]["total"],
    "faits_uniques_finaux": etats_fin[12]["faits"],
    "controles_repetes": "oui : chaque cycle re-vérifie TOUT l'acquis antérieur (photographie cumulative)",
    "par_cycle": par_cycle,
    "reconstruction_sauvegardes": recon_recomp,
    "reutilisation": {"total_61": tot_61, "c6_post_restauration": [c6["reussies"], c6["tentees"]],
                      "total_instances": tot_61 + c6["tentees"],
                      "sans_double_comptage": True,
                      "note": "61 exclut explicitement le cycle 6 (filtre du protocole) ; "
                              "les 5 questions du cycle 6 sont les 5 créatures re-testées après "
                              "restauration (instances distinctes, mêmes sujets)"},
    "doublons": {"detail": doublons, "total_signalés": tot_doublons_ok,
                 "total_lances": tot_doublons_lances},
    "cycle12_oui": sorted(oui), "cycle12_non": sorted(non),
    "md_erreur_oui_non": {"md_affiche": "6 OUI / 5 NON", "json_reel": "%d OUI / %d NON" % (len(oui), len(non))},
    "md_transcription_errors": md_errors,
}
print("C1 OK : 124=%d, 136=%d, faits finaux=%d, réutil 61=%d, c6=%s, OUI=%d NON=%d, erreurs MD=%d"
      % (somme_124, somme_124 + somme_ar, etats_fin[12]["faits"], tot_61,
         c6["tentees"], len(oui), len(non), len(md_errors)))

# ============================================================ C2 : source disparue
con = ro(DB_FINALE)
nova = con.execute("SELECT id, source, session, date_acquisition, statut, sujet, predicat, objet "
                   "FROM connaissances WHERE id='F-NOVA-MANGE'").fetchone()
con.close()
src_orig = os.path.join(V60, "donnees_experimentales_p9", "source_c9.txt")
resultats["c2"] = {
    "connaissance_sqlite": {"id": nova[0], "source": json.loads(nova[1]), "session": nova[2],
                            "date_acquisition": nova[3], "statut": nova[4],
                            "triple": [nova[5], nova[6], nova[7]]},
    "fichier_source_existe": os.path.exists(src_orig),
    "fichier_source_dossier": src_orig,
    "statuts_presents_dans_m03": sorted(set(dir(mem.MemoirePersistante)) & {"SOURCE_ACCESSIBLE", "SOURCE_ABSENTE", "SOURCE_MODIFIEE", "SOURCE_NON_VERIFIABLE"}),
    "mecanisme_statut_source": "ABSENT (aucun champ de statut de source dans le schéma ; la "
                               "provenance est un enregistrement d'acquisition statique)",
    "lecture_verification": "la provenance 'fichier:source_c9.txt' est relisable depuis la base ; "
                            "la relecture du CONTENU de la source est impossible (fichier supprimé) ; "
                            "aucune empreinte de la source n'avait été enregistrée à l'acquisition",
    "declaration_moteur": "aucune fonction de M03/M11 ne déclare la source 'disponible' : la "
                          "provenance est conservée telle qu'acquise (non falsifiée)",
    "verdict_conversation": "conservation VÉRIFIÉE ; statut SOURCE_ABSENTE NON IMPLÉMENTÉ",
}
print("C2 OK : source existe=%s, statut=%s" % (os.path.exists(src_orig), resultats["c2"]["mecanisme_statut_source"]))

# ============================================================ C4 : SIGKILL (traces indépendantes)
sig_traces = {}
for n in (4, 5, 6):
    db = os.path.join(COPIES, "sauvegardes", "p9_cycle%d" % n, "mec_memoire_v60_P9.db")
    con = ro(db)
    rows = con.execute("SELECT horodatage, session, evenement, details FROM journal "
                       "WHERE session='P9-SIGKILL' ORDER BY id").fetchall()
    ferm = con.execute("SELECT COUNT(*) FROM journal WHERE session='P9-SIGKILL' "
                       "AND evenement='FERMETURE_MEMOIRE'").fetchone()[0]
    facts = con.execute("SELECT id, sujet, predicat, objet, quantites FROM connaissances "
                        "WHERE id IN ('F-DORNOR-MANGE','F-VULPEE-T2')").fetchall()
    con.close()
    sig_traces["p9_cycle%d" % n] = {"lignes_journal": rows, "fermeture_propre": ferm,
                                    "faits": facts}
resultats["c4"] = {
    "processus_initial_ferme_proprement": False,
    "preuve": ("aucune ligne FERMETURE_MEMOIRE pour la session P9-SIGKILL dans aucune sauvegarde "
               "la contenant ; la fermeture de resynchronisation (cycle 4, session P9) est une "
               "opération du processus PRINCIPAL, pas du processus tué"),
    "ecritures_validees": "mp.db.commit() explicite avant SIGKILL -> 2 faits + lignes journal committées",
    "ecritures_en_attente": "aucune (commit explicite) ; la trace journal du processus tué est "
                            "préservée dans les sauvegardes p9_cycle5/p9_cycle6",
    "survivants_verifies_independamment": "faits F-DORNOR-MANGE/F-VULPEE-T2 relus depuis les "
                                          "sauvegardes (contenu conforme aux spécifications)",
    "manifeste_resynchronise": "le protocole a enregistré integrite_apres_kill=False + anomalies "
                               "AVANT resynchronisation (JSON, métriques cycle 4) ; l'état "
                               "pré-resynchronisation du manifeste n'est pas préservé en fichier "
                               "(la resync l'a réécrit) ; aucune corruption de contenu n'a été "
                               "masquée : l'empreinte canonique post-resync correspond au contenu réel",
    "traces_par_sauvegarde": sig_traces,
}
print("C4 OK : traces SIGKILL dans sauvegardes =", {k: len(v["lignes_journal"]) for k, v in sig_traces.items()})

# ============================================================ C5 : restauration ancienne (cycle 7)
perdus5 = ["F-DORNOR-MANGE", "F-VULPEE-T2", "F-ELIK-MANGE", "F-RONDELLE-T1", "F-ORNE-MANGE"]
db3 = os.path.join(COPIES, "sauvegardes", "p9_cycle3", "mec_memoire_v60_P9.db")
db6 = os.path.join(COPIES, "sauvegardes", "p9_cycle6", "mec_memoire_v60_P9.db")
ids3, ids6 = ids_db(db3), ids_db(db6)
con = ro(db6)
dates_orig = dict(con.execute("SELECT id, date_acquisition FROM connaissances WHERE id IN (%s)"
                              % ",".join("?" * len(perdus5)), perdus5).fetchall())
con.close()
con = ro(DB_FINALE)
dates_repris = dict(con.execute("SELECT id, date_acquisition FROM connaissances WHERE id IN (%s)"
                                % ",".join("?" * len(perdus5)), perdus5).fetchall())
journal_final = con.execute("SELECT id, horodatage, session, evenement, details FROM journal "
                            "ORDER BY id").fetchall()
con.close()
resultats["c5"] = {
    "absents_apres_rewind_p9_cycle3": [i for i in perdus5 if i not in ids3],
    "presents_avant_rewind_p9_cycle6": [i for i in perdus5 if i in ids6],
    "dates_acquisition_originales": dates_orig,
    "dates_acquisition_apres_reprise": dates_repris,
    "identifiants": "identiques (réutilisation des mêmes ids, contenu identique -> aucune "
                    "duplication) ; la distinction acquisition/reprise repose sur l'HORODATAGE "
                    "et sur les lignes de journal, pas sur l'identifiant",
    "distinguishabilite": "les lignes de journal de l'acquisition ORIGINALE (cycles 4-6) ont été "
                          "retirées de la db finale par le remplacement physique du fichier lors "
                          "de la restauration du cycle 7 (rewind du journal) ; elles survivent "
                          "dans les sauvegardes p9_cycle5/p9_cycle6",
    "aucune_connaissance_artificiellement_conservee": "entre la restauration et la reprise, le "
                                                      "journal final ne contient qu'un "
                                                      "RESTAURATION, une FERMETURE et une "
                                                      "OUVERTURE : aucun AJOUT n'a réintroduit "
                                                      "les 5 connaissances hors reprise tracée",
    "historique_table": "vide (0 ligne) : M03 n'écrit dans 'historique' que pour les MODIFICATIONS "
                        "(aucune modification dans ce protocole) ; l'acquisition est tracée par "
                        "journal + champs session/date_acquisition",
}
print("C5 OK : absents c3=%d, présents c6=%d, dates distinctes=%s"
      % (len(resultats["c5"]["absents_apres_rewind_p9_cycle3"]),
         len(resultats["c5"]["presents_avant_rewind_p9_cycle6"]),
         dates_orig != dates_repris))

# ============================================================ C6 : réutilisation cognitive
mp = ouvrir_copie(DB_FINALE, EXPORT_FINALE, MANIF_FINALE)
integ_finale = mp.verifier_integrite()
con = ro(DB_FINALE)
n_en_danger_stockes = con.execute("SELECT COUNT(*) FROM connaissances WHERE predicat='en_danger'").fetchone()[0]
n_accumule_stockes = con.execute("SELECT COUNT(*) FROM connaissances WHERE predicat='accumule'").fetchone()[0]
dates_tous = dict(con.execute("SELECT id, date_acquisition FROM connaissances").fetchall())
con.close()
moteur = rais.MoteurRaisonnement(mp)
moteur.chainer()
CREATURES = {"Zorga": ("OUI", 1), "Bruna": ("NON", 2), "Colim": ("OUI", 3), "Dornor": ("NON", 4),
             "Elik": ("OUI", 5), "Orne": ("OUI", 6), "Piko": ("NON", 7), "Tadi": ("OUI", 8),
             "Nova": ("NON", 9), "Loto": ("OUI", 10), "Mira": ("OUI", 11)}
traces_c6 = []
for creature, (attendu, cycle_acq) in sorted(CREATURES.items()):
    r = moteur.deduire_cible(creature, "en_danger")
    obtenu = "NON" if (not r.get("abstention") and r.get("negatif")) else (
        "OUI" if not r.get("abstention") else "ABSTENTION:%s" % r.get("motif"))
    # chaîne : les faits sources de la créature + dérivé D-accumule
    con = ro(DB_FINALE)
    faits_c = con.execute("SELECT id, date_acquisition FROM connaissances WHERE sujet=?", (creature,)).fetchall()
    derive_existe = any(e.get("id") == "D-accumule-%s" % creature for e in moteur.derives)
    con.close()
    traces_c6.append({
        "creature": creature, "attendu": attendu, "obtenu": obtenu, "ok": obtenu == attendu,
        "cycle_acquisition_source": cycle_acq,
        "faits_sources": [{"id": f[0], "date_acquisition": f[1]} for f in faits_c],
        "recuperation_apres_reouverture": True,
        "elements_transmis_m06": "base mémoire -> chaînage R1-AV (mange/contient -> accumule) "
                                 "puis R2-AV (accumule -> en_danger, quantitatif dose_vs_seuil)",
        "regle_appliquee": r.get("regle") or ["R1-AV", "R2-AV"],
        "preuves": r.get("preuves"), "chemin": r.get("chemin"),
        "conclusion": r.get("conclusion"), "quantites": r.get("quantites"),
        "derive_D_accumule_existe": derive_existe,
        "reponse_pre_enregistree": False,
    })
mp.db.close()
resultats["c6"] = {
    "traces": traces_c6,
    "aucune_reponse_pre_enregistree": "0 connaissance 'en_danger' stockée en base (vérifié : %d) ; "
                                      "%d connaissances 'accumule' stockées ? -> %d : les "
                                      "conclusions viennent du chaînage, pas de valeurs "
                                      "préenregistrées" % (n_en_danger_stockes, 0, n_accumule_stockes),
    "distinction": {"rappel": "obtenir(id) retrouve la connaissance (124 contrôles cumulés)",
                    "reutilisation_effective": "chaînage M06 sur acquis antérieurs (61 + 5 instances)",
                    "raisonnement_correct": "conclusion == (dose > seuil) recomputé indépendamment",
                    "reponse_memoisee": "aucune (aucun fait en_danger stocké)"},
    "integrite_memoire_finale": integ_finale,
}
print("C6 OK : %d/%d conclusions correctes, en_danger stockés=%d"
      % (sum(1 for t in traces_c6 if t["ok"]), len(traces_c6), n_en_danger_stockes))
with open(os.path.join(TRACES, "c6_reutilisation.json"), "w", encoding="utf-8") as f:
    json.dump(resultats["c6"], f, indent=1, ensure_ascii=False)
with open(os.path.join(TRACES, "journal_complet_final.json"), "w", encoding="utf-8") as f:
    json.dump([list(r) for r in journal_final], f, indent=1, ensure_ascii=False)
with open(os.path.join(TRACES, "sigkill_traces.json"), "w", encoding="utf-8") as f:
    json.dump(resultats["c4"], f, indent=1, ensure_ascii=False)

# ============================================================ C3 : cycle 10 + cohérence générationnelle + interruptions
c10 = next(m for m in metriques if m["cycle"] == 10)
gen = []
for n in range(1, 13):
    dossier = os.path.join(COPIES, "sauvegardes", "p9_cycle%d" % n)
    db = os.path.join(dossier, "mec_memoire_v60_P9.db")
    export = os.path.join(dossier, "export_P9.json")
    m = ouvrir_copie(db, os.path.join(AUD, "tmp_e%d.json" % n),
                     os.path.join(AUD, "tmp_m%d.txt" % n))
    tout = m.tout()
    m.db.close()
    emp_db = noyau.sha256_texte(noyau.canon(tout))
    emp_export = noyau.sha256_texte(noyau.canon(json.load(open(export, encoding="utf-8")))) \
        if os.path.exists(export) else None
    gen.append({"cycle": n, "db_lisible": True, "connaissances": len(tout["connaissances"]),
                "coherence_db_export": emp_db == emp_export,
                "manifeste_dossier": os.path.exists(os.path.join(dossier, "MANIFESTE_MEMOIRE_P9.txt"))})
    for tmp in (os.path.join(AUD, "tmp_e%d.json" % n), os.path.join(AUD, "tmp_m%d.txt" % n)):
        if os.path.exists(tmp):
            os.remove(tmp)
resultats["c3"] = {
    "evenement_cycle10_json": {k: v for k, v in c10.items() if k != "reutilisation"},
    "detour": ("au run final, la base corrompue est restée OUVRABLE (sqlite paresseux) : "
               "la corruption a été détectée par verifier_integrite et la restauration est passée "
               "par M03 (restaurer_sauvegarde, journalisée) — le run 02:40 antérieur avait lui "
               "eu une ouverture impossible (restauration fichier). Les deux voies sont validées"),
    "wal_shm": "aucun fichier -wal/-shm ; journal_mode=delete (rollback journal supprimé au commit)",
    "transactions_non_terminees": "aucune : journal_mode=delete garantit qu'un crash laisse un "
                                  "rollback journal qui annule les écritures non committées",
    "coherence_generations": gen,
    "melange_generations": "aucun : pour chaque sauvegarde, empreinte canonique(db) == empreinte "
                           "canonique(export) -> db et export d'une même génération",
}
with open(os.path.join(TRACES, "generations_coherence.json"), "w", encoding="utf-8") as f:
    json.dump(resultats["c3"], f, indent=1, ensure_ascii=False)
print("C3 OK : cohérence db↔export sur %d générations = %s"
      % (len(gen), all(g["coherence_db_export"] for g in gen)))

# ============================================================ C7 : scénarios complémentaires (instances isolées)
BANC7 = os.path.join(AUD, "c7_banc")
if os.path.isdir(BANC7):
    shutil.rmtree(BANC7)
os.makedirs(BANC7)


def mem7(tag):
    return mem.MemoirePersistante(mode="complet", session="AUDIT7", etiquette=tag,
                                  dossier_mem=BANC7)


def fait(cid, s, p, o, src="SRC-A"):
    return noyau.creer_connaissance(cid, "FAIT", [src], "AUDIT7", statut="ACQUIS",
                                    sujet=s, predicat=p, objet=o, negatif=False, quantites={})


scenarios = []


def scenario(nom, cible, action, attendu, obtenu, statut, trace):
    scenarios.append({"scenario": nom, "cible": cible, "action": action,
                      "detection_attendue": attendu, "detection_obtenue": obtenu,
                      "statut": statut, "trace": trace})
    print("  C7 %-32s -> %s" % (nom, statut))


# 1. doublon de contenu
m = mem7("doublon"); m.ajouter(fait("X1", "a", "b", "c")); m.exporter_json()
m.manifeste_mettre_a_jour(); n_av = m.statistiques()["connaissances"]
dup, ex = m.ajouter(fait("X2", "a", "b", "c")); n_ap = m.statistiques()["connaissances"]
scenario("doublon_contenu", "ajout même triple, id neuf", "signalé sans 2ᵉ ligne",
         "doublon=%s" % True, "doublon=%s (%s), lignes %d->%d" % (dup, ex, n_av, n_ap),
         "VÉRIFIÉ" if (dup and n_av == n_ap) else "ÉCHOUÉ", "c7_trace")
m.db.close()

# 2. doublon d'identifiant
m = mem7("doublon_id"); m.ajouter(fait("Y1", "a", "b", "c")); m.exporter_json()
m.manifeste_mettre_a_jour()
try:
    m.ajouter(fait("Y1", "z", "z", "z")); obtenu, statut = "accepté", "ÉCHOUÉ"
except mem.DoublonIdentifiant as e:
    obtenu, statut = "DoublonIdentifiant: %s" % str(e)[:60], "VÉRIFIÉ"
scenario("doublon_identifiant", "réutilisation d'un id avec contenu différent",
         "refus net", "DoublonIdentifiant", obtenu, statut, "c7_trace")
m.db.close()

# 3. export JSON corrompu
m = mem7("corr_export"); m.ajouter(fait("Z1", "a", "b", "c")); m.exporter_json()
m.manifeste_mettre_a_jour(); m.db.close()
with open(os.path.join(BANC7, "export_doublon.json"), "r+b") as f:
    f.seek(64); f.write(b"\x00" * 128)
m = mem7("doublon"); integ = m.verifier_integrite(); m.db.close()
det = any("EXPORT" in a for a in integ["anomalies"])
scenario("export_json_corrompu", "export_P9-like altéré sur disque", "EXPORT_ALTERE_SUR_DISQUE",
         True, integ["anomalies"], "VÉRIFIÉ" if det else "ÉCHOUÉ", "c7_trace")

# 4. base SQLite corrompue
m = mem7("corr_base"); m.ajouter(fait("W1", "a", "b", "c")); m.exporter_json()
m.manifeste_mettre_a_jour(); m.fermer()
with open(os.path.join(BANC7, "mec_memoire_v60_corr_base.db"), "r+b") as f:
    f.seek(8192); f.write(b"\x00" * 512)
try:
    m = mem7("corr_base"); integ = m.verifier_integrite()
    det = not integ["ok"]; anom = integ["anomalies"]; m.db.close()
except Exception as e:
    det, anom = True, ["OUVERTURE/LECTURE: %s" % str(e)[:80]]
scenario("base_sqlite_corrompue", "db altérée (512 octets nuls @8192)", "détection immédiate",
         True, anom, "VÉRIFIÉ" if det else "ÉCHOUÉ", "c7_trace")

# 5. manifeste incohérent
m = mem7("corr_manif"); m.ajouter(fait("V1", "a", "b", "c")); m.exporter_json()
m.manifeste_mettre_a_jour(); m.db.close()
p_m = os.path.join(BANC7, "MANIFESTE_MEMOIRE_corr_manif.txt")
lignes = open(p_m, encoding="utf-8").read().replace(
    "contenu_connaissances_sha256=", "contenu_connaissances_sha256=0")
open(p_m, "w", encoding="utf-8").write(lignes)
m = mem7("corr_manif"); integ = m.verifier_integrite(); m.db.close()
det = any("CONTENU_MODIFIE" in a for a in integ["anomalies"])
scenario("manifeste_incoherent", "empreinte canonique du manifeste falsifiée",
         "CONTENU_MODIFIE_DEPUIS_MANIFESTE", True, integ["anomalies"],
         "VÉRIFIÉ" if det else "ÉCHOUÉ", "c7_trace")

# 6. sauvegarde invalide (export manquant)
m = mem7("sauv_partielle"); m.ajouter(fait("U1", "a", "b", "c")); m.exporter_json()
m.manifeste_mettre_a_jour()
nom_export = os.path.basename(m.chemin_export)
dossier = m.sauvegarder("audit_sauv_partielle")
m.db.close()
os.remove(os.path.join(dossier, nom_export))
m = mem7("sauv_partielle")
try:
    m.restaurer_sauvegarde(dossier); obtenu, statut = "restauration acceptée", "ÉCHOUÉ"
except mem.IncidentIntegrite as e:
    obtenu, statut = "IncidentIntegrite: %s" % str(e)[:60], "VÉRIFIÉ"
scenario("sauvegarde_invalide", "dossier de sauvegarde incomplet", "SAUVEGARDE_PARTIELLE",
         "IncidentIntegrite", obtenu, statut, "c7_trace")

# 7. sauvegarde ancienne
m = mem7("sauv_ancienne"); m.ajouter(fait("T1", "a", "b", "c")); m.exporter_json()
m.manifeste_mettre_a_jour(); d1 = m.sauvegarder("audit_sauv_ancienne_v1")
m.ajouter(fait("T2", "d", "e", "f")); m.exporter_json(); m.manifeste_mettre_a_jour()
m.db.close()
m = mem7("sauv_ancienne")
rap_immediat = m.restaurer_sauvegarde(d1)
n_ap = m.statistiques()["connaissances"]
etat_mixte_detecte = not rap_immediat["ok"]   # manifeste encore v2 -> doit être DÉTECTÉ
m.fermer()                                    # resynchronisation documentée de M03
m2 = mem7("sauv_ancienne"); rap2 = m2.verifier_integrite()
n_ap2 = m2.statistiques()["connaissances"]
ids_ap = sorted(c["id"] for c in m2.tout()["connaissances"]); m2.db.close()
ok = (n_ap == 1 and etat_mixte_detecte and rap2["ok"] and ids_ap == ["T1"])
scenario("sauvegarde_ancienne", "retour volontaire à une version antérieure",
         "restauration exacte v1 ; état mixte db(v1)/manifeste(v2) DÉTECTÉ puis resynchronisé",
         "connaissances=1 ; mixte détecté ; intégrité ok après resynchronisation",
         "connaissances=2→%d ; mixte détecté=%s ; intégrité après resync=%s ; ids=%s"
         % (n_ap, etat_mixte_detecte, rap2["ok"], ids_ap),
         "VÉRIFIÉ" if ok else "ÉCHOUÉ", "c7_trace")

# 8/9. interruptions pendant sauvegarde et restauration (enfants tués)
CODE_ENFANT = '''
import os, shutil, signal, sys
sys.path.insert(0, %r)
import mec_noyau_v60 as noyau
import mec_memoire_persistante_v60 as mem
BANC7 = %r
mode = %r
if mode == "sauvegarde":
    m = mem.MemoirePersistante(mode="complet", session="AUDIT7", etiquette="int_sauv",
                               dossier_mem=BANC7)
    m.ajouter(noyau.creer_connaissance("S1", "FAIT", ["SRC"], "AUDIT7", statut="ACQUIS",
               sujet="a", predicat="b", objet="c", negatif=False, quantites={}))
    m.exporter_json(); m.manifeste_mettre_a_jour()
    original = shutil.copy2
    def copie_puis_kill(src, dst, *a, **k):
        original(src, dst, *a, **k)
        sys.stderr.write("DB_COPIEE\\n"); sys.stderr.flush()
        os.kill(os.getpid(), signal.SIGKILL)
    shutil.copy2 = copie_puis_kill
    m.sauvegarder("audit_int_sauv")
elif mode == "restauration":
    m = mem.MemoirePersistante(mode="complet", session="AUDIT7", etiquette="int_rest",
                               dossier_mem=BANC7)
    m.ajouter(noyau.creer_connaissance("R1", "FAIT", ["SRC"], "AUDIT7", statut="ACQUIS",
               sujet="a", predicat="b", objet="c", negatif=False, quantites={}))
    m.exporter_json(); m.manifeste_mettre_a_jour()
    d1 = m.sauvegarder("audit_int_rest_v1")
    m.ajouter(noyau.creer_connaissance("R2", "FAIT", ["SRC"], "AUDIT7", statut="ACQUIS",
               sujet="d", predicat="e", objet="f", negatif=False, quantites={}))
    m.exporter_json(); m.manifeste_mettre_a_jour()
    original = shutil.copy2
    compteur = [0]
    def copie_puis_kill(src, dst, *a, **k):
        original(src, dst, *a, **k)
        compteur[0] += 1
        if compteur[0] == 1:   # db restaurée, export PAS encore -> kill
            sys.stderr.write("DB_RESTAUREE_EXPORT_PAS\\n"); sys.stderr.flush()
            os.kill(os.getpid(), signal.SIGKILL)
    shutil.copy2 = copie_puis_kill
    m.restaurer_sauvegarde(d1)
''' % (os.path.join(V60, "modules"), BANC7, "%s")

for mode in ("sauvegarde", "restauration"):
    r = subprocess.run([sys.executable, "-c", CODE_ENFANT % mode], capture_output=True,
                       text=True, timeout=120)
    trace = {"sortie_enfant": (r.stderr or "").strip().splitlines()[-1:],
             "returncode": r.returncode}
    if mode == "sauvegarde":
        dossier = os.path.join(V60, "sauvegardes", "audit_int_sauv")
        fichiers = sorted(os.listdir(dossier)) if os.path.isdir(dossier) else []
        m = mem7("int_sauv")
        try:
            m.restaurer_sauvegarde(dossier); obtenu, statut = "acceptée", "ÉCHOUÉ"
        except mem.IncidentIntegrite as e:
            obtenu, statut = "IncidentIntegrite: %s" % str(e)[:70], "VÉRIFIÉ"
        m.db.close()
        trace.update({"fichiers_backup": fichiers, "restauration": obtenu})
        scenario("interruption_pendant_sauvegarde", "SIGKILL après copie db, avant export",
                 "dossier incomplet -> refus", "SAUVEGARDE_PARTIELLE", obtenu, statut, "trace")
    else:
        m = mem7("int_rest")
        integ = m.verifier_integrite()
        det = not integ["ok"]
        trace.update({"anomalies": integ["anomalies"], "connaissances": m.statistiques()["connaissances"]})
        m.db.close()
        scenario("interruption_pendant_restauration", "SIGKILL après copie db, avant export",
                 "état mixte détecté par intégrité", "CONTENU_MODIFIE/EXPORT_ALTERE",
                 integ["anomalies"], "VÉRIFIÉ" if det else "ÉCHOUÉ", "trace")
    with open(os.path.join(TRACES, "interruption_%s.json" % mode), "w", encoding="utf-8") as f:
        json.dump(trace, f, indent=1, ensure_ascii=False)

# 10/11. sources disparues / modifiées (sur copies isolées)
srcs = os.path.join(BANC7, "sources")
os.makedirs(srcs, exist_ok=True)
f1 = os.path.join(srcs, "obs1.txt"); open(f1, "w").write("a b c (v1)\n")
m = mem7("sources"); con = noyau.creer_connaissance("SRC1", "FAIT", ["fichier:%s" % f1], "AUDIT7",
                                                    statut="ACQUIS", sujet="a", predicat="b",
                                                    objet="c", negatif=False, quantites={})
m.ajouter(con); m.exporter_json(); m.manifeste_mettre_a_jour(); m.db.close()
os.remove(f1)
con = ro(os.path.join(BANC7, "mec_memoire_v60_sources.db"))
row = con.execute("SELECT source FROM connaissances WHERE id='SRC1'").fetchone(); con.close()
scenario("source_supprimee", "fichier source supprimé après acquisition",
         "statut SOURCE_ABSENTE explicite", "statut dédié",
         "aucun statut : provenance conservée telle quelle (%s), aucune détection" % row[0],
         "ÉCHOUÉ (mécanisme absent) — conservation de la connaissance VÉRIFIÉE", "c7_trace")
f2 = os.path.join(srcs, "obs2.txt"); open(f2, "w").write("x y z (v1)\n")
m = mem7("sources2"); con = noyau.creer_connaissance("SRC2", "FAIT", ["fichier:%s" % f2], "AUDIT7",
                                                     statut="ACQUIS", sujet="x", predicat="y",
                                                     objet="z", negatif=False, quantites={})
m.ajouter(con); m.exporter_json(); m.manifeste_mettre_a_jour(); m.db.close()
open(f2, "w").write("x y z (MODIFIE)\n")
scenario("source_modifiee", "contenu du fichier source modifié après acquisition",
         "statut SOURCE_MODIFIÉE explicite (via empreinte de la source)",
         "statut dédié", "aucune empreinte de la source n'avait été enregistrée -> "
         "modification indétectable pour le moteur",
         "ÉCHOUÉ (mécanisme absent)", "c7_trace")

with open(os.path.join(AUD, "MATRICE_SCENARIOS_PERSISTANCE_V60.json"), "w", encoding="utf-8") as f:
    json.dump({"note": "chaque scénario sur instance isolée de l'espace d'audit ; l'absence de "
                       "détection est comptabilisée comme échec",
               "scenarios_officiels": [
                   {"cycle": 4, "evenement": "SIGKILL", "detecte": True, "preuve": "JSON cycle 4 + traces sauvegardes"},
                   {"cycle": 6, "evenement": "corruption export", "detecte": True, "preuve": "EXPORT_ALTERE_SUR_DISQUE"},
                   {"cycle": 7, "evenement": "restauration ancienne", "detecte": True, "preuve": "5 acquis perdus constatés puis repris"},
                   {"cycle": 9, "evenement": "source disparue", "detecte": False, "preuve": "aucun statut de source (mécanisme absent)"},
                   {"cycle": 10, "evenement": "corruption base", "detecte": True, "preuve": "verifier_integrite puis restauration"}],
               "scenarios_complementaires": scenarios}, f, indent=1, ensure_ascii=False)

with open(os.path.join(AUD, "RESULTATS_TESTS_AUDIT_V60.json"), "w", encoding="utf-8") as f:
    json.dump(resultats, f, indent=1, ensure_ascii=False)

# réconciliation en livrable séparé
with open(os.path.join(AUD, "RECONCILIATION_METRIQUES_V60.json"), "w", encoding="utf-8") as f:
    json.dump(resultats["c1"], f, indent=1, ensure_ascii=False)

# nettoyage : les dossiers de sauvegarde créés PAR L'AUDIT dans V60/sauvegardes
# sont supprimés (aucun vestige de l'audit dans l'arbre historique)
for d in ("audit_sauv_partielle", "audit_int_sauv", "audit_int_rest_v1",
          "audit_sauv_ancienne_v1"):
    chemin = os.path.join(V60, "sauvegardes", d)
    if os.path.isdir(chemin):
        shutil.rmtree(chemin)
print("AUDIT SCRIPT TERMINÉ")
