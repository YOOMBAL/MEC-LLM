# -*- coding: utf-8 -*-
"""
MEC-LLM — ESPACE EXPÉRIMENTAL E · composant e2 : MÉMOIRE DES RELATIONS TYPOÉES
==============================================================================
Périmètre autorisé (MASTER-AUTONOMOUS-1.0) : fondations (priorité 2) et fiabilité
(priorité 3), DANS L'ESPACE INDÉPENDANT E. Ce module ne modifie AUCUN moteur
(M11–M14), AUCUN banc, AUCUN historique ; il ne dépend pas de l'approbation D3-R.
Support : composant e1 (memoire_connaissances_e1.py) — les deux extrémités de
chaque relation doivent exister dans la mémoire e1.

DÉCISIONS DE CONCEPTION (traçables) :
- Un TYPE de relation n'est jamais une chaîne libre : il doit être DÉCLARÉ dans
  un registre avec ses propriétés (symétrie, ce qu'il affirme, ce qu'il
  n'affirme PAS, implications, négation déclarée, exigences de preuves).
  Cinq types par défaut : ASSOCIATION, DEPENDANCE, CAUSALITE,
  NEGATION_ASSOCIATION, NEGATION_CAUSALITE.
- DISTINCTION ASSOCIATION / DEPENDANCE / CAUSALITE appliquée par la machine :
  * ASSOCIATION : co-occurrence observée ; n'affirme NI direction NI mécanisme ;
  * DEPENDANCE  : la source requiert la cible (structurel) ; n'affirme PAS que
    la cible produit un effet ;
  * CAUSALITE   : la source produit la cible VIA UN MÉCANISME EXPLICITE ;
    exigences renforcées (2 preuves, 2 sources DISTINCTES, mécanisme obligatoire).
  Une causalité insuffisamment documentée reste en statut « hypothese », porte
  le marqueur documentation.suffisante=False, et la validation est REFUSÉE tant
  que les exigences ne sont pas réunies (impossible de déguiser une association
  en causalité validée).
- CONTRADICTIONS : détectées à l'insertion et à la révision (négations déclarées
  + implications : une causalité ou une dépendance IMPLIQUE une association, donc
  contredit une négation d'association). Par défaut la création est REFUSÉE ;
  forcer=True enregistre la relation en statut « contested » avec la contradiction
  consignée — jamais en « validee ».
- STATUTS : vocabulaire e1 réutilisé tel quel : hypothese / validee / contested /
  refutee. Toute relation naît « hypothese » ; la validation est un acte séparé
  et tracé.
- RÉVISION sans destruction (avant/après dans l'historique) ; RÉFUTATION sans
  effacement (preuves conservées) ; rouverture tracée.
- INTÉGRITÉ : empreinte SHA-256 par relation (état courant) + chaîne de hachage
  sur l'historique de chaque relation (altération détectée) + intégrité
  référentielle vers e1 + cohérence (contradictions actives, cycles de
  dépendance, causalités mal documentées).
- PERSISTANCE : FORMAT MEC-LLM-relations-E/1.0, empreinte de contenu vérifiée
  au chargement.

LIMITES DÉCLARÉES : ce composant STRUCTURE des relations déclarées avec leurs
preuves ; il ne VÉRIFIE pas leur vérité dans le monde. L'ordre de lecture de
relations_pertinentes() est une heuristique de tri, PAS une mesure de vérité.
Association ≠ causalité est appliquée au niveau du schéma, pas compris sémantiquement.
"""
import copy, hashlib, json, os, datetime

from memoire_connaissances_e1 import MemoireConnaissances

FORMAT = "MEC-LLM-relations-E/1.0"
STATUTS = {"hypothese", "validee", "contested", "refutee"}  # vocabulaire e1
GENESE = "0" * 64  # racine de la chaîne de hachage d'historique

CLEFS_EMPREINTE = ("id", "type", "source_id", "cible_id", "preuves", "mecanisme",
                   "note", "statut", "confiance", "documentation", "contradictions")


