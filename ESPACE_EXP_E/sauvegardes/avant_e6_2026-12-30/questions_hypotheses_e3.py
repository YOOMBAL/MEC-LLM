# -*- coding: utf-8 -*-
"""
MEC-LLM — ESPACE EXPÉRIMENTAL E · composant e3 : QUESTIONS ET HYPOTHÈSES
========================================================================
Périmètre autorisé (MASTER-AUTONOMOUS-1.0) : compréhension/raisonnement en
PRIORITÉS 4–5, DANS L'ESPACE INDÉPENDANT E (priorités 2–3 satisfaites par e1/e2).
Supports : e1 (mémoire de connaissances) et, en option, e2 (relations typées).
Aucun moteur (M11–M14), aucun banc, aucun historique modifié ; aucune dépendance
à l'approbation D3-R.

DÉCISIONS DE CONCEPTION (traçables) :
- QUESTIONS générées à partir de l'état de la connaissance : entrées e1 en
  statut « hypothese » → question de vérification (priorité = 1 − confiance) ;
  entrées « contested » → question d'arbitrage ; inconnues déclarées → question
  d'exploration ; relations e2 mal documentées → question de documentation ;
  contradictions e2 actives → question d'arbitrage de relation. Chaque question
  porte ses ANCRAGES et ses INFORMATIONS MANQUANTES. Les questions sont
  dédupliquées (même type + mêmes ancrages + même texte → pas de doublon).
- INCONNUES : lacunes déclarées explicitement (U-0001…), comblées de façon
  tracée par une entrée e1 (jamais silencieusement).
- DOSSIERS D'HYPOTHÈSES CONCURRENTES : un dossier exige AU MOINS 2 hypothèses
  (refus d'un dossier mono-hypothèse). Preuves pour/contre sourcées. Élimination
  = réfutation tracée (l'hypothèse éliminée reste consultable). Tant qu'une
  hypothèse concurrente est VIVANTE, aucune conclusion n'est produite.
- PREUVES NÉCESSAIRES : pour chaque hypothèse vivante — nombre de preuves pour,
  sources distinctes, prédictions DISCRIMINANTES (non partagées par les
  concurrentes vivantes), liste des manquants.
- CONCLUSION PAR DÉFAUT REFUSÉE (ErreurConclusionInsuffisante avec raisons) :
  il faut UNE hypothèse vivante, ≥2 preuves pour, ≥2 sources distinctes et un
  soutien total ≥ MINIMUM_SOUTIEN. La conclusion produite est toujours
  « hypothese_mieux_soutenue », niveau « provisoire », JAMAIS un fait.
- FAIT / HYPOTHÈSE / DÉDUCTION : statut épistémique explicite par entrée
  (validee→fait, hypothese→hypothese, contested→conteste, refutee→refute) ;
  les déductions (DD-0001…) portent leur chaîne (prémisses, règle, conclusion) ;
  prémisse réfutée → déduction REFUSÉE ; toute prémisse non validée →
  « deduction_speculative » ; même avec toutes les prémisses validées, le
  statut reste « deduction_solide » — une déduction n'est JAMAIS un fait.
- INTÉGRITÉ : chaînes de hachage sur l'historique des dossiers, intégrité
  référentielle (ancrages/observations/prémisses existent), export/import
  FORMAT MEC-LLM-questions-E/1.0 avec empreinte de contenu et détection
  d'altération.

LIMITES DÉCLARÉES : ce composant ORGANISE des questions, des hypothèses et des
déductions déclarées ; il ne découvre pas le monde et ne comprend pas les
textes. Les scores sont des sommes de confiances déclarées — pas une mesure de
vérité. Les capacités générales de raisonnement ne sont PAS démontrées :
seuls les mécanismes listés sont testés.
"""
import copy, hashlib, json, os, datetime

from memoire_connaissances_e1 import MemoireConnaissances
from relations_typees_e2 import MemoireRelations

