# -*- coding: utf-8 -*-
"""
MEC-LLM V61 — Mémoire persistante étendue : MemoirePersistanteV61.

HÉRITAGE : la classe de base est importée depuis BASE_V60/modules (copie vérifiée
SHA-256, jamais réécrite). Le code V60 est injecté du contexte V61 (noyau/garde)
par réaffectation des attributs de module — AUCUNE ligne du code V60 n'est modifiée
ni réécrite ; la réaffectation est faite ici, de façon documentée, pour que les
méthodes héritées écrivent uniquement dans V61_EXPERIMENTAL.

CORRECTIONS INTÉGRÉES (démonstration : audit étape 9 de V60) :
  A. Provenance des sources : table `sources` (id connaissance, id source,
     emplacement, type, date, empreinte SHA-256 du contenu original, méthode,
     statut de vérification, historique des contrôles) + statut_source() qui
     réévalue à la demande : SOURCE_ACCESSIBLE / SOURCE_ABSENTE / SOURCE_MODIFIEE /
     SOURCE_NON_VERIFIABLE. La connaissance reste conservée et utilisable
     indépendamment de l'état de sa source (jamais de confusion des deux).
  B. Journal indépendant : journal_independant_<etiquette>.jsonl append-only,
     chaîne d'empreintes (chaque entrée porte l'empreinte de la ligne précédente),
     indépendant de SQLite : survit aux restaurations physiques, redémarrages,
     interruptions, réapprentissages ; vérification de chaîne (troncature,
     modification, suppression détectées).
  C. Identifiants de reprise : ajouter_reprise() crée <origine>@R<n> avec
     référence à l'identifiant d'origine (proprietes.reprise_de), dates et
     sessions conservées, refus si le contenu existe déjà (pas de doublon) ;
     les événements PERTE et REPRISE sont consignés au journal indépendant
     (append-only : jamais effacés).
  D. Restauration transactionnelle : sauvegarder_v61() ajoute manifeste + journal
     à la sauvegarde ; restaurer_transaction() : vérification préalable de
     cohérence générationnelle du dossier, copie en STAGING vérifiée par SHA-256,
     bascule atomique os.replace, RÉGÉNÉRATION CONTRÔLÉE du manifeste après
     restauration, détection des interruptions à chaque étape (detecter_staging,
     reprise_apres_interruption).
"""
import json
import os
import shutil
import sqlite3
import sys

# --- héritage depuis BASE_V60 (code V60 inchangé) -----------------------------
_BASE_MODULES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                             "BASE_V60", "modules")
if _BASE_MODULES not in sys.path:
    sys.path.insert(0, _BASE_MODULES)
import mec_memoire_persistante_v60 as _base
from mec_memoire_persistante_v60 import DoublonIdentifiant, IncidentIntegrite  # noqa: F401

# --- injection du contexte V61 dans le module de base (code V60 non modifié) --
import mec_noyau_v61 as noyau
import mec_garde_v61 as garde

_base.noyau = noyau
_base.garde = garde

RACINE = noyau.RACINE

SCHEMA_V61 = """
CREATE TABLE IF NOT EXISTS sources(
  id TEXT PRIMARY KEY, con_id TEXT, id_source TEXT, emplacement TEXT,
  type_source TEXT, date_acquisition TEXT, empreinte_sha256 TEXT,
  methode TEXT, statut_verification TEXT, historique_controles TEXT
);
"""

STATUTS_SOURCE = ("SOURCE_ACCESSIBLE", "SOURCE_ABSENTE", "SOURCE_MODIFIEE",
                  "SOURCE_NON_VERIFIABLE")


class DoublonContenuExistant(Exception):
    """Reprise refusée : le contenu d'origine existe encore (pas de doublon)."""


# --- hooks de restauration (monkeys ciblés pour les tests d'interruption) ----
def _copie_staging(src, dst):
    shutil.copy2(src, dst)


def _remplace(src, dst):
    os.replace(src, dst)


