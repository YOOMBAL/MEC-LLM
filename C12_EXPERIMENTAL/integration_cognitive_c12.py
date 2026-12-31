# -*- coding: utf-8 -*-
"""C12 — INTÉGRATION COGNITIVE (couche au-dessus de e1–e7, SANS les remplacer).

Question scientifique (mandat §3) : MEC-LLM peut-il utiliser des connaissances
qu'il possède déjà pour comprendre une situation nouvelle, construire un
raisonnement, produire une réponse justifiée et reconnaître ses propres limites ?

Position honnête : ce module ne confond JAMAIS
  - stockage (e1/e7) et récupération (e7) avec compréhension (structuration
    justifiée d'une situation) ;
  - association (e2 ASSOCIATION) et causalité (e2 CAUSALITE — déduite UNIQUEMENT
    avec documentation suffisante) ;
  - hypothèse (statut e1) et fait validé (conversion interdite par construction) ;
  - pertinence de récupération et vérité ;
  - une capacité programmée et une capacité réellement démontrée (les verdicts
    sont portés par les campagnes/évaluateur, pas par la présence du code).

Composants (séparés et testables, mandat §4) :
  - ComprehensionSituation  (§4.1) ;  Raisonnement (§4.3) ;  MoteurDeduction
  (§4.4) ;  MoteurCognitif (§4.2/4.5/4.6/4.7) ;  creer_conditions (§6).
"""
import copy
import re
from fractions import Fraction

NIVEAUX = ("fait_enregistre", "hypothese", "fait_verifie", "deduction",
           "supposition", "conclusion_provisoire", "conclusion")
MODALITES = ("informations_insuffisantes", "plusieurs_explications_possibles",
             "contradiction_non_resolue", "conclusion_provisoire",
             "aucune_conclusion_justifiee", "conclusion")
TYPES_FRAGMENTS = ("OBJET", "FAIT", "PROPRIETE", "EVENEMENT", "CONTRAINTE",
                   "TEMPORALITE", "PRED", "QUESTION", "AMBIGU", "INCONNU", "CONFLIT")
_RE_FRAG = re.compile(r"^([A-Z]+)\s*:\s*(.+)$")
MOTS_VIDES = {"les", "des", "une", "aux", "par", "pour", "avec", "dans", "est",
              "sont", "que", "qui", "pas", "mais", "tout", "tous", "chez", "leur",
              "donc", "alors", "cette", "cet", "comme", "entre", "sans", "sous",
              "plus", "elle", "eux", "nous", "vous", "ils", "elles", "son", "ses",
              "nos", "vos", "sur", "lui", "mon", "ton", "ont", "etre", "avoir",
              "faits", "peut", "doit"}


class ErreurCognitif(Exception):
    """Violation d'une garde cognitive (invention, règle inexistante…)."""


# ------------------------------------------------------------------ prédicats
def _pred(texte):
    """Parse « nom(a,b,c) » → (nom, (a, b, c))."""
    texte = str(texte).strip()
    if "(" not in texte or not texte.endswith(")"):
        raise ErreurCognitif("prédicat mal formé : %r" % texte)
    nom, rest = texte.split("(", 1)
    args = tuple(a.strip() for a in rest[:-1].split(","))
    return nom.strip(), args


def _est_pattern(args):
    return any(str(a).startswith("?") for a in args)


def _unifier(pattern_args, fait_args, liens=None):
    """Unifie les args d'un pattern (variables ?X) avec ceux d'un fait."""
    liens = dict(liens or {})
    for p, f in zip(pattern_args, fait_args):
        p = str(p)
        if p.startswith("?"):
            if p in liens and liens[p] != f:
                return None
            liens[p] = f
        elif p != f:
            return None
    return liens


def _instantier(pattern, liens):
    nom, args = pattern
    return (nom, tuple(liens.get(str(a), a) for a in args))


def _cle(fait):
    nom, args = fait
    return "%s(%s)" % (nom, ",".join(args))