FORMAT = "MEC-LLM-questions-E/1.0"
GENESE = "0" * 64


def _now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds") + "Z"


def _canon(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False)


def _sha(texte):
    return hashlib.sha256(texte.encode("utf-8")).hexdigest()


def _apercu(contenu, limite=120):
    texte = _canon(contenu)
    return texte if len(texte) <= limite else texte[:limite - 3] + "…"


class ErreurQuestions(ValueError):
    """Erreur de validation du moteur de questions/hypothèses."""


class ErreurConclusionInsuffisante(ErreurQuestions):
    """Refus de conclusion : preuves insuffisantes. .raisons = liste détaillée."""

    def __init__(self, raisons):
        super().__init__("conclusion refusée : " + " ; ".join(raisons))
        self.raisons = list(raisons)


def _evenement_chaine(historique, operation, **details):
    """Événement d'historique avec chaîne de hachage (append-only)."""
    ev = {"index": len(historique) + 1, "horodatage": _now(), "operation": operation}
    ev.update(details)
    prev = historique[-1]["hash"] if historique else GENESE
    ev["hash"] = _sha(prev + _canon({k: v for k, v in ev.items() if k != "hash"}))
    historique.append(ev)


def _valider_preuve(p):
    if not isinstance(p, dict):
        raise ErreurQuestions("chaque preuve doit être un dict")
    desc, src, conf = p.get("description"), p.get("source"), p.get("confiance")
    if not isinstance(desc, str) or not desc.strip():
        raise ErreurQuestions("chaque preuve exige une description non vide")
    if not isinstance(src, str) or not src.strip():
        raise ErreurQuestions("chaque preuve exige une source (origine)")
    if not isinstance(conf, (int, float)) or isinstance(conf, bool) \
            or not (0.0 <= float(conf) <= 1.0):
        raise ErreurQuestions("confiance de preuve dans [0,1]")
    return {"description": desc.strip(), "source": src.strip(),
            "confiance": round(float(conf), 3), "date": p.get("date") or _now()}


STATUT_EPISTEMIQUE = {"validee": "fait", "hypothese": "hypothese",
                      "contested": "conteste", "refutee": "refute"}


