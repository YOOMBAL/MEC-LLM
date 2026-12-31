# -*- coding: utf-8 -*-
"""
MEC-LLM — ESPACE EXPÉRIMENTAL E · composant e1 : MÉMOIRE DE CONNAISSANCES
=========================================================================
Périmètre autorisé (MASTER-AUTONOMOUS-1.0) : fondations (priorité 2) et fiabilité
(priorité 3), DANS UN ESPACE INDÉPENDANT. Ce module ne modifie AUCUN moteur
(M11–M14), AUCUN banc, AUCUN historique ; il ne dépend pas de l'approbation D3-R.

Responsabilité unique : stockage TRAÇABLE de connaissances structurées —
chaque entrée conserve son ORIGINE (source), son NIVEAU DE CONFIANCE, son
STATUT (hypothèse / validée / contestée / réfutée) et son HISTORIQUE complet.
Règles de fiabilité :
- une révision ne détruit JAMAIS l'ancien contenu (conservé dans l'historique) ;
- une réfutation conserve la donnée (l'erreur reste consultable, jamais effacée) ;
- l'export porte une empreinte de contenu vérifiée au chargement (détection de
  toute altération) ;
- le refus d'un doublon exact évite la duplication silencieuse.
Ce composant MEMORISE ; il ne PRÉTEND PAS COMPRENDRE (statuts explicites).
"""
import json, hashlib, os, datetime

TYPES = {"identite", "definition", "fait", "relation", "regle", "methode",
         "experience", "erreur", "decision", "source"}
STATUTS = {"hypothese", "validee", "contested", "refutee"}
FORMAT = "MEC-LLM-memoire-E/1.0"


class ErreurMemoire(ValueError):
    """Erreur de validation de la mémoire de connaissances."""


def _now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds") + "Z"


