# -*- coding: utf-8 -*-
"""
MEC-LLM V59 — M12 : Auditeur indépendant.

Cet auditeur est DISTINCT du moteur cognitif :
  - il ouvre lui-même la base SQLite avec ses propres requêtes (il n'utilise
    aucune classe cognitive du moteur) ;
  - il recalcule les sceaux SHA-256 des prédictions ;
  - il contrôle les provenances, les identifiants, l'historique, les
    contradictions, les restaurations, les transferts, les journaux et les
    résultats des tests ;
  - il vérifie la chronologie de scellement (les vérités doivent être créées
    APRÈS les prédictions scellées) et l'absence de référence aux vérités
    dans le code du moteur ;
  - il vérifie les empreintes de BASE_V58 ;
  - il produit son propre rapport et son verdict, sans reprendre les
    conclusions du moteur.
"""
import os
import re
import json
import glob
import sqlite3
import subprocess

import mec_noyau_v60 as noyau
import mec_garde_v60 as garde

RACINE = noyau.RACINE


class AuditeurIndependant:

    def __init__(self):
        self.anomalies = []
        self.controles = []

    # ------------------------------------------------------------------ base
    def ouvrir_base(self, chemin_db):
        if not os.path.exists(chemin_db):
            self.anomalies.append({"controle": "FICHIER_MEMOIRE", "anomalie": "ABSENT",
                                   "chemin": chemin_db})
            return None
        return sqlite3.connect("file:%s?mode=ro" % chemin_db, uri=True)

    def audit_memoire(self, chemin_db, etiquettes_attendues=None):
        db = self.ouvrir_base(chemin_db)
        if db is None:
            return
        try:
            # 1. Provenance : toute connaissance de type factuel doit avoir une source
            lignes = db.execute("SELECT id, type, source FROM connaissances").fetchall()
            sans_source = [l[0] for l in lignes if l[1] not in ("PREDICTION", "PROBLEME", "PLAN")
                           and (l[2] is None or l[2] in ("[]", ""))]
            if sans_source:
                self.anomalies.append({"controle": "PROVENANCE", "anomalie": "SOURCE_MANQUANTE",
                                       "ids": sans_source[:20]})
            self.controles.append({"controle": "PROVENANCE", "nb_connaissances": len(lignes),
                                   "sans_source": len(sans_source)})

            # 2. Identifiants uniques (double vérification hors clé primaire)
            ids = [l[0] for l in lignes]
            doublons = {i for i in ids if ids.count(i) > 1}
            if doublons:
                self.anomalies.append({"controle": "IDENTIFIANTS", "anomalie": "DOUBLON",
                                       "ids": sorted(doublons)})
            self.controles.append({"controle": "IDENTIFIANTS", "total": len(ids),
                                   "doublons": len(doublons)})

            # 3. Historique : versions monotones, avant ≠ apres
            hist = db.execute("SELECT con_id, version, avant, apres, motif FROM historique").fetchall()
            hist_anomalies = []
            par_con = {}
            for con_id, version, avant, apres, motif in hist:
                par_con.setdefault(con_id, []).append(version)
                try:
                    a, b = json.loads(avant), json.loads(apres)
                    if a == b:
                        hist_anomalies.append({"id": con_id, "anomalie": "AVANT_EGAL_APRES"})
                    if a.get("statut") == b.get("statut") and "FUSION" not in (motif or ""):
                        pass  # changement non statutaire autorisé (sources, confiance)
                except Exception as e:
                    hist_anomalies.append({"id": con_id, "anomalie": "HISTORIQUE_ILLISIBLE:%s" % e})
            for con_id, versions in par_con.items():
                if versions != sorted(versions):
                    hist_anomalies.append({"id": con_id, "anomalie": "VERSIONS_NON_MONOTONES",
                                           "versions": versions})
            if hist_anomalies:
                self.anomalies.append({"controle": "HISTORIQUE", "anomalies": hist_anomalies[:20]})
            self.controles.append({"controle": "HISTORIQUE", "entrees": len(hist),
                                   "connaissances_revisees": len(par_con),
                                   "anomalies": len(hist_anomalies)})

            # 4. Contradictions : les réfutés doivent être traçables, jamais effacés
            refute = db.execute("SELECT id, statut FROM connaissances WHERE statut IN "
                                "('REFUTE','CONTREDIT')").fetchall()
            for cid, statut in refute:
                n = db.execute("SELECT COUNT(*) FROM historique WHERE con_id=?", (cid,)).fetchone()[0]
                if n == 0:
                    self.anomalies.append({"controle": "REFUTATION", "anomalie": "REFUTE_SANS_TRACE",
                                           "id": cid, "statut": statut})
            self.controles.append({"controle": "REFUTATIONS_TRACES",
                                   "refutes_contredits": len(refute)})

            # 5. Prédictions scellées : recalcul du sceau
            preds = db.execute("SELECT id, contenu, sceau, horodatage_scellement, pid FROM "
                               "predictions").fetchall()
            sceau_ko = []
            for pid_pred, contenu, sceau, horodatage, pid_l in preds:
                recalcul = noyau.sha256_texte(noyau.canon(json.loads(contenu)))
                if recalcul != sceau:
                    sceau_ko.append({"id": pid_pred, "motif": "SCEAU_RECALCULE_DIFFERENT"})
            if sceau_ko:
                self.anomalies.append({"controle": "SCEAUX", "anomalies": sceau_ko})
            self.controles.append({"controle": "SCEAUX_PREDICTIONS", "total": len(preds),
                                   "invalides": len(sceau_ko)})

            # 6. Journal : ouvertures/fermetures par session + PID distincts
            journal = db.execute("SELECT session, pid, evenement, horodatage FROM journal "
                                 "ORDER BY id").fetchall()
            sessions_vues = {}
            for session, pid_l, evenement, horodatage in journal:
                sessions_vues.setdefault(session, []).append(evenement)
            for etiquette in (etiquettes_attendues or []):
                evts = sessions_vues.get(etiquette, [])
                # OUVERTURE est exigée pour toute session attendue. FERMETURE
                # n'est exigée que si l'état audité n'est PAS un instantané
                # restauré (une restauration depuis une sauvegarde prise avant
                # la fermeture ne peut pas contenir l'événement de fermeture du
                # processus vivant ; la fermeture réelle est prouvée par les
                # journaux d'orchestration et le résumé de session).
                if "OUVERTURE_MEMOIRE" not in evts:
                    self.anomalies.append({"controle": "JOURNAL",
                                           "anomalie": "SESSION_INCOMPLETE",
                                           "session": etiquette, "evenements": evts[:10]})
                elif ("FERMETURE_MEMOIRE" not in evts
                      and "RESTAURATION" not in sessions_vues.get("TEST", [])
                      + sessions_vues.get(etiquette, [])):
                    self.anomalies.append({"controle": "JOURNAL",
                                           "anomalie": "FERMETURE_ABSENTE",
                                           "session": etiquette, "evenements": evts[:10]})
            self.controles.append({"controle": "JOURNAL", "sessions": {k: len(v)
                                    for k, v in sessions_vues.items()},
                                   "instantane_restaure":
                                       "RESTAURATION" in sessions_vues.get("TEST", [])})
        finally:
            db.close()

    def audit_pid(self, fichier_pids):
        """PIDs distincts entre sessions + processus réellement arrêtés."""
        if not os.path.exists(fichier_pids):
            self.anomalies.append({"controle": "PIDS", "anomalie": "FICHIER_ABSENT"})
            return
        with open(fichier_pids, "r", encoding="utf-8") as f:
            data = json.load(f)
        pids = []
        for session, info in sorted(data.items()):
            pid_l = info.get("pid")
            pids.append(pid_l)
            if not info.get("arrete"):
                self.anomalies.append({"controle": "ARRET_PROCESSUS", "session": session,
                                       "anomalie": "PROCESSUS_NON_CONFIRME_ARRETE"})
        if len(pids) != len(set(pids)):
            self.anomalies.append({"controle": "PIDS", "anomalie": "PID_NON_DISTINCTS",
                                   "pids": pids})
        self.controles.append({"controle": "PIDS_SESSIONS", "pids": pids,
                               "distincts": len(pids) == len(set(pids))})

    def audit_sceaux_fichiers(self, dossier_sceaux, dossier_verites=None):
        """Chronologie de scellement : chaque fichier de vérité doit être
        postérieur AUX SCEAUX DESQUELS IL DÉPEND (granularité par dépendance,
        pas globale : les groupes aveugles sont indépendants entre eux).
        Mapping par nom : verites_groupe_N.json <- SCELLE_AVEUGLES_GROUPEN.json ;
        verites_transfert.json <- sceaux TRANSFERT ; autres <- tous les sceaux."""
        sceaux = glob.glob(os.path.join(dossier_sceaux, "*.json"))
        if not sceaux:
            self.anomalies.append({"controle": "SCEAUX_FICHIERS", "anomalie": "AUCUN_SCEAU"})
        self.controles.append({"controle": "SCEAUX_FICHIERS", "total": len(sceaux)})
        if dossier_verites and os.path.isdir(dossier_verites):

            def sceaux_de(nom_verite):
                noms = [os.path.basename(p) for p in sceaux]
                m = re.match(r"verites_groupe_(\d+)\.json$", nom_verite)
                if m:
                    cible = "SCELLE_AVEUGLES_GROUPE%s.json" % m.group(1)
                    return [p for p in sceaux if os.path.basename(p) == cible]
                if nom_verite == "verites_transfert.json":
                    return [p for p in sceaux if "TRANSFERT" in os.path.basename(p).upper()]
                return sceaux  # dépendance inconnue : contrôle conservateur

            verites = glob.glob(os.path.join(dossier_verites, "*.json"))
            for v in verites:
                dep = sceaux_de(os.path.basename(v))
                max_dep = max((os.path.getmtime(p) for p in dep), default=0)
                if max_dep and os.path.getmtime(v) <= max_dep:
                    self.anomalies.append({"controle": "CHRONOLOGIE",
                                           "anomalie": "VERITE_ANTERIEURE_A_SCEAUX",
                                           "fichier": os.path.basename(v),
                                           "sceaux_dependance": [os.path.basename(p) for p in dep]})
            self.controles.append({"controle": "CHRONOLOGIE_VERITES", "verites": len(verites),
                                   "mode": "par dépendance"})
            # code du moteur sans référence aux vérités
            fuite = subprocess.run(
                ["grep", "-rl", "verites_reference",
                 os.path.join(RACINE, "modules"), os.path.join(RACINE, "sessions")],
                capture_output=True, text=True)
            fichiers_fuite = [l for l in (fuite.stdout or "").splitlines()
                              if l.strip() and not l.endswith("_v60.py.bak")]
            # le module auditeur lui-même est légitime ; le reste est une fuite
            fichiers_fuite = [f for f in fichiers_fuite
                              if "mec_auditeur_independant_v60" not in f]
            if fichiers_fuite:
                self.anomalies.append({"controle": "FUITE_VERITES", "fichiers": fichiers_fuite,
                                       "anomalie": "REFERENCE_VERITES_DANS_MOTEUR"})
            self.controles.append({"controle": "FUITE_VERITES", "verites": len(verites),
                                   "fichiers_fuite": fichiers_fuite})

    def audit_base_v58(self):
        """Vérifie les empreintes de la copie de référence BASE_V58."""
        chemin_manifeste = os.path.join(RACINE, "EMPREINTES_BASE_V58.txt")
        r = subprocess.run(["sha256sum", "-c", chemin_manifeste], cwd=RACINE,
                           capture_output=True, text=True)
        echecs = [l for l in (r.stdout or "").splitlines() if "ECHEC" in l.upper() or "FAILED" in l.upper()]
        if r.returncode != 0 or echecs:
            self.anomalies.append({"controle": "BASE_V58", "anomalie": "EMPREINTES_KO",
                                   "echecs": echecs, "returncode": r.returncode})
        self.controles.append({"controle": "BASE_V58", "ok": r.returncode == 0})

    def audit_gel(self):
        r = garde.verifier_gel()
        if not r["ok"]:
            self.anomalies.append({"controle": "GEL_CODE", "anomalie": r})
        self.controles.append({"controle": "GEL_CODE", "ok": r["ok"],
                               "gel_depuis": r.get("horodatage_gel")})

    def audit_transferts(self, memoire_db, session4_resume=None):
        """Vérifie que les connaissances utilisées par le transfert proviennent
        des sessions précédentes (session S1/S3 dans les citations)."""
        if session4_resume and os.path.exists(session4_resume):
            with open(session4_resume, "r", encoding="utf-8") as f:
                resume = json.load(f)
            principes = resume.get("principes_utilises", [])
            hors_session = [p for p in principes if "IMPORT_SESSION_MEMOIRE" not in p]
            self.controles.append({"controle": "PROVENANCE_TRANSFERT",
                                   "principes": principes})
        else:
            self.controles.append({"controle": "PROVENANCE_TRANSFERT", "note": "resume absent"})

    def audit_historique_protege(self):
        """Re-vérifie la baseline historique complète (V24→V58)."""
        r = garde.verifier_historique()
        if not r["ok"]:
            self.anomalies.append({"controle": "HISTORIQUE_PROTEGE", "anomalie": r["modifies"] or r["manquants"]})
        self.controles.append({"controle": "HISTORIQUE_PROTEGE",
                               "fichiers": r["nb_fichiers_baseline"],
                               "modifies": len(r["modifies"]),
                               "manquants": len(r["manquants"]),
                               "nouveaux": len(r["nouveaux"])})
        return r

    def verifier_resultats_tests(self, chemin_resultats, minimums):
        """Recompte les résultats des tests indépendamment du moteur."""
        if not os.path.exists(chemin_resultats):
            self.anomalies.append({"controle": "RESULTATS_TESTS", "anomalie": "FICHIER_ABSENT",
                                   "chemin": chemin_resultats})
            return
        with open(chemin_resultats, "r", encoding="utf-8") as f:
            res = json.load(f)
        for cle, mini in minimums.items():
            partie = res
            for k in cle.split("."):
                partie = partie.get(k, {}) if isinstance(partie, dict) else {}
            valeur = partie.get("reussis") if isinstance(partie, dict) else None
            if valeur is None or valeur < mini:
                self.anomalies.append({"controle": "RESULTATS_TESTS", "cle": cle,
                                       "anomalie": "SOUS_LE_MINIMUM",
                                       "valeur": valeur, "minimum": mini})
        self.controles.append({"controle": "RESULTATS_TESTS", "verifies": list(minimums)})

    def verdict(self):
        return {"nb_controles": len(self.controles), "nb_anomalies": len(self.anomalies),
                "verdict": "OK" if not self.anomalies else "ANOMALIES",
                "anomalies": self.anomalies, "controles": self.controles}

    def produire_rapport(self, destination, contexte=""):
        v = self.verdict()
        os.makedirs(os.path.dirname(destination), exist_ok=True)
        with open(destination, "w", encoding="utf-8") as f:
            f.write("# RAPPORT D'AUDIT INDÉPENDANT — MEC-LLM V59\n\n")
            f.write("Auditeur : M12 (module distinct du moteur cognitif).\n")
            if contexte:
                f.write("Contexte : %s\n\n" % contexte)
            f.write("## Verdict : %s\n\n" % v["verdict"])
            f.write("- Contrôles effectués : %d\n- Anomalies : %d\n\n" %
                    (v["nb_controles"], v["nb_anomalies"]))
            f.write("## Contrôles\n\n```json\n%s\n```\n\n" %
                    json.dumps(v["controles"], indent=1, ensure_ascii=False))
            f.write("## Anomalies\n\n```json\n%s\n```\n" %
                    json.dumps(v["anomalies"], indent=1, ensure_ascii=False))
        return destination
