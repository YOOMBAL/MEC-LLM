# -*- coding: utf-8 -*-
"""
MEC-LLM — ESPACE EXPÉRIMENTAL E · composant e6 v2 : MÉMOIRE DES DÉCISIONS
=========================================================================
Périmètre autorisé (mandat C10 du décideur) : continuité décisionnelle dans
ESPACE_EXP_E — aucun moteur gelé, aucun banc, aucun historique antérieur modifié.

Chaque décision comporte : identifiant unique ; date et cycle d'origine ;
contexte ; problème traité ; options examinées ; option retenue OU refus de
décider ; justification ; preuves associées (entrées e1 ou dictionnaires
sourcés) ; hypothèses utilisées ; niveau de confiance déclaré ; statut ;
empreinte des éléments justificatifs ; historique des modifications (e1,
append-only) ; décision de remplacement éventuelle ; auteur/origine ;
liens avec les décisions antérieures.

STATUTS et TRANSITIONS (une proposition n'est JAMAIS une décision approuvée) :
  appliquee → annulee | remplacee          (terminales : annulee, refusee, remplacee)
  provisoire → appliquee | refusee | annulee | remplacee
  en_attente → appliquee | provisoire | refusee | annulee | remplacee
  proposee  → refusee | annulee            (AUCUNE transformation automatique en
                                            décision appliquée — l'accord du
                                            décideur serait consigné comme une
                                            NOUVELLE décision citant la proposition)
Toute modification produit une nouvelle VERSION traçable (historique e1,
avant/après) ; une décision n'est jamais effacée pour être remplacée.
Décisions legacy (format 1.0) : conservées telles quelles, champs manquants
renvoyés par défaut — jamais réécrites silencieusement.
Le journal d'exécution des cycles refuse la double exécution à empreinte
identique (les cycles ne passent pas deux fois inaperçus).

LIMITES : le registre consigne et vérifie des empreintes déclarées ; les
propositions restent des propositions tant que le décideur n'a pas statué.
"""
import copy, hashlib, json, os, re, datetime

from memoire_connaissances_e1 import MemoireConnaissances

FORMAT = "MEC-LLM-decisions-E/2.0"
STATUTS = {"appliquee", "provisoire", "proposee", "refusee", "annulee",
           "remplacee", "en_attente"}
TRANSITIONS = {
    "appliquee": {"annulee", "remplacee"},
    "provisoire": {"appliquee", "refusee", "annulee", "remplacee"},
    "en_attente": {"appliquee", "provisoire", "refusee", "annulee", "remplacee"},
    "proposee": {"refusee", "annulee"},   # jamais « appliquee » : point d'arrêt
    "refusee": set(),
    "annulee": set(),
    "remplacee": set(),
}
TYPES = {"technique", "correctif", "proposition_decideur"}
STATUTS_CREATION = {"appliquee", "provisoire", "en_attente"}
MOTIF_SHA256 = re.compile(r"^[0-9a-f]{64}$")
CHAMPS_DECISION = ("description", "composant", "type", "justification", "contexte",
                   "probleme", "options", "option_retenue", "refus_de_decider",
                   "hypotheses_utilisees", "preuves", "confiance", "statut",
                   "empreintes_fichiers", "auteur", "cycle_origine", "date_creation",
                   "liens", "remplace", "remplace_par", "version")


def _now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds") + "Z"


def _canon(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False)


def _sha(texte):
    return hashlib.sha256(texte.encode("utf-8")).hexdigest()


class ErreurDecisions(ValueError):
    """Erreur de validation du registre des décisions."""


