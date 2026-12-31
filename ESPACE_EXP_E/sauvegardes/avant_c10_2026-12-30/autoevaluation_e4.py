# -*- coding: utf-8 -*-
"""
MEC-LLM — ESPACE EXPÉRIMENTAL E · composant e4 : AUTOÉVALUATION
===============================================================
Périmètre autorisé (MASTER-AUTONOMOUS-1.0) : fiabilité/autonomie (priorités 3 et 6),
DANS L'ESPACE INDÉPENDANT E. Aucun moteur (M11–M14), aucun banc, aucun historique
modifié ; aucune dépendance à l'approbation D3-R.

DÉCISIONS DE CONCEPTION (traçables) :
- PRÉTENTIONS (P-xxxx) : toute capacité déclarée porte un NIVEAU explicite :
  « non_demontre » (défaut) / « implemente » / « teste » / « valide_domaine_limite ».
  « capacite_generale » est REFUSÉ PAR CONSTRUCTION — aucune prétention de
  capacité générale ne peut être enregistrée. L'avancement vers « teste » ou
  « valide_domaine_limite » exige une MESURE RÉELLE PASSANTE d'une suite de tests
  (et un domaine déclaré pour la validation de domaine limité).
- MESURES (M-xxxx) : soit EXÉCUTION RÉELLE d'une suite (mesurer_suite, sortie
  unittest parsée), soit enregistrement déclaré (source obligatoire). Les
  mesures forment une série horodatée ; la couverture des prétentions est
  re-vérifiable : si la dernière mesure d'une suite de preuve échoue, la
  prétention est DÉGRADÉE automatiquement vers « implemente » et une anomalie
  est ouverte.
- JOURNAL D'ERREURS (AE-xxxx) : cause racine OBLIGATOIRE à la déclaration ;
  correction impossible sans TEST RÉGRESSIF nommé ; réutilisable.
- PRÉVISIONS/RÉSULTATS (PR-xxxx) : prévision {métrique, cible, direction min/max} ;
  le verdict est CALCULÉ par la machine (atteinte si resultat ≥ cible en « min »,
  resultat ≤ cible en « max »), jamais déclaré ; le résultat est immuable ; la
  falsification d'un verdict est détectée par re-calcul.
- RAPPORT : qualification permanente « NON INDEPENDANTE — ÉVALUATION INTERNE » ;
  taux de réussite des tests CALCULÉ sur les mesures réelles ; liste de limites
  imposée ; AUCUN champ de type « 100 % terminé ».

LIMITES DÉCLARÉES : ce composant mesure ce qui est exécutable et structure les
prétentions ; il ne démontre rien de plus que ses preuves. Les confiances et
prédictions restent des valeurs déclarées.
"""
import copy, hashlib, json, os, re, subprocess, sys, datetime

FORMAT = "MEC-LLM-autoevaluation-E/1.0"
GENESE = "0" * 64

NIVEAUX = {"non_demontre", "implemente", "teste", "valide_domaine_limite",
           "capacite_generale"}  # capacite_generale listée mais REFUSÉE à l'usage
NIVEAUX_INITIAUX = {"non_demontre", "implemente"}


def _now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds") + "Z"


def _canon(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False)


def _sha(texte):
    return hashlib.sha256(texte.encode("utf-8")).hexdigest()


def _evenement_chaine(historique, operation, **details):
    ev = {"index": len(historique) + 1, "horodatage": _now(), "operation": operation}
    ev.update(details)
    prev = historique[-1]["hash"] if historique else GENESE
    ev["hash"] = _sha(prev + _canon({k: v for k, v in ev.items() if k != "hash"}))
    historique.append(ev)


class ErreurAutoevaluation(ValueError):
    """Erreur de validation du composant d'autoévaluation."""