class MemoireConnaissances:
    """Mémoire de connaissances traçable (composant e1, espace expérimental E)."""

    def __init__(self):
        self._entries = {}
        self._next = 1

    # ---------- outils internes ----------
    @staticmethod
    def _cle_contenu(type_entree, contenu):
        return json.dumps({"t": type_entree, "c": contenu}, sort_keys=True, ensure_ascii=False)

    def _valider_confiance(self, confiance):
        if not isinstance(confiance, (int, float)) or isinstance(confiance, bool) \
                or not (0.0 <= float(confiance) <= 1.0):
            raise ErreurMemoire("confiance doit être un nombre dans [0,1]")

    def _valider_statut(self, statut):
        if statut not in STATUTS:
            raise ErreurMemoire("statut inconnu : %r (attendus : %s)" % (statut, sorted(STATUTS)))

    # ---------- opérations ----------
    def ajouter(self, type_entree, contenu, source, confiance, statut="hypothese"):
        """Ajoute une connaissance. Refuse le doublon exact (même type + même contenu)."""
        if type_entree not in TYPES:
            raise ErreurMemoire("type inconnu : %r" % (type_entree,))
        if not isinstance(contenu, dict) or not contenu:
            raise ErreurMemoire("contenu doit être un dict non vide")
        if not isinstance(source, str) or not source.strip():
            raise ErreurMemoire("source obligatoire (origine de la connaissance)")
        self._valider_confiance(confiance)
        if statut is None:
            statut = "hypothese"
        self._valider_statut(statut)
        cle = self._cle_contenu(type_entree, contenu)
        for e in self._entries.values():
            if e["_cle"] == cle:
                raise ErreurMemoire("doublon exact refusé : %s" % e["id"])
        eid = "E-%04d" % self._next
        self._next += 1
        self._entries[eid] = {
            "id": eid, "type": type_entree, "contenu": contenu,
            "source": source.strip(), "confiance": round(float(confiance), 3),
            "statut": statut, "_cle": cle,
            "historique": [{"horodatage": _now(), "operation": "creation",
                            "contenu": contenu, "statut": statut,
                            "confiance": round(float(confiance), 3),
                            "source": source.strip(), "motif": None}],
        }
        return eid

    def consulter(self, eid):
        if eid not in self._entries:
            raise KeyError("entrée inconnue : %s" % eid)
        return dict(self._entries[eid])

    def chercher(self, type_entree=None, texte=None, statut=None):
        res = []
        for e in self._entries.values():
            if type_entree is not None and e["type"] != type_entree:
                continue
            if statut is not None and e["statut"] != statut:
                continue
            if texte is not None:
                blob = json.dumps(e["contenu"], ensure_ascii=False).lower()
                if texte.lower() not in blob:
                    continue
            res.append(dict(e))
        return res

    def reviser(self, eid, contenu=None, statut=None, confiance=None, motif=None, source=None):
        """Révise une entrée en conservant l'ancien état dans l'historique."""
        if eid not in self._entries:
            raise KeyError("entrée inconnue : %s" % eid)
        e = self._entries[eid]  # opère sur l'entrée STOCKÉE (pas une copie)
        if not motif or not str(motif).strip():
            raise ErreurMemoire("motif de révision obligatoire (traçabilité)")
        if not source or not str(source).strip():
            raise ErreurMemoire("source de révision obligatoire (traçabilité)")
        if statut is not None:
            self._valider_statut(statut)
        if confiance is not None:
            self._valider_confiance(confiance)
        e["historique"].append({
            "horodatage": _now(), "operation": "revision",
            "avant": {"contenu": e["contenu"], "statut": e["statut"], "confiance": e["confiance"]},
            "source": str(source).strip(), "motif": str(motif).strip()})
        if contenu is not None:
            if not isinstance(contenu, dict) or not contenu:
                raise ErreurMemoire("contenu doit être un dict non vide")
            e["contenu"] = contenu
            e["_cle"] = self._cle_contenu(e["type"], contenu)  # clé anti-doublon recalculée
        if statut is not None:
            e["statut"] = statut
        if confiance is not None:
            e["confiance"] = round(float(confiance), 3)
        return dict(e)

    def contester(self, eid, motif, source):
        return self.reviser(eid, statut="contested", motif=motif, source=source)

    def refuter(self, eid, motif, source):
        """Réfute UNE entrée — la donnée est CONSERVÉE (l'erreur reste consultable)."""
        return self.reviser(eid, statut="refutee", motif=motif, source=source)

    def nb(self):
        return len(self._entries)

    def stats(self):
        s = {"total": self.nb(), "par_type": {}, "par_statut": {}}
        for e in self._entries.values():
            s["par_type"][e["type"]] = s["par_type"].get(e["type"], 0) + 1
            s["par_statut"][e["statut"]] = s["par_statut"].get(e["statut"], 0) + 1
        return s

    # ---------- persistance avec empreinte ----------
    def exporter(self, chemin):
        corps = {"format": FORMAT, "nb_entrees": self.nb(),
                 "entrees": {k: self._entries[k] for k in sorted(self._entries)}}
        canon = json.dumps(corps, sort_keys=True, ensure_ascii=False)
        doc = dict(corps)
        doc["horodatage"] = _now()
        doc["empreinte_contenu"] = hashlib.sha256(canon.encode("utf-8")).hexdigest()
        d = os.path.dirname(chemin)
        if d:
            os.makedirs(d, exist_ok=True)
        with open(chemin, "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False, indent=1)
        return doc["empreinte_contenu"]

    @classmethod
    def charger(cls, chemin):
        doc = json.load(open(chemin, encoding="utf-8"))
        corps = {k: doc[k] for k in ("format", "nb_entrees", "entrees")}
        canon = json.dumps(corps, sort_keys=True, ensure_ascii=False)
        if hashlib.sha256(canon.encode("utf-8")).hexdigest() != doc.get("empreinte_contenu"):
            raise ErreurMemoire("empreinte de contenu divergente — fichier altéré ou tronqué")
        if doc.get("nb_entrees") != len(doc.get("entrees", {})):
            raise ErreurMemoire("compteur d'entrées incohérent")
        m = cls()
        m._entries = {k: v for k, v in doc["entrees"].items()}
        m._next = max((int(k.split("-")[1]) for k in m._entries), default=0) + 1
        return m