class MoteurQuestionsHypotheses:
    """Moteur de questions / hypothèses (composant e3, espace expérimental E)."""

    SEUIL_ECART = 1.0        # informatif : l'écart n'ouvre PAS la conclusion tant
    MINIMUM_SOUTIEN = 1.0    # qu'une concurrente vit ; soutien minimal requis

    def __init__(self, memoire, relations=None):
        if not isinstance(memoire, MemoireConnaissances):
            raise ErreurQuestions("e3 exige une MemoireConnaissances (e1)")
        if relations is not None and not isinstance(relations, MemoireRelations):
            raise ErreurQuestions("l'argument relations doit être une MemoireRelations (e2)")
        self._memoire = memoire
        self._relations = relations
        self._questions = {}
        self._inconnues = {}
        self._dossiers = {}
        self._deductions = {}
        self._next = {"Q": 1, "U": 1, "D": 1, "DD": 1}

    # ---------- outils internes ----------
    def _entree_existe(self, eid):
        try:
            self._memoire.consulter(eid)
            return True
        except KeyError:
            return False

    def _question(self, type_q, texte, ancrages, manquants, priorite):
        cle = (type_q, tuple(sorted(ancrages)), texte)
        for q in self._questions.values():
            if (q["type"], tuple(sorted(q["ancrages"])), q["texte"]) == cle:
                return q["id"]  # déduplication : pas de double question identique
        qid = "Q-%04d" % self._next["Q"]
        self._next["Q"] += 1
        self._questions[qid] = {"id": qid, "type": type_q, "texte": texte,
                                "ancrages": list(ancrages),
                                "informations_manquantes": list(manquants),
                                "priorite": round(float(priorite), 3), "date": _now()}
        return qid

    def _dossier(self, did):
        if did not in self._dossiers:
            raise ErreurQuestions("dossier inconnu : %r" % (did,))
        return self._dossiers[did]

    def _hypothese(self, d, hid):
        for h in d["hypotheses"]:
            if h["id"] == hid:
                return h
        raise ErreurQuestions("hypothèse inconnue : %r" % (hid,))

    @staticmethod
    def _score(hyp):
        return (sum(p["confiance"] for p in hyp["preuves_pour"])
                - sum(p["confiance"] for p in hyp["preuves_contre"]))

    def _vivantes(self, d):
        return [h for h in d["hypotheses"] if h["statut"] == "vivante"]

    # ---------- inconnues ----------
    def declarer_inconnue(self, sujet, raison=None, priorite=0.5):
        if not isinstance(sujet, str) or not sujet.strip():
            raise ErreurQuestions("sujet de l'inconnue obligatoire")
        if not isinstance(priorite, (int, float)) or isinstance(priorite, bool) \
                or not (0.0 <= float(priorite) <= 1.0):
            raise ErreurQuestions("priorité dans [0,1]")
        sujet = sujet.strip()
        for u in self._inconnues.values():
            if u["sujet"] == sujet:
                raise ErreurQuestions("inconnue déjà déclarée : %s (%s)" % (u["id"], u["sujet"]))
        uid = "U-%04d" % self._next["U"]
        self._next["U"] += 1
        self._inconnues[uid] = {"id": uid, "sujet": sujet,
                                "raison": (str(raison).strip() if raison else None),
                                "statut": "ouverte", "id_entree": None,
                                "priorite": round(float(priorite), 3), "date": _now()}
        return uid

    def combler_inconnue(self, uid, id_entree, motif, source):
        if uid not in self._inconnues:
            raise ErreurQuestions("inconnue inconnue : %r" % (uid,))
        u = self._inconnues[uid]
        if u["statut"] != "ouverte":
            raise ErreurQuestions("inconnue déjà comblée (%s)" % u["id_entree"])
        if not self._entree_existe(id_entree):
            raise ErreurQuestions("entrée e1 inconnue : %r" % (id_entree,))
        if not motif or not str(motif).strip() or not source or not str(source).strip():
            raise ErreurQuestions("motif et source obligatoires (traçabilité)")
        u["statut"] = "comblee"
        u["id_entree"] = id_entree
        u["motif_comblement"] = {"motif": str(motif).strip(), "source": str(source).strip(),
                                 "date": _now()}
        return dict(u)

    # ---------- questions ----------
    def generer_questions(self):
        """Génère/déduplique les questions découlant de l'état de la connaissance."""
        for e in self._memoire.chercher(statut="hypothese"):
            self._question("verification",
                           "Quelles preuves confirmeraient ou infirmeraient « %s » ?"
                           % _apercu(e["contenu"]), [e["id"]],
                           ["preuve confirmante sourcée", "preuve infirmante sourcée"],
                           1.0 - e["confiance"])
        for e in self._memoire.chercher(statut="contested"):
            self._question("arbitrage",
                           "Trancher le désaccord sur « %s » : quelle donnée externe départage ?"
                           % _apercu(e["contenu"]), [e["id"]],
                           ["donnée externe indépendante"], 0.9)
        for u in self._inconnues.values():
            if u["statut"] == "ouverte":
                self._question("exploration",
                               "Que sait-on de « %s » ? Quelles observations combleraient cette lacune ?"
                               % u["sujet"], [u["id"]],
                               ["observations sur %s" % u["sujet"]], u["priorite"])
        if self._relations is not None:
            for rel in self._relations.chercher():
                if rel["statut"] == "refutee":
                    continue
                if not rel["documentation"]["suffisante"]:
                    self._question("documentation",
                                   "Compléter la documentation de la relation %s (%s entre %s et %s) : %s"
                                   % (rel["id"], rel["type"], rel["source_id"], rel["cible_id"],
                                      "; ".join(rel["documentation"]["manquants"])),
                                   [rel["id"]], list(rel["documentation"]["manquants"]), 0.6)
                for c in rel["contradictions"]:
                    autre = self._relations._relations.get(c)
                    if autre is not None and autre["statut"] != "refutee":
                        self._question("arbitrage_relation",
                                       "Résoudre la contradiction %s ↔ %s : quelle preuve externe départage ?"
                                       % (rel["id"], c), [rel["id"], c],
                                       ["preuve externe départageant la contradiction"], 0.9)
        questions = sorted(self._questions.values(),
                           key=lambda q: (-q["priorite"], q["id"]))
        return copy.deepcopy(questions)

    # ---------- dossiers d'hypothèses concurrentes ----------
    def ouvrir_dossier(self, observation_ids, hypotheses):
        ids = list(observation_ids)
        if not ids:
            raise ErreurQuestions("au moins une observation (entrée e1) obligatoire")
        for eid in ids:
            if not self._entree_existe(eid):
                raise ErreurQuestions("observation inconnue dans la mémoire e1 : %r" % (eid,))
        if not isinstance(hypotheses, list) or len(hypotheses) < 2:
            raise ErreurQuestions("au moins 2 hypothèses CONCURRENTES obligatoires "
                                  "(refus d'un dossier mono-hypothèse)")
        hyps, vus = [], set()
        for i, h in enumerate(hypotheses, start=1):
            if not isinstance(h, dict):
                raise ErreurQuestions("chaque hypothèse doit être un dict")
            enonce = h.get("enonce")
            if not isinstance(enonce, str) or not enonce.strip():
                raise ErreurQuestions("chaque hypothèse exige un énoncé non vide")
            enonce = enonce.strip()
            if enonce in vus:
                raise ErreurQuestions("énoncé dupliqué dans le dossier : « %s »" % enonce)
            vus.add(enonce)
            hyps.append({"id": "H%d" % i, "enonce": enonce,
                         "preuves_pour": [_valider_preuve(p) for p in h.get("preuves_pour", [])],
                         "preuves_contre": [_valider_preuve(p) for p in h.get("preuves_contre", [])],
                         "predictions": [str(p).strip() for p in h.get("predictions", [])
                                         if str(p).strip()],
                         "statut": "vivante"})
        did = "D-%04d" % self._next["D"]
        self._next["D"] += 1
        d = {"id": did, "observation_ids": ids, "hypotheses": hyps, "statut": "ouvert",
             "conclusion": None, "historique": []}
        _evenement_chaine(d["historique"], "ouverture", observations=ids,
                          hypotheses=[h["id"] for h in hyps])
        self._dossiers[did] = d
        return did

    def ajouter_preuve(self, did, hid, preuve, pour_ou_contre):
        d = self._dossier(did)
        if d["statut"] != "ouvert":
            raise ErreurQuestions("dossier %s clos : ajout de preuve refusé" % did)
        h = self._hypothese(d, hid)
        if h["statut"] != "vivante":
            raise ErreurQuestions("hypothèse %s éliminée : preuve refusée" % hid)
        p = _valider_preuve(preuve)
        if pour_ou_contre == "pour":
            h["preuves_pour"].append(p)
        elif pour_ou_contre == "contre":
            h["preuves_contre"].append(p)
        else:
            raise ErreurQuestions("pour_ou_contre doit être « pour » ou « contre »")
        _evenement_chaine(d["historique"], "ajout_preuve", hypothese=hid,
                          orientation=pour_ou_contre,
                          preuve={"description": p["description"], "source": p["source"],
                                  "confiance": p["confiance"]})
        return self.consulter_dossier(did)

    def eliminer(self, did, hid, preuve_contre, motif):
        d = self._dossier(did)
        if d["statut"] != "ouvert":
            raise ErreurQuestions("dossier %s clos : élimination refusée" % did)
        h = self._hypothese(d, hid)
        if h["statut"] != "vivante":
            raise ErreurQuestions("hypothèse %s déjà éliminée" % hid)
        p = _valider_preuve(preuve_contre)
        h["preuves_contre"].append(p)
        h["statut"] = "refutee"  # conservée : l'élimination n'efface rien
        _evenement_chaine(d["historique"], "elimination", hypothese=hid,
                          preuve={"description": p["description"], "source": p["source"],
                                  "confiance": p["confiance"]}, motif=str(motif).strip())
        return self.consulter_dossier(did)

    def classer(self, did):
        """Classement par somme de confiances déclarées (heuristique, pas vérité).
        Avec ≥2 hypothèses vivantes, le classement est déclaré NON CONCLUANT."""
        d = self._dossier(did)
        vivantes = self._vivantes(d)
        ordre = sorted(vivantes, key=lambda h: (-self._score(h), h["id"]))
        classement = [{"id": h["id"], "score": round(self._score(h), 3),
                       "nb_pour": len(h["preuves_pour"]),
                       "nb_contre": len(h["preuves_contre"])} for h in ordre]
        ecart = (round(self._score(ordre[0]) - self._score(ordre[1]), 3)
                 if len(ordre) >= 2 else None)
        return {"dossier": did, "classement": classement,
                "vivantes": [h["id"] for h in vivantes],
                "eliminees": [h["id"] for h in d["hypotheses"] if h["statut"] == "refutee"],
                "ecart": ecart,
                "classement_non_concluant": len(vivantes) >= 2,
                "soutien_faible": bool(ordre) and self._score(ordre[0]) < self.MINIMUM_SOUTIEN}

    def preuves_necessaires(self, did):
        """Ce qu'il manque pour décider : par hypothèse vivante — soutien actuel,
        prédictions discriminantes (non partagées par les concurrentes vivantes)."""
        d = self._dossier(did)
        vivantes = self._vivantes(d)
        res = []
        for h in vivantes:
            autres = [o for o in vivantes if o["id"] != h["id"]]
            pred_autres = {p for o in autres for p in o["predictions"]}
            discriminants = [p for p in h["predictions"] if p not in pred_autres]
            sources = {p["source"] for p in h["preuves_pour"]}
            manquants = []
            if len(h["preuves_pour"]) < 2:
                manquants.append("preuves pour : %d/2" % len(h["preuves_pour"]))
            if len(sources) < 2:
                manquants.append("sources distinctes pour : %d/2" % len(sources))
            if autres:
                manquants.append("éliminer ou départager : %s"
                                 % ", ".join(o["id"] for o in autres))
            res.append({"hypothese": h["id"], "preuves_pour": len(h["preuves_pour"]),
                        "sources_distinctes_pour": len(sources),
                        "discriminants_possibles": discriminants,
                        "manquants": manquants})
        return res

    def conclure(self, did):
        """CONCLUSION PAR DÉFAUT REFUSÉE. Produite seulement si une hypothèse
        vivante unique a ≥2 preuves pour, ≥2 sources distinctes et un soutien
        ≥ MINIMUM_SOUTIEN. La conclusion reste « hypothese_mieux_soutenue »,
        provisoire, JAMAIS un fait."""
        d = self._dossier(did)
        if d["statut"] == "conclu":
            raise ErreurQuestions("dossier déjà conclu")
        vivantes = self._vivantes(d)
        if not vivantes:
            raise ErreurConclusionInsuffisante(
                ["aucune hypothèse vivante : ouvrir un nouveau dossier ou réviser"])
        if len(vivantes) > 1:
            raise ErreurConclusionInsuffisante(
                ["hypothèses concurrentes encore vivantes : %s — éliminer ou "
                 "départager par des observations discriminantes"
                 % ", ".join(h["id"] for h in vivantes)])
        leader = vivantes[0]  # une seule hypothèse vivante (les concurrentes vivantes
        sources = {p["source"] for p in leader["preuves_pour"]}  # sont déjà refusées)
        manquants = []
        if len(leader["preuves_pour"]) < 2:
            manquants.append("preuves pour : %d/2" % len(leader["preuves_pour"]))
        if len(sources) < 2:
            manquants.append("sources distinctes pour : %d/2" % len(sources))
        if self._score(leader) < self.MINIMUM_SOUTIEN:
            manquants.append("soutien total insuffisant : %.2f < %.2f"
                             % (self._score(leader), self.MINIMUM_SOUTIEN))
        if manquants:
            raise ErreurConclusionInsuffisante(manquants)
        eliminees = [h["id"] for h in d["hypotheses"] if h["statut"] == "refutee"]
        conclusion = {"enonce": "« %s » est l'hypothèse mieux soutenue à ce stade"
                      % leader["enonce"],
                      "hypothese": leader["id"], "statut": "hypothese_mieux_soutenue",
                      "niveau": "provisoire", "jamais_un_fait": True,
                      "soutien": round(self._score(leader), 3),
                      "concurrentes_eliminees": eliminees}
        d["statut"] = "conclu"
        d["conclusion"] = conclusion
        _evenement_chaine(d["historique"], "conclusion", hypothese=leader["id"],
                          soutien=conclusion["soutien"])
        return dict(conclusion)

    def consulter_dossier(self, did):
        return copy.deepcopy(self._dossier(did))

    # ---------- déductions ----------
    def deduire(self, premisses, regle, conclusion):
        """Déduction tracée : prémisses = entrées e1 existantes ; REFUS si une
        prémisse est réfutée ; « deduction_solide » seulement si TOUTES les
        prémisses sont des faits — et une déduction n'est JAMAIS un fait."""
        ids = list(premisses)
        if not ids:
            raise ErreurQuestions("au moins une prémisse obligatoire")
        statuts = []
        for eid in ids:
            if not self._entree_existe(eid):
                raise ErreurQuestions("prémisse inconnue dans la mémoire e1 : %r" % (eid,))
            statuts.append(self._memoire.consulter(eid)["statut"])
        refutees = [eid for eid, s in zip(ids, statuts) if s == "refutee"]
        if refutees:
            raise ErreurQuestions("déduction refusée : prémisse(s) réfutée(s) : %s"
                                  % ", ".join(refutees))
        if not isinstance(regle, str) or not regle.strip():
            raise ErreurQuestions("règle de déduction obligatoire")
        if not isinstance(conclusion, str) or not conclusion.strip():
            raise ErreurQuestions("conclusion de déduction obligatoire")
        statut = ("deduction_solide" if all(s == "validee" for s in statuts)
                  else "deduction_speculative")
        xid = "DD-%04d" % self._next["DD"]
        self._next["DD"] += 1
        self._deductions[xid] = {"id": xid, "premisses": ids, "regle": regle.strip(),
                                 "conclusion": conclusion.strip(), "statut": statut,
                                 "statuts_premisses": dict(zip(ids, statuts)),
                                 "date": _now()}
        return xid

    def statut_epistemique(self, eid):
        if not self._entree_existe(eid):
            raise ErreurQuestions("entrée inconnue : %r" % (eid,))
        return STATUT_EPISTEMIQUE[self._memoire.consulter(eid)["statut"]]

    def faits_disponibles(self):
        return [{"id": e["id"], "type": e["type"], "contenu": copy.deepcopy(e["contenu"]),
                 "source": e["source"], "confiance": e["confiance"]}
                for e in self._memoire.chercher(statut="validee")]

    def lister_deductions(self):
        return [copy.deepcopy(v) for v in self._deductions.values()]

    # ---------- lacunes ----------
    def identifier_lacunes(self):
        """État des manques au niveau de la connaissance (vue, pas une question)."""
        lacunes = {"hypotheses_faibles": [e["id"] for e in
                                          self._memoire.chercher(statut="hypothese")
                                          if e["confiance"] < 0.5],
                   "entrees_contestees": [e["id"] for e in
                                          self._memoire.chercher(statut="contested")],
                   "inconnues_ouvertes": [u["id"] for u in self._inconnues.values()
                                          if u["statut"] == "ouverte"],
                   "relations_a_documenter": [], "contradictions_actives": []}
        if self._relations is not None:
            for rel in self._relations.chercher():
                if rel["statut"] == "refutee":
                    continue
                if not rel["documentation"]["suffisante"]:
                    lacunes["relations_a_documenter"].append(rel["id"])
                for c in rel["contradictions"]:
                    autre = self._relations._relations.get(c)
                    if autre is not None and autre["statut"] != "refutee":
                        lacunes["contradictions_actives"].append(rel["id"])
        return lacunes

    # ---------- intégrité / persistance ----------
    def verifier_integrite(self):
        problemes = []
        for did in sorted(self._dossiers):
            d = self._dossiers[did]
            prev = GENESE
            for ev in d["historique"]:
                if _sha(prev + _canon({k: v for k, v in ev.items() if k != "hash"})) \
                        != ev.get("hash"):
                    problemes.append("%s : chaîne d'historique rompue à l'événement %s"
                                     % (did, ev.get("index")))
                prev = ev.get("hash")
            for eid in d["observation_ids"]:
                if not self._entree_existe(eid):
                    problemes.append("%s : observation e1 manquante %s" % (did, eid))
        for qid in sorted(self._questions):
            for anc in self._questions[qid]["ancrages"]:
                if anc.startswith("E-") and not self._entree_existe(anc):
                    problemes.append("%s : ancrage e1 manquant %s" % (qid, anc))
                elif anc.startswith("U-") and anc not in self._inconnues:
                    problemes.append("%s : ancrage inconnue manquant %s" % (qid, anc))
                elif anc.startswith("R-") and self._relations is not None \
                        and anc not in self._relations._relations:
                    problemes.append("%s : ancrage relation manquant %s" % (qid, anc))
        for xid in sorted(self._deductions):
            for eid in self._deductions[xid]["premisses"]:
                if not self._entree_existe(eid):
                    problemes.append("%s : prémisse e1 manquante %s" % (xid, eid))
        for cle in ("Q", "U", "D", "DD"):
            if self._next[cle] < 1:
                problemes.append("compteur %s incohérent" % cle)
        return {"ok": not problemes, "problemes": problemes,
                "questions": len(self._questions), "dossiers": len(self._dossiers),
                "deductions": len(self._deductions), "inconnues": len(self._inconnues)}

    def stats(self):
        return {"questions": len(self._questions), "inconnues": len(self._inconnues),
                "dossiers": len(self._dossiers), "deductions": len(self._deductions)}

    def exporter(self, chemin):
        corps = {"format": FORMAT,
                 "compteurs": dict(self._next),
                 "questions": {k: self._questions[k] for k in sorted(self._questions)},
                 "inconnues": {k: self._inconnues[k] for k in sorted(self._inconnues)},
                 "dossiers": {k: self._dossiers[k] for k in sorted(self._dossiers)},
                 "deductions": {k: self._deductions[k] for k in sorted(self._deductions)}}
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
    def charger(cls, chemin, memoire, relations=None):
        doc = json.load(open(chemin, encoding="utf-8"))
        if doc.get("format") != FORMAT:
            raise ErreurQuestions("format inattendu : %r (attendu %r)"
                                  % (doc.get("format"), FORMAT))
        corps = {k: doc[k] for k in ("format", "compteurs", "questions", "inconnues",
                                     "dossiers", "deductions")}
        if _sha(_canon(corps)) != doc.get("empreinte_contenu"):
            raise ErreurQuestions("empreinte de contenu divergente — fichier altéré ou tronqué")
        obj = cls(memoire, relations)
        obj._questions = doc["questions"]
        obj._inconnues = doc["inconnues"]
        obj._dossiers = doc["dossiers"]
        obj._deductions = doc["deductions"]
        for cle, valeur in doc["compteurs"].items():
            obj._next[cle] = int(valeur)
        return obj
