# -*- coding: utf-8 -*-
"""
MEC-LLM — ESPACE EXPÉRIMENTAL E · composant e7 : MÉMOIRE LONGUE (C11)
=====================================================================
Périmètre autorisé (mandat C11 du décideur) : mémoire longue structurée,
persistante et interconnectée, DANS ESPACE_EXP_E — aucun moteur gelé, aucun banc,
aucun historique antérieur modifié ; v1.0.3 non approuvée ; phase 1 non ouverte.

ARCHITECTURE : e7 N'EST PAS un stockage parallèle — c'est une COUCHE
d'organisation, de récupération et d'évolution au-dessus des composants
existants (interopérabilité §10) :
  A. identité       → entrées e1 de type « identite » (identité stable, index)
  B. sémantique     → entrées e1 (definition/regle/methode/fait…) statut conservé
  C. relationnelle  → relations e2 (types déclarés, including hiérarchie,
                      équivalence, appartenance, composition, temporelles)
  D. épisodique     → entrées e1 (fait/experience/hypothese/erreur) + dossiers e3
                      + cycles e5
  E. décisionnelle  → registre e6 (preuves = entrées e1)
  F. temporelle     → reconstruite depuis les historiques e1 (état à une date,
                      périodes de validité, évolution)
Un même élément est accessible depuis plusieurs catégories via SON IDENTIFIANT
e1 — jamais de duplication de contenu.

PRINCIPES (§3) appliqués : identité stable, origine identifiable (e1.source),
statut épistémique conservé, historique conservé à toute révision, réfutation
sans effacement, coexistence des contradictoires (arbitrage explicite), l'ancien
≠ faux, le récent ≠ vrai, une hypothèse ne devient JAMAIS un fait par
accumulation (aucune écriture automatique de statut dans ce composant),
l'inconnu reste inconnu (aucune invention), sources/preuves/confiances
distingués, relations retrouvables dans les deux sens.

RÉCUPÉRATION (§4) : recherche combinée (terme, identifiant, type, statut,
origine, période, décision, expérience, catégorie) ; chaque résultat porte ses
RAISONS de correspondance, sa pertinence (heuristique de tri DÉCLARÉE — pas une
mesure de vérité), ses relations bidirectionnelles, son historique ; la recherche
n'exclut PAS les réfutées par défaut et ne sélectionne jamais pour confirmer une
hypothèse. Réponse explicite « informations insuffisantes » quand rien n'est trouvé.

ÉVOLUTION (§5) : contradictions actives (e2 + e6), versions concurrentes
conservées, obsolètes = remplacées/réfutées SIGNALÉES (jamais supprimées),
remplacement ≠ réfutation (statuts distincts), état d'une connaissance à une
date donnée (replay d'historique), évolution d'un concept, validité non
re-vérifiée SIGNALÉE (aucune suppression automatique).

MÉMOIRE DE TRAVAIL (§6) : registre par cycle courant (références vers la mémoire
longue, pas de copies) ; catégories reliées par identifiants.

COMPRESSION (§7) : déduplication SÉMANTIQUE = détection et rapport (aucun
fusionnement automatique) ; index compact par empreinte de contenu = vue
dérivée, les originaux restent intacts et retrouvables (transformation
réversible : chaque groupe garde ses identifiants).

LIMITES DÉCLARÉES (§11) : e7 STOCKE, ORGANISE et RETROUVE ; il ne COMPREND pas,
ne raisonne pas et ne démontre aucune intelligence ; la pertinence n'est pas la
vérité ; les scores sont des heuristiques sur des données déclarées ;
qualification permanente : NON INDEPENDANTE — ÉVALUATION INTERNE.
"""
import copy, hashlib, json, os, re, datetime, unicodedata

from memoire_connaissances_e1 import MemoireConnaissances
from relations_typees_e2 import MemoireRelations
from decisions_e6 import RegistreDecisions

FORMAT = "MEC-LLM-memoire-longue-E/1.0"
TYPES_IDENTITE = ("identite", "definition")
CATEGORIES = {"identite", "semantique", "relationnelle", "episodique",
              "decisionnelle", "temporelle", "travail"}