def _now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds") + "Z"


def _canon(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False)


def _sha(texte):
    return hashlib.sha256(texte.encode("utf-8")).hexdigest()


class ErreurRelations(ValueError):
    """Erreur de validation de la mémoire des relations."""


class ContradictionDetectee(ErreurRelations):
    """Contradiction détectée entre relations. .conflits = liste détaillée."""

    def __init__(self, message, conflits):
        super().__init__(message)
        self.conflits = conflits


# ---------- registre par défaut : chaque type est précisément déclaré ----------
TYPES_DEFAUT = {
    "ASSOCIATION": {
        "symetrique": True,
        "affirme": "co-occurrence / co-variance observée entre les deux entrées",
        "n_affirme_pas": "ni direction d'influence, ni mécanisme, ni causalité",
        "entraine": [],
        "negation_de": None,
        "exigences": {"nb_preuves_min": 1, "sources_distinctes_min": 1,
                      "mecanisme_requis": False},
    },
    "DEPENDANCE": {
        "symetrique": False,  # orientée : la source DÉPEND DE la cible
        "affirme": "l'entrée source requiert l'entrée cible (dépendance structurelle ou fonctionnelle)",
        "n_affirme_pas": "que la cible PRODUIT un effet sur la source (pas une causalité en soi)",
        "entraine": ["ASSOCIATION"],
        "negation_de": None,
        "exigences": {"nb_preuves_min": 2, "sources_distinctes_min": 1,
                      "mecanisme_requis": False},
    },
    "CAUSALITE": {
        "symetrique": False,  # orientée : la source PRODUIT la cible
        "affirme": "l'entrée source produit ou augmente l'entrée cible via un mécanisme explicite",
        "n_affirme_pas": "rien au-delà du mécanisme déclaré",
        "entraine": ["ASSOCIATION"],  # une causalité implique une association
        "negation_de": None,
        "exigences": {"nb_preuves_min": 2, "sources_distinctes_min": 2,
                      "mecanisme_requis": True},
    },
    "NEGATION_ASSOCIATION": {
        "symetrique": True,
        "affirme": "aucune association observée entre les deux entrées",
        "n_affirme_pas": "l'absence de causalité ne se déduit PAS de l'absence d'association observée (implication à sens unique : sans association, pas de causalité établie)",
        "entraine": ["NEGATION_CAUSALITE"],
        "negation_de": "ASSOCIATION",
        "exigences": {"nb_preuves_min": 1, "sources_distinctes_min": 1,
                      "mecanisme_requis": False},
    },
    "NEGATION_CAUSALITE": {
        "symetrique": False,
        "affirme": "l'entrée source n'entraîne pas l'entrée cible (dans ce sens)",
        "n_affirme_pas": "l'absence d'association — une négation de causalité reste compatible avec une association",
        "entraine": [],
        "negation_de": "CAUSALITE",
        "exigences": {"nb_preuves_min": 1, "sources_distinctes_min": 1,
                      "mecanisme_requis": False},
    },
}


def _exigences_valides(ex):
    if not isinstance(ex, dict) or set(ex) != {"nb_preuves_min", "sources_distinctes_min",
                                               "mecanisme_requis"}:
        return False
    n1, n2 = ex["nb_preuves_min"], ex["sources_distinctes_min"]
    if not isinstance(n1, int) or isinstance(n1, bool) or n1 < 1:
        return False
    if not isinstance(n2, int) or isinstance(n2, bool) or n2 < 1:
        return False
    return isinstance(ex["mecanisme_requis"], bool)


