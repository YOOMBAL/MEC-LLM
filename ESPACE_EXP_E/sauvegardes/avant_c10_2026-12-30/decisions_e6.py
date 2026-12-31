# -*- coding: utf-8 -*-
"""
MEC-LLM — ESPACE EXPÉRIMENTAL E · composant e6 : MÉMOIRE DES DÉCISIONS (C09)
============================================================================
Périmètre autorisé (mandat permanent + §9 du mandat C08) : développement dans
ESPACE_EXP_E, sans moteurs gelés ni bancs ni historiques antérieurs modifiés.

Responsabilité : mémoire des décisions techniques ordinaires, AVEC preuves
d'empreinte et statut explicite — pour qu'une reprise (ETAT_REPRISE_MEC_LLM.json)
puisse être vérifiée plutôt que simplement lue.
- Chaque décision est AUSSI une entrée e1 de type « decision » (source,
  confiance, statut, historique) : pas de registre parallèle non vérifiable.
- Empreintes SHA-256 des fichiers concernés, enregistrées AU MOMENT de la
  décision ; la vérification signale honnêtement les fichiers évolués depuis
  (information, pas une erreur : le registre fige l'état au moment de la décision).
- Une décision réservée au décideur est « proposee » (jamais « appliquee ») ;
  l'annulation est tracée dans l'historique e1, sans suppression.
Statuts : appliquee / proposee / annulee. Types : technique / correctif /
proposition_decideur.
LIMITES : ce registre consigne et vérifie des empreintes déclarées ; il ne
garantit pas l'intégrité des fichiers hors de son champ (voir verifier_integrite).
"""
import copy, hashlib, json, os, re, datetime

from memoire_connaissances_e1 import MemoireConnaissances

FORMAT = "MEC-LLM-decisions-E/1.0"
STATUTS = {"appliquee", "proposee", "annulee"}
TYPES = {"technique", "correctif", "proposition_decideur"}
MOTIF_SHA256 = re.compile(r"^[0-9a-f]{64}$")


def _now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds") + "Z"


def _canon(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False)


def _sha(texte):
    return hashlib.sha256(texte.encode("utf-8")).hexdigest()


class ErreurDecisions(ValueError):
    """Erreur de validation du registre des décisions."""