# types relationnels additionnels déclarés par e7 (extension contrôlée du
# registre e2 — chaque type précise ce qu'il affirme et n'affirme PAS)
TYPES_RELATIONNELS_E7 = {
    "APPARTENANCE": {"symetrique": False,
                     "affirme": "l'élément source appartient à l'ensemble cible",
                     "n_affirme_pas": "aucune causalité ni hiérarchie",
                     "entraine": [], "negation_de": None,
                     "exigences": {"nb_preuves_min": 1, "sources_distinctes_min": 1,
                                   "mecanisme_requis": False}},
    "COMPOSITION": {"symetrique": False,
                    "affirme": "la cible est une composante de la source",
                    "n_affirme_pas": "aucune dépendance fonctionnelle déclarée",
                    "entraine": [], "negation_de": None,
                    "exigences": {"nb_preuves_min": 1, "sources_distinctes_min": 1,
                                  "mecanisme_requis": False}},
    "HIERARCHIE": {"symetrique": False,
                   "affirme": "la source est subordonnée à la cible (enfant → parent)",
                   "n_affirme_pas": "aucune transitivité automatique au-delà du lien déclaré",
                   "entraine": [], "negation_de": None,
                   "exigences": {"nb_preuves_min": 1, "sources_distinctes_min": 1,
                                 "mecanisme_requis": False}},
    "EQUIVALENCE": {"symetrique": True,
                    "affirme": "les deux entrées désignent la même chose dans ce contexte",
                    "n_affirme_pas": "aucune identité d'identifiant (les entrées restent distinctes)",
                    "entraine": [], "negation_de": None,
                    "exigences": {"nb_preuves_min": 1, "sources_distinctes_min": 1,
                                  "mecanisme_requis": False}},
    "RELATION_TEMPORELLE": {"symetrique": False,
                            "affirme": "l'ordre temporel déclaré entre les deux entrées",
                            "n_affirme_pas": "aucune causalité (précéder n'est pas provoquer)",
                            "entraine": [], "negation_de": None,
                            "exigences": {"nb_preuves_min": 1, "sources_distinctes_min": 1,
                                          "mecanisme_requis": False}},
}


def _now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds") + "Z"


def _canon(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False)


def _sha(texte):
    return hashlib.sha256(texte.encode("utf-8")).hexdigest()


def _norme(texte):
    """Normalisation : minuscules, sans accents ni ponctuation, espaces compactés."""
    texte = unicodedata.normalize("NFD", str(texte).lower())
    texte = "".join(c for c in texte if not unicodedata.combining(c))
    texte = "".join(c for c in texte if c.isalnum() or c.isspace())
    return " ".join(texte.split())


class ErreurMemoireLongue(ValueError):
    """Erreur de validation de la mémoire longue."""