def _valider_preuves(preuves):
    """Chaque preuve : description + source (obligatoires) + confiance ∈ [0,1] + date."""
    if not isinstance(preuves, list) or not preuves:
        raise ErreurRelations("au moins une preuve obligatoire (liste non vide)")
    out = []
    for p in preuves:
        if not isinstance(p, dict):
            raise ErreurRelations("chaque preuve doit être un dict")
        desc, src, conf = p.get("description"), p.get("source"), p.get("confiance")
        if not isinstance(desc, str) or not desc.strip():
            raise ErreurRelations("chaque preuve exige une description non vide")
        if not isinstance(src, str) or not src.strip():
            raise ErreurRelations("chaque preuve exige une source (origine de la preuve)")
        if not isinstance(conf, (int, float)) or isinstance(conf, bool) \
                or not (0.0 <= float(conf) <= 1.0):
            raise ErreurRelations("confiance de preuve doit être un nombre dans [0,1]")
        date = p.get("date") or _now()
        if not isinstance(date, str) or not date.strip():
            raise ErreurRelations("date de preuve invalide")
        out.append({"description": desc.strip(), "source": src.strip(),
                    "confiance": round(float(conf), 3), "date": date})
    return out


class MemoireRelations:
    """Mémoire des relations typées (composant e2, espace expérimental E)."""

    def __init__(self, memoire):
        if not isinstance(memoire, MemoireConnaissances):
            raise ErreurRelations("e2 exige une MemoireConnaissances (e1) comme support")
        self._memoire = memoire
        self._relations = {}
        self._next = 1
        self._types = {k: copy.deepcopy(v) for k, v in TYPES_DEFAUT.items()}

    # ---------- registre des types ----------
    def declarer_type(self, code, symetrique, affirme, n_affirme_pas, entraine,
                      negation_de, exigences):
        """Déclare un NOUVEAU type de relation (jamais d'écrasement)."""
        if not isinstance(code, str) or not code.strip():
            raise ErreurRelations("code de type invalide")
        if code in self._types:
            raise ErreurRelations("type déjà déclaré : %s (pas d'écrasement)" % code)
        if not isinstance(symetrique, bool):
            raise ErreurRelations("symetrique doit être un booléen")
        for s in (affirme, n_affirme_pas):
            if not isinstance(s, str) or not s.strip():
                raise ErreurRelations("affirme / n_affirme_pas obligatoires (précision du type)")
        entraine = list(entraine or [])
        for c in entraine:
            if c not in self._types:
                raise ErreurRelations("type entraîné inconnu : %r" % (c,))
        if negation_de is not None and negation_de not in self._types:
            raise ErreurRelations("type nié inconnu : %r" % (negation_de,))
        if not _exigences_valides(exigences):
            raise ErreurRelations("exigences invalides : {nb_preuves_min≥1, "
                                  "sources_distinctes_min≥1, mecanisme_requis bool}")
        self._types[code] = {"symetrique": symetrique, "affirme": affirme,
                             "n_affirme_pas": n_affirme_pas, "entraine": entraine,
                             "negation_de": negation_de, "exigences": dict(exigences)}

    def types_connus(self):
        return sorted(self._types)

    def spec_type(self, code):
        if code not in self._types:
            raise ErreurRelations("type non déclaré : %r" % (code,))
        return copy.deepcopy(self._types[code])

    # ---------- internes ----------
    def _entree_existe(self, eid):
        try:
            self._memoire.consulter(eid)
            return True
        except KeyError:
            return False

    def _exiger(self, rid):
        if rid not in self._relations:
            raise ErreurRelations("relation inconnue : %r" % (rid,))
        return self._relations[rid]

    def _cle_paire(self, type_rel, s, c):
        if self._types[type_rel]["symetrique"]:
            return (type_rel, "SYM") + tuple(sorted((s, c)))
        return (type_rel, "DIR", s, c)

    @staticmethod
    def _meme_paire(spec_a, s_a, c_a, spec_b, s_b, c_b):
        if spec_a["symetrique"] or spec_b["symetrique"]:
            return {s_a, c_a} == {s_b, c_b}
        return (s_a, c_a) == (s_b, c_b)

    def _conflits(self, type_rel, s, c, ignorer=None):
        """Contradictions entre le couple (type, paire) proposé et les relations vivantes."""
        spec = self._types[type_rel]
        conflits = []
        for rid, r in self._relations.items():
            if rid == ignorer or r["statut"] == "refutee":
                continue
            spec_r = self._types[r["type"]]
            if not self._meme_paire(spec, s, c, spec_r, r["source_id"], r["cible_id"]):
                continue
            raison = None
            if spec["negation_de"] == r["type"]:
                raison = "%s nie %s (même paire/orientation) : R=%s" % (type_rel, r["type"], rid)
            elif spec_r["negation_de"] == type_rel:
                raison = "%s existante est niée par %s : R=%s" % (r["type"], type_rel, rid)
            elif spec["negation_de"] in spec_r["entraine"]:
                raison = "%s implique %s sur cette paire ; %s la nie : R=%s" % (
                    r["type"], spec["negation_de"], type_rel, rid)
            elif spec_r["negation_de"] in spec["entraine"]:
                raison = "%s implique %s sur cette paire ; %s la nie : R=%s" % (
                    type_rel, spec_r["negation_de"], r["type"], rid)
            if raison:
                conflits.append({"relation": rid, "raison": raison})
        return conflits

    def _recalculer(self, rel):
        """Recalcule confiance (moyenne des preuves), documentation et empreinte."""
        ex = self._types[rel["type"]]["exigences"]
        nb_p = len(rel["preuves"])
        sources = {p["source"] for p in rel["preuves"]}
        manquants = []
        if nb_p < ex["nb_preuves_min"]:
            manquants.append("preuves : %d/%d" % (nb_p, ex["nb_preuves_min"]))
        if len(sources) < ex["sources_distinctes_min"]:
            manquants.append("sources distinctes : %d/%d" % (len(sources), ex["sources_distinctes_min"]))
        if ex["mecanisme_requis"] and not (rel.get("mecanisme") or "").strip():
            manquants.append("mécanisme explicite requis")
        rel["confiance"] = round(sum(p["confiance"] for p in rel["preuves"]) / nb_p, 3) if nb_p else 0.0
        rel["documentation"] = {"suffisante": not manquants, "manquants": manquants}
        rel["empreinte"] = _sha(_canon({k: rel[k] for k in CLEFS_EMPREINTE}))

    def _evenement(self, rel, operation, **details):
        """Ajoute un événement d'historique dans la chaîne de hachage (append-only)."""
        ev = {"index": len(rel["historique"]) + 1, "horodatage": _now(), "operation": operation}
        ev.update(details)
        prev = rel["historique"][-1]["hash"] if rel["historique"] else GENESE
        ev["hash"] = _sha(prev + _canon({k: v for k, v in ev.items() if k != "hash"}))
        rel["historique"].append(ev)

    # ---------- création ----------
    def ajouter(self, type_rel, id_source, id_cible, preuves, mecanisme=None,
                note=None, forcer=False):
        """Crée une relation (statut initial : hypothese). Refuse doublons,
        auto-relations, entrées inconnues, mécanisme manquant pour CAUSALITE,
        et contradictions (sauf forcer=True → statut « contested » tracé)."""
        if type_rel not in self._types:
            raise ErreurRelations("type de relation non déclaré : %r (types connus : %s)"
                                  % (type_rel, ", ".join(self.types_connus())))
        if not self._entree_existe(id_source):
            raise ErreurRelations("entrée source inconnue dans la mémoire e1 : %r" % (id_source,))
        if not self._entree_existe(id_cible):
            raise ErreurRelations("entrée cible inconnue dans la mémoire e1 : %r" % (id_cible,))
        if id_source == id_cible:
            raise ErreurRelations("auto-relation refusée (%s → %s)" % (id_source, id_cible))
        preuves_ok = _valider_preuves(preuves)
        if self._types[type_rel]["exigences"]["mecanisme_requis"] \
                and not (mecanisme or "").strip():
            raise ErreurRelations("mécanisme explicite obligatoire pour %s "
                                  "(distinguer causalité d'association)" % type_rel)
        note = str(note).strip() or None if note is not None else None
        cle = self._cle_paire(type_rel, id_source, id_cible)
        for r in self._relations.values():
            if r["_cle"] == cle:
                raise ErreurRelations("doublon refusé : %s (même type, même paire)" % r["id"])
        conflits = self._conflits(type_rel, id_source, id_cible)
        statut, contradictions = "hypothese", []
        if conflits:
            if not forcer:
                raise ContradictionDetectee(
                    "contradiction détectée : %d conflit(s) ; forcer=True pour enregistrer "
                    "en statut « contested »" % len(conflits), conflits)
            statut, contradictions = "contested", sorted({c["relation"] for c in conflits})
        rid = "R-%04d" % self._next
        self._next += 1
        rel = {"id": rid, "type": type_rel, "source_id": id_source, "cible_id": id_cible,
               "preuves": preuves_ok, "mecanisme": (str(mecanisme).strip() if mecanisme else None),
               "note": note, "statut": statut, "contradictions": contradictions,
               "historique": [], "_cle": cle}
        self._recalculer(rel)
        self._evenement(rel, "creation", type=type_rel, source_id=id_source,
                        cible_id=id_cible, nb_preuves=len(preuves_ok), statut=statut,
                        forcee=bool(conflits), contradictions=contradictions)
        self._relations[rid] = rel
        return rid

    # ---------- preuves ----------
    def ajouter_preuve(self, rid, description, source, confiance, date=None):
        rel = self._exiger(rid)
        if rel["statut"] == "refutee":
            raise ErreurRelations("relation réfutée (%s) : preuve refusée ; "
                                  "rouvrir() pour réexaminer" % rid)
        p = _valider_preuves([{"description": description, "source": source,
                               "confiance": confiance, "date": date}])[0]
        rel["preuves"].append(p)
        self._recalculer(rel)
        self._evenement(rel, "ajout_preuve",
                        preuve={"description": p["description"], "source": p["source"],
                                "confiance": p["confiance"], "date": p["date"]})
        return self.consulter(rid)

    # ---------- révision / validation / réfutation ----------
    def reviser(self, rid, type_rel=None, mecanisme=None, note=None, motif=None,
                source=None, forcer=False):
        """Révise type/mécanisme/note SANS détruire l'historique (avant/après tracés).
        Si les nouvelles exigences ne sont plus réunies, une relation validée
        redescend automatiquement en « hypothese » (perte de validité tracée)."""
        rel = self._exiger(rid)
        if not motif or not str(motif).strip():
            raise ErreurRelations("motif de révision obligatoire (traçabilité)")
        if not source or not str(source).strip():
            raise ErreurRelations("source de révision obligatoire (traçabilité)")
        # --- validations AVANT toute mutation ---
        nouveau_type = type_rel if type_rel is not None else rel["type"]
        if nouveau_type not in self._types:
            raise ErreurRelations("type de relation non déclaré : %r" % (nouveau_type,))
        meca_futur = str(mecanisme).strip() if mecanisme is not None else rel.get("mecanisme")
        if self._types[nouveau_type]["exigences"]["mecanisme_requis"] \
                and not (meca_futur or "").strip():
            raise ErreurRelations("mécanisme explicite obligatoire pour %s" % nouveau_type)
        conflits, cle = [], None
        if type_rel is not None and type_rel != rel["type"]:
            cle = self._cle_paire(type_rel, rel["source_id"], rel["cible_id"])
            for r in self._relations.values():
                if r["id"] != rid and r["_cle"] == cle:
                    raise ErreurRelations("doublon refusé : %s (même type, même paire)" % r["id"])
            conflits = self._conflits(type_rel, rel["source_id"], rel["cible_id"], ignorer=rid)
            if conflits and not forcer:
                raise ContradictionDetectee(
                    "contradiction détectée : %d conflit(s) ; forcer=True pour réviser "
                    "en statut « contested »" % len(conflits), conflits)
        # --- mutations ---
        avant = {"type": rel["type"], "mecanisme": rel["mecanisme"],
                 "note": rel["note"], "statut": rel["statut"]}
        if cle is not None:
            rel["type"] = type_rel
            rel["_cle"] = cle
            if conflits:
                rel["contradictions"] = sorted(set(rel["contradictions"])
                                               | {c["relation"] for c in conflits})
        if mecanisme is not None:
            rel["mecanisme"] = str(mecanisme).strip() or None
        if note is not None:
            rel["note"] = str(note).strip() or None
        self._recalculer(rel)
        if rel["statut"] == "validee" and not rel["documentation"]["suffisante"]:
            rel["statut"] = "hypothese"  # validité perdue : exigences non réunies
            self._recalculer(rel)
        if conflits and rel["statut"] in ("hypothese", "validee"):
            rel["statut"] = "contested"
            self._recalculer(rel)
        self._evenement(rel, "revision", motif=str(motif).strip(),
                        source=str(source).strip(), avant=avant,
                        apres={"type": rel["type"], "mecanisme": rel["mecanisme"],
                               "note": rel["note"], "statut": rel["statut"]})
        return self.consulter(rid)

    def _action_statut(self, rid, operation, statut_cible, motif, source,
                       interdits=(), motif_erreur=None):
        rel = self._exiger(rid)
        if rel["statut"] in interdits:
            raise ErreurRelations(motif_erreur or
                                  "opération %s refusée depuis le statut « %s »"
                                  % (operation, rel["statut"]))
        if not motif or not str(motif).strip():
            raise ErreurRelations("motif obligatoire (traçabilité)")
        if not source or not str(source).strip():
            raise ErreurRelations("source obligatoire (traçabilité)")
        rel["statut"] = statut_cible
        self._recalculer(rel)
        self._evenement(rel, operation, motif=str(motif).strip(), source=str(source).strip())
        return self.consulter(rid)

    def valider(self, rid, motif, source):
        """Valide une relation — REFUSÉ si documentation insuffisante ou
        contradiction active (jamais de causalité validée à moitié documentée)."""
        rel = self._exiger(rid)
        if rel["statut"] == "refutee":
            raise ErreurRelations("relation réfutée : rouvrir() avant validation")
        if rel["statut"] == "validee":
            raise ErreurRelations("relation déjà validée")
        if not rel["documentation"]["suffisante"]:
            raise ErreurRelations("documentation insuffisante : %s"
                                  % "; ".join(rel["documentation"]["manquants"]))
        actives = [c for c in rel["contradictions"]
                   if c in self._relations and self._relations[c]["statut"] != "refutee"]
        if actives:
            raise ErreurRelations("contradiction(s) active(s) avec %s : résoudre avant validation"
                                  % ", ".join(actives))
        return self._action_statut(rid, "validation", "validee", motif, source,
                                   interdits=("refutee", "validee"))

    def contester(self, rid, motif, source):
        if self._exiger(rid)["statut"] == "refutee":
            raise ErreurRelations("relation réfutée : rouvrir() avant contestation")
        return self._action_statut(rid, "contestation", "contested", motif, source,
                                   interdits=("refutee",))

    def refuter(self, rid, motif, source):
        """Réfute UNE relation — toutes les preuves antérieures sont CONSERVÉES."""
        rel = self._exiger(rid)
        avant = len(rel["preuves"])
        out = self._action_statut(rid, "refutation", "refutee", motif, source,
                                  interdits=("refutee",),
                                  motif_erreur="relation déjà réfutée")
        assert len(self._relations[rid]["preuves"]) == avant  # invariant : rien n'est effacé
        return out

    def rouvrir(self, rid, motif, source):
        if self._exiger(rid)["statut"] not in ("refutee", "contested"):
            raise ErreurRelations("rouverture réservée aux statuts « refutee »/« contested »")
        return self._action_statut(rid, "reouverture", "hypothese", motif, source)

    def resoudre_contradiction(self, rid_garde, rid_rejete, motif, source):
        """Résout une contradiction consignée en réfutant l'un des deux côtés."""
        rel = self._exiger(rid_garde)
        if rid_rejete not in rel["contradictions"]:
            raise ErreurRelations("%s n'est pas consigné en contradiction avec %s"
                                  % (rid_rejete, rid_garde))
        self.refuter(rid_rejete, "résolution de contradiction — " + str(motif).strip(), source)
        self._evenement(rel, "contradiction_resolue", rejetee=rid_rejete,
                        motif=str(motif).strip(), source=str(source).strip())
        return self.consulter(rid_garde)

    # ---------- consultation / recherche ----------
    def consulter(self, rid):
        return copy.deepcopy(self._exiger(rid))

    def chercher(self, id_entree=None, type_rel=None, statut=None, texte=None):
        res = []
        for rel in self._relations.values():
            if id_entree is not None and id_entree not in (rel["source_id"], rel["cible_id"]):
                continue
            if type_rel is not None and rel["type"] != type_rel:
                continue
            if statut is not None and rel["statut"] != statut:
                continue
            if texte is not None:
                blob = _canon({"note": rel["note"], "mecanisme": rel["mecanisme"],
                               "preuves": rel["preuves"]}).lower()
                if texte.lower() not in blob:
                    continue
            res.append(copy.deepcopy(rel))
        return res

    def relations_pertinentes(self, id_entree, incluses_refutees=False):
        """Relations touchant l'entrée, triées par score de LECTURE (heuristique
        déclarée : type puis statut) — PAS une mesure de vérité."""
        if not self._entree_existe(id_entree):
            raise ErreurRelations("entrée inconnue dans la mémoire e1 : %r" % (id_entree,))
        poids_type = {"CAUSALITE": 3, "DEPENDANCE": 2}
        poids_statut = {"validee": 3, "contested": 2, "hypothese": 1, "refutee": 0}
        res = []
        for rel in self._relations.values():
            if id_entree not in (rel["source_id"], rel["cible_id"]):
                continue
            if rel["statut"] == "refutee" and not incluses_refutees:
                continue
            copie = copy.deepcopy(rel)
            copie["score_lecture"] = (poids_type.get(rel["type"], 1)
                                      + poids_statut.get(rel["statut"], 0))
            res.append(copie)
        res.sort(key=lambda r: (-r["score_lecture"], r["id"]))
        return res

    # ---------- intégrité / cohérence ----------
    def verifier_integrite(self):
        problemes = []
        for rid in sorted(self._relations):
            rel = self._relations[rid]
            coeur = {k: rel.get(k) for k in CLEFS_EMPREINTE}
            if _sha(_canon(coeur)) != rel.get("empreinte"):
                problemes.append("%s : empreinte divergente (altération hors méthodes ?)" % rid)
            prev = GENESE
            for ev in rel["historique"]:
                if _sha(prev + _canon({k: v for k, v in ev.items() if k != "hash"})) \
                        != ev.get("hash"):
                    problemes.append("%s : chaîne d'historique rompue à l'événement %s"
                                     % (rid, ev.get("index")))
                prev = ev.get("hash")
            if [ev.get("index") for ev in rel["historique"]] != \
                    list(range(1, len(rel["historique"]) + 1)):
                problemes.append("%s : indices d'historique non séquentiels" % rid)
            if not self._entree_existe(rel["source_id"]) \
                    or not self._entree_existe(rel["cible_id"]):
                problemes.append("%s : entrée e1 manquante (%s → %s)"
                                 % (rid, rel["source_id"], rel["cible_id"]))
        vues = {}
        for rid, rel in self._relations.items():
            if rel["_cle"] in vues:
                problemes.append("doublon de clé : %s et %s" % (vues[rel["_cle"]], rid))
            vues[rel["_cle"]] = rid
        maxi = max((int(r["id"].split("-")[1]) for r in self._relations.values()), default=0)
        if self._next <= maxi:
            problemes.append("compteur d'identifiants incohérent (%d ≤ R-%04d)"
                             % (self._next, maxi))
        return {"ok": not problemes, "problemes": problemes,
                "relations_verifiees": len(self._relations)}

    @staticmethod
    def _cycle_canonique(chemin):
        corps = chemin[:-1]
        i = corps.index(min(corps))
        rot = corps[i:] + corps[:i]
        return list(rot + [rot[0]])

    def verifier_coherence(self):
        contradictions_actives = []
        for rid in sorted(self._relations):
            rel = self._relations[rid]
            if rel["statut"] == "refutee":
                continue
            actifs = [c for c in rel["contradictions"]
                      if c in self._relations and self._relations[c]["statut"] != "refutee"]
            if actifs:
                contradictions_actives.append({"relation": rid, "avec": actifs})
        graphe = {}
        for rel in self._relations.values():  # source DÉPEND DE cible
            if rel["type"] == "DEPENDANCE" and rel["statut"] != "refutee":
                graphe.setdefault(rel["source_id"], []).append(rel["cible_id"])
        cycles = set()

        def _dfs(depart, noeud, chemin):
            for suivant in graphe.get(noeud, []):
                if suivant == depart:
                    cycles.add(tuple(self._cycle_canonique(chemin + [depart])))
                elif suivant not in chemin:
                    _dfs(depart, suivant, chemin + [suivant])

        for depart in sorted(graphe):
            _dfs(depart, depart, [depart])
        causalites_non_documentees = [rid for rid in sorted(self._relations)
                                      if self._relations[rid]["type"] == "CAUSALITE"
                                      and self._relations[rid]["statut"] != "refutee"
                                      and not self._relations[rid]["documentation"]["suffisante"]]
        return {"ok": not (contradictions_actives or cycles),
                "contradictions_actives": contradictions_actives,
                "cycles_dependance": sorted(list(c) for c in cycles),
                "causalites_non_documentees": causalites_non_documentees}

    # ---------- statistiques / persistance ----------
    def nb(self):
        return len(self._relations)

    def stats(self):
        s = {"total": self.nb(), "par_type": {}, "par_statut": {}}
        for rel in self._relations.values():
            s["par_type"][rel["type"]] = s["par_type"].get(rel["type"], 0) + 1
            s["par_statut"][rel["statut"]] = s["par_statut"].get(rel["statut"], 0) + 1
        return s

    def exporter(self, chemin):
        corps = {"format": FORMAT, "nb_relations": self.nb(), "compteur": self._next,
                 "types": self._types,
                 "relations": {k: self._relations[k] for k in sorted(self._relations)}}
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
    def charger(cls, chemin, memoire):
        """Recharge une base de relations. Refuse tout fichier altéré (empreinte)."""
        doc = json.load(open(chemin, encoding="utf-8"))
        if doc.get("format") != FORMAT:
            raise ErreurRelations("format inattendu : %r (attendu %r)" % (doc.get("format"), FORMAT))
        corps = {k: doc[k] for k in ("format", "nb_relations", "compteur", "types", "relations")}
        if _sha(_canon(corps)) != doc.get("empreinte_contenu"):
            raise ErreurRelations("empreinte de contenu divergente — fichier altéré ou tronqué")
        if doc["nb_relations"] != len(doc["relations"]):
            raise ErreurRelations("compteur de relations incohérent")
        for code, spec in doc["types"].items():
            if not _exigences_valides(spec.get("exigences")):
                raise ErreurRelations("registre de types invalide pour %r" % code)
        obj = cls(memoire)
        obj._types = doc["types"]
        obj._relations = {k: v for k, v in doc["relations"].items()}
        for rel in obj._relations.values():  # normalisation round-trip JSON
            if isinstance(rel.get("_cle"), list):
                rel["_cle"] = tuple(rel["_cle"])
        obj._next = int(doc["compteur"])
        maxi = max((int(r["id"].split("-")[1]) for r in obj._relations.values()), default=0)
        if obj._next <= maxi:
            raise ErreurRelations("compteur d'identifiants incohérent après chargement")
        return obj
