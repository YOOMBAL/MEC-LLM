# -*- coding: utf-8 -*-
"""
MEC-LLM — ESPACE EXPÉRIMENTAL E · composant e5 : BOUCLE EXPÉRIMENTALE INTÉGRÉE
==============================================================================
Périmètre autorisé (mandat C08 du décideur) : développement dans ESPACE_EXP_E,
SANS toucher V61, moteurs gelés, bancs historiques, historiques antérieurs ;
SANS approuver v1.0.3 ni ouvrir la phase 1 D3-R.

PIPELINE RÉEL (chaque étape délègue au composant correspondant — aucune
recopie de résultats attendus) :
  observation (e1 : origine + statut) → analyse des lacunes + questions (e3)
  → cycle avec ≥2 hypothèses CONCURRENTES + prédictions (e3)
  → planification d'expériences AVANT tout résultat (garde anti-sélection)
  → conflits d'observations tracés dans e2 (négations déclarées)
  → résultat d'expérience = entrée e1 de type « experience » (séparation
    des données) → comparaison mécanique prédiction/résultat (preuves pour/contre)
  → décision par règles FIGÉES à la planification (éliminations, conclusion)
  → conclusion provisoire JAMAIS un fait → retour en mémoire (e1 : entrée
    « decision » de statut « hypothese » ; e2 : associations preuve ;
    e4 : prévision de reproductibilité à verdict calculé).

ANTI-ARTIFICIALITÉ (imposée par le mandat) :
- aucune conclusion attendue n'est codée ici : ce fichier ne contient AUCUNE
  donnée de domaine (vérifié par un test de pureté lexicale) ;
- un résultat ne peut viser qu'une expérience PLANIFIÉE avant lui (refus sinon) ;
- les règles de décision sont figées à la planification (aucune réduction
  possible après un échec) ; la falsification est détectée au rejouage ;
- les échecs restent dans la trace (éliminations, refus) — rien n'est effacé ;
- les données (scénarios), les règles (figées) et les résultats (décisions)
  sont trois structures séparées ;
- _simuler est une fonction PURE : appliquer et rejouer utilisent LE MÊME code,
  le rejouage compare la décision enregistrée à la décision recalculée.

LIMITES DÉCLARÉES : les résultats d'expérience sont ENREGISTRÉS (déclarés),
pas mesurés par des instruments réels ; domaine synthétique ; aucune
compréhension générale, intelligence générale ou autonomie générale n'est
démontrée ; qualification permanente : NON INDEPENDANTE — ÉVALUATION INTERNE.
"""
import copy, hashlib, json, os, datetime

from memoire_connaissances_e1 import MemoireConnaissances
from relations_typees_e2 import MemoireRelations
from questions_hypotheses_e3 import MoteurQuestionsHypotheses
from autoevaluation_e4 import AutoEvaluation

FORMAT = "MEC-LLM-boucle-E/1.0"
GENESE = "0" * 64

REGLES_DEFAUT = {"seuil_refutation": 0.7}
TYPES_OBSERVATION = ("fait", "experience")
RESULTATS_VALIDES = ("observee", "absente")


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


class ErreurBoucle(ValueError):
    """Erreur de validation de la boucle expérimentale."""