def _valider_preuves(preuves, memoire):
    """Preuves : identifiants d'entrées e1 existantes OU dictionnaires sourcés."""
    if preuves is None:
        return []
    if not isinstance(preuves, list):
        raise ErreurDecisions("preuves doit être une liste")
    out = []
    for p in preuves:
        if isinstance(p, str):
            if p not in memoire._entries:
                raise ErreurDecisions("preuve inconnue dans la mémoire e1 : %r" % (p,))
            out.append({"entree": p})
        elif isinstance(p, dict):
            if not isinstance(p.get("description"), str) or not p["description"].strip():
                raise ErreurDecisions("preuve dictionnaire : description obligatoire")
            if not isinstance(p.get("source"), str) or not p["source"].strip():
                raise ErreurDecisions("preuve dictionnaire : source obligatoire")
            out.append({"description": p["description"].strip(),
                        "source": p["source"].strip(),
                        "empreinte": p.get("empreinte")})
        else:
            raise ErreurDecisions("preuve invalide : %r" % (p,))
    return out


def _cycles_canoniques(graphe):
    """Cycles canoniques d'un graphe de dépendance (détection, pas de crash)."""
    cycles = set()

    def dfs(depart, noeud, chemin):
        for suivant in sorted(graphe.get(noeud, [])):
            if suivant == depart:
                corps = chemin
                i = corps.index(min(corps))
                cycles.add(tuple(corps[i:] + corps[:i]))
            elif suivant not in chemin:
                dfs(depart, suivant, chemin + [suivant])

    for depart in sorted(graphe):
        dfs(depart, depart, [depart])
    return sorted(list(c) for c in cycles)