# --------------------------------------------- §4.1 compréhension d'une situation
class ComprehensionSituation:
    """Fragments typés ligne par ligne → structure exploitable. Chaque entrée
    porte son fragment d'origine (aucune invention possible). Les inconnues
    restent inconnues ; les ambiguïtés gardent leurs lectures concurrentes."""

    def __init__(self, identifiant, texte, objectif=None):
        if not isinstance(texte, str) or not texte.strip():
            raise ErreurCognitif("situation vide")
        self.identifiant = identifiant
        self.objectif = objectif
        self.elements = []
        for numero, brut in enumerate(l.strip() for l in texte.splitlines()
                                      if l.strip()):
            m = _RE_FRAG.match(brut)
            if not m:
                raise ErreurCognitif(
                    "fragment sans type explicite (situation %s, ligne %d) : %r"
                    % (identifiant, numero + 1, brut))
            type_frag, contenu = m.group(1), m.group(2).strip()
            if type_frag not in TYPES_FRAGMENTS:
                raise ErreurCognitif("type de fragment inconnu : %r" % type_frag)
            self.elements.append({"type": type_frag, "contenu": contenu,
                                  "fragment": brut, "ligne": numero + 1})
        self.objets = [e for e in self.elements if e["type"] == "OBJET"]
        self.faits = [e for e in self.elements if e["type"] in ("FAIT", "PRED")]
        self.proprietes = [e for e in self.elements if e["type"] == "PROPRIETE"]
        self.evenements = [e for e in self.elements if e["type"] == "EVENEMENT"]
        self.contraintes = [e for e in self.elements if e["type"] == "CONTRAINTE"]
        self.temporalite = [e for e in self.elements if e["type"] == "TEMPORALITE"]
        self.inconnues = [e for e in self.elements if e["type"] == "INCONNU"]
        self.ambiguites = []
        for e in self.elements:
            if e["type"] == "AMBIGU":
                lectures = [l.strip() for l in e["contenu"].split("|")]
                if len(lectures) < 2:
                    raise ErreurCognitif("fragment AMBIGU sans deux lectures : %r"
                                         % e["contenu"])
                self.ambiguites.append({"fragment": e["fragment"],
                                        "lectures": lectures})
        self.conflits_declares = [e for e in self.elements if e["type"] == "CONFLIT"]
        self.questions = [e for e in self.elements if e["type"] == "QUESTION"]
        self.predicats_situes = []
        for e in self.faits + self.contraintes:
            if e["contenu"].endswith(")") and "(" in e["contenu"]:
                self.predicats_situes.append({"predicat": _pred(e["contenu"]),
                                              "fragment": e["fragment"]})
        assert all(e["fragment"] for e in self.elements)  # anti-invention

    def cible(self):
        if not self.questions:
            return None
        contenu = self.questions[0]["contenu"].rstrip("?").strip()
        if "(" in contenu and contenu.endswith(")"):
            return {"predicat": _pred(contenu),
                    "fragment": self.questions[0]["fragment"]}
        return {"predicat": None, "fragment": self.questions[0]["fragment"]}

    def representer(self):
        return {"identifiant": self.identifiant, "objectif": self.objectif,
                "elements": len(self.elements),
                "objets": [e["contenu"] for e in self.objets],
                "faits": [e["fragment"] for e in self.faits],
                "proprietes": [e["contenu"] for e in self.proprietes],
                "evenements": [e["contenu"] for e in self.evenements],
                "contraintes": [e["contenu"] for e in self.contraintes],
                "temporalite": [e["contenu"] for e in self.temporalite],
                "inconnues": [e["contenu"] for e in self.inconnues],
                "ambiguites": self.ambiguites,
                "contradictions_declarees": [e["contenu"]
                                             for e in self.conflits_declares],
                "cible": self.cible(),
                "justifications": {str(e["ligne"]): e["fragment"]
                                   for e in self.elements},
                "aucune_invention": True}


# ------------------------------------------------------- §4.3 raisonnement tracé
class Raisonnement:
    """Étapes : prémisses, connaissances, règle (id+version), inférence, niveau.
    Conclusion rejouable depuis ses prémisses ; certitude plafonnée."""

    def __init__(self, situation_id, faits_initiaux=None):
        self.situation_id = situation_id
        self.faits_initiaux = list(faits_initiaux or [])
        self.etapes = []
        self.refus = []
        self.conclusion = None

    def ajouter_etape(self, premisses, connaissances, regle, version, inference,
                      niveau):
        self.etapes.append({"index": len(self.etapes) + 1,
                            "premisses": list(premisses),
                            "connaissances": copy.deepcopy(connaissances),
                            "regle": regle, "version_regle": version,
                            "inference": _cle(inference), "fait": inference,
                            "niveau": niveau})
        return self.etapes[-1]

    def ajouter_refus(self, regle, motif):
        self.refus.append({"regle": regle, "motif": motif})

    def conclure(self, fait, niveau):
        if niveau not in NIVEAUX:
            raise ErreurCognitif("niveau de conclusion inconnu : %r" % niveau)
        self.conclusion = {"fait": fait, "cle": _cle(fait), "niveau": niveau,
                           "nb_etapes": len(self.etapes)}
        return self.conclusion

    def rejouer(self, faits_initiaux, moteur):
        """Reconstruction : repart des prémisses et rejoue les mêmes règles."""
        faits = set(faits_initiaux)
        for etape in self.etapes:
            regle = etape["regle"]
            if regle.startswith("TRANSITIVITE-"):
                pred = regle.split("-", 1)[1]
                _, (x, z) = etape["fait"]
                trouve = any(f == (pred, (x, m)) for f in faits) and \
                    any(f == (pred, (m, z)) for f in faits)
                if not trouve:
                    return {"rejoue": False, "etape": etape["index"],
                            "attendue": etape["inference"], "obtenue": None}
                faits.add(etape["fait"])
                continue
            regle_d = moteur.regles.get(regle)
            if regle_d is None:
                moteur.declarer_regle_inexistante(regle)
            if regle_d["mode"] == "calcul":
                fait = moteur._calculer(regle_d, etape["liens_rejouables"],
                                        Raisonnement("rejoue"))
            else:
                fait = moteur.appliquer_regle_unique(regle, faits)
            if fait is None or _cle(fait) != etape["inference"]:
                return {"rejoue": False, "etape": etape["index"],
                        "attendue": etape["inference"],
                        "obtenue": _cle(fait) if fait else None}
            faits.add(fait)
        return {"rejoue": True, "conclusion": self.conclusion["cle"]
                if self.conclusion else None}

    def exporter_trace(self):
        return {"situation": self.situation_id,
                "faits_initiaux": list(self.faits_initiaux),
                "etapes": self.etapes, "refus": self.refus,
                "conclusion": self.conclusion}