class AutoEvaluation:
    """Autoévaluation traçable (composant e4, espace expérimental E)."""

    QUALIFICATION = "NON INDEPENDANTE — ÉVALUATION INTERNE"
    LIMITES_IMPOSEES = [
        "aucune capacité générale démontrée (« capacite_generale » refusé par construction)",
        "évaluation interne sans contrôleur indépendant (décision décideur en attente)",
        "les confiances sont des valeurs déclarées, pas des mesures du monde",
        "les mécanismes testés ne couvrent ni le langage naturel ni le raisonnement général",
    ]

    def __init__(self):
        self._pretentions = {}
        self._erreurs = {}
        self._previsions = {}
        self._mesures = []
        self._next = {"P": 1, "AE": 1, "PR": 1, "M": 1}

    # ---------- outils internes ----------
    def _id(self, prefixe):
        ident = "%s-%04d" % (prefixe, self._next[prefixe])
        self._next[prefixe] += 1
        return ident

    def _pretention(self, pid):
        if pid not in self._pretentions:
            raise ErreurAutoevaluation("prétention inconnue : %r" % (pid,))
        return self._pretentions[pid]

    def _derniere_mesure(self, suite):
        for m in reversed(self._mesures):
            if m["suite"] == suite:
                return m
        return None

    @staticmethod
    def _verdict_calcule(valeur, cible, direction):
        if direction == "min":
            return "atteinte" if valeur >= cible else "non_atteinte"
        return "atteinte" if valeur <= cible else "non_atteinte"  # direction "max"

    # ---------- mesures ----------
    def mesurer_suite(self, chemin_suite, timeout=120):
        """Exécution RÉELLE d'une suite unittest ; sortie parsée (aucune invention)."""
        if not os.path.isfile(chemin_suite):
            raise ErreurAutoevaluation("suite introuvable : %r" % (chemin_suite,))
        try:
            proc = subprocess.run([sys.executable, chemin_suite], capture_output=True,
                                  text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            raise ErreurAutoevaluation("délai dépassé en exécutant %r" % (chemin_suite,))
        sortie = (proc.stdout or "") + "\n" + (proc.stderr or "")
        m1 = re.search(r"Ran (\d+) tests?", sortie)
        if not m1:
            raise ErreurAutoevaluation("sortie unittest non reconnue pour %r" % (chemin_suite,))
        nb_tests = int(m1.group(1))
        if re.search(r"^OK\b", sortie, flags=re.MULTILINE):
            echecs = 0
        else:
            # unittest omet les champs nuls : « FAILED (failures=1) »,
            # « FAILED (errors=2) », « FAILED (failures=1, errors=2, skipped=1) »…
            m2 = re.search(r"FAILED \(([^)]*)\)", sortie)
            echecs = sum(int(v) for cle, v in re.findall(r"(\w+)=(\d+)", m2.group(1))
                         if cle in ("failures", "errors")) if m2 else 0
            if echecs == 0:
                echecs = max(1, nb_tests)
        return self.enregistrer_mesure(os.path.basename(chemin_suite), nb_tests, echecs,
                                       "exécution réelle (subprocess)", mode="execute")

    def enregistrer_mesure(self, suite, nb_tests, nb_echecs, source, mode="declare"):
        if not isinstance(suite, str) or not suite.strip():
            raise ErreurAutoevaluation("nom de suite obligatoire")
        for v in (nb_tests, nb_echecs):
            if not isinstance(v, int) or isinstance(v, bool) or v < 0:
                raise ErreurAutoevaluation("nb_tests/nb_echecs doivent être des entiers ≥ 0")
        if nb_echecs > nb_tests:
            raise ErreurAutoevaluation("nb_echecs (%d) ne peut dépasser nb_tests (%d)"
                                       % (nb_echecs, nb_tests))
        if not isinstance(source, str) or not source.strip():
            raise ErreurAutoevaluation("source de la mesure obligatoire")
        if mode not in ("execute", "declare"):
            raise ErreurAutoevaluation("mode invalide : %r" % (mode,))
        mesure = {"id": self._id("M"), "suite": suite.strip(), "nb_tests": nb_tests,
                  "nb_echecs": nb_echecs, "source": source.strip(), "mode": mode,
                  "date": _now()}
        self._mesures.append(mesure)
        return dict(mesure)

    # ---------- prétentions ----------
    def declarer_pretention(self, enonce, composant, niveau="non_demontre"):
        if not isinstance(enonce, str) or not enonce.strip():
            raise ErreurAutoevaluation("énoncé de prétention obligatoire")
        if not isinstance(composant, str) or not composant.strip():
            raise ErreurAutoevaluation("composant obligatoire")
        if niveau not in NIVEAUX:
            raise ErreurAutoevaluation("niveau inconnu : %r (attendus : %s)"
                                       % (niveau, sorted(NIVEAUX)))
        if niveau == "capacite_generale":
            raise ErreurAutoevaluation("aucune capacité générale ne peut être déclarée "
                                       "par construction — choisir un autre niveau")
        if niveau not in NIVEAUX_INITIAUX:
            raise ErreurAutoevaluation("le niveau « %s » se gagne par avancement avec "
                                       "preuve, pas par déclaration" % niveau)
        pid = self._id("P")
        self._pretentions[pid] = {"id": pid, "enonce": enonce.strip(),
                                  "composant": composant.strip(), "niveau": niveau,
                                  "domaine": None, "preuves": [], "historique": []}
        _evenement_chaine(self._pretentions[pid]["historique"], "declaration",
                          niveau=niveau, composant=composant.strip())
        return pid

    def avancer_pretention(self, pid, niveau_cible, suite, source, domaine=None):
        """Avance « teste » ou « valide_domaine_limite » — PREUVE OBLIGATOIRE :
        dernière mesure PASSANTE de la suite nommée."""
        pret = self._pretention(pid)
        if niveau_cible not in ("teste", "valide_domaine_limite"):
            raise ErreurAutoevaluation("niveau cible invalide : %r (« capacite_generale » "
                                       "et déclarations sans preuve sont refusés)" % (niveau_cible,))
        if not isinstance(source, str) or not source.strip():
            raise ErreurAutoevaluation("source de l'avancement obligatoire")
        mesure = self._derniere_mesure(suite)
        if mesure is None:
            raise ErreurAutoevaluation("aucune mesure de la suite %r — preuve obligatoire"
                                       % (suite,))
        if mesure["nb_echecs"] != 0:
            raise ErreurAutoevaluation("dernière mesure de %r échouée (%d/%d) : avancement refusé"
                                       % (suite, mesure["nb_echecs"], mesure["nb_tests"]))
        if niveau_cible == "valide_domaine_limite":
            domaine = domaine or pret["domaine"]
            if not isinstance(domaine, str) or not domaine.strip():
                raise ErreurAutoevaluation("domaine limité obligatoire pour "
                                           "« valide_domaine_limite »")
            pret["domaine"] = domaine.strip()
        avant = pret["niveau"]
        pret["niveau"] = niveau_cible
        pret["preuves"].append({"mesure": mesure["id"], "suite": mesure["suite"],
                                "date": mesure["date"]})
        _evenement_chaine(pret["historique"], "avancement", avant=avant,
                          apres=niveau_cible, preuve=mesure["id"], source=source.strip())
        return dict(pret)

    def couverture_pretentions(self):
        """Re-vérifie chaque preuve : une suite qui échoue à nouveau dégrade la
        prétention vers « implemente » et ouvre une anomalie."""
        degradees = []
        for pid in sorted(self._pretentions):
            pret = self._pretentions[pid]
            if pret["niveau"] not in ("teste", "valide_domaine_limite"):
                continue
            for preuve in pret["preuves"]:
                latest = self._derniere_mesure(preuve["suite"])
                if latest is not None and latest["nb_echecs"] > 0:
                    _evenement_chaine(pret["historique"], "retrogradation",
                                      avant=pret["niveau"], apres="implemente",
                                      preuve=preuve["suite"],
                                      motif="la suite %s échoue à nouveau (%d/%d)"
                                      % (preuve["suite"], latest["nb_echecs"], latest["nb_tests"]))
                    pret["niveau"] = "implemente"
                    self.declarer_erreur("autoevaluation",
                                         "prétention %s dégradée : la suite %s échoue à nouveau"
                                         % (pid, preuve["suite"]),
                                         "la preuve de validité a cessé de tenir — "
                                         "couverture réelle réduite")
                    degradees.append(pid)
                    break
        return {"ok": not degradees, "pretentions_degradees": degradees}

    def consulter_pretention(self, pid):
        return copy.deepcopy(self._pretention(pid))

    # ---------- journal d'erreurs ----------
    def declarer_erreur(self, composant, description, cause_racine, severite="normale"):
        if not isinstance(cause_racine, str) or not cause_racine.strip():
            raise ErreurAutoevaluation("cause racine OBLIGATOIRE (pas de symptôme orphelin)")
        if not isinstance(description, str) or not description.strip():
            raise ErreurAutoevaluation("description obligatoire")
        if severite not in ("normale", "majeure", "critique"):
            raise ErreurAutoevaluation("sévérité invalide : %r" % (severite,))
        eid = self._id("AE")
        self._erreurs[eid] = {"id": eid, "composant": composant.strip(),
                              "description": description.strip(),
                              "cause_racine": cause_racine.strip(), "severite": severite,
                              "statut": "ouverte", "correction": None,
                              "test_regressif": None, "historique": []}
        _evenement_chaine(self._erreurs[eid]["historique"], "declaration", severite=severite)
        return eid

    def corriger_erreur(self, eid, correction, test_regressif, source):
        err = self._erreurs.get(eid)
        if err is None:
            raise ErreurAutoevaluation("erreur inconnue : %r" % (eid,))
        if err["statut"] == "corrigee":
            raise ErreurAutoevaluation("erreur déjà corrigée (%s)" % eid)
        if not isinstance(correction, str) or not correction.strip():
            raise ErreurAutoevaluation("correction obligatoire")
        if not isinstance(test_regressif, str) or not test_regressif.strip():
            raise ErreurAutoevaluation("test régressif OBLIGATOIRE (la correction doit "
                                       "être gardée par un test)")
        err["statut"] = "corrigee"
        err["correction"] = correction.strip()
        err["test_regressif"] = test_regressif.strip()
        _evenement_chaine(err["historique"], "correction", test_regressif=test_regressif.strip(),
                          source=str(source).strip())
        return dict(err)

    def erreurs_ouvertes(self, composant=None):
        return [copy.deepcopy(e) for e in self._erreurs.values()
                if e["statut"] == "ouverte" and
                (composant is None or e["composant"] == composant)]

    # ---------- prévisions / résultats ----------
    def enregistrer_prevision(self, composant, metrique, cible, direction, description=None):
        if not isinstance(metrique, str) or not metrique.strip():
            raise ErreurAutoevaluation("métrique obligatoire")
        if not isinstance(cible, (int, float)) or isinstance(cible, bool):
            raise ErreurAutoevaluation("cible numérique obligatoire")
        if direction not in ("min", "max"):
            raise ErreurAutoevaluation("direction doit être « min » (réussi si ≥ cible) "
                                       "ou « max » (réussi si ≤ cible)")
        pid = self._id("PR")
        self._previsions[pid] = {"id": pid, "composant": composant.strip(),
                                 "metrique": metrique.strip(), "cible": cible,
                                 "direction": direction,
                                 "description": (str(description).strip() if description else None),
                                 "resultat": None, "date": _now()}
        return pid

    def enregistrer_resultat(self, pid, valeur, source):
        prev = self._previsions.get(pid)
        if prev is None:
            raise ErreurAutoevaluation("prévision inconnue : %r" % (pid,))
        if prev["resultat"] is not None:
            raise ErreurAutoevaluation("résultat immuable : une prévision ne reçoit "
                                       "qu'UN résultat (%s déjà mesuré)" % pid)
        if not isinstance(valeur, (int, float)) or isinstance(valeur, bool):
            raise ErreurAutoevaluation("résultat numérique obligatoire")
        if not isinstance(source, str) or not source.strip():
            raise ErreurAutoevaluation("source du résultat obligatoire")
        verdict = self._verdict_calcule(valeur, prev["cible"], prev["direction"])
        prev["resultat"] = {"valeur": valeur, "source": source.strip(), "date": _now(),
                            "verdict": verdict}  # verdict CALCULÉ, jamais déclaré
        return dict(prev["resultat"])

    # ---------- rapport ----------
    def rapport_autoevaluation(self):
        par_niveau = {}
        for pret in self._pretentions.values():
            par_niveau[pret["niveau"]] = par_niveau.get(pret["niveau"], 0) + 1
        total_t = sum(m["nb_tests"] for m in self._mesures)
        total_e = sum(m["nb_echecs"] for m in self._mesures)
        couverture = self.couverture_pretentions()
        return {
            "qualification": self.QUALIFICATION,
            "pretentions_total": len(self._pretentions),
            "pretentions_par_niveau": par_niveau,
            "capacite_generale_declaree": False,  # garanti par construction
            "couverture_ok": couverture["ok"],
            "pretentions_degradees": couverture["pretentions_degradees"],
            "erreurs_ouvertes": [e["id"] for e in self.erreurs_ouvertes()],
            "previsions": [{"id": pid, "metrique": p["metrique"], "cible": p["cible"],
                            "direction": p["direction"],
                            "resultat": (p["resultat"]["valeur"] if p["resultat"] else None),
                            "verdict": (p["resultat"]["verdict"] if p["resultat"] else "sans_resultat")}
                           for pid, p in sorted(self._previsions.items())],
            "tests_taux_reussite": (round(100.0 * (total_t - total_e) / total_t, 1)
                                    if total_t else None),
            "mesures_recentes": [{"suite": m["suite"], "nb_tests": m["nb_tests"],
                                  "nb_echecs": m["nb_echecs"], "mode": m["mode"]}
                                 for m in self._mesures[-5:]],
            "limites": list(self.LIMITES_IMPOSEES),
        }

    # ---------- intégrité / persistance ----------
    def verifier_integrite(self):
        problemes = []
        for pid in sorted(self._pretentions):
            pret = self._pretentions[pid]
            prev = GENESE
            for ev in pret["historique"]:
                if _sha(prev + _canon({k: v for k, v in ev.items() if k != "hash"})) != ev.get("hash"):
                    problemes.append("%s : chaîne d'historique rompue" % pid)
                prev = ev.get("hash")
            for preuve in pret["preuves"]:
                if not any(m["id"] == preuve["mesure"] for m in self._mesures):
                    problemes.append("%s : preuve %s sans mesure correspondante"
                                     % (pid, preuve["mesure"]))
        for eid in sorted(self._erreurs):
            err = self._erreurs[eid]
            prev = GENESE
            for ev in err["historique"]:
                if _sha(prev + _canon({k: v for k, v in ev.items() if k != "hash"})) != ev.get("hash"):
                    problemes.append("%s : chaîne d'historique rompue" % eid)
                prev = ev.get("hash")
            if err["statut"] == "corrigee" and not err["test_regressif"]:
                problemes.append("%s : correction sans test régressif" % eid)
        for pid, p in self._previsions.items():
            if p["resultat"] is not None:
                attendu = self._verdict_calcule(p["resultat"]["valeur"], p["cible"], p["direction"])
                if p["resultat"]["verdict"] != attendu:
                    problemes.append("%s : verdict falsifié (re-calcul divergent)" % pid)
        for m in self._mesures:
            if m["nb_echecs"] > m["nb_tests"]:
                problemes.append("%s : mesure incohérente (%s)" % (m["id"], m["suite"]))
        return {"ok": not problemes, "problemes": problemes}

    def exporter(self, chemin):
        corps = {"format": FORMAT, "compteurs": dict(self._next),
                 "pretentions": {k: self._pretentions[k] for k in sorted(self._pretentions)},
                 "erreurs": {k: self._erreurs[k] for k in sorted(self._erreurs)},
                 "previsions": {k: self._previsions[k] for k in sorted(self._previsions)},
                 "mesures": self._mesures}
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
    def charger(cls, chemin):
        doc = json.load(open(chemin, encoding="utf-8"))
        if doc.get("format") != FORMAT:
            raise ErreurAutoevaluation("format inattendu : %r (attendu %r)"
                                       % (doc.get("format"), FORMAT))
        corps = {k: doc[k] for k in ("format", "compteurs", "pretentions", "erreurs",
                                     "previsions", "mesures")}
        if _sha(_canon(corps)) != doc.get("empreinte_contenu"):
            raise ErreurAutoevaluation("empreinte de contenu divergente — fichier altéré ou tronqué")
        obj = cls()
        obj._pretentions = doc["pretentions"]
        obj._erreurs = doc["erreurs"]
        obj._previsions = doc["previsions"]
        obj._mesures = doc["mesures"]
        for cle, valeur in doc["compteurs"].items():
            obj._next[cle] = int(valeur)
        return obj