class RegistreDecisions:
    """Mémoire des décisions avec preuves d'empreinte (composant e6)."""

    def __init__(self, memoire):
        if not isinstance(memoire, MemoireConnaissances):
            raise ErreurDecisions("e6 exige une MemoireConnaissances (e1) comme support")
        self._memoire = memoire
        self._decisions = {}
        self._next = 1

    # ---------- enregistrement ----------
    def enregistrer_decision(self, description, composant, type_decision, motif,
                             empreintes_fichiers, source, confiance=0.9):
        """Enregistre une décision technique/correctif APPLIQUÉE, avec les
        empreintes SHA-256 des fichiers concernés au moment de la décision."""
        return self._enregistrer(description, composant, type_decision, motif,
                                 empreintes_fichiers, source, confiance, "appliquee")

    def proposer_au_decideur(self, description, options, motif, source, confiance=0.9):
        """Enregistre une proposition RÉSERVÉE au décideur (statut « proposee » ;
        jamais appliquée par l'agent)."""
        if not isinstance(options, list) or not options \
                or not all(isinstance(o, str) and o.strip() for o in options):
            raise ErreurDecisions("options obligatoires (chaînes non vides)")
        return self._enregistrer(description, "decideur", "proposition_decideur",
                                 motif, {}, source, confiance, "proposee",
                                 options=[o.strip() for o in options])

    def _enregistrer(self, description, composant, type_decision, motif,
                     empreintes_fichiers, source, confiance, statut, options=None):
        if not isinstance(description, str) or not description.strip():
            raise ErreurDecisions("description obligatoire")
        if not isinstance(composant, str) or not composant.strip():
            raise ErreurDecisions("composant obligatoire")
        if type_decision not in TYPES:
            raise ErreurDecisions("type de décision invalide : %r (attendus : %s)"
                                  % (type_decision, sorted(TYPES)))
        if not motif or not str(motif).strip():
            raise ErreurDecisions("motif obligatoire (traçabilité)")
        if not source or not str(source).strip():
            raise ErreurDecisions("source obligatoire (traçabilité)")
        if statut == "appliquee":
            if not isinstance(empreintes_fichiers, dict) or not empreintes_fichiers:
                raise ErreurDecisions("empreintes de fichiers obligatoires pour une "
                                      "décision appliquée")
            for chemin, empreinte in empreintes_fichiers.items():
                if not MOTIF_SHA256.match(str(empreinte)):
                    raise ErreurDecisions("empreinte SHA-256 invalide pour %r" % (chemin,))
        empreintes = {str(k): str(v) for k, v in (empreintes_fichiers or {}).items()}
        eid = self._memoire.ajouter(
            "decision",
            {"registre": "e6", "description": description.strip(),
             "composant": composant.strip(), "type": type_decision,
             "motif": str(motif).strip(), "empreintes_fichiers": empreintes,
             **({"options": options} if options else {})},
            str(source).strip(), confiance, statut="hypothese")
        did = "D-%04d" % self._next
        self._next += 1
        self._decisions[did] = {"id": did, "id_entree": eid, "statut": statut,
                                "date": _now()}
        return did

    # ---------- consultation ----------
    def consulter(self, did):
        if did not in self._decisions:
            raise ErreurDecisions("décision inconnue : %r" % (did,))
        entree = self._memoire.consulter(self._decisions[did]["id_entree"])
        return {"id": did, "id_entree": self._decisions[did]["id_entree"],
                "statut_registre": self._decisions[did]["statut"],
                "date": self._decisions[did]["date"],
                "contenu": copy.deepcopy(entree["contenu"]),
                "statut_entree": entree["statut"],
                "historique": copy.deepcopy(entree["historique"])}

    def annuler(self, did, motif, source):
        """Annule une décision : statut « annulee » + révision e1 tracée —
        l'entrée et son historique restent consultables."""
        if did not in self._decisions:
            raise ErreurDecisions("décision inconnue : %r" % (did,))
        if not motif or not str(motif).strip() or not source or not str(source).strip():
            raise ErreurDecisions("motif et source obligatoires (traçabilité)")
        reg = self._decisions[did]
        if reg["statut"] == "annulee":
            raise ErreurDecisions("décision déjà annulée (%s)" % did)
        entree = self._memoire.consulter(reg["id_entree"])
        contenu = copy.deepcopy(entree["contenu"])
        contenu["annulation"] = {"motif": str(motif).strip(), "date": _now()}
        self._memoire.reviser(reg["id_entree"], contenu=contenu,
                              motif="annulation : " + str(motif).strip(),
                              source=str(source).strip())
        reg["statut"] = "annulee"
        return self.consulter(did)

    def decisions_par_statut(self, statut=None):
        return [did for did, reg in sorted(self._decisions.items())
                if statut is None or reg["statut"] == statut]

    def en_attente_decideur(self):
        return [did for did in self.decisions_par_statut("proposee")]

    # ---------- vérification ----------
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
            if reg["statut"] == "annulee" and "annulation" not in entree["contenu"]:
                problemes.append("%s : annulation non tracée dans l'entrée e1" % did)
        for did in sorted(self._decisions):
            reg = self._decisions[did]
            try:
                contenu = self._memoire.consulter(reg["id_entree"])["contenu"]
            except KeyError:
                continue
            for chemin, empreinte in contenu.get("empreintes_fichiers", {}).items():
                if not os.path.isfile(chemin):
                    problemes.append("%s : fichier non trouvé (%s) — vérification "
                                     "de preuve impossible" % (did, chemin))
                    continue
                reel = hashlib.sha256(open(chemin, "rb").read()).hexdigest()
                if reel != empreinte:
                    problemes.append("%s : fichier évolué depuis la décision (%s) "
                                     "— information, pas une erreur" % (did, chemin))
        if self._next <= max((int(d.split("-")[1]) for d in self._decisions), default=0):
            problemes.append("compteur d'identifiants incohérent")
        return {"ok": not any("non" in p or "manquante" in p or "inattendu" in p
                              or "incohérent" in p or "non tracée" in p for p in problemes),
                "problemes": problemes, "decisions": len(self._decisions)}

    # ---------- persistance ----------
    def nb(self):
        return len(self._decisions)

    def exporter(self, chemin):
        corps = {"format": FORMAT, "compteur": self._next,
                 "decisions": {k: self._decisions[k] for k in sorted(self._decisions)}}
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
        doc = json.load(open(chemin, encoding="utf-8"))
        if doc.get("format") != FORMAT:
            raise ErreurDecisions("format inattendu : %r (attendu %r)"
                                  % (doc.get("format"), FORMAT))
        corps = {k: doc[k] for k in ("format", "compteur", "decisions")}
        if _sha(_canon(corps)) != doc.get("empreinte_contenu"):
            raise ErreurDecisions("empreinte de contenu divergente — fichier altéré ou tronqué")
        obj = cls(memoire)
        obj._decisions = doc["decisions"]
        obj._next = int(doc["compteur"])
        maxi = max((int(d.split("-")[1]) for d in obj._decisions), default=0)
        if obj._next <= maxi:
            raise ErreurDecisions("compteur d'identifiants incohérent après chargement")
        return obj