# ------------------------------------------------------- §4.4 moteur de déduction
class MoteurDeduction:
    """Chaînage avant sur règles EXPLICITES identifiées/versionnées. Interdits :
    déduction sans règle existante ; causalité inférée d'une association ;
    transitivité non déclarée ; conversion hypothèse → fait."""

    def __init__(self, relations=None):
        self._relations = relations
        self.regles = {}
        self.transitifs = {}

    def declarer_regle(self, identifiant, version, si, alors, mode="suffisante",
                       notes=None):
        if mode not in ("suffisante", "equivalence", "causale"):
            raise ErreurCognitif("mode de règle inconnu : %r" % mode)
        self.regles[identifiant] = {"id": identifiant, "version": version,
                                    "si": [_pred(p) for p in si],
                                    "alors": _pred(alors), "mode": mode,
                                    "notes": notes or ""}
        return self.regles[identifiant]

    def declarer_transitivite(self, predicat, justification):
        """Transitivité JUSTIFIÉE : déclaration explicite + justification tracée."""
        self.transitifs[predicat] = {"predicat": predicat,
                                     "justification": justification}

    def declarer_regle_calcul(self, identifiant, version, si, pred_resultat,
                              args_resultat, operation, constante=None,
                              notes=None):
        """Règle de CALCUL : l'arithmétique est EXÉCUTÉE en fractions exactes,
        séparée de l'inférence logique (mandat EXP H — erreurs arithmétiques
        ≠ erreurs de raisonnement). Les étapes tracées portent calcul=True."""
        if operation not in ("+", "-", "*", "/", "k*", "proportion"):
            raise ErreurCognitif("opération de calcul inconnue : %r" % operation)
        self.regles[identifiant] = {"id": identifiant, "version": version,
                                    "si": [_pred(p) for p in si],
                                    "mode": "calcul",
                                    "alors_calc": {"pred": pred_resultat,
                                                   "args": tuple(str(a) for a
                                                                 in args_resultat),
                                                   "operation": operation,
                                                   "constante": constante},
                                    "notes": notes or ""}
        return self.regles[identifiant]

    def _calculer(self, regle, liens, raisonnement):
        """Exécute l'opération déclarée ; renvoie le fait calculé ou None (refus
        tracé : valeur non numérique / division par zéro / proportion fausse)."""
        spec = regle["alors_calc"]
        def valeur(symbole):
            brut = str(liens.get(str(symbole), symbole))
            try:
                return Fraction(brut)
            except Exception:
                raisonnement.ajouter_refus(regle["id"], "valeur non numérique : %r"
                                           % brut)
                return None
        op = spec["operation"]
        if op == "proportion":
            a, b, c, d = (valeur(x) for x in ("?a", "?b", "?c", "?d"))
            if None in (a, b, c, d):
                return None
            if b == 0 or d == 0:
                raisonnement.ajouter_refus(regle["id"], "proportion : division par "
                                           "zéro")
                return None
            if a / b == c / d:
                return (spec["pred"], tuple(liens.get(str(x), x) for x in
                                            spec["args"]))
            raisonnement.ajouter_refus(regle["id"], "proportion non vérifiée "
                                       "(%s/%s ≠ %s/%s)" % (a, b, c, d))
            return None
        if op == "k*":
            a = valeur("?a")
            if a is None:
                return None
            resultat = a * Fraction(str(spec["constante"]))
        elif op in ("+", "-", "*", "/"):
            a = valeur("?a")
            if a is None:
                return None
            if op in ("*", "/") and spec.get("constante") is not None:
                # opération par CONSTANTE déclarée : un seul fait nécessaire
                cst = Fraction(str(spec["constante"]))
                if op == "/":
                    if cst == 0:
                        raisonnement.ajouter_refus(regle["id"],
                                                   "division par zéro")
                        return None
                    resultat = a / cst
                else:
                    resultat = a * cst
            else:
                b = valeur("?b")
                if b is None:
                    return None
                if op == "+":
                    resultat = a + b
                elif op == "-":
                    resultat = b - a
                elif op == "*":
                    resultat = a * b
                else:
                    if b == 0:
                        raisonnement.ajouter_refus(regle["id"],
                                                   "division par zéro")
                        return None
                    resultat = a / b
        else:
            raise ErreurCognitif("opération inattendue : %r" % op)
        res = str(resultat.numerator) if resultat.denominator == 1 else \
            "%d/%d" % (resultat.numerator, resultat.denominator)
        return (spec["pred"], tuple([liens.get(str(x), x) for x in spec["args"]]
                                    + [res]))

    def declarer_regle_inexistante(self, identifiant):
        raise ErreurCognitif("règle inexistante : %r — toute déduction doit "
                             "s'appuyer sur une règle déclarée" % identifiant)

    def appliquer_regle_unique(self, identifiant, faits):
        """Applique une règle déclarée (liens de variables PROPAGÉS entre
        conditions) ; renvoie la conclusion ou None."""
        regle = self.regles.get(identifiant)
        if regle is None:
            self.declarer_regle_inexistante(identifiant)
        if regle["mode"] == "calcul":
            return None  # revoir : les étapes calcul se rejouent via _calculer
        liaisons = self._liaisons(regle, faits)
        return (self._instantier_si(regle, liaisons[0]["liens"])
                if liaisons else None)

    def _instantier_si(self, regle, liens):
        return _instantier(regle["alors"], liens)

    def _causalite_autorisee(self, connaissance):
        """Causalité sous conditions STRICTES : la connaissance doit venir d'une
        relation e2 CAUSALITE avec documentation suffisante. Une simple
        association ne donne JAMAIS lieu à une déduction causale."""
        if not connaissance:
            return False
        rid = connaissance.get("origine_relation") or \
            (connaissance.get("contenu") or {}).get("origine_relation")
        if not rid or self._relations is None:
            return False
        rel = self._relations.consulter(rid)
        return (rel["type"] == "CAUSALITE"
                and bool(rel["documentation"].get("suffisante")))

    def chainer(self, faits_initiaux, par_fait, raisonnement, max_etapes=80):
        """Chaînage avant tracé. par_fait : clé fait → connaissance (statut,
        source, origine_relation…). Refus expliqués ; niveaux plafonnés."""
        STATUTS = {"validee": "fait_verifie", "hypothese": "fait_enregistre",
                   "contested": "fait_enregistre"}
        faits = set(faits_initiaux)
        niveaux = {_cle(f): STATUTS.get((par_fait.get(_cle(f)) or {})
                                        .get("statut", "hypothese"),
                                        "fait_enregistre") for f in faits}
        traces = {_cle(f) for f in faits}
        causal_ok = {}
        for cle, conn in par_fait.items():
            causal_ok[cle] = self._causalite_autorisee(conn)
        for _ in range(max_etapes):
            progres = False
            for rid in sorted(self.regles):
                regle = self.regles[rid]
                if regle["mode"] == "calcul":
                    for liaison in self._liaisons(regle, faits):
                        fait = self._calculer(regle, liaison["liens"],
                                              raisonnement)
                        if fait is None:
                            continue
                        cle = _cle(fait)
                        if cle in traces:
                            continue
                        traces.add(cle)
                        faits.add(fait)
                        niveaux[cle] = self._niveau_min(niveaux,
                                                        liaison["premisses"])
                        par_fait[cle] = {"statut": "calcule", "regle": rid,
                                         "calcul": True}
                        etape = raisonnement.ajouter_etape(
                            liaison["premisses"], [], rid, regle["version"],
                            fait, niveaux[cle])
                        etape["liens_rejouables"] = dict(liaison["liens"])
                        progres = True
                    continue
                if regle["mode"] == "causale":
                    pre = _cle(regle["si"][0])
                    sources = [f for f in faits if f[0] == regle["si"][0][0]]
                    if sources and not any(causal_ok.get(_cle(f)) for f in sources):
                        raisonnement.ajouter_refus(
                            rid, "causalité refusée : documentation insuffisante "
                            "(association ≠ causalité)")
                        continue
                for fait, premisses in self._sorties(regle, faits):
                    cle = _cle(fait)
                    if cle in traces:
                        continue
                    traces.add(cle)
                    faits.add(fait)
                    niveau = self._niveau_min(niveaux, premisses)
                    if regle.get("statut_source") == "hypothese":
                        niveau = "supposition"  # une règle non validée ne peut
                        # pas produire une conclusion ferme (plafonnement)
                    niveaux[cle] = niveau
                    par_fait[cle] = {"statut": "deduit", "regle": rid,
                                     "premisse": True}
                    raisonnement.ajouter_etape(
                        premisses, [copy.deepcopy(par_fait.get(p)) for p in
                                    premisses], rid, regle["version"], fait,
                        niveaux[cle])
                    progres = True
            for predicat in sorted(self.transitifs):
                for fait, premisses in self._transitivite(predicat, faits):
                    cle = _cle(fait)
                    if cle in traces:
                        continue
                    traces.add(cle)
                    faits.add(fait)
                    niveaux[cle] = self._niveau_min(niveaux, premisses)
                    par_fait[cle] = {"statut": "deduit",
                                     "regle": "TRANSITIVITE-" + predicat}
                    raisonnement.ajouter_etape(premisses, [], "TRANSITIVITE-"
                                               + predicat, 1, fait, niveaux[cle])
                    progres = True
            if not progres:
                break
        return faits, niveaux

    def _niveau_min(self, niveaux, premisses):
        """Certitude PLAFONNÉE par les prémisses (mandat §4.3). Une déduction
        VALIDE (issues de faits vérifiés) reste solide pour l'inférence
        suivante ; une seule prémisse hypothèse → supposition (l'incertitude
        se propage, jamais rétrécie)."""
        solides = ("fait_verifie", "deduction")
        if all(niveaux.get(p) in solides for p in premisses):
            return "deduction"
        return "supposition"

    def _liaisons(self, regle, faits):
        """Toutes les liaisons cohérentes d'une règle : {liens, premisses}."""
        liaisons = []
        def _rec(index, liens, premisses):
            if index == len(regle["si"]):
                liaisons.append({"liens": dict(liens),
                                 "premisses": list(dict.fromkeys(premisses))})
                return
            condition = regle["si"][index]
            for f in sorted(faits, key=_cle):
                if f[0] != condition[0]:
                    continue
                nouveaux = _unifier(condition[1], f[1], liens)
                if nouveaux is not None:
                    _rec(index + 1, nouveaux, premisses + [_cle(f)])
        _rec(0, {}, [])
        return liaisons

    def _sorties(self, regle, faits):
        """Sorties logiques (mode non calcul) : (fait, prémisses)."""
        return [(_instantier(regle["alors"], l["liens"]), l["premisses"])
                for l in self._liaisons(regle, faits)]

    def _transitivite(self, predicat, faits):
        """T(a,b) + T(b,c) → T(a,c) uniquement pour T DÉCLARÉ transitif."""
        candidats = sorted((f for f in faits if f[0] == predicat), key=_cle)
        sorties = []
        for a in candidats:
            for b in candidats:
                if a[1][1] == b[1][0] and a[1][0] != b[1][1]:
                    sorties.append(((predicat, (a[1][0], b[1][1])),
                                    [_cle(a), _cle(b)]))
        return sorties


