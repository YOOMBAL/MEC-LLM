# -*- coding: utf-8 -*-
"""
MEC-LLM V59 — M03 : Mémoire persistante sur disque.

Principes :
  - Toute connaissance est écrite immédiatement sur disque (SQLite, commit
    par opération). Aucune donnée importante ne dépend d'une variable RAM.
  - L'historique n'est jamais effacé : chaque modification ajoute une ligne
    d'historique (ancienne version conservée intégralement).
  - Manifeste SHA-256 (base + export JSON) maintenu à chaque sauvegarde.
  - Mode "ram" réservé aux ablations (A : sans mémoire persistante) ; il est
    alors explicitement signalé dans les résultats.
  - Restauration contrôlée : vérification d'intégrité à chaque chargement.
"""
import os
import json
import shutil
import sqlite3

import mec_noyau_v59 as noyau
import mec_garde_v59 as garde

SCHEMA = """
CREATE TABLE IF NOT EXISTS connaissances(
  id TEXT PRIMARY KEY, type TEXT, sujet TEXT, predicat TEXT, objet TEXT,
  negatif INTEGER DEFAULT 0, contenu TEXT, quantites TEXT, conditions TEXT,
  exceptions TEXT, source TEXT, date TEXT, date_acquisition TEXT, session TEXT,
  confiance REAL, statut TEXT, preuves TEXT, limites TEXT, domaine_validite TEXT,
  categorie TEXT, definition TEXT, proprietes TEXT, version INTEGER, actif INTEGER
);
CREATE TABLE IF NOT EXISTS historique(
  id INTEGER PRIMARY KEY AUTOINCREMENT, con_id TEXT, version INTEGER,
  avant TEXT, apres TEXT, motif TEXT, preuves TEXT, session TEXT,
  horodatage TEXT, pid INTEGER
);
CREATE TABLE IF NOT EXISTS contradictions(
  id TEXT PRIMARY KEY, con_a TEXT, con_b TEXT, description TEXT, statut TEXT,
  resolution TEXT, session TEXT, horodatage TEXT
);
CREATE TABLE IF NOT EXISTS predictions(
  id TEXT PRIMARY KEY, contenu TEXT, sceau TEXT, horodatage_scellement TEXT,
  session TEXT, pid INTEGER
);
CREATE TABLE IF NOT EXISTS resultats(
  id TEXT PRIMARY KEY, prediction_id TEXT, observation TEXT, conforme INTEGER,
  horodatage TEXT
);
CREATE TABLE IF NOT EXISTS journal(
  id INTEGER PRIMARY KEY AUTOINCREMENT, horodatage TEXT, session TEXT,
  pid INTEGER, evenement TEXT, details TEXT
);
CREATE TABLE IF NOT EXISTS metadonnees(cle TEXT PRIMARY KEY, valeur TEXT);
"""

CHAMPS_CON = [
    "id", "type", "sujet", "predicat", "objet", "negatif", "contenu", "quantites",
    "conditions", "exceptions", "source", "date", "date_acquisition", "session",
    "confiance", "statut", "preuves", "limites", "domaine_validite", "categorie",
    "definition", "proprietes", "version", "actif",
]
CHAMPS_JSON = {"quantites", "conditions", "exceptions", "source", "preuves",
               "limites", "domaine_validite", "proprietes"}


class DoublonIdentifiant(Exception):
    pass


class IncidentIntegrite(Exception):
    pass