class BoucleExperimentale:
    """Boucle expérimentale intégrée (composant e5, espace expérimental E)."""

    QUALIFICATION = "NON INDEPENDANTE — ÉVALUATION INTERNE"
    LIMITES_IMPOSEES = (
        "conclusion toujours provisoire : « hypothese_mieux_soutenue », jamais un fait",
        "résultats d'expérience ENREGISTRÉS (déclarés), pas produits par des instruments réels",
        "domaine synthétique : aucune généralisation au monde réel n'est démontrée",
        "aucune compréhension générale, intelligence générale ou autonomie générale n'est démontrée",
    )

    def __init__(self, memoire=None, relations=None, moteur=None, autoeval=None):
        if relations is not None and memoire is None:
            raise ErreurBoucle("relations fournie sans mémoire e1")
        if moteur is not None and memoire is None:
            raise ErreurBoucle("moteur fourni sans mémoire e1")
        self._memoire = memoire if memoire is not None else MemoireConnaissances()
        self._relations = relations if relations is not None else MemoireRelations(self._memoire)
        if relations is not None and relations._memoire is not self._memoire:
            raise ErreurBoucle("relations et mémoire sont sur des supports distincts")
        self._moteur = moteur if moteur is not None \
            else MoteurQuestionsHypotheses(self._memoire, self._relations)
        if moteur is not None and moteur._memoire is not self._memoire:
            raise ErreurBoucle("moteur et mémoire sont sur des supports distincts")
        if autoeval is not None and not isinstance(autoeval, AutoEvaluation):
            raise ErreurBoucle("autoeval doit être une AutoEvaluation (e4)")
        self._autoeval = autoeval
        self._cycles = {}
        self._next = {"C": 1, "XP": 1}

    # ---------- accès aux composants (intégration réelle e1–e4) ----------
    @property
    def memoire(self):
        return self._memoire

    @property
    def relations(self):
        return self._relations

    @property
    def moteur(self):
        return self._moteur

    @property
    def autoeval(self):
        return self._autoeval

    # ---------- outils internes ----------
    def _entree_existe(self, eid):
        try:
            self._memoire.consulter(eid)
            return True
        except KeyError:
            return False

    def _cycle(self, cid):
        if cid not in self._cycles:
            raise ErreurBoucle("cycle inconnu : %r" % (cid,))
        return self._cycles[cid]

    def _xp(self, cycle, xp_id):
        for xp in cycle["experiences_planifiees"]:
            if xp["id"] == xp_id:
                return xp
        raise ErreurBoucle("expérience planifiée inconnue : %r" % (xp_id,))

    def _id(self, prefixe):
        ident = "%s-%04d" % (prefixe, self._next[prefixe])
        self._next[prefixe] += 1
        return ident

    # ---------- étape 1 : observations (e1) ----------
    def enregistrer_observation(self, type_entree, contenu, source, confiance,
                                statut="hypothese"):
        """Enregistre une observation avec origine + statut (e1).
        Séparation des données : seuls « fait » (observation de terrain) et
        « experience » (résultat d'un protocole) sont admis ici."""
        if type_entree not in TYPES_OBSERVATION:
            raise ErreurBoucle("type d'observation invalide : %r (attendus : %s)"
                               % (type_entree, TYPES_OBSERVATION))
        return self._memoire.ajouter(type_entree, contenu, source, confiance, statut=statut)

    # ---------- étape 2 : lacunes et questions (e3) ----------
    def analyser_etat(self):
        """Lacunes + questions réellement calculées par e3 sur l'état courant."""
        return {"lacunes": self._moteur.identifier_lacunes(),
                "questions": self._moteur.generer_questions()}

    # ---------- étape 3 : planification du cycle (e3, règles figées) ----------
    def planifier_cycle(self, nom, observation_ids, hypotheses, regles=None):
        """Ouvre un cycle : ≥2 hypothèses concurrentes (exigé par e3) avec
        prédictions ; calcule les discriminants à la planification ; FIGE les
        règles de décision (aucune modification possible ensuite)."""
        if not isinstance(nom, str) or not nom.strip():
            raise ErreurBoucle("nom de cycle obligatoire")
        if regles is None:
            regles_finales = dict(REGLES_DEFAUT)
        else:
            if not isinstance(regles, dict) or set(regles) != {"seuil_refutation"}:
                raise ErreurBoucle("règles : exactement {seuil_refutation}")
            seuil = regles["seuil_refutation"]
            if not isinstance(seuil, (int, float)) or isinstance(seuil, bool) \
                    or not (0.0 <= float(seuil) <= 1.0):
                raise ErreurBoucle("seuil_refutation doit être un nombre dans [0,1]")
            regles_finales = {"seuil_refutation": round(float(seuil), 3)}
        obs_ids = list(observation_ids)
        if not obs_ids:
            raise ErreurBoucle("au moins une observation d'ancrage obligatoire")
        for eid in obs_ids:
            if not self._entree_existe(eid):
                raise ErreurBoucle("observation d'ancrage inconnue : %r" % (eid,))
        specs = []
        for h in hypotheses:
            specs.append({"enonce": h["enonce"], "predictions": list(h.get("predictions", [])),
                          "preuves_pour": list(h.get("preuves_pour", [])),
                          "preuves_contre": list(h.get("preuves_contre", []))})
        dossier_id = self._moteur.ouvrir_dossier(obs_ids, specs)  # exige ≥2 concurrentes
        dossier = self._moteur.consulter_dossier(dossier_id)
        hyps = [{"id": h["id"], "enonce": h["enonce"], "predictions": list(h["predictions"])}
                for h in dossier["hypotheses"]]
        partages = {}
        for h in hyps:
            for p in h["predictions"]:
                partages[p] = partages.get(p, 0) + 1
        discriminants = {h["id"]: [p for p in h["predictions"] if partages[p] == 1]
                         for h in hyps}
        cid = self._id("C")
        cycle = {"id": cid, "nom": nom.strip(), "dossier_id": dossier_id,
                 "observation_ids": obs_ids, "hypotheses": hyps,
                 "discriminants_plan": discriminants, "experiences_planifiees": [],
                 "experiences": [], "conflits": [], "decisions": [], "regles": regles_finales,
                 "verdict": None, "conclusion": None, "dossier_empreinte_decision": None,
                 "memoire": {}, "statut": "planifie", "limites": list(self.LIMITES_IMPOSEES),
                 "qualification": self.QUALIFICATION, "date": _now(), "historique": []}
        _evenement_chaine(cycle["historique"], "planification",
                          hypotheses=[h["id"] for h in hyps], observations=len(obs_ids),
                          regles=dict(regles_finales))
        self._cycles[cid] = cycle
        return cid

    # ---------- étape 4 : planification d'expériences AVANT les résultats ----------
    def planifier_experience(self, cid, prediction):
        """Planifie la vérification d'une prédiction. Garde anti-sélection :
        une prédiction déjà testée ne peut plus être replanifiée."""
        cycle = self._cycle(cid)
        if cycle["verdict"] is not None:
            raise ErreurBoucle("cycle %s déjà décidé" % cid)
        porteurs = [h["id"] for h in cycle["hypotheses"] if prediction in h["predictions"]]
        if not porteurs:
            raise ErreurBoucle("prédiction inconnue du cycle %s : %r" % (cid, prediction))
        for autre in cycle["experiences_planifiees"]:
            if autre["prediction"] == prediction and autre["resultat"] is not None:
                raise ErreurBoucle("prédiction déjà testée — replanification après "
                                   "résultat refusée (anti-sélection)")
        xp = {"id": self._id("XP"), "prediction": prediction, "porteurs": porteurs,
              "discriminante": len(porteurs) == 1, "resultat": None, "date_plan": _now()}
        cycle["experiences_planifiees"].append(xp)
        _evenement_chaine(cycle["historique"], "planification_experience",
                          experience=xp["id"], prediction=prediction,
                          discriminante=xp["discriminante"])
        return xp["id"]

    def experiences_discriminantes(self, cid):
        """Vue des vérifications capables de départager les hypothèses
        (discriminants calculés À LA PLANIFICATION) + discriminants non planifiés."""
        cycle = self._cycle(cid)
        vues = [{"experience": xp["id"], "prediction": xp["prediction"],
                 "porteurs": xp["porteurs"], "discriminante": xp["discriminante"],
                 "resultat": (dict(xp["resultat"]) if xp["resultat"] else None)}
                for xp in cycle["experiences_planifiees"]]
        planifies = {xp["prediction"] for xp in cycle["experiences_planifiees"]}
        for hid, preds in cycle["discriminants_plan"].items():
            for p in preds:
                if p not in planifies:
                    vues.append({"experience": None, "prediction": p,
                                 "porteurs": [hid], "discriminante": True,
                                 "resultat": None})
        return vues

    # ---------- étape 5 : conflits d'observations (e2) ----------
    def declarer_conflit(self, cid, obs_a, obs_b, preuve):
        """Déclare deux observations contradictoires : relation e2
        NEGATION_ASSOCIATION tracée (forcer=True → jamais en statut validée)."""
        cycle = self._cycle(cid)
        if cycle["verdict"] is not None:
            raise ErreurBoucle("cycle %s déjà décidé" % cid)
        for eid in (obs_a, obs_b):
            if eid not in cycle["observation_ids"]:
                raise ErreurBoucle("observation hors cycle : %r" % (eid,))
        if obs_a == obs_b:
            raise ErreurBoucle("auto-conflit refusé")
        rid = self._relations.ajouter("NEGATION_ASSOCIATION", obs_a, obs_b, [preuve],
                                      forcer=True)
        cycle["conflits"].append({"observations": [obs_a, obs_b], "relation": rid})
        _evenement_chaine(cycle["historique"], "conflit_declare", relation=rid)
        return rid

    def resoudre_conflit(self, cid, motif, source):
        """Résout les conflits déclarés en réfutant leurs relations e2
        (les preuves antérieures sont conservées)."""
        cycle = self._cycle(cid)
        if cycle["verdict"] is not None:
            raise ErreurBoucle("cycle %s déjà décidé" % cid)
        if not cycle["conflits"]:
            raise ErreurBoucle("aucun conflit déclaré sur %s" % cid)
        if not motif or not str(motif).strip() or not source or not str(source).strip():
            raise ErreurBoucle("motif et source obligatoires (traçabilité)")
        resolus = []
        for conflit in cycle["conflits"]:
            self._relations.refuter(conflit["relation"], str(motif).strip(), str(source).strip())
            resolus.append(conflit["relation"])
        _evenement_chaine(cycle["historique"], "conflit_resolu", relations=resolus,
                          motif=str(motif).strip())
        return resolus

    # ---------- étape 6 : résultats d'expérience + comparaison mécanique ----------
    def enregistrer_experience(self, cid, xp_id, observation_id, resultat):
        """Compare un résultat d'expérience à la prédiction planifiée.
        Le résultat DOIT être une entrée e1 de type « experience » (séparation
        des données) et viser une expérience PLANIFIÉE (anti-sélection).
        observee → preuve POUR ; absente → preuve CONTRE (e3)."""
        cycle = self._cycle(cid)
        if cycle["verdict"] is not None:
            raise ErreurBoucle("cycle %s déjà décidé" % cid)
        xp = self._xp(cycle, xp_id)
        if xp["resultat"] is not None:
            raise ErreurBoucle("%s a déjà un résultat (un résultat par expérience)"
                               % xp_id)
        if resultat not in RESULTATS_VALIDES:
            raise ErreurBoucle("résultat invalide : %r (attendus : %s)"
                               % (resultat, RESULTATS_VALIDES))
        if not self._entree_existe(observation_id):
            raise ErreurBoucle("entrée résultat inconnue : %r" % (observation_id,))
        obs = self._memoire.consulter(observation_id)
        if obs["type"] != "experience":
            raise ErreurBoucle("séparation des données : le résultat doit être une "
                               "entrée de type « experience » (reçu : %s)" % obs["type"])
        preuve = {"description": "%s : prédiction « %s » — résultat « %s »"
                  % (xp_id, xp["prediction"], resultat),
                  "source": obs["source"], "confiance": obs["confiance"]}
        orientation = "pour" if resultat == "observee" else "contre"
        dossier = self._moteur.consulter_dossier(cycle["dossier_id"])
        statuts = {h["id"]: h["statut"] for h in dossier["hypotheses"]}
        ajoutees, ignorees = [], []
        for hid in xp["porteurs"]:
            if statuts.get(hid) == "vivante":
                self._moteur.ajouter_preuve(cycle["dossier_id"], hid, preuve, orientation)
                ajoutees.append(hid)
            else:
                ignorees.append(hid)  # déjà éliminée : sa trace existe déjà
        xp["resultat"] = {"observation_id": observation_id, "resultat": resultat,
                          "confiance": obs["confiance"], "date": _now()}
        cycle["experiences"].append({"experience": xp_id, "observation_id": observation_id,
                                     "resultat": resultat, "orientation": orientation,
                                     "porteurs_vivants": ajoutees, "porteurs_ignores": ignorees})
        cycle["statut"] = "en_cours"
        _evenement_chaine(cycle["historique"], "resultat_experience",
                          experience=xp_id, resultat=resultat,
                          observation=observation_id, orientation=orientation)
        return {"experience": xp_id, "orientation": orientation,
                "preuves_ajoutees": ajoutees, "porteurs_ignores": ignorees}

    # ---------- décision : fonction PURE partagée (appliquer / rejouer) ----------
    def _simuler(self, cycle):
        """Décision recalculée SANS effet de bord, selon les règles FIGÉES."""
        regles = cycle["regles"]
        vivantes = [h["id"] for h in cycle["hypotheses"]]
        eliminations, raisons = [], []
        actifs = [c["relation"] for c in cycle["conflits"]
                  if c["relation"] in self._relations._relations
                  and self._relations._relations[c["relation"]]["statut"] != "refutee"]
        if actifs:
            raisons.append("observations contradictoires non résolues (%s)"
                           % ", ".join(actifs))
        resultats_discriminants = [xp for xp in cycle["experiences_planifiees"]
                                   if xp["resultat"] is not None and xp["discriminante"]]
        if not resultats_discriminants and not actifs:
            raisons.append("aucun résultat discriminant — observations non discriminantes")
        for xp in cycle["experiences_planifiees"]:
            res = xp["resultat"]
            if res is None or not xp["discriminante"] or res["resultat"] != "absente":
                continue
            if res["confiance"] < regles["seuil_refutation"]:
                continue
            for hid in xp["porteurs"]:
                if hid in vivantes:
                    vivantes.remove(hid)
                    eliminations.append({
                        "hypothese": hid, "experience": xp["id"],
                        "confiance": res["confiance"],
                        "motif": "%s : prédiction discriminante « %s » absente "
                                 "(confiance %.2f ≥ seuil %.2f)"
                                 % (xp["id"], xp["prediction"], res["confiance"],
                                    regles["seuil_refutation"])})
        if not actifs:
            if not vivantes:
                raisons.append("aucune hypothèse vivante : toutes éliminées")
            elif len(vivantes) > 1:
                raisons.append("hypothèses concurrentes encore vivantes : %s"
                               % ", ".join(vivantes))
            else:
                chef = vivantes[0]
                dossier = self._moteur.consulter_dossier(cycle["dossier_id"])
                hyp = [x for x in dossier["hypotheses"] if x["id"] == chef][0]
                sources = {p["source"] for p in hyp["preuves_pour"]}
                soutien = (sum(p["confiance"] for p in hyp["preuves_pour"])
                           - sum(p["confiance"] for p in hyp["preuves_contre"]))
                if len(hyp["preuves_pour"]) < 2:
                    raisons.append("preuves pour : %d/2" % len(hyp["preuves_pour"]))
                if len(sources) < 2:
                    raisons.append("sources distinctes pour : %d/2" % len(sources))
                if soutien < self._moteur.MINIMUM_SOUTIEN:
                    raisons.append("soutien total insuffisant : %.2f < %.2f"
                                   % (soutien, self._moteur.MINIMUM_SOUTIEN))
        verdict = "refus" if raisons else "conclusion_provisoire"
        return {"verdict": verdict, "raisons": raisons, "eliminations": eliminations,
                "vivante": (vivantes[0] if verdict == "conclusion_provisoire" else None)}

    # ---------- étape 7 : décision (effets réels via e3) ----------
    def appliquer_regles_decision(self, cid):
        """Applique la décision calculée par _simuler : éliminations réelles (e3,
        tracées, rien n'est effacé) puis conclusion via e3.conclure (qui refuse
        de son côté si les critères ne sont pas réunis — double vérification)."""
        cycle = self._cycle(cid)
        if cycle["verdict"] is not None:
            raise ErreurBoucle("cycle %s déjà décidé — rejouer() pour vérifier" % cid)
        sim = self._simuler(cycle)
        dossier_id = cycle["dossier_id"]
        appliquees = []
        for elim in sim["eliminations"]:
            xp = self._xp(cycle, elim["experience"])
            self._moteur.eliminer(dossier_id, elim["hypothese"],
                                  {"description": "%s : prédiction « %s » — résultat « absente »"
                                   % (elim["experience"], xp["prediction"]),
                                   "source": "résultat d'expérience %s" % elim["experience"],
                                   "confiance": elim["confiance"]},
                                  elim["motif"])
            appliquees.append(dict(elim))
        conclusion = None
        if sim["verdict"] == "conclusion_provisoire":
            conclusion = self._moteur.conclure(dossier_id)  # doit réussir (sinon anomalie)
        decision = {"index": len(cycle["decisions"]) + 1, "verdict": sim["verdict"],
                    "raisons": list(sim["raisons"]), "eliminations": appliquees,
                    "conclusion": (dict(conclusion) if conclusion else None),
                    "date": _now()}
        cycle["decisions"].append(decision)
        cycle["verdict"] = sim["verdict"]
        cycle["conclusion"] = dict(conclusion) if conclusion else None
        cycle["dossier_empreinte_decision"] = \
            _sha(_canon(self._moteur.consulter_dossier(dossier_id)))
        cycle["statut"] = "decide"
        _evenement_chaine(cycle["historique"], "decision", verdict=sim["verdict"],
                          eliminations=[e["hypothese"] for e in appliquees],
                          raisons=list(sim["raisons"]))
        return dict(decision)

    # ---------- étape 8 : clôture — retour en mémoire (e1, e2, e4) ----------
    def clore_cycle(self, cid):
        """Consigne l'issue en mémoire : entrée e1 de type « decision » avec
        statut « hypothese » (JAMAIS un fait) ; associations e2 entre la
        conclusion et les observations d'ancrage ; prévision e4 de
        reproductibilité à verdict calculé."""
        cycle = self._cycle(cid)
        if cycle["verdict"] is None:
            raise ErreurBoucle("cycle %s non décidé" % cid)
        if cycle["statut"] == "clos":
            raise ErreurBoucle("cycle %s déjà clos" % cid)
        if cycle["verdict"] == "conclusion_provisoire":
            dossier = self._moteur.consulter_dossier(cycle["dossier_id"])
            hyp = [x for x in dossier["hypotheses"]
                   if x["id"] == cycle["conclusion"]["hypothese"]][0]
            soutien = (sum(p["confiance"] for p in hyp["preuves_pour"])
                       - sum(p["confiance"] for p in hyp["preuves_contre"]))
            sources = {p["source"] for p in hyp["preuves_pour"]}
            confiance = round(min(0.95, 0.5 + soutien / 10.0), 3)  # heuristique déclarée
            contenu = {"cycle": cid, "issue": "conclusion_provisoire",
                       "enonce": cycle["conclusion"]["enonce"],
                       "statut_epistemique": "hypothese_mieux_soutenue",
                       "niveau": "provisoire", "soutien": round(soutien, 3)}
            eid = self._memoire.ajouter("decision", contenu, "boucle e5 (cycle %s)" % cid,
                                        confiance, statut="hypothese")
            for obs_id in cycle["observation_ids"]:
                self._relations.ajouter("ASSOCIATION", eid, obs_id,
                                        [{"description": "observation d'ancrage appuyant "
                                          "la conclusion du cycle %s" % cid,
                                          "source": "boucle e5", "confiance": 0.8}])
            cycle["memoire"] = {"entree_decision": eid,
                                "associations": len(cycle["observation_ids"])}
            incertitudes = {"soutien_leader": round(soutien, 3),
                            "sources_pour": len(sources),
                            "seuil_refutation": cycle["regles"]["seuil_refutation"],
                            "concurrentes_eliminees": len(cycle["conclusion"]["concurrentes_eliminees"]),
                            "conflits_non_resolus": [c["relation"] for c in cycle["conflits"]
                                                     if c["relation"] in self._relations._relations
                                                     and self._relations._relations[c["relation"]]["statut"] != "refutee"]}
        else:
            eid = self._memoire.ajouter("decision",
                                        {"cycle": cid, "issue": "refus",
                                         "raisons": list(cycle["decisions"][-1]["raisons"])},
                                        "boucle e5 (cycle %s)" % cid, 0.9,
                                        statut="hypothese")
            cycle["memoire"] = {"entree_decision": eid}
            incertitudes = {"seuil_refutation": cycle["regles"]["seuil_refutation"],
                            "conflits_non_resolus": [c["relation"] for c in cycle["conflits"]
                                                     if c["relation"] in self._relations._relations
                                                     and self._relations._relations[c["relation"]]["statut"] != "refutee"]}
        if self._autoeval is not None:
            conforme = 1 if self.rejouer(cid)["conforme"] else 0
            prev = self._autoeval.enregistrer_prevision(
                "e5", "rejouer_conforme_%s_%s" % (cycle["nom"], cid), 1, "min",
                "reproductibilité du cycle %s (%s)" % (cid, cycle["nom"]))
            self._autoeval.enregistrer_resultat(prev, conforme, "boucle e5 (rejouer)")
            cycle["memoire"]["e4_prevision"] = prev
            cycle["memoire"]["e4_conforme"] = conforme
        cycle["incertitudes"] = incertitudes
        cycle["statut"] = "clos"
        _evenement_chaine(cycle["historique"], "cloture",
                          entree_decision=eid, verdict=cycle["verdict"])
        return {"cycle": cid, "verdict": cycle["verdict"],
                "conclusion": (dict(cycle["conclusion"]) if cycle["conclusion"] else None),
                "raisons": list(cycle["decisions"][-1]["raisons"]),
                "limites": list(cycle["limites"]), "incertitudes": dict(incertitudes),
                "qualification": self.QUALIFICATION, "entree_decision": eid}

    # ---------- reproductibilité ----------
    def rejouer(self, cid):
        """Rejoue la décision avec LE MÊME code pur (_simuler) et compare à la
        décision enregistrée : divergences = falsification ou état modifié
        après décision (empreinte du dossier, chaînes d'intégrité)."""
        cycle = self._cycle(cid)
        if cycle["verdict"] is None:
            raise ErreurBoucle("cycle %s non décidé : rien à rejouer" % cid)
        divergences = []
        sim = self._simuler(cycle)
        derniere = cycle["decisions"][-1]
        if sim["verdict"] != derniere["verdict"]:
            divergences.append("verdict rejoué « %s » ≠ enregistré « %s »"
                               % (sim["verdict"], derniere["verdict"]))
        if sorted(sim["raisons"]) != sorted(derniere["raisons"]):
            divergences.append("raisons divergentes : %s" % sim["raisons"])
        if [e["hypothese"] for e in sim["eliminations"]] != \
                [e["hypothese"] for e in derniere["eliminations"]]:
            divergences.append("séquence d'éliminations divergente")
        empreinte_actuelle = _sha(_canon(self._moteur.consulter_dossier(cycle["dossier_id"])))
        if empreinte_actuelle != cycle.get("dossier_empreinte_decision"):
            divergences.append("empreinte du dossier divergente — modification "
                               "après décision")
        integrite = self.verifier_integrite()
        if not integrite["ok"]:
            divergences.extend(integrite["problemes"])
        return {"conforme": not divergences, "divergences": divergences}

    # ---------- intégrité ----------
    def verifier_integrite(self):
        problemes = []
        for cid in sorted(self._cycles):
            cycle = self._cycles[cid]
            prev = GENESE
            for ev in cycle["historique"]:
                if _sha(prev + _canon({k: v for k, v in ev.items() if k != "hash"})) \
                        != ev.get("hash"):
                    problemes.append("%s : chaîne d'historique rompue" % cid)
                prev = ev.get("hash")
            for eid in cycle["observation_ids"]:
                if not self._entree_existe(eid):
                    problemes.append("%s : observation e1 manquante %s" % (cid, eid))
            if cycle["dossier_id"] not in self._moteur._dossiers:
                problemes.append("%s : dossier e3 manquant %s" % (cid, cycle["dossier_id"]))
            for conflit in cycle["conflits"]:
                if conflit["relation"] not in self._relations._relations:
                    problemes.append("%s : relation de conflit e2 manquante %s"
                                     % (cid, conflit["relation"]))
            for xp in cycle["experiences_planifiees"]:
                if xp["resultat"] is not None \
                        and not self._entree_existe(xp["resultat"]["observation_id"]):
                    problemes.append("%s : entrée résultat manquante pour %s"
                                     % (cid, xp["id"]))
        for cle in ("C", "XP"):
            if self._next[cle] < 1:
                problemes.append("compteur %s incohérent" % cle)
        return {"ok": not problemes, "problemes": problemes,
                "cycles": len(self._cycles)}

    # ---------- statistiques / persistance ----------
    def nb_cycles(self):
        return len(self._cycles)

    def consulter_cycle(self, cid):
        return copy.deepcopy(self._cycle(cid))

    def stats(self):
        par_verdict = {}
        for cycle in self._cycles.values():
            cle = cycle["verdict"] or "non_decide"
            par_verdict[cle] = par_verdict.get(cle, 0) + 1
        return {"cycles": len(self._cycles), "par_verdict": par_verdict,
                "experiences": sum(len(c["experiences"]) for c in self._cycles.values())}

    def exporter(self, chemin):
        corps = {"format": FORMAT, "compteurs": dict(self._next),
                 "cycles": {k: self._cycles[k] for k in sorted(self._cycles)}}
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
    def charger(cls, chemin, memoire=None, relations=None, moteur=None, autoeval=None):
        doc = json.load(open(chemin, encoding="utf-8"))
        if doc.get("format") != FORMAT:
            raise ErreurBoucle("format inattendu : %r (attendu %r)"
                               % (doc.get("format"), FORMAT))
        corps = {k: doc[k] for k in ("format", "compteurs", "cycles")}
        if _sha(_canon(corps)) != doc.get("empreinte_contenu"):
            raise ErreurBoucle("empreinte de contenu divergente — fichier altéré ou tronqué")
        obj = cls(memoire=memoire, relations=relations, moteur=moteur, autoeval=autoeval)
        obj._cycles = doc["cycles"]
        for cle, valeur in doc["compteurs"].items():
            obj._next[cle] = int(valeur)
        return obj