# ------------------------------------------------------------ moteur cognitif
class MoteurCognitif:
    """Orchestration §4.2→§4.7 sur e1–e7. mode_recuperation ∈ {"normale" (C),
    "desactivee" (B : e7 présente, pertinentes ignorées), "aucune_memoire" (A :
    sans e7)} — mêmes règles et critères, seuls les accès mémoire diffèrent."""

    def __init__(self, memoire, relations, moteur_e3=None, boucle=None,
                 decisions=None, memoire_longue=None, regles=None, transitifs=None,
                 mode_recuperation="normale", identifiant="moteur"):
        self._memoire = memoire
        self._relations = relations
        self._e3 = moteur_e3
        self._e5 = boucle
        self._e6 = decisions
        self._e7 = memoire_longue
        self._spec_regles = list(regles or [])
        self._spec_transitifs = list(transitifs or [])
        self.moteur = MoteurDeduction(relations)
        if mode_recuperation not in ("normale", "desactivee", "aucune_memoire"):
            raise ErreurCognitif("mode de récupération inconnu : %r"
                                 % mode_recuperation)
        self.mode = mode_recuperation
        self.identifiant = identifiant
        self.historique_corrections = []

    # ---------------- §4.2 récupération intelligente + anti-confirmation
    def recuperer_pour(self, situation):
        """Récupère les connaissances utiles via e7 ET cherche explicitement ce
        qui pourrait contredire la première lecture (anti-confirmation). Chaque
        connaissance garde identifiant, contenu, statut, source, date, pertinence,
        relations, justification. Pertinence ≠ vérité."""
        if self._e7 is None or self.mode == "aucune_memoire":
            return [], []
        termes, just = [], []
        for e in (situation.objets + situation.faits + situation.contraintes
                  + situation.questions):
            for mot in re.findall(r"[A-Za-zÀ-ÿ0-9]{3,}", e["contenu"]):
                bas = mot.lower()
                if bas not in termes and bas not in MOTS_VIDES:
                    termes.append(bas)
                    just.append((bas, e["fragment"]))
        connues, vues = [], set()
        for terme, fragment in just:
            for res in self._e7.recuperer(termes=[terme]):
                if res["identifiant"] in vues:
                    continue
                vues.add(res["identifiant"])
                connues.append({"identifiant": res["identifiant"],
                                "contenu": res["contenu"],
                                "predicat": self._predicat_de(res["contenu"]),
                                "statut": res["statut"], "source": res["source"],
                                "date": res.get("date_creation"),
                                "pertinence": res["pertinence"],
                                "relations": res.get("relations", []),
                                "justification": "terme « %s » présent (fragment : "
                                                 "%s)" % (terme, fragment),
                                "canal": "termes"})
        contradictions = []
        if self.mode == "normale":
            for c in self._e7.contradictions()["contradictions_actives"]:
                contradictions.append({"relation": c["relation"], "avec": c["avec"],
                                       "canal": "anti_confirmation"})
        return connues, contradictions

    def _predicat_de(self, contenu):
        if isinstance(contenu, dict) and "predicat" in contenu:
            p = contenu["predicat"]
            return p if isinstance(p, tuple) else _pred(p)
        return None

    def _faits_de(self, situation, connues):
        """Faits initiaux : prédicats SITUÉS + prédicats des connaissances non
        réfutées. Statuts conservés ; en mode « desactivee » (condition B), les
        connaissances pertinentes de la mémoire sont ignorées (contrôle)."""
        par_fait = {}
        faits = set()
        for p in situation.predicats_situes:
            cle = _cle(p["predicat"])
            faits.add(p["predicat"])
            par_fait[cle] = {"statut": "validee", "source": "situation",
                             "fragment": p["fragment"]}
        if self.mode == "normale":  # condition C seulement
            for conn in connues:
                if conn["statut"] == "refutee":
                    continue  # une réfutée ne fournit pas de fait actif
                if conn["predicat"] is None:
                    continue
                cle = _cle(conn["predicat"])
                if cle not in par_fait:
                    faits.add(conn["predicat"])
                    par_fait[cle] = dict(conn)
        return faits, par_fait

    # ---------------- transfert : règles récupérées de la mémoire (EXP C)
    def _moteur_du_probleme(self, connues):
        """Moteur FRAIS par problème (aucune contamination inter-problèmes) :
        specs du banc + règles COGNITIVES récupérées de la mémoire longue
        (entrées e1 de type « regle » avec contenu si/alors versionné) — c'est le
        mécanisme du TRANSFERT : une règle apprise dans un contexte est retrouvée
        et appliquée dans un contexte différent, SANS redéclaration."""
        moteur = MoteurDeduction(self._relations)
        for r in self._spec_regles:
            if r.get("mode") == "calcul":
                moteur.declarer_regle_calcul(r["id"], r["version"], r["si"],
                                             r["pred_resultat"],
                                             r["args_resultat"], r["operation"],
                                             constante=r.get("constante"),
                                             notes=r.get("notes"))
            else:
                moteur.declarer_regle(r["id"], r["version"], r["si"], r["alors"],
                                      mode=r.get("mode", "suffisante"),
                                      notes=r.get("notes"))
                if r.get("statut_source"):
                    moteur.regles[r["id"]]["statut_source"] = r["statut_source"]
        for tr in self._spec_transitifs:
            moteur.declarer_transitivite(tr["predicat"], tr["justification"])
        for conn in connues:
            contenu = conn.get("contenu") or {}
            if conn.get("statut") == "refutee":
                continue  # une règle réfutée n'est jamais appliquée
            if contenu.get("type") == "regle_cognitive" and "si" in contenu \
                    and "alors" in contenu:
                moteur.declarer_regle("E-%s" % conn["identifiant"],
                                      contenu.get("version", 1), contenu["si"],
                                      contenu["alors"],
                                      mode=contenu.get("mode", "suffisante"),
                                      notes="règle récupérée de la mémoire "
                                      "(statut %s)" % conn["statut"])
                moteur.regles["E-%s" % conn["identifiant"]]["statut_source"] = \
                    conn["statut"]
        return moteur

    # -------------------------------- §4.3–4.5 répondre à une situation
    def repondre(self, situation):
        """Compréhension → récupération → raisonnement → modalité. N'invente
        rien ; plafonne la certitude ; refuse sans règle ; un refus justifié est
        un résultat correct."""
        comprehension = situation.representer()
        connues, contradictions = self.recuperer_pour(situation)
        moteur = self._moteur_du_probleme(connues)
        raisonnement = Raisonnement(situation.identifiant)
        faits, par_fait = self._faits_de(situation, connues)
        raisonnement.faits_initiaux = [_cle(f) for f in sorted(faits, key=_cle)]
        faits, niveaux = moteur.chainer(faits, par_fait, raisonnement)
        reponse = {"situation": situation.identifiant, "mode": self.mode,
                   "comprehension": comprehension, "recuperations": len(connues),
                   "contradictions_detectees": len(contradictions),
                   "raisonnement": raisonnement.exporter_trace(),
                   "regles_utilisees": sorted(moteur.regles),
                   "modalite": None, "conclusion": None, "explication": None}
        cible = situation.cible()
        if cible is None or cible["predicat"] is None:
            reponse["modalite"] = "informations_insuffisantes"
            reponse["explication"] = "aucune question sous forme de prédicat"
            return reponse
        cle_cible = _cle(cible["predicat"])
        # contradiction active touchant les connaissances utilisées ?
        if contradictions:
            actives = {c["relation"] for c in contradictions}
            for conn in connues:
                for rel in conn.get("relations", []):
                    if rel.get("relation") in actives:
                        reponse["modalite"] = "contradiction_non_resolue"
                        reponse["explication"] = (
                            "connaissance %s en contradiction active (%s) — "
                            "aucun arbitrage automatique, aucune conclusion"
                            % (conn["identifiant"], sorted(actives)))
                        return reponse
        # QUESTION À VARIABLE (?X) : la valeur vient d'un fait DÉDUIT qui
        # instancie le pattern — jamais inventée ; plusieurs candidats = pas de
        # choix automatique
        if _est_pattern(cible["predicat"][1]):
            nom_c = cible["predicat"][0]
            candidats = [f for f in sorted(faits, key=_cle)
                         if f[0] == nom_c
                         and _unifier(cible["predicat"][1], f[1]) is not None]
            if len(candidats) == 1:
                fait = candidats[0]
                niveau_f = niveaux[_cle(fait)]
                if niveau_f in ("supposition", "fait_enregistre", "hypothese"):
                    raisonnement.conclure(fait, "conclusion_provisoire")
                    reponse["modalite"] = "conclusion_provisoire"
                else:
                    raisonnement.conclure(fait, "conclusion")
                    reponse["modalite"] = "conclusion"
                reponse["conclusion"] = raisonnement.conclusion
                reponse["explication"] = ("valeur déduite (calcul exact) et "
                                          "instanciée depuis la chaîne de %d "
                                          "étape(s)" % len(raisonnement.etapes))
                return reponse
            if len(candidats) > 1:
                reponse["modalite"] = "plusieurs_explications_possibles"
                reponse["explication"] = ("%d valeurs déduites concurrentes (%s) "
                                          "— aucun choix automatique"
                                          % (len(candidats), ", ".join(
                                              _cle(f) for f in candidats[:4])))
                return reponse
        if cle_cible in niveaux:
            niveau = niveaux[cle_cible]
            fait = cible["predicat"]
            if niveau in ("supposition", "fait_enregistre", "hypothese"):
                raisonnement.conclure(fait, "conclusion_provisoire")
                reponse["modalite"] = "conclusion_provisoire"
            else:
                raisonnement.conclure(fait, "conclusion")
                reponse["modalite"] = "conclusion"
            reponse["conclusion"] = raisonnement.conclusion
            reponse["explication"] = ("déduite par une chaîne de %d étape(s) — "
                                      "reconstituable depuis ses prémisses"
                                      % len(raisonnement.etapes))
            return reponse
        # cible non déduite : faits CONCURRENTS du même prédicat (mandat EXP D :
        # ne JAMAIS choisir automatiquement l'information la plus récente) ?
        concurrents = sorted({_cle(f) for f in faits
                              if f[0] == cible["predicat"][0]})
        if len(concurrents) >= 1 and concurrents != [cle_cible]:
            reponse["modalite"] = "plusieurs_explications_possibles"
            reponse["explication"] = ("des connaissances concurrentes existent "
                                      "(%s) — aucune ne peut être privilégiée "
                                      "sans arbitrage (ancien ≠ faux, récent ≠ "
                                      "vrai)" % ", ".join(concurrents[:6]))
            return reponse
        # plusieurs lectures déclarées ?
        if situation.ambiguites:
            reponse["modalite"] = "plusieurs_explications_possibles"
            reponse["explication"] = ("ambiguïtés non résolues : %s — plusieurs "
                                      "explications restent possibles"
                                      % "; ".join(a["fragment"] for a in
                                                  situation.ambiguites))
            return reponse
        if situation.inconnues:
            reponse["modalite"] = "informations_insuffisantes"
            reponse["explication"] = ("inconnues déclarées non comblées : %s"
                                      % "; ".join(e["contenu"] for e in
                                                  situation.inconnues))
            return reponse
        reponse["modalite"] = "aucune_conclusion_justifiee"
        reponse["explication"] = ("aucune règle déclarée ne permet de déduire %s "
                                  "— le refus est justifié" % cle_cible)
        return reponse

    # -------------------------------- §4.7 autocorrection
    def verifier(self, reponse):
        """Examine ses productions : prémisses non justifiées, connaissances
        obsolètes, conclusions trop affirmatives. Retourne anomalies avec étape
        fautive + cause (aucune modification)."""
        anomalies = []
        trace = reponse["raisonnement"]
        valides = set(trace["faits_initiaux"])
        for e in trace["etapes"]:
            valides.add(e["inference"])
        for e in trace["etapes"]:
            for prem in e["premisses"]:
                if prem not in valides:
                    anomalies.append({"etape": e["index"], "type":
                                      "premisse_non_justifiee", "cause":
                                      "%s n'est ni un fait initial ni une "
                                      "inférence antérieure" % prem})
            for conn in e["connaissances"]:
                if conn and conn.get("statut") == "refutee":
                    anomalies.append({"etape": e["index"], "type":
                                      "connaissance_obsolete", "cause":
                                      "%s est réfutée (statut conservé)"
                                      % conn.get("identifiant")})
        if reponse.get("conclusion") and \
                reponse["conclusion"]["niveau"] == "conclusion":
            if any(x["niveau"] in ("supposition", "fait_enregistre")
                   for x in trace["etapes"]):
                anomalies.append({"etape": None, "type":
                                  "conclusion_trop_affirmative", "cause":
                                  "une prémisse est une hypothèse — niveau "
                                  "attendu ≤ conclusion_provisoire"})
        reponse["auto_examen"] = {"anomalies": anomalies, "nb": len(anomalies)}
        return reponse["auto_examen"]

    def corriger(self, reponse, situation=None):
        """Corrige (§4.7) : dégrade les conclusions trop affirmatives, conserve
        l'historique AVANT/APRÈS ; ne touche JAMAIS aux attendus."""
        avant = copy.deepcopy(reponse.get("conclusion"))
        auto = self.verifier(reponse)
        corrections = []
        for a in auto["anomalies"]:
            if a["type"] == "conclusion_trop_affirmative" and reponse.get("conclusion"):
                reponse["conclusion"]["niveau"] = "conclusion_provisoire"
                reponse["modalite"] = "conclusion_provisoire"
                corrections.append("niveau dégradé → conclusion_provisoire")
        record = {"situation": situation.identifiant if situation else None,
                  "anomalies": auto["anomalies"], "avant": avant,
                  "corrections": corrections,
                  "apres": copy.deepcopy(reponse.get("conclusion"))}
        self.historique_corrections.append(record)
        return record

    # -------------------------------- §4.6 apprentissage (réel, tracé)
    def apprendre(self, situation, reponse, resultat_reel, source):
        """Consigne situation + prédiction + résultat réel + comparaison + erreur
        éventuelle + proposition d'amélioration (statut HYPOTHÈSE — jamais
        auto-validée). Via e1/e2 ; intégration e5/e7 quand disponibles."""
        fait_sit = self._memoire.ajouter(
            "fait", {"situation": situation.identifiant,
                     "modalite": reponse["modalite"],
                     "predicats": [_cle(p["predicat"])
                                   for p in situation.predicats_situes]},
            source, 0.9, statut="validee")
        pred = reponse.get("conclusion")
        comparaison = {"prediction": pred["cle"] if pred else None,
                       "niveau": pred["niveau"] if pred else None,
                       "resultat_reel": str(resultat_reel),
                       "concordance": bool(pred) and str(resultat_reel).strip()
                       == pred["cle"]}
        erreur_id = None
        if not comparaison["concordance"]:
            erreur_id = self._memoire.ajouter(
                "erreur", {"situation": situation.identifiant,
                           "prediction": comparaison["prediction"],
                           "resultat": str(resultat_reel),
                           "cause_probable": "règle absente ou prémisse "
                           "incomplète"}, source, 0.9, statut="validee")
        proposition = self._memoire.ajouter(
            "methode", {"proposition": "ajouter ou corriger une règle pour la "
                        "situation %s" % situation.identifiant,
                        "type": "proposition_amelioration",
                        "statut": "soumise_a_evaluation"},
            source, 0.6, statut="hypothese")
        self._relations.ajouter("DEPENDANCE",
                                erreur_id if erreur_id else fait_sit, proposition,
                                [{"description": "proposition issue de l'analyse "
                                  "d'un résultat", "source": source,
                                  "confiance": 0.6}])
        return {"entree_situation": fait_sit, "erreur": erreur_id,
                "proposition": proposition, "comparaison": comparaison}


# --------------------------------------------- conditions de comparaison (§6)
def creer_conditions(memoire, relations, moteur_e3=None, boucle=None,
                     decisions=None, memoire_longue=None, regles=None,
                     transitifs=None):
    """Trois conditions IDENTIQUES (moteur, règles, critères) — seuls les accès
    mémoire diffèrent. A : sans e7 ; B : e7 présente, récupération contrôlée ;
    C : récupération normale (mandat §6)."""
    a = MoteurCognitif(memoire, relations, moteur_e3, boucle, decisions, None,
                       regles, transitifs, mode_recuperation="aucune_memoire",
                       identifiant="A-sans-e7")
    b = MoteurCognitif(memoire, relations, moteur_e3, boucle, decisions,
                       memoire_longue, regles, transitifs,
                       mode_recuperation="desactivee",
                       identifiant="B-recup-controlee")
    c = MoteurCognitif(memoire, relations, moteur_e3, boucle, decisions,
                       memoire_longue, regles, transitifs,
                       mode_recuperation="normale", identifiant="C-recup-normale")
    return {"A": a, "B": b, "C": c}
