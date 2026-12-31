# -*- coding: utf-8 -*-
"""
MEC-LLM V61 — Noyau dérivé fidèlement de mec_noyau_v60.py (BASE_V60, empreinte
conservée dans INVENTAIRE_SHA256_V60_COMPLET.json) : SEULE la RACINE change.
Statuts, types, drapeaux, utilitaires et creer_connaissance : identiques.

Rôle : définitions partagées par les 12 modules cognitifs.
Aucune connaissance n'est stockée ici : le noyau ne porte aucune donnée.
"""
import os
import json
import hashlib
import datetime
import resource

# --- Racine de l'espace expérimental V59 -------------------------------------
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # .../V61_EXPERIMENTAL
RACINE_MEC = os.path.dirname(RACINE)                                   # .../MEC-LLM

# --- Statuts de connaissances (héritage V60) ---------------------
STATUTS = [
    "OBSERVATION", "ACQUIS", "HYPOTHESE", "A_VERIFIER", "DEDUIT", "PARTIEL",
    "VALIDE", "REFUTE", "CONTREDIT", "INSUFFISANT", "INCONNU",
]
# Statuts utilisables pour le raisonnement (les autres sont exclus) :
STATUTS_UTILISABLES = {"OBSERVATION", "ACQUIS", "VALIDE", "DEDUIT", "PARTIEL"}

# --- Types de connaissances ---------------------------------------------------
TYPES = [
    "CONCEPT", "FAIT", "RELATION", "REGLE", "EXCEPTION", "PRINCIPE",
    "HYPOTHESE", "PREDICTION", "RESULTAT_EXPERIENCE", "CONTRADICTION",
    "DECISION_REVISION", "PROBLEME", "PLAN", "ENSEIGNEMENT",
]

# --- Drapeaux d'ablation (section 7) -----------------------------------------
DRAPEAUX_DEFAUT = {
    "memoire_persistante": True,   # A
    "consolidation": True,         # B
    "revision": True,              # C
    "transfert": True,             # D
    "raisonnement": True,          # E
    "provenance": True,            # F
    "auditeur": True,              # G
    "analyse_linguistique": True,  # H (V60) — patrons M11
    "gestion_contradictions": True,  # I (V60) — détection de conflits M08
    "modelisation": True,          # J (V60) — modèles concurrents M05
}


def configuration(sans=None):
    """Retourne la configuration courante. `sans` : liste de drapeaux à désactiver."""
    cfg = dict(DRAPEAUX_DEFAUT)
    for d in (sans or []):
        if d in cfg:
            cfg[d] = False
    return cfg


# --- Utilitaires --------------------------------------------------------------
def horodatage():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"


def pid():
    return os.getpid()


def sha256_texte(texte):
    return hashlib.sha256(texte.encode("utf-8")).hexdigest()


def sha256_fichier(chemin):
    h = hashlib.sha256()
    with open(chemin, "rb") as f:
        for morceau in iter(lambda: f.read(262144), b""):
            h.update(morceau)
    return h.hexdigest()


def canon(objet):
    """Canonicalisation JSON stable (clés triées, séparateurs compacts) pour scellement."""
    return json.dumps(objet, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def mémoire_utilisée_ko():
    """Volume mémoire maximal utilisé par le processus (RSS max, en Ko)."""
    try:
        return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    except Exception:
        return -1


# --- Création de connaissances ------------------------------------------------
def creer_connaissance(idc, typec, source, session, statut="OBSERVATION",
                       sujet=None, predicat=None, objet=None, negatif=False,
                       contenu=None, quantites=None, conditions=None,
                       exceptions=None, confiance=0.5, preuves=None,
                       limites=None, domaine_validite=None, date=None,
                       categorie=None, definition=None, proprietes=None):
    """Fabrique une connaissance (dictionnaire normalisé).

    Règle absolue : une connaissance n'est jamais validée par le seul fait
    d'être enregistrée — le statut initial reste contrôlé par l'appelant.
    """
    if statut not in STATUTS:
        raise ValueError("STATUT_INVALIDE: %s" % statut)
    if typec not in TYPES:
        raise ValueError("TYPE_INVALIDE: %s" % typec)
    if not idc or not isinstance(idc, str):
        raise ValueError("IDENTIFIANT_MANQUANT")
    # Provenance obligatoire (sauf si le drapeau provenance est désactivé — ablation F)
    if source is None:
        source = []
    if isinstance(source, str):
        source = [source]
    con = {
        "id": idc,
        "type": typec,
        "sujet": sujet,
        "predicat": predicat,
        "objet": objet,
        "negatif": bool(negatif),
        "contenu": contenu if contenu is not None else _contenu_par_defaut(typec, sujet, predicat, objet, negatif),
        "quantites": quantites or {},
        "conditions": conditions or [],
        "exceptions": exceptions or [],
        "source": list(source),
        "date": date,
        "date_acquisition": horodatage(),
        "session": session,
        "confiance": float(confiance),
        "statut": statut,
        "preuves": list(preuves or []),
        "limites": list(limites or []),
        "domaine_validite": list(domaine_validite or []),
        "categorie": categorie,
        "definition": definition,
        "proprietes": proprietes or [],
        "version": 1,
        "actif": True,
    }
    return con


def _contenu_par_defaut(typec, sujet, predicat, objet, negatif):
    if typec in ("FAIT", "RELATION", "HYPOTHESE", "PREDICTION") and sujet and predicat:
        liaison = " " + predicat + " "
        if negatif:
            return "%s ne %s pas %s" % (sujet, predicat.replace("_", " "), objet)
        return sujet + liaison + (objet or "")
    return ""


def verifier_provenance(con, cfg=None):
    """Contrôle F — sans provenance (ablation), les sources sont volontairement perdues.
    En régime normal, une connaissance sans source est signalée."""
    if cfg is not None and not cfg.get("provenance", True):
        return {"ok": True, "note": "PROVENANCE_DESACTIVEE_ABLATION"}
    if con.get("type") in ("PREDICTION", "PROBLEME", "PLAN"):
        return {"ok": True, "note": "TYPE_SANS_SOURCE_OBLIGATOIRE"}
    if not con.get("source"):
        return {"ok": False, "anomalie": "SOURCE_MANQUANTE", "id": con.get("id")}
    return {"ok": True, "note": "PROVENANCE_COMPLETE"}