class RegistreDecisions:
    """Mémoire des décisions avec preuves, versions et transitions (e6 v2)."""

    def __init__(self, memoire):
        if not isinstance(memoire, MemoireConnaissances):
            raise ErreurDecisions("e6 exige une MemoireConnaissances (e1) comme support")
        self._memoire = memoire
        self._decisions = {}
        self._cycles_exec = {}
        self._next = 1

    # ---------- enregistrement ----------
    def enregistrer_decision(self, description, composant, type_decision, motif,
                             empreintes_fichiers, source, confiance=0.9,
                             statut="appliquee", contexte=None, probleme=None,
                             options=None, option_retenue=None, refus_de_decider=False,
                             hypotheses_utilisees=None, preuves=None, cycle=None,
                             liens=None, auteur="agent"):
        """Crée une décision complète (version 1). statut ∈ {appliquee (empreintes
        obligatoires), provisoire, en_attente} ; proposee passe par
        proposer_au_decideur ; refusee/remplacee/annulee s'obtiennent par transition."""
        if statut not in STATUTS_CREATION:
            raise ErreurDecisions("statut de création invalide : %r (créables : %s ; "
                                  "proposee via proposer_au_decideur ; refusee/remplacee/"
                                  "annulee via transitions)" % (statut, sorted(STATUTS_CREATION)))
        return self._enregistrer(description, composant, type_decision, motif,
                                 empreintes_fichiers, source, confiance=confiance,
                                 statut=statut, contexte=contexte, probleme=probleme,
                                 options=options, option_retenue=option_retenue,
                                 refus_de_decider=refus_de_decider,
                                 hypotheses_utilisees=hypotheses_utilisees,
                                 preuves=preuves, cycle=cycle, liens=liens, auteur=auteur)

    def _enregistrer(self, description, composant, type_decision, motif,
                     empreintes_fichiers, source, confiance=0.9, statut="appliquee",
                     contexte=None, probleme=None, options=None, option_retenue=None,
                     refus_de_decider=False, hypotheses_utilisees=None, preuves=None,
                     cycle=None, liens=None, auteur="agent"):
        if not isinstance(description, str) or not description.strip():
            raise ErreurDecisions("description obligatoire")
        if not isinstance(composant, str) or not composant.strip():
            raise ErreurDecisions("composant obligatoire")
        if type_decision not in TYPES:
            raise ErreurDecisions("type de décision invalide : %r (attendus : %s)"
                                  % (type_decision, sorted(TYPES)))
        if not motif or not str(motif).strip():
            raise ErreurDecisions("justification obligatoire (traçabilité)")
        if not source or not str(source).strip():
            raise ErreurDecisions("source/auteur obligatoire (traçabilité)")
        if statut == "appliquee":
            if not isinstance(empreintes_fichiers, dict) or not empreintes_fichiers:
                raise ErreurDecisions("empreintes de fichiers obligatoires pour une "
                                      "décision appliquée")
            for chemin, empreinte in empreintes_fichiers.items():
                if not MOTIF_SHA256.match(str(empreinte)):
                    raise ErreurDecisions("empreinte SHA-256 invalide pour %r" % (chemin,))
        empreintes = {str(k): str(v) for k, v in (empreintes_fichiers or {}).items()}
        if not isinstance(confiance, (int, float)) or isinstance(confiance, bool) \
                or not (0.0 <= float(confiance) <= 1.0):
            raise ErreurDecisions("confiance dans [0,1]")
        if option_retenue is not None and refus_de_decider:
            raise ErreurDecisions("« option_retenue » et « refus_de_decider » sont exclusifs")
        if refus_de_decider and not (options or option_retenue is None):
            pass  # refus explicite documenté dans la justification
        preuves_ok = _valider_preuves(preuves, self._memoire)
        liens = self._valider_liens(liens, autoriser_inexistants=False)
        description = description.strip()
        contenu = {"registre": "e6", "version": 1,
                   "description": description,
                   "composant": composant.strip(),
                   "type": type_decision,
                   "justification": str(motif).strip(),
                   "contexte": (contexte.strip() if isinstance(contexte, str) and contexte.strip()
                                else description),
                   "probleme": (probleme.strip() if isinstance(probleme, str) and probleme.strip()
                                else description),
                   "options": [str(o).strip() for o in (options or []) if str(o).strip()],
                   "option_retenue": (str(option_retenue).strip() if option_retenue else None),
                   "refus_de_decider": bool(refus_de_decider),
                   "hypotheses_utilisees": [str(h).strip() for h in (hypotheses_utilisees or [])
                                            if str(h).strip()],
                   "preuves": preuves_ok,
                   "confiance": round(float(confiance), 3),
                   "statut": statut,
                   "empreintes_fichiers": empreintes,
                   "auteur": str(source).strip(),
                   "cycle_origine": (str(cycle).strip() if cycle else None),
                   "date_creation": _now(),
                   "liens": liens,
                   "remplace": None, "remplace_par": None}
        eid = self._memoire.ajouter("decision", contenu, str(source).strip(),
                                    float(confiance), statut="hypothese")
        did = "D-%04d" % self._next
        self._next += 1
        self._decisions[did] = {"id": did, "id_entree": eid, "statut": statut,
                                "version": 1, "date": _now()}
        return did

    def proposer_au_decideur(self, description, options, motif, source, confiance=0.9,
                             cycle=None, liens=None, contexte=None, probleme=None):
        """Proposition soumise au décideur : statut « proposee » — jamais une
        décision approuvée, jamais transformée automatiquement."""
        if not isinstance(options, list) or not options \
                or not all(isinstance(o, str) and o.strip() for o in options):
            raise ErreurDecisions("options obligatoires (chaînes non vides)")
        did = self._enregistrer(description, "decideur", "proposition_decideur",
                                motif, {}, source, confiance=confiance,
                                statut="proposee", options=options,
                                cycle=cycle, liens=liens, contexte=contexte,
                                probleme=probleme)
        return did

    def _valider_liens(self, liens, autoriser_inexistants):
        if liens is None:
            return []
        if not isinstance(liens, list):
            raise ErreurDecisions("liens doit être une liste d'identifiants D-xxxx")
        liens_ok = []
        for lien in liens:
            if not isinstance(lien, str) or not lien.strip():
                raise ErreurDecisions("lien invalide : %r" % (lien,))
            lien = lien.strip()
            if not autoriser_inexistants and lien not in self._decisions:
                raise ErreurDecisions("lien vers décision inconnue : %r" % (lien,))
            liens_ok.append(lien)
        return liens_ok

    # ---------- consultation ----------
    def _entree(self, did):
        reg = self._decisions.get(did)
        if reg is None:
            raise ErreurDecisions("décision inconnue : %r" % (did,))
        try:
            return self._memoire.consulter(reg["id_entree"]), reg
        except KeyError:
            raise ErreurDecisions("%s : entrée e1 manquante %s (corruption)"
                                  % (did, reg["id_entree"]))

    def consulter(self, did):
        entree, reg = self._entree(did)
        contenu = entree["contenu"]
        return {"id": did, "id_entree": reg["id_entree"],
                "date_registre": reg["date"],
                # champs imposés par le mandat (défauts pour les décisions legacy)
                "description": contenu.get("description"),
                "composant": contenu.get("composant"),
                "type": contenu.get("type"),
                "contexte": contenu.get("contexte"),
                "probleme": contenu.get("probleme"),
                "options": contenu.get("options", []),
                "option_retenue": contenu.get("option_retenue"),
                "refus_de_decider": contenu.get("refus_de_decider", False),
                "justification": contenu.get("justification"),
                "preuves": contenu.get("preuves", []),
                "hypotheses_utilisees": contenu.get("hypotheses_utilisees", []),
                "confiance": contenu.get("confiance"),
                "statut": contenu.get("statut", reg["statut"]),  # legacy : registre
                "empreintes_fichiers": contenu.get("empreintes_fichiers", {}),
                "version": contenu.get("version", 1),
                "auteur": contenu.get("auteur"),
                "cycle_origine": contenu.get("cycle_origine"),
                "date_creation": contenu.get("date_creation"),
                "liens": contenu.get("liens", []),
                "remplace": contenu.get("remplace"),
                "remplace_par": contenu.get("remplace_par"),
                "legacy": "statut" not in contenu,
                "contenu": copy.deepcopy(contenu),
                "statut_entree": entree["statut"],
                "historique": copy.deepcopy(entree["historique"])}

    # ---------- révision (nouvelle version traçable) ----------
    def reviser_decision(self, did, motif, source, **champs):
        """Modifie des champs → NOUVELLE VERSION traçable (historique e1).
        Champs modifiables : description, contexte, probleme, options,
        option_retenue, refus_de_decider, justification, hypotheses_utilisees,
        preuves, liens, confiance, empreintes_fichiers, auteur, cycle_origine.
        Le statut ne se change QUE par les méthodes de transition."""
        entree, reg = self._entree(did)
        if not motif or not str(motif).strip() or not source or not str(source).strip():
            raise ErreurDecisions("motif et source obligatoires (traçabilité)")
        if reg["statut"] in ("annulee", "remplacee", "refusee"):
            raise ErreurDecisions("décision %s en statut terminal « %s » : révision refusée"
                                  % (did, reg["statut"]))
        modifiables = {"description", "contexte", "probleme", "options", "option_retenue",
                       "refus_de_decider", "justification", "hypotheses_utilisees",
                       "preuves", "liens", "confiance", "empreintes_fichiers",
                       "auteur", "cycle_origine"}
        inconnus = set(champs) - modifiables
        if inconnus or not champs:
            raise ErreurDecisions("champs invalides : %s (modifiables : %s)"
                                  % (sorted(inconnus) or "aucun", sorted(modifiables)))
        contenu = copy.deepcopy(entree["contenu"])
        for cle, valeur in champs.items():
            if cle == "preuves":
                contenu["preuves"] = _valider_preuves(valeur, self._memoire)
            elif cle == "liens":
                contenu["liens"] = self._valider_liens(valeur, autoriser_inexistants=False)
            elif cle == "empreintes_fichiers":
                if not isinstance(valeur, dict):
                    raise ErreurDecisions("empreintes_fichiers doit être un dict")
                for chemin, empreinte in valeur.items():
                    if not MOTIF_SHA256.match(str(empreinte)):
                        raise ErreurDecisions("empreinte SHA-256 invalide pour %r" % (chemin,))
                contenu["empreintes_fichiers"] = {str(k): str(v) for k, v in valeur.items()}
            elif cle == "confiance":
                if not isinstance(valeur, (int, float)) or isinstance(valeur, bool) \
                        or not (0.0 <= float(valeur) <= 1.0):
                    raise ErreurDecisions("confiance dans [0,1]")
                contenu["confiance"] = round(float(valeur), 3)
            elif cle in ("options", "hypotheses_utilisees"):
                contenu[cle] = [str(v).strip() for v in (valeur or []) if str(v).strip()]
            else:
                contenu[cle] = (str(valeur).strip() if isinstance(valeur, str) else valeur)
        contenu["version"] = contenu.get("version", 1) + 1
        if "statut" not in contenu:  # décision legacy : migration traçable au format v2
            contenu["statut"] = reg["statut"]
            contenu.setdefault("date_creation", reg["date"])
            contenu.setdefault("auteur", entree["source"])
            for champ in CHAMPS_DECISION:
                contenu.setdefault(champ, [] if champ in ("options", "options_examined",
                                                          "hypotheses_utilisees", "preuves",
                                                          "liens") else None)
            contenu.setdefault("options", [])
            contenu.setdefault("hypotheses_utilisees", [])
            contenu.setdefault("preuves", [])
            contenu.setdefault("liens", [])
            contenu.setdefault("empreintes_fichiers", {})
        self._memoire.reviser(reg["id_entree"], contenu=contenu,
                              motif=str(motif).strip(), source=str(source).strip())
        reg["version"] = contenu["version"]
        return self.consulter(did)

    # ---------- transitions de statut ----------
    def _changer_statut(self, did, cible, motif, source, extra=None):
        entree, reg = self._entree(did)
        if cible not in TRANSITIONS.get(reg["statut"], set()):
            raise ErreurDecisions("transition refusée : %s → %s (statut actuel « %s »)"
                                  % (reg["statut"], cible, reg["statut"]))
        if not motif or not str(motif).strip() or not source or not str(source).strip():
            raise ErreurDecisions("motif et source obligatoires (traçabilité)")
        contenu = copy.deepcopy(entree["contenu"])
        contenu["statut"] = cible
        contenu["version"] = contenu.get("version", 1) + 1
        if extra:
            contenu.update(extra)
        self._memoire.reviser(reg["id_entree"], contenu=contenu,
                              motif="transition %s → %s : %s"
                              % (reg["statut"], cible, str(motif).strip()),
                              source=str(source).strip())
        reg["statut"] = cible
        reg["version"] = contenu["version"]
        return self.consulter(did)

    def confirmer(self, did, empreintes_fichiers, source, motif=None):
        """provisoire/en_attente → appliquee (empreintes obligatoires)."""
        if not isinstance(empreintes_fichiers, dict) or not empreintes_fichiers:
            raise ErreurDecisions("empreintes de fichiers obligatoires pour confirmer")
        for chemin, empreinte in empreintes_fichiers.items():
            if not MOTIF_SHA256.match(str(empreinte)):
                raise ErreurDecisions("empreinte SHA-256 invalide pour %r" % (chemin,))
        return self._changer_statut(did, "appliquee", motif or "confirmation",
                                    source, extra={str(k): str(v)
                                                   for k, v in empreintes_fichiers.items()})

    def refuser(self, did, motif, source):
        """proposee/provisoire/en_attente → refusee (trace conservée)."""
        return self._changer_statut(did, "refusee", motif, source)

    def annuler(self, did, motif, source):
        """appliquee/provisoire/proposee/en_attente → annulee (trace conservée)."""
        entree, reg = self._entree(did)
        if reg["statut"] in ("annulee",):
            raise ErreurDecisions("décision déjà annulée (%s)" % did)
        if "annulation" in entree["contenu"]:
            raise ErreurDecisions("annulation déjà tracée (%s)" % did)
        extra = {"annulation": {"motif": str(motif).strip(), "date": _now()}}
        return self._changer_statut(did, "annulee", motif, source, extra=extra)

    def remplacer(self, did, nouveau_did, motif, source):
        """did → remplacee (remplace_par=nouveau) ; nouveau → remplace=did.
        Rien n'est effacé : les deux décisions restent consultables."""
        entree, reg = self._entree(did)
        if nouveau_did not in self._decisions:
            raise ErreurDecisions("décision de remplacement inconnue : %r" % (nouveau_did,))
        if nouveau_did == did:
            raise ErreurDecisions("auto-remplacement refusé")
        entree_n, _ = self._entree(nouveau_did)
        if entree_n["contenu"].get("remplace") is not None \
                and entree_n["contenu"]["remplace"] != did:
            raise ErreurDecisions("%s remplace déjà %s" % (nouveau_did,
                                                           entree_n["contenu"]["remplace"]))
        self._changer_statut(did, "remplacee", motif, source,
                             extra={"remplace_par": nouveau_did})
        contenu_n = copy.deepcopy(entree_n["contenu"])
        contenu_n["remplace"] = did
        contenu_n["version"] = contenu_n.get("version", 1) + 1
        self._memoire.reviser(self._decisions[nouveau_did]["id_entree"],
                              contenu=contenu_n,
                              motif="remplace %s : %s" % (did, str(motif).strip()),
                              source=str(source).strip())
        self._decisions[nouveau_did]["version"] = contenu_n["version"]
        return self.consulter(did)

    # ---------- journal d'exécution des cycles ----------
    def enregistrer_execution_cycle(self, cycle, resume, empreinte_cycle):
        """Consigne l'exécution d'un cycle. Même empreinte pour le même cycle
        = double exécution REFUSÉE ; nouvelle empreinte = nouvelle exécution
        tracée (le cycle a changé entre-temps)."""
        if not isinstance(cycle, str) or not cycle.strip():
            raise ErreurDecisions("identifiant de cycle obligatoire")
        if not MOTIF_SHA256.match(str(empreinte_cycle)):
            raise ErreurDecisions("empreinte de cycle invalide (64 hex)")
        cycle = cycle.strip()
        executions = self._cycles_exec.setdefault(cycle, [])
        if any(e["empreinte"] == empreinte_cycle for e in executions):
            raise ErreurDecisions("cycle %s déjà exécuté avec cette empreinte "
                                  "(double exécution refusée)" % cycle)
        execution = {"resume": str(resume).strip(), "empreinte": empreinte_cycle,
                     "date": _now()}
        executions.append(execution)
        return dict(execution)

    def executions_de_cycle(self, cycle):
        return copy.deepcopy(self._cycles_exec.get(cycle, []))

    def cycles_executes(self):
        return sorted(self._cycles_exec)

    # ---------- liste / attentes ----------
    def decisions_par_statut(self, statut=None):
        return [did for did, reg in sorted(self._decisions.items())
                if statut is None or reg["statut"] == statut]

    def en_attente_decideur(self):
        return self.decisions_par_statut("proposee")

    # ---------- cohérence (liens, cycles de dépendance) ----------
    def verifier_coherence(self):
        problemes, graphe = [], {}
        for did in sorted(self._decisions):
            entree, _ = self._entree(did)
            for lien in entree["contenu"].get("liens", []):
                if lien not in self._decisions:
                    problemes.append("%s : lien vers décision inconnue %s" % (did, lien))
                else:
                    graphe.setdefault(did, []).append(lien)
            remplace_par = entree["contenu"].get("remplace_par")
            if remplace_par is not None and remplace_par not in self._decisions:
                problemes.append("%s : remplace_par inconnu %s" % (did, remplace_par))
            remplace = entree["contenu"].get("remplace")
            if remplace is not None and remplace not in self._decisions:
                problemes.append("%s : remplace inconnu %s" % (did, remplace))
        cycles = _cycles_canoniques(graphe)
        if cycles:
            problemes.extend("cycle de dépendance entre décisions : %s" % " → ".join(c)
                             for c in cycles)
        return {"ok": not problemes, "problemes": problemes, "cycles": cycles}

    # ---------- intégrité ----------
    def verifier_integrite(self):
        problemes = []
        for did in sorted(self._decisions):
            reg = self._decisions[did]
            try:
                entree = self._memoire.consulter(reg["id_entree"])
            except KeyError:
                problemes.append("%s : entrée e1 manquante %s" % (did, reg["id_entree"]))
                continue
            if entree["type"] != "decision":
                problemes.append("%s : entrée %s de type %s inattendu"
                                 % (did, reg["id_entree"], entree["type"]))
            contenu = entree["contenu"]
            if "statut" in contenu and contenu["statut"] != reg["statut"]:
                problemes.append("%s : statut du registre (%s) ≠ statut de l'entrée (%s)"
                                 % (did, reg["statut"], contenu["statut"]))
            if contenu.get("version", 1) != reg.get("version", 1):
                problemes.append("%s : version du registre (%s) ≠ version de l'entrée (%s)"
                                 % (did, reg.get("version"), contenu.get("version")))
            if reg["statut"] == "annulee" and "annulation" not in contenu:
                problemes.append("%s : annulation non tracée dans l'entrée e1" % did)
            for preuve in contenu.get("preuves", []):
                if "entree" in preuve and preuve["entree"] not in self._memoire._entries:
                    problemes.append("%s : preuve e1 manquante %s" % (did, preuve["entree"]))
            for chemin, empreinte in contenu.get("empreintes_fichiers", {}).items():
                if not os.path.isfile(chemin):
                    problemes.append("%s : fichier non trouvé (%s) — vérification de "
                                     "preuve impossible" % (did, chemin))
                    continue
                reel = hashlib.sha256(open(chemin, "rb").read()).hexdigest()
                if reel != empreinte:
                    problemes.append("%s : fichier évolué depuis la décision (%s) — "
                                     "information, pas une erreur" % (did, chemin))
        if self._next <= max((int(d.split("-")[1]) for d in self._decisions), default=0):
            problemes.append("compteur d'identifiants incohérent")
        return {"ok": not any(("manquante" in p or "inattendu" in p or "incohérent" in p
                               or "non tracée" in p or "≠" in p or "corruption" in p)
                              for p in problemes),
                "problemes": problemes, "decisions": len(self._decisions)}

    # ---------- persistance ----------
    def nb(self):
        return len(self._decisions)

    def exporter(self, chemin):
        corps = {"format": FORMAT, "compteur": self._next,
                 "decisions": {k: self._decisions[k] for k in sorted(self._decisions)},
                 "cycles_exec": {k: self._cycles_exec[k] for k in sorted(self._cycles_exec)}}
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
        """Recharge un registre (formats 1.0 legacy et 2.0). Refuse tout fichier
        altéré ou incomplet — jamais de réparation automatique."""
        doc = json.load(open(chemin, encoding="utf-8"))
        fmt = doc.get("format")
        if fmt == "MEC-LLM-decisions-E/1.0":
            cles = ("format", "compteur", "decisions")
        elif fmt == FORMAT:
            cles = ("format", "compteur", "decisions", "cycles_exec")
        else:
            raise ErreurDecisions("format inattendu : %r (attendu 1.0 ou %r)"
                                  % (fmt, FORMAT))
        for cle in cles:
            if cle not in doc:
                raise ErreurDecisions("fichier incomplet : clé « %s » absente" % cle)
        corps = {k: doc[k] for k in cles}
        if _sha(_canon(corps)) != doc.get("empreinte_contenu"):
            raise ErreurDecisions("empreinte de contenu divergente — fichier altéré ou tronqué")
        obj = cls(memoire)
        obj._decisions = doc["decisions"]
        if fmt == FORMAT:
            obj._cycles_exec = doc["cycles_exec"]
        obj._next = int(doc["compteur"])
        maxi = max((int(d.split("-")[1]) for d in obj._decisions), default=0)
        if obj._next <= maxi:
            raise ErreurDecisions("compteur d'identifiants incohérent après chargement")
        return obj