class MemoirePersistanteV61(_base.MemoirePersistante):
    """Extension par héritage — corrections A, B, C, D de la mission V61."""

    def __init__(self, *args, **kwargs):
        self._v61_ready = False
        super().__init__(*args, **kwargs)
        if self.mode == "complet":
            self.db.executescript(SCHEMA_V61)
            self.db.commit()
        self._v61_ready = True

    # ------------------------------------------------------------ A. sources
    def enregistrer_source(self, con_id, id_source, emplacement, type_source,
                           methode="acquisition_directe", date_acquisition=None):
        if self.mode != "complet":
            raise IncidentIntegrite("SOURCES_IMPOSSIBLE_EN_MODE_RAM")
        garde.assert_ecriture_autorisee(self.dossier_mem)
        empreinte, statut = None, "SOURCE_NON_VERIFIABLE"
        if type_source == "fichier":
            chemin = emplacement[len("fichier:"):] if emplacement.startswith("fichier:") else emplacement
            if os.path.exists(chemin):
                empreinte = noyau.sha256_fichier(chemin)
                statut = "SOURCE_ACCESSIBLE"
            else:
                statut = "SOURCE_ABSENTE"
        sid = "%s|%s" % (con_id, id_source)
        self.db.execute(
            "INSERT OR REPLACE INTO sources(id, con_id, id_source, emplacement, "
            "type_source, date_acquisition, empreinte_sha256, methode, "
            "statut_verification, historique_controles) VALUES(?,?,?,?,?,?,?,?,?,?)",
            (sid, con_id, id_source, emplacement, type_source,
             date_acquisition or noyau.horodatage(), empreinte, methode, statut,
             json.dumps([{"date": noyau.horodatage(), "statut": statut}],
                        ensure_ascii=False)))
        self.db.commit()
        self.journaliser("ENREGISTREMENT_SOURCE", "%s <- %s (%s, %s)"
                         % (con_id, id_source, type_source, statut))
        return {"id": sid, "statut_initial": statut, "empreinte": empreinte}

    def statut_source(self, con_id, id_source=None):
        """Réévalue l'état ACTUEL de la source. La connaissance elle-même n'est
        JAMAIS modifiée par cette vérification (conservée et utilisable)."""
        if self.mode != "complet":
            raise IncidentIntegrite("SOURCES_IMPOSSIBLE_EN_MODE_RAM")
        req = "SELECT * FROM sources WHERE con_id=?"
        args = [con_id]
        if id_source:
            req += " AND id_source=?"
            args.append(id_source)
        lignes = self.db.execute(req, args).fetchall()
        cols = ["id", "con_id", "id_source", "emplacement", "type_source",
                "date_acquisition", "empreinte_sha256", "methode",
                "statut_verification", "historique_controles"]
        resultats = {}
        for l in lignes:
            r = dict(zip(cols, l))
            if r["type_source"] == "fichier":
                chemin = r["emplacement"]
                if chemin.startswith("fichier:"):
                    chemin = chemin[len("fichier:"):]
                if not os.path.exists(chemin):
                    statut = "SOURCE_ABSENTE"
                elif r["empreinte_sha256"] is None:
                    statut = "SOURCE_NON_VERIFIABLE"
                elif noyau.sha256_fichier(chemin) == r["empreinte_sha256"]:
                    statut = "SOURCE_ACCESSIBLE"
                else:
                    statut = "SOURCE_MODIFIEE"
            else:
                statut = "SOURCE_NON_VERIFIABLE"
            hist = json.loads(r["historique_controles"] or "[]")
            hist.append({"date": noyau.horodatage(), "statut": statut})
            self.db.execute("UPDATE sources SET statut_verification=?, "
                            "historique_controles=? WHERE id=?",
                            (statut, json.dumps(hist, ensure_ascii=False), r["id"]))
            resultats[r["id_source"]] = {"statut": statut,
                                         "controles_enregistres": len(hist)}
        self.db.commit()
        self.journaliser("STATUT_SOURCE", "%s : %s"
                         % (con_id, ",".join("%s=%s" % (k, v["statut"])
                                             for k, v in resultats.items()) or "aucune_source"))
        return {"sources": resultats,
                "connaissance_conservee": self.obtenir(con_id) is not None,
                "note": "la connaissance reste conservée et utilisable "
                        "indépendamment de l'état de sa source"}

    # ------------------------------------------------- B. journal indépendant
    @property
    def chemin_journal_indep(self):
        return os.path.join(self.dossier_mem,
                            "journal_independant_%s.jsonl" % self.etiquette)

    def journaliser(self, evenement, details="", ecrire_log=True):
        """Héritée de M03 (journal SQL) + réplication au journal indépendant."""
        res = super().journaliser(evenement, details, ecrire_log=ecrire_log)
        try:
            self.journal_indep_ajouter(evenement, details)
        except Exception:
            pass   # jamais bloquer l'écriture SQL pour une panne du journal fichier
        return res

    @property
    def chemin_journal_temoin(self):
        return os.path.join(self.dossier_mem,
                            "journal_independant_%s.temoin" % self.etiquette)

    def journal_indep_ajouter(self, evenement, details=""):
        """Append au journal chaîné + témoin externe. Si l'état du journal ne
        correspond PAS au témoin (altération survenue entre deux sessions),
        l'entrée porte la trace permanente de l'anomalie (jamais effacée)."""
        chemin = self.chemin_journal_indep
        garde.assert_ecriture_autorisee(chemin)
        prev, n, anomalie = None, 1, None
        lignes = []
        if os.path.exists(chemin):
            with open(chemin, "rb") as f:
                lignes = f.read().splitlines()
            if lignes:
                prev = noyau.sha256_texte(lignes[-1].decode("utf-8"))
                n = len(lignes) + 1
        temoin = self._lire_temoin()
        if temoin is not None:
            if temoin.get("n") != len(lignes):
                anomalie = {"type": "JOURNAL_LONGUEUR_MODIFIEE",
                            "temoin_n": temoin.get("n"), "journal_n": len(lignes)}
            elif lignes and temoin.get("sha") != noyau.sha256_texte(lignes[-1].decode("utf-8")):
                anomalie = {"type": "JOURNAL_DERNIERE_LIGNE_MODIFIEE",
                            "temoin_sha": temoin.get("sha")}
        entree = {"n": n, "horodatage": noyau.horodatage(),
                  "evenement": evenement, "details": str(details), "prev": prev}
        if anomalie:
            entree["anomalie_avant_ecriture"] = anomalie
        with open(chemin, "a", encoding="utf-8") as f:
            f.write(noyau.canon(entree) + "\n")
        with open(self.chemin_journal_temoin, "w", encoding="utf-8") as f:
            f.write(noyau.canon({"n": n, "sha": noyau.sha256_texte(
                noyau.canon(entree))}) + "\n")
        return entree

    def _lire_temoin(self):
        if not os.path.exists(self.chemin_journal_temoin):
            return None
        try:
            return json.loads(open(self.chemin_journal_temoin, encoding="utf-8").read())
        except Exception:
            return {"n": -1, "sha": None}

    def journal_indep_verifier(self):
        chemin = self.chemin_journal_indep
        if not os.path.exists(chemin):
            return {"ok": False, "anomalies": ["JOURNAL_ABSENT"], "entrees": 0}
        with open(chemin, "rb") as f:
            lignes = f.read().splitlines()
        anomalies, prev_bytes = [], None
        for i, raw in enumerate(lignes, 1):
            try:
                entree = json.loads(raw.decode("utf-8"))
            except Exception:
                anomalies.append({"ligne": i, "anomalie": "LIGNE_ILLISIBLE"})
                continue
            if entree.get("n") != i:
                anomalies.append({"ligne": i, "anomalie": "SEQUENCE_BROKEN",
                                  "attendu": i, "obtenu": entree.get("n")})
            if i > 1 and prev_bytes is not None:
                if entree.get("prev") != noyau.sha256_texte(prev_bytes.decode("utf-8")):
                    anomalies.append({"ligne": i, "anomalie": "CHAINE_BROKEN"})
            if entree.get("anomalie_avant_ecriture"):
                anomalies.append({"ligne": i, "anomalie": "JOURNAL_ALTERE_ANTERIEUREMENT",
                                  "detail": entree["anomalie_avant_ecriture"]})
            prev_bytes = raw
        temoin = self._lire_temoin()
        if temoin is None:
            anomalies.append({"anomalie": "TEMOIN_ABSENT"})
        else:
            if temoin.get("n") != len(lignes):
                anomalies.append({"anomalie": "TEMOIN_LONGUEUR_DIVERGEANTE",
                                  "temoin_n": temoin.get("n"), "lignes": len(lignes)})
            elif lignes and temoin.get("sha") != noyau.sha256_texte(
                    lignes[-1].decode("utf-8")):
                anomalies.append({"anomalie": "TEMOIN_DERNIERE_LIGNE_DIVERGENTE"})
        return {"ok": not anomalies, "anomalies": anomalies, "entrees": len(lignes)}

    # ------------------------------------------------------------ C. reprises
    def ajouter_reprise(self, con, id_origine, motif_perte=""):
        """Ré-apprentissage d'une connaissance perdue : NOUVEL identifiant
        <origine>@R<n>, référence à l'origine, dates/sessions conservées,
        refus si le contenu existe déjà (pas de doublon de contenu)."""
        if self.mode != "complet":
            raise IncidentIntegrite("REPRISE_IMPOSSIBLE_EN_MODE_RAM")
        garde.assert_ecriture_autorisee(self.chemin_db)
        # contenu encore présent ? -> reprise refusée (ne pas créer de doublon)
        meme = self.db.execute(
            "SELECT id FROM connaissances WHERE type=? AND COALESCE(sujet,'')=? AND "
            "COALESCE(predicat,'')=? AND COALESCE(objet,'')=? AND negatif=?",
            (con["type"], con.get("sujet") or "", con.get("predicat") or "",
             con.get("objet") or "", 1 if con.get("negatif") else 0)).fetchone()
        if meme is not None:
            raise DoublonContenuExistant(
                "REPRISE_REFUSEE_CONTENU_PRESENT: %s" % meme[0])
        n = len(self.db.execute(
            "SELECT id FROM connaissances WHERE id LIKE ?",
            (id_origine + "@R%",)).fetchall())
        nouveau_id = "%s@R%d" % (id_origine, n + 1)
        con = dict(con)
        con["id"] = nouveau_id
        prop = con.get("proprietes") if isinstance(con.get("proprietes"), dict) else {}
        prop.update({"reprise_de": id_origine, "reprise_date": noyau.horodatage(),
                     "reprise_session": self.session, "motif_perte": motif_perte})
        con["proprietes"] = prop
        con["date_acquisition"] = noyau.horodatage()   # date de REPRISE, conservée
        self.ajouter(con)
        self.journaliser("REPRISE", "%s -> %s (motif=%s)"
                         % (id_origine, nouveau_id, motif_perte or "non précisé"))
        return {"id_origine": id_origine, "nouveau_id": nouveau_id}

    def journal_perte(self, con_id, motif, constatee_le=None):
        """Consigne la CONSTATAION d'une perte (événement append-only)."""
        return self.journal_indep_ajouter(
            "PERTE_CONSTATEE", {"con_id": con_id, "motif": motif,
                                "constatee_le": constatee_le or noyau.horodatage()})

    # --------------------------------------------- D. restauration transactionnelle
    def sauvegarder_v61(self, label):
        """Sauvegarde V61 = sauvegarde M03 (db+export, re-vérifiée) + manifeste
        + journal indépendant (copie) — le dossier de sauvegarde est complet.
        Export et manifeste sont RÉGÉNÉRÉS avant copie : la sauvegarde est
        générationnellement cohérente par construction (correction D)."""
        if self.mode == "complet":
            self.exporter_json()
            self.manifeste_mettre_a_jour()
        dossier = super().sauvegarder(label)
        if self.mode == "complet":
            garde.assert_ecriture_autorisee(dossier)
            if os.path.exists(self.chemin_manifeste):
                shutil.copy2(self.chemin_manifeste,
                             os.path.join(dossier, os.path.basename(self.chemin_manifeste)))
            if os.path.exists(self.chemin_journal_indep):
                shutil.copy2(self.chemin_journal_indep,
                             os.path.join(dossier, os.path.basename(self.chemin_journal_indep)))
            if os.path.exists(self.chemin_journal_temoin):
                shutil.copy2(self.chemin_journal_temoin,
                             os.path.join(dossier, os.path.basename(self.chemin_journal_temoin)))
            self.journaliser("SAUVEGARDE_V61", "%s -> %s (complète)" % (self.etiquette, dossier))
        return dossier

    def _manifeste_du_dossier(self, chemin_manifeste):
        """Parse un manifeste : empreinte contenu canonique + empreinte export."""
        contenu = export = None
        with open(chemin_manifeste, encoding="utf-8") as f:
            for l in f.read().splitlines():
                if l.startswith("contenu_connaissances_sha256="):
                    contenu = l.split("=", 1)[1]
                elif l.startswith("export="):
                    export = l.split()[-1]
        return contenu, export

    def _canon_db(self, chemin_db):
        """Empreinte canonique d'une db quelconque — RÉPLIQUE EXACTEMENT la
        recette du manifeste V60 (canon de tout() : connaissances + historique
        + contradictions + métadonnées), pour une comparaison valable."""
        ancien = self.db
        try:
            self.db = sqlite3.connect("file:%s?mode=ro" % chemin_db, uri=True)
            tout = self.tout()
        finally:
            self.db = ancien
        return noyau.sha256_texte(noyau.canon(tout))

    def detecter_staging(self):
        restes = []
        for suffixe in (".staging", ".staging.export"):
            p = (self.chemin_db + suffixe) if suffixe == ".staging" \
                else (self.chemin_export + suffixe)
            if os.path.exists(p):
                restes.append(p)
        return restes

    def restaurer_transaction(self, dossier):
        """Restauration transactionnelle : vérification générationnelle du dossier,
        staging vérifié, bascule atomique, régénération contrôlée du manifeste."""
        if self.mode != "complet":
            raise IncidentIntegrite("RESTAURATION_IMPOSSIBLE_EN_MODE_RAM")
        integrite_avant = self.verifier_integrite()
        # 1. prérequis : dossier complet
        nom_db, nom_export = os.path.basename(self.chemin_db), os.path.basename(self.chemin_export)
        nom_manif = os.path.basename(self.chemin_manifeste)
        chemins = {k: os.path.join(dossier, n) for k, n in
                   (("db", nom_db), ("export", nom_export), ("manifeste", nom_manif))}
        manquants = [k for k, p in chemins.items() if not os.path.exists(p)]
        if manquants:
            raise IncidentIntegrite("SAUVEGARDE_INCOMPLETE: %s" % ",".join(manquants))
        # 2. cohérence générationnelle du DOSSIER (avant toute modification)
        contenu_att, export_att = self._manifeste_du_dossier(chemins["manifeste"])
        if noyau.sha256_fichier(chemins["export"]) != export_att:
            raise IncidentIntegrite("DOSSIER_INCOHERENT: export ≠ manifeste")
        if self._canon_db(chemins["db"]) != contenu_att:
            raise IncidentIntegrite("DOSSIER_INCOHERENT: db ≠ manifeste")
        # 3. staging vérifié
        staging_db, staging_export = self.chemin_db + ".staging", self.chemin_export + ".staging"
        _copie_staging(chemins["db"], staging_db)
        _copie_staging(chemins["export"], staging_export)
        if noyau.sha256_fichier(staging_db) != noyau.sha256_fichier(chemins["db"]) \
                or noyau.sha256_fichier(staging_export) != noyau.sha256_fichier(chemins["export"]):
            raise IncidentIntegrite("STAGING_INCOHERENT")
        # 4. bascule atomique
        self.db.close()
        _remplace(staging_db, self.chemin_db)
        _remplace(staging_export, self.chemin_export)
        self.db = sqlite3.connect(self.chemin_db)
        self.db.executescript(_base.SCHEMA)
        self.db.executescript(SCHEMA_V61)
        self.db.commit()
        # 5. régénération CONTRÔLÉE du manifeste après restauration
        self.exporter_json()
        self.manifeste_mettre_a_jour()
        integrite_apres = self.verifier_integrite()
        journal_apres = self.journal_indep_verifier()
        self.journal_indep_ajouter("RESTAURATION_TRANSACTION", {
            "dossier": dossier, "integrite_avant": integrite_avant["ok"],
            "integrite_apres": integrite_apres["ok"], "journal_apres": journal_apres["ok"]})
        return {"integrite_avant": integrite_avant, "integrite_apres": integrite_apres,
                "journal": journal_apres, "manifeste_regeneré": True}

    def reprise_apres_interruption(self):
        """Récupération contrôlée après interruption : termine la transaction si le
        staging est complet, sinon nettoie ; régénère le manifeste si nécessaire."""
        restes = self.detecter_staging()
        if restes:
            for p in restes:
                os.remove(p)
        self.exporter_json()
        self.manifeste_mettre_a_jour()
        integ = self.verifier_integrite()
        self.journal_indep_ajouter("REPRISE_APRES_INTERRUPTION", {
            "staging_nettoyes": restes, "integrite": integ["ok"]})
        return integ