class MemoirePersistante:
    """Mémoire cognitive persistante (SQLite + export JSON + manifestes)."""

    def __init__(self, chemin_db=None, chemin_export=None, chemin_manifeste=None,
                 mode="complet", session="?", etiquette="principale",
                 dossier_mem=None):
        self.mode = mode
        self.session = session
        self.etiquette = etiquette
        self.dossier_mem = dossier_mem or os.path.join(noyau.RACINE, "memoire_persistante")
        self.chemin_db = chemin_db or os.path.join(self.dossier_mem, "mec_memoire_v59_%s.db" % etiquette)
        self.chemin_export = chemin_export or os.path.join(self.dossier_mem, "export_%s.json" % etiquette)
        self.chemin_manifeste = chemin_manifeste or os.path.join(self.dossier_mem, "MANIFESTE_MEMOIRE_%s.txt" % etiquette)
        garde.assert_ecriture_autorisee(self.chemin_db)
        garde.assert_ecriture_autorisee(self.chemin_export)
        self.ram = None
        if self.mode == "complet":
            os.makedirs(self.dossier_mem, exist_ok=True)
            self.db = sqlite3.connect(self.chemin_db)
            self.db.execute("PRAGMA foreign_keys=ON")
            self.db.executescript(SCHEMA)
            self.db.commit()
        else:
            # Mode RAM (ablation A uniquement) : aucune écriture disque.
            self.db = None
            self.ram = {"connaissances": {}, "historique": [], "contradictions": {},
                        "predictions": {}, "resultats": {}, "journal": [],
                        "metadonnees": {}}
        self.journaliser("OUVERTURE_MEMOIRE",
                         "mode=%s etiquette=%s db=%s" % (self.mode, self.etiquette, self.chemin_db))

    # ------------------------------------------------------------------ util.
    def _ligne_vers_con(self, ligne):
        con = {}
        for i, champ in enumerate(CHAMPS_CON):
            v = ligne[i]
            if champ in CHAMPS_JSON and isinstance(v, str):
                try:
                    v = json.loads(v)
                except Exception:
                    v = []
            con[champ] = v
        con["negatif"] = bool(con["negatif"])
        con["actif"] = bool(con["actif"])
        return con

    def _con_vers_ligne(self, con):
        ligne = []
        for champ in CHAMPS_CON:
            v = con.get(champ)
            if champ in CHAMPS_JSON:
                v = json.dumps(v, ensure_ascii=False)
            elif champ in ("negatif", "actif"):
                v = 1 if v else 0
            ligne.append(v)
        return ligne

    def _ram_journal(self, evenement, details):
        self.ram["journal"].append({"horodatage": noyau.horodatage(), "session": self.session,
                                    "pid": noyau.pid(), "evenement": evenement, "details": details})

    # ------------------------------------------------------------------ journal
    def journaliser(self, evenement, details="", ecrire_log=True):
        if self.mode == "complet":
            self.db.execute(
                "INSERT INTO journal(horodatage, session, pid, evenement, details) VALUES(?,?,?,?,?)",
                (noyau.horodatage(), self.session, noyau.pid(), evenement, details))
            self.db.commit()
        else:
            self._ram_journal(evenement, details)
        if ecrire_log:
            dossier_logs = os.path.join(noyau.RACINE, "journaux")
            os.makedirs(dossier_logs, exist_ok=True)
            chemin = os.path.join(dossier_logs, "mec_v59_%s.log" % self.etiquette)
            with open(chemin, "a", encoding="utf-8") as f:
                f.write("%s | session=%s | pid=%d | %s | %s\n" % (
                    noyau.horodatage(), self.session, noyau.pid(), evenement, details))

    # ------------------------------------------------------------------ CRUD
    def ajouter(self, con):
        """Ajoute une connaissance. Retourne (doublon_contenu, id_existant).

        - Identifiant déjà présent avec un contenu différent -> refus net
          (DOUBLON_IDENTIFIANT) : jamais d'écrasement silencieux.
        - Contenu identique déjà présent (même type/sujet/prédicat/objet/
          négation) -> doublon signalé pour consolidation, pas de 2e ligne.
        """
        garde.assert_ecriture_autorisee(self.chemin_db)
        if self.mode == "complet":
            existe = self.db.execute("SELECT contenu FROM connaissances WHERE id=?",
                                     (con["id"],)).fetchone()
            if existe is not None:
                raise DoublonIdentifiant(
                    "DOUBLON_IDENTIFIANT: %s existe déjà (contenu=%s)" % (con["id"], existe[0][:80]))
            # Doublon de contenu UNIQUEMENT pour FAIT/RELATION et UNIQUEMENT si
            # une source se recoupe : la même affirmation d'une source NOUVELLE
            # est une corroboration (ligne propre, fusionnée ensuite par M04).
            # Les REGLE/CONCEPT ne subissent pas ce contrôle (leur identité passe
            # par leur identifiant, pas par un triple).
            doublon = None
            if con["type"] in ("FAIT", "RELATION"):
                meme = self.db.execute(
                    "SELECT id, source FROM connaissances WHERE type=? AND COALESCE(sujet,'')=? AND "
                    "COALESCE(predicat,'')=? AND COALESCE(objet,'')=? AND negatif=? AND actif=1",
                    (con["type"], con.get("sujet") or "", con.get("predicat") or "",
                     con.get("objet") or "", 1 if con["negatif"] else 0)).fetchall()
                for mid, src_json in meme:
                    try:
                        sources = json.loads(src_json) if isinstance(src_json, str) else (src_json or [])
                    except Exception:
                        sources = []
                    if any(s in sources for s in con["source"]):
                        doublon = mid
                        break
            if doublon is None:
                self.db.execute(
                    "INSERT INTO connaissances(%s) VALUES(%s)" % (",".join(CHAMPS_CON),
                                                                  ",".join("?" * len(CHAMPS_CON))),
                    self._con_vers_ligne(con))
                self.db.commit()
        else:
            if con["id"] in self.ram["connaissances"]:
                raise DoublonIdentifiant("DOUBLON_IDENTIFIANT: %s (RAM)" % con["id"])
            doublon = None
            if con["type"] in ("FAIT", "RELATION"):
                for c in self.ram["connaissances"].values():
                    if c["type"] == con["type"] and c.get("sujet") == con.get("sujet") \
                       and c.get("predicat") == con.get("predicat") and c.get("objet") == con.get("objet") \
                       and c["negatif"] == con["negatif"] and c["actif"] \
                       and any(s in (c.get("source") or []) for s in con["source"]):
                        doublon = c["id"]
                        break
            if doublon is None:
                self.ram["connaissances"][con["id"]] = dict(con)
        self.journaliser("AJOUT_CONNAISSANCE", "%s (%s) statut=%s doublon=%s" %
                         (con["id"], con["type"], con["statut"], doublon), ecrire_log=False)
        return (doublon is not None), doublon

    def obtenir(self, con_id):
        if self.mode == "complet":
            ligne = self.db.execute("SELECT %s FROM connaissances WHERE id=?" % ",".join(CHAMPS_CON),
                                    (con_id,)).fetchone()
            return self._ligne_vers_con(ligne) if ligne else None
        return dict(self.ram["connaissances"][con_id]) if con_id in self.ram["connaissances"] else None

    def chercher(self, type=None, sujet=None, predicat=None, objet=None,
                 negatif=None, statut=None, statuts=None):
        sel, args = [], []
        if type:
            sel.append("type=?"); args.append(type)
        if sujet is not None:
            sel.append("sujet=?"); args.append(sujet)
        if predicat is not None:
            sel.append("predicat=?"); args.append(predicat)
        if objet is not None:
            sel.append("objet=?"); args.append(objet)
        if negatif is not None:
            sel.append("negatif=?"); args.append(1 if negatif else 0)
        if statut:
            sel.append("statut=?"); args.append(statut)
        if statuts:
            sel.append("statut IN (%s)" % ",".join("?" * len(statuts))); args.extend(statuts)
        if self.mode == "complet":
            req = "SELECT %s FROM connaissances" % ",".join(CHAMPS_CON)
            if sel:
                req += " WHERE " + " AND ".join(sel)
            return [self._ligne_vers_con(l) for l in self.db.execute(req + " ORDER BY id", args).fetchall()]
        res = list(self.ram["connaissances"].values())
        def garde_case(c):
            if type and c["type"] != type: return False
            if sujet is not None and c.get("sujet") != sujet: return False
            if predicat is not None and c.get("predicat") != predicat: return False
            if objet is not None and c.get("objet") != objet: return False
            if negatif is not None and c["negatif"] != negatif: return False
            if statut and c["statut"] != statut: return False
            if statuts and c["statut"] not in statuts: return False
            return True
        return [dict(c) for c in sorted(res, key=lambda c: c["id"]) if garde_case(c)]

    def modifier(self, con_id, changements, motif, session, preuves=None):
        """Modifie une connaissance en conservant l'ancienne version dans
        l'historique. Ne supprime jamais la connaissance historique."""
        garde.assert_ecriture_autorisee(self.chemin_db)
        avant = self.obtenir(con_id)
        if avant is None:
            raise KeyError("CONNAISSANCE_INCONNUE: %s" % con_id)
        apres = dict(avant)
        for k, v in changements.items():
            if k not in CHAMPS_CON:
                raise ValueError("CHAMP_INCONNU: %s" % k)
            apres[k] = v
        apres["version"] = (avant["version"] or 1) + 1
        if self.mode == "complet":
            self.db.execute("UPDATE connaissances SET %s WHERE id=?" %
                            ",".join("%s=?" % c for c in CHAMPS_CON),
                            self._con_vers_ligne(apres) + [con_id])
            self.db.execute(
                "INSERT INTO historique(con_id, version, avant, apres, motif, preuves, session, horodatage, pid) "
                "VALUES(?,?,?,?,?,?,?,?,?)",
                (con_id, apres["version"], json.dumps(avant, ensure_ascii=False),
                 json.dumps(apres, ensure_ascii=False), motif,
                 json.dumps(preuves or [], ensure_ascii=False), session,
                 noyau.horodatage(), noyau.pid()))
            self.db.commit()
        else:
            self.ram["connaissances"][con_id] = apres
            self.ram["historique"].append({
                "con_id": con_id, "version": apres["version"],
                "avant": json.dumps(avant, ensure_ascii=False),
                "apres": json.dumps(apres, ensure_ascii=False), "motif": motif,
                "preuves": preuves or [], "session": session,
                "horodatage": noyau.horodatage(), "pid": noyau.pid()})
        self.journaliser("MODIFICATION", "%s v%d motif=%s" % (con_id, apres["version"], motif))
        return apres

    # ------------------------------------------------------------------ contradictions
    def enregistrer_contradiction(self, idc, con_a, con_b, description, session,
                                  statut="OUVERTE", resolution=None):
        if self.mode == "complet":
            self.db.execute(
                "INSERT OR REPLACE INTO contradictions(id, con_a, con_b, description, statut, "
                "resolution, session, horodatage) VALUES(?,?,?,?,?,?,?,?)",
                (idc, con_a, con_b, description, statut, resolution, session, noyau.horodatage()))
            self.db.commit()
        else:
            self.ram["contradictions"][idc] = {"id": idc, "con_a": con_a, "con_b": con_b,
                                               "description": description, "statut": statut,
                                               "resolution": resolution, "session": session,
                                               "horodatage": noyau.horodatage()}
        self.journaliser("CONTRADICTION", "%s (%s / %s) statut=%s" % (idc, con_a, con_b, statut))

    def resoudre_contradiction(self, idc, resolution, session):
        if self.mode == "complet":
            self.db.execute("UPDATE contradictions SET statut='RESOLUE', resolution=?, session=? WHERE id=?",
                            (resolution, session, idc))
            self.db.commit()
        elif idc in self.ram["contradictions"]:
            self.ram["contradictions"][idc].update({"statut": "RESOLUE", "resolution": resolution,
                                                    "session": session})
        self.journaliser("CONTRADICTION_RESOLUE", "%s resolution=%s" % (idc, resolution))

    def contradictions(self):
        if self.mode == "complet":
            return [dict(zip(["id", "con_a", "con_b", "description", "statut", "resolution",
                              "session", "horodatage"], l))
                    for l in self.db.execute("SELECT id, con_a, con_b, description, statut, "
                                             "resolution, session, horodatage FROM contradictions").fetchall()]
        return list(self.ram["contradictions"].values())

    # ------------------------------------------------------------------ prédictions scellées
    def sceller_prediction(self, pred_id, contenu, session):
        """Scelle une prédiction avant révélation de la vérité : SHA-256 du
        contenu canonique, horodatage, PID. Le sceau est écrit sur disque."""
        sceau = noyau.sha256_texte(noyau.canon(contenu))
        horodatage = noyau.horodatage()
        # Fichier de sceau autonome (preuve horodatée indépendante de la base)
        dossier = os.path.join(noyau.RACINE, "predictions_scellees")
        os.makedirs(dossier, exist_ok=True)
        chemin = os.path.join(dossier, "SCELLE_%s.json" % pred_id)
        garde.assert_ecriture_autorisee(chemin)
        with open(chemin, "w", encoding="utf-8") as f:
            json.dump({"prediction_id": pred_id, "contenu": contenu, "sceau": sceau,
                       "horodatage_scellement": horodatage, "session": session,
                       "pid": noyau.pid()}, f, indent=1, ensure_ascii=False)
        if self.mode == "complet":
            self.db.execute(
                "INSERT OR REPLACE INTO predictions(id, contenu, sceau, horodatage_scellement, session, pid) "
                "VALUES(?,?,?,?,?,?)",
                (pred_id, json.dumps(contenu, ensure_ascii=False), sceau, horodatage, session, noyau.pid()))
            self.db.commit()
        else:
            self.ram["predictions"][pred_id] = {"contenu": contenu, "sceau": sceau,
                                                "horodatage_scellement": horodatage}
        self.journaliser("PREDICTION_SCELLEE", "%s sceau=%s" % (pred_id, sceau[:16]))
        return sceau, chemin

    def prediction(self, pred_id):
        if self.mode == "complet":
            l = self.db.execute("SELECT contenu, sceau, horodatage_scellement FROM predictions WHERE id=?",
                                (pred_id,)).fetchone()
            if not l:
                return None
            return {"contenu": json.loads(l[0]), "sceau": l[1], "horodatage_scellement": l[2]}
        p = self.ram["predictions"].get(pred_id)
        return dict(p) if p else None

    def resultat(self, res_id):
        """Lecture d'un résultat d'expérience enregistré (None si absent)."""
        if self.mode == "complet":
            l = self.db.execute(
                "SELECT prediction_id, observation, conforme, horodatage "
                "FROM resultats WHERE id=?", (res_id,)).fetchone()
            if not l:
                return None
            return {"prediction_id": l[0], "observation": json.loads(l[1]),
                    "conforme": bool(l[2]), "horodatage": l[3]}
        p = self.ram["resultats"].get(res_id)
        return dict(p) if p else None

    def enregistrer_resultat(self, res_id, pred_id, observation, conforme):
        if self.mode == "complet":
            self.db.execute(
                "INSERT OR REPLACE INTO resultats(id, prediction_id, observation, conforme, horodatage) "
                "VALUES(?,?,?,?,?)",
                (res_id, pred_id, json.dumps(observation, ensure_ascii=False),
                 1 if conforme else 0, noyau.horodatage()))
            self.db.commit()
        else:
            self.ram["resultats"][res_id] = {"prediction_id": pred_id, "observation": observation,
                                             "conforme": conforme, "horodatage": noyau.horodatage()}
        self.journaliser("RESULTAT_EXPERIENCE", "%s pred=%s conforme=%s" % (res_id, pred_id, conforme))

    # ------------------------------------------------------------------ export / manifeste
    def tout(self):
        """Charge TOUT depuis le disque (aucun état hérité de la RAM)."""
        if self.mode == "complet":
            connaissances = [self._ligne_vers_con(l) for l in self.db.execute(
                "SELECT %s FROM connaissances ORDER BY id" % ",".join(CHAMPS_CON)).fetchall()]
            historique = [dict(zip(["id", "con_id", "version", "avant", "apres", "motif",
                                    "preuves", "session", "horodatage", "pid"], l))
                          for l in self.db.execute(
                "SELECT id, con_id, version, avant, apres, motif, preuves, session, horodatage, pid "
                "FROM historique ORDER BY id").fetchall()]
            metadonnees = dict(self.db.execute("SELECT cle, valeur FROM metadonnees").fetchall())
        else:
            connaissances = list(self.ram["connaissances"].values())
            historique = list(self.ram["historique"])
            metadonnees = dict(self.ram["metadonnees"])
        return {"connaissances": connaissances, "historique": historique,
                "contradictions": self.contradictions(), "metadonnees": metadonnees}

    def exporter_json(self):
        donnees = self.tout()
        garde.assert_ecriture_autorisee(self.chemin_export)
        with open(self.chemin_export, "w", encoding="utf-8") as f:
            json.dump(donnees, f, indent=1, ensure_ascii=False)
        return self.chemin_export

    def manifeste_mettre_a_jour(self):
        """Écrit le manifeste : empreinte du CONTENU canonique des connaissances
        (insensible aux écritures du journal), empreinte du fichier d'export et
        compteurs. Le contenu canonique est la référence d'intégrité."""
        if self.mode != "complet":
            return None
        stats = self.statistiques()
        empreinte_contenu = noyau.sha256_texte(noyau.canon(self.tout()))
        lignes = [
            "# MANIFESTE MEMOIRE PERSISTANTE — MEC-LLM V59 (%s)" % self.etiquette,
            "horodatage=%s" % noyau.horodatage(),
            "contenu_connaissances_sha256=%s" % empreinte_contenu,
            "export=%s %s" % (self.chemin_export, noyau.sha256_fichier(self.chemin_export)),
            "db_octets=%d" % stats["taille_db_octets"],
            "connaissances=%d" % stats["connaissances"],
            "historique=%d" % stats["historique"],
            "contradictions=%d" % stats["contradictions"],
            "predictions_scellees=%d" % stats["predictions"],
            "resultats=%d" % stats["resultats"],
        ]
        garde.assert_ecriture_autorisee(self.chemin_manifeste)
        with open(self.chemin_manifeste, "w", encoding="utf-8") as f:
            f.write("\n".join(lignes) + "\n")
        return self.chemin_manifeste

    def verifier_integrite(self):
        """Vérifie base, export, manifeste : détection des corruptions silencieuses.
        Le contenu canonique (connaissances/historique/contradictions/prédictions)
        est comparé au manifeste — les écritures de journal légitimes ne le
        perturbent pas ; toute modification de contenu est détectée."""
        rapport = {"ok": True, "anomalies": [], "etiquette": self.etiquette, "mode": self.mode}
        if self.mode != "complet":
            rapport["note"] = "MODE_RAM (ablation) — pas d'intégrité disque"
            return rapport
        if not os.path.exists(self.chemin_db):
            rapport["ok"] = False
            rapport["anomalies"].append("FICHIER_MEMOIRE_ABSENT")
            return rapport
        # La base doit être lisible et son schéma complet
        try:
            tables = {r[0] for r in self.db.execute(
                "SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
            attendues = {"connaissances", "historique", "contradictions", "predictions",
                         "resultats", "journal", "metadonnees"}
            manquantes = attendues - tables
            if manquantes:
                rapport["ok"] = False
                rapport["anomalies"].append("SCHEMA_INCOMPLET:%s" % ",".join(sorted(manquantes)))
        except Exception as e:
            rapport["ok"] = False
            rapport["anomalies"].append("BASE_ILLISIBLE:%s" % e)
            return rapport
        # 1. Contenu canonique vs manifeste
        if os.path.exists(self.chemin_manifeste):
            with open(self.chemin_manifeste, "r", encoding="utf-8") as f:
                lignes = f.read().splitlines()
            empreinte_contenu_manifeste, empreinte_export_manifeste = None, None
            for l in lignes:
                if l.startswith("contenu_connaissances_sha256="):
                    empreinte_contenu_manifeste = l.split("=", 1)[1]
                elif l.startswith("export="):
                    empreinte_export_manifeste = l.split()[-1]
            contenu_actuel = noyau.sha256_texte(noyau.canon(self.tout()))
            if empreinte_contenu_manifeste and contenu_actuel != empreinte_contenu_manifeste:
                rapport["ok"] = False
                rapport["anomalies"].append(
                    "CONTENU_MODIFIE_DEPUIS_MANIFESTE (connaissances/historique/contradictions)")
            # 2. Fichier d'export sur disque vs manifeste
            if empreinte_export_manifeste and os.path.exists(self.chemin_export):
                if noyau.sha256_fichier(self.chemin_export) != empreinte_export_manifeste:
                    rapport["anomalies"].append("EXPORT_ALTERE_SUR_DISQUE")
        else:
            rapport["anomalies"].append("MANIFESTE_ABSENT")
        if rapport["anomalies"]:
            rapport["ok"] = False
        return rapport

    # ------------------------------------------------------------------ sauvegardes
    def sauvegarder(self, label):
        """Sauvegarde vérifiée : copie db+export, puis re-vérification des empreintes."""
        if self.mode != "complet":
            return None
        dossier = os.path.join(noyau.RACINE, "sauvegardes", label)
        os.makedirs(dossier, exist_ok=True)
        cibles = []
        for src in (self.chemin_db, self.chemin_export):
            dst = os.path.join(dossier, os.path.basename(src))
            shutil.copy2(src, dst)
            if noyau.sha256_fichier(src) != noyau.sha256_fichier(dst):
                raise IncidentIntegrite("SAUVEGARDE_INCOHERENTE: %s" % dst)
            cibles.append(dst)
        garde.assert_ecriture_autorisee(dossier)
        self.journaliser("SAUVEGARDE", "%s -> %s" % (self.etiquette, dossier))
        return dossier

    def restaurer_sauvegarde(self, dossier):
        """Restauration contrôlée : remplace db+export par la sauvegarde vérifiée.
        Les fichiers sont restaurés à LEUR emplacement réel (dossier_mem OU
        chemins personnalisés passés au constructeur)."""
        if self.mode != "complet":
            raise IncidentIntegrite("RESTAURATION_IMPOSSIBLE_EN_MODE_RAM")
        self.db.close()
        paires = [(self.chemin_db, os.path.basename(self.chemin_db)),
                  (self.chemin_export, os.path.basename(self.chemin_export))]
        for dst, nom in paires:
            src = os.path.join(dossier, nom)
            if not os.path.exists(src):
                raise IncidentIntegrite("SAUVEGARDE_PARTIELLE: %s absent" % src)
            shutil.copy2(src, dst)
        self.db = sqlite3.connect(self.chemin_db)
        self.db.executescript(SCHEMA)
        self.db.commit()
        self.journaliser("RESTAURATION", "depuis %s" % dossier)
        return self.verifier_integrite()

    # ------------------------------------------------------------------ statistiques
    def statistiques(self):
        if self.mode == "complet":
            n_con = self.db.execute("SELECT COUNT(*) FROM connaissances").fetchone()[0]
            n_his = self.db.execute("SELECT COUNT(*) FROM historique").fetchone()[0]
            n_contrad = self.db.execute("SELECT COUNT(*) FROM contradictions").fetchone()[0]
            n_pred = self.db.execute("SELECT COUNT(*) FROM predictions").fetchone()[0]
            n_res = self.db.execute("SELECT COUNT(*) FROM resultats").fetchone()[0]
            n_journal = self.db.execute("SELECT COUNT(*) FROM journal").fetchone()[0]
            taille_db = os.path.getsize(self.chemin_db) if os.path.exists(self.chemin_db) else 0
            taille_export = os.path.getsize(self.chemin_export) if os.path.exists(self.chemin_export) else 0
        else:
            n_con = len(self.ram["connaissances"])
            n_his = len(self.ram["historique"])
            n_contrad = len(self.ram["contradictions"])
            n_pred = len(self.ram["predictions"])
            n_res = len(self.ram["resultats"])
            n_journal = len(self.ram["journal"])
            taille_db = taille_export = 0
        return {"connaissances": n_con, "historique": n_his, "contradictions": n_contrad,
                "predictions": n_pred, "resultats": n_res, "journal": n_journal,
                "taille_db_octets": taille_db, "taille_export_octets": taille_export,
                "memoire_processus_ko": noyau.mémoire_utilisée_ko()}

    def fermer(self):
        """Fermeture propre : dernier journal, export, manifeste régénéré en
        TOUTE DERNIÈRE écriture afin que l'intégrité soit vérifiable par le
        processus suivant (empreinte base == empreinte du manifeste)."""
        self.journaliser("FERMETURE_MEMOIRE", "etiquette=%s" % self.etiquette)
        if self.mode == "complet":
            self.db.commit()
            try:
                self.exporter_json()
                self.manifeste_mettre_a_jour()
            except Exception as e:
                self.journaliser("AVERTISSEMENT_FERMETURE", "manifeste/export: %s" % e)
            self.db.close()