class MemoireLongue:
    """Couche mémoire longue (composant e7) au-dessus de e1, e2, e3, e4, e5, e6."""

    def __init__(self, memoire, relations=None, moteur=None, decisions=None,
                 autoeval=None, cycles_ids=None):
        if not isinstance(memoire, MemoireConnaissances):
            raise ErreurMemoireLongue("e7 exige une MemoireConnaissances (e1)")
        if relations is not None and not isinstance(relations, MemoireRelations):
            raise ErreurMemoireLongue("relations doit être une MemoireRelations (e2)")
        if decisions is not None and not isinstance(decisions, RegistreDecisions):
            raise ErreurMemoireLongue("decisions doit être un RegistreDecisions (e6)")
        self._memoire = memoire
        self._relations = relations
        self._moteur = moteur
        self._decisions = decisions
        self._autoeval = autoeval
        self._cycles_ids = list(cycles_ids or [])       # épisodique : cycles e5
        self._sessions = []                              # temporelle : sessions
        self._session_ouverte = None
        for code, spec in TYPES_RELATIONNELS_E7.items():  # extension contrôlée e2
            if self._relations is not None and code not in self._relations.types_connus():
                self._relations.declarer_type(
                    code, spec["symetrique"], spec["affirme"], spec["n_affirme_pas"],
                    spec["entraine"], spec["negation_de"], spec["exigences"])

    # ---------- accès composants ----------
    @property
    def memoire(self):
        return self._memoire

    @property
    def relations(self):
        return self._relations

    @property
    def decisions(self):
        return self._decisions

    # ---------- catégories (vues par identifiant, sans duplication) ----------
    def categorie_de(self, entree):
        if entree["type"] in TYPES_IDENTITE:
            cats = ["identite", "semantique"]
        elif entree["type"] in ("regle", "methode"):
            cats = ["semantique"]
        elif entree["type"] in ("fait", "experience", "hypothese", "erreur"):
            cats = ["episodique"]
        elif entree["type"] == "decision":
            cats = ["decisionnelle"]
        elif entree["type"] in ("relation", "source", "experience"):
            cats = ["semantique", "episodique"]
        else:
            cats = ["semantique"]
        return cats

    def compter_par_categorie(self):
        c = {cle: 0 for cle in sorted(CATEGORIES)}
        c["relationnelle"] = self._relations.nb() if self._relations else 0
        c["decisionnelle"] = (self._decisions.nb() if self._decisions else 0) + \
            len(self._memoire.chercher(type_entree="decision"))
        for e in self._memoire.chercher():
            for cat in self.categorie_de(e):
                c[cat] = c.get(cat, 0) + 1
        c["temporelle"] = len(self._sessions)  # sessions consignées
        c["travail"] = 1 if self._session_ouverte else 0
        return c

    # ---------- identités stables (A) ----------
    def enregistrer_identite(self, nom, contenu, source, confiance, categorie="concept",
                             statut="hypothese"):
        """Crée une identité (entrée e1 de type « identite ») avec un nom normalisé
        unique ; le contenu conserve la catégorie déclarée."""
        if not isinstance(nom, str) or not nom.strip():
            raise ErreurMemoireLongue("nom d'identité obligatoire")
        nom_norm = _norme(nom)
        for e in self._memoire.chercher(type_entree="identite"):
            if _norme(e["contenu"].get("nom", "")) == nom_norm:
                raise ErreurMemoireLongue("identité déjà enregistrée : %s (E-%s)"
                                          % (nom, e["id"]))
        eid = self._memoire.ajouter("identite", {"nom": nom.strip(), "categorie": categorie,
                                                 **dict(contenu)}, source, confiance,
                                    statut=statut)
        return eid

    def identite(self, nom):
        nom_norm = _norme(nom)
        for e in self._memoire.chercher(type_entree="identite"):
            if _norme(e["contenu"].get("nom", "")) == nom_norm:
                return dict(e)
        return None

    # ---------- mémoire de travail (§6) ----------
    def ouvrir_session(self, cycle):
        if self._session_ouverte is not None:
            raise ErreurMemoireLongue("session %s déjà ouverte" % self._session_ouverte["cycle"])
        self._session_ouverte = {"cycle": cycle, "ouverture": _now(),
                                 "travail": [], "cloture": None}
        return dict(self._session_ouverte)

    def noter_travail(self, references, note):
        """Consigne les éléments nécessaires au cycle courant : RÉFÉRENCES vers la
        mémoire longue (identifiants existants) — jamais de copies."""
        if self._session_ouverte is None:
            raise ErreurMemoireLongue("aucune session ouverte")
        refs = []
        for ref in references:
            if not isinstance(ref, str) or not ref.startswith("E-"):
                raise ErreurMemoireLongue("référence de travail invalide : %r "
                                          "(identifiants e1 uniquement)" % (ref,))
            if ref not in self._memoire._entries:
                raise ErreurMemoireLongue("référence inconnue en mémoire : %r" % (ref,))
            refs.append(ref)
        item = {"references": refs, "note": str(note or "").strip(), "date": _now()}
        self._session_ouverte["travail"].append(item)
        return dict(item)

    def cloturer_session(self):
        if self._session_ouverte is None:
            raise ErreurMemoireLongue("aucune session ouverte")
        session = self._session_ouverte
        session["cloture"] = _now()
        self._sessions.append(session)
        self._session_ouverte = None
        return copy.deepcopy(session)

    # ---------- récupération combinée (§4) ----------
    def recuperer(self, termes=None, identifiant=None, type_entree=None, statut=None,
                  origine=None, periode=None, type_relation=None, decision=None,
                  experience=None, categories=None, inclure_refutees=True,
                  inclure_contested=True, limite=None):
        """Recherche combinée. Retourne [] si rien ne correspond — l'appelant doit
        alors répondre « informations insuffisantes » (voir reponse())."""
        termes_norm = [_norme(t) for t in (termes or []) if str(t).strip()]
        resultats = []
        decisions_cache = None
        if decision is not None:
            if self._decisions is None:
                return []
            d = self._decisions.consulter(decision)
            ids_preuves = [p["entree"] for p in d["preuves"] if "entree" in p]
            ids_empreintes = []  # les empreintes de fichiers ne sont pas des entrées
            decisions_cache = {"preuves": ids_preuves, "info": d}
        for e in self._memoire.chercher():
            raisons = []
            if identifiant is not None:
                if e["id"] != identifiant:
                    continue
                raisons.append("identifiant exact %s" % e["id"])
            if type_entree is not None and e["type"] != type_entree:
                continue
            if statut is not None and e["statut"] != statut:
                continue
            if e["statut"] == "refutee" and not inclure_refutees:
                continue  # exclusions explicites uniquement — jamais de biais caché
            if e["statut"] == "contested" and not inclure_contested:
                continue
            if origine is not None:
                if _norme(origine) not in _norme(e["source"]):
                    continue
                raisons.append("origine « %s »" % e["source"])
            if periode is not None:
                de, a = periode
                horodatage = e["historique"][0]["horodatage"]
                if not (de <= horodatage <= a):
                    continue
                raisons.append("créée dans la période demandée (%s)" % horodatage[:10])
            if categories is not None:
                cats = set(self.categorie_de(e))
                if not cats.intersection(categories):
                    continue
                raisons.append("catégorie %s" % sorted(cats.intersection(categories)))
            if decision is not None:
                if e["id"] not in decisions_cache["preuves"]:
                    continue
                raisons.append("preuve citée par la décision %s" % decision)
            if experience is not None:
                exp = self._memoire.consulter(experience)
                liee = (e["id"] == experience
                        or any(rel["source_id"] == experience or rel["cible_id"] == experience
                               for rel in (self._relations.chercher(id_entree=e["id"])
                                           if self._relations else [])))
                if not liee:
                    continue
                raisons.append("liée à l'expérience %s" % experience)
            blob = _norme(_canon(e["contenu"]) + " " + e["source"] + " " + e["type"])
            score = 0.0
            for t in termes_norm:
                if identifiant is None and t in blob:
                    score += 2.0 if t in _norme(e["source"]) else 1.0
                    raisons.append("terme « %s » présent" % t)
                elif identifiant is None:
                    continue_flag = True
                    break
            else:
                continue_flag = False
            if identifiant is None:
                if termes_norm and (continue_flag or score == 0.0):
                    continue
            pertinence = round(min(1.0, score / 4.0) if termes_norm else 0.5, 3)
            # relations bidirectionnelles (§3.12)
            relations = []
            if self._relations is not None and (type_relation is not None or True):
                for rel in self._relations.chercher(id_entree=e["id"]):
                    if type_relation is not None and rel["type"] != type_relation:
                        continue
                    relations.append({"relation": rel["id"], "type": rel["type"],
                                      "sens": ("sortant" if rel["source_id"] == e["id"]
                                               else "entrant"),
                                      "autre": (rel["cible_id"] if rel["source_id"] == e["id"]
                                                else rel["source_id"]),
                                      "statut": rel["statut"]})
                    if type_relation is not None:
                        raisons.append("relation %s (%s)" % (rel["type"], rel["id"]))
                if type_relation is not None and not relations:
                    continue
            resultats.append({
                "identifiant": e["id"], "type": e["type"],
                "categories": self.categorie_de(e),
                "contenu": copy.deepcopy(e["contenu"]),
                "statut": e["statut"], "source": e["source"],
                "confiance": e["confiance"], "date_creation": e["historique"][0]["horodatage"],
                "relations": relations,
                "historique_taille": len(e["historique"]),
                "pertinence": pertinence, "raisons": raisons})
        resultats.sort(key=lambda r: (-r["pertinence"], r["identifiant"]))
        if limite is not None:
            resultats = resultats[:limite]
        return resultats

    def reponse(self, **critères):
        """Récupération avec réponse explicite : « informations insuffisantes »
        quand rien ne correspond (l'inconnu reste inconnu, §3.10)."""
        resultats = self.recuperer(**critères)
        if not resultats:
            return {"resultats": [], "informations_suffisantes": False,
                    "message": "informations insuffisantes : aucune connaissance ne "
                               "correspond aux critères — aucune conclusion ne peut "
                               "être tirée de cette absence",
                    "critères": {k: v for k, v in critères.items() if v is not None}}
        return {"resultats": resultats, "informations_suffisantes": True,
                "nb": len(resultats)}

    # ---------- temporel (§5 / catégorie F) ----------
    def _snapshots(self, eid):
        """États valides AVEC leur date de début : création, puis l'état APRÈS
        chaque révision (= avant de la révision suivante, sinon l'état courant)."""
        entree = self._memoire.consulter(eid)
        hist = entree["historique"]
        etats = []
        for i, ev in enumerate(hist):
            if ev["operation"] == "creation":
                etats.append({"date": ev["horodatage"],
                              "contenu": copy.deepcopy(ev["contenu"]),
                              "statut": ev["statut"], "confiance": ev["confiance"]})
            elif ev["operation"] == "revision":
                if i + 1 < len(hist) and hist[i + 1]["operation"] == "revision":
                    apres = hist[i + 1]["avant"]
                else:
                    apres = {"contenu": entree["contenu"], "statut": entree["statut"],
                             "confiance": entree["confiance"]}
                etats.append({"date": ev["horodatage"],
                              "contenu": copy.deepcopy(apres["contenu"]),
                              "statut": apres["statut"], "confiance": apres["confiance"]})
        return etats, entree

    def etat_a_date(self, eid, horodatage):
        """Reconstitue l'état (contenu, statut, confiance) VALID à la date donnée :
        le dernier état dont la date de début ≤ horodatage."""
        etats, entree = self._snapshots(eid)
        valides = [e_ for e_ in etats if e_["date"] <= horodatage]
        if not valides:
            raise ErreurMemoireLongue("aucun état antérieur à %s (création : %s)"
                                      % (horodatage, etats[0]["date"] if etats else "?"))
        etat = valides[-1]
        return {"identifiant": eid, "date_demandee": horodatage,
                "date_etat": etat["date"], "contenu": etat["contenu"],
                "statut": etat["statut"], "confiance": etat["confiance"]}

    def evolution(self, eid):
        """Reconstitue l'évolution : chaque événement daté (création, révision,
        contestation, réfutation…)."""
        entree = self._memoire.consulter(eid)
        return [{"index": position + 1, "date": ev["horodatage"],
                 "operation": ev["operation"],
                 "detail": ({k: v for k, v in ev.items()
                             if k in ("motif", "source", "avant", "statut", "confiance")}
                            if ev["operation"] != "creation" else None)}
                for position, ev in enumerate(entree["historique"])]

    def periode_validite(self, eid):
        """Période de validité : création, dernière révision, réfutation éventuelle,
        remplacement éventuel (via e6), validité re-vérifiée ou non (SIGNALÉ,
        jamais supprimé)."""
        points, entree = self._snapshots(eid)
        infos = {"identifiant": eid, "creation": points[0]["date"] if points else None,
                 "derniere_revision": None, "refutation": None,
                 "remplacement": None, "validite_non_reverifiee": False}
        for ev in entree["historique"][1:]:
            if ev["operation"] == "revision":
                infos["derniere_revision"] = ev["horodatage"]
        if entree["statut"] == "refutee":  # la réfutation est la dernière révision tracée
            infos["refutation"] = entree["historique"][-1]["horodatage"]
        infos["etat_courant"] = {"statut": entree["statut"], "confiance": entree["confiance"]}
        if self._decisions is not None:
            for did in self._decisions.decisions_par_statut("remplacee"):
                d = self._decisions.consulter(did)
                for preuve in d["preuves"]:
                    if preuve.get("entree") == eid:
                        infos["remplacement"] = {"decision": did,
                                                 "remplace_par": d["remplace_par"]}
        if infos["derniere_revision"] is None:
            infos["validite_non_reverifiee"] = True  # jamais révisée depuis création
        return infos

    def signaler_obsoletes(self):
        """Signale (SANS supprimer) : réfutées, remplacées (décisions e6), jamais
        révisées (validité non re-vérifiée)."""
        obsoletes = {"refutees": [], "remplacees": [], "non_reverifiees": []}
        for e in self._memoire.chercher(statut="refutee"):
            obsoletes["refutees"].append(e["id"])
        for e in self._memoire.chercher():
            if self.periode_validite(e["id"])["validite_non_reverifiee"] \
                    and e["id"] not in obsoletes["non_reverifiees"]:
                obsoletes["non_reverifiees"].append(e["id"])
        if self._decisions is not None:
            for did in self._decisions.decisions_par_statut("remplacee"):
                obsoletes["remplacees"].append(did)
            for did in self._decisions.decisions_par_statut():
                d = self._decisions.consulter(did)
                for preuve in d["preuves"]:
                    eid = preuve.get("entree")
                    if eid and self.periode_validite(eid)["validite_non_reverifiee"] \
                            and eid not in obsoletes["non_reverifiees"]:
                        obsoletes["non_reverifiees"].append(eid)
        return obsoletes

    def contradictions(self):
        """Contradictions actives : e2 (négations vivantes) + versions concurrentes
        coexistantes (statut contested conservé)."""
        actives = []
        if self._relations is not None:
            coherence = self._relations.verifier_coherence()
            actives = coherence["contradictions_actives"]
        concurrentes = [e["id"] for e in self._memoire.chercher(statut="contested")]
        return {"contradictions_actives": actives,
                "versions_concurrentes_contested": concurrentes,
                "note": "les contradictoires coexistent tant que l'arbitrage n'est "
                        "pas établi — aucune n'est supprimée"}

    # ---------- déduplication / compression (§7) ----------
    def doublons_semantiques(self):
        """Détecte les groupes d'entrées de même type au contenu quasi identique
        (normalisation + similarité de jetons ≥ 0.9) — RAPPORT uniquement,
        aucun fusionnement automatique."""
        groupes = {}
        for e in self._memoire.chercher():
            cle_type = e["type"]
            groupes.setdefault(cle_type, []).append(e)
        candidats = []
        for cle_type, entrees in groupes.items():
            vus = []
            for i, a in enumerate(entrees):
                for b in entrees[i + 1:]:
                    na, nb_ = _norme(_canon(a["contenu"])), _norme(_canon(b["contenu"]))
                    if na == nb_:
                        similarite = 1.0
                    else:
                        ta, tb = set(na.split()), set(nb_.split())
                        if not ta or not tb:
                            continue
                        jaccard = len(ta & tb) / len(ta | tb)
                        similarite = jaccard
                    if similarite >= 0.9:
                        candidats.append({"a": a["id"], "b": b["id"], "type": cle_type,
                                          "similarite": round(similarite, 3),
                                          "action": "rapport_seulement — aucun "
                                                    "fusionnement automatique ; les "
                                                    "origines restent distinguées"})
        return {"nb_candidats": len(candidats), "candidats": candidats}

    def index_compact(self):
        """Vue compacte : CONTENU NORMALISÉ (type + contenu sans accents/espaces
        superflus) → identifiants. Compression LOGIQUE dérivée : les originaux
        restent intacts et retrouvables (vue réversible, chaque groupe garde ses
        ids) ; les nuances (statut, source, confiance) restent par identifiant."""
        index = {}
        for e in self._memoire.chercher():
            empreinte = _sha(e["type"] + "|" + _norme(_canon(e["contenu"])))
            index.setdefault(empreinte, []).append(e["id"])
        uniques = len(index)
        total = sum(len(v) for v in index.values())
        return {"groupes": index, "entrees_totales": total,
                "contenus_uniques": uniques,
                "gain_potentiel": round(1.0 - uniques / max(total, 1), 3),
                "note": "vue dérivée réversible — les originaux ne sont jamais "
                        "supprimés ni fusionnés ; statut et source restent par "
                        "identifiant"}

    # ---------- statistiques / persistance ----------
    def stats(self):
        s = self.compter_par_categorie()
        s["sessions"] = len(self._sessions)
        s["session_ouverte"] = bool(self._session_ouverte)
        s["cycles_episodiques"] = len(self._cycles_ids)
        return s

    def exporter(self, chemin):
        corps = {"format": FORMAT, "sessions": self._sessions,
                 "cycles_episodiques": self._cycles_ids,
                 "types_relationnels_e7": sorted(TYPES_RELATIONNELS_E7)}
        doc = dict(corps)
        doc["horodatage"] = _now()
        doc["empreinte_contenu"] = _sha(_canon(corps))
        d = os.path.dirname(chemin)
        if d:
            os.makedirs(d, exist_ok=True)
        with open(chemin, "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False, indent=1)
        return doc["empreinte_contenu"]

    @classmethod
    def charger(cls, chemin, memoire, relations=None, moteur=None, decisions=None,
                autoeval=None):
        doc = json.load(open(chemin, encoding="utf-8"))
        if doc.get("format") != FORMAT:
            raise ErreurMemoireLongue("format inattendu : %r (attendu %r)"
                                      % (doc.get("format"), FORMAT))
        corps = {k: doc[k] for k in ("format", "sessions", "cycles_episodiques",
                                     "types_relationnels_e7")}
        if _sha(_canon(corps)) != doc.get("empreinte_contenu"):
            raise ErreurMemoireLongue("empreinte de contenu divergente — fichier altéré")
        obj = cls(memoire, relations, moteur, decisions, autoeval,
                  cycles_ids=doc["cycles_episodiques"])
        obj._sessions = doc["sessions"]
        return obj
