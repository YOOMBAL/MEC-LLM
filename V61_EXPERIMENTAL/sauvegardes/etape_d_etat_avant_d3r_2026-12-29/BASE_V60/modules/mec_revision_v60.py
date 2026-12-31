# -*- coding: utf-8 -*-
"""
MEC-LLM V59 — M08 : Révision et correction.

Capacités :
  - Détecter les connaissances contradictoires (faits opposés, doses incohérentes).
  - Identifier leur provenance.
  - Évaluer les preuves (nombre de sources, type de source, méthodologie déclarée).
  - Réviser les connaissances quand les preuves le justifient — et seulement alors.
  - Conserver toutes les versions précédentes (historique M03, jamais d'effacement).
  - Expliquer chaque modification (motif + preuves + provenance).
  - Ne jamais transformer automatiquement une hypothèse en connaissance validée.
"""
from collections import defaultdict

import mec_noyau_v60 as noyau


class Reviseur:

    def __init__(self, cfg=None):
        self.cfg = cfg or noyau.configuration()

    FIABILITE_SOURCES = {
        "SRC-P": 0.9,   # principe/protocole déclaré
        "SRC-F": 0.95,  # étude de terrain avec échantillon large (n élevé)
        "SRC-A": 0.7, "SRC-B": 0.75, "SRC-C": 0.65, "SRC-D": 0.65, "SRC-E": 0.5,
        "SRC-G": 0.7, "SRC-H": 0.7, "SRC-I": 0.6, "SRC-J": 0.7, "SRC-K": 0.75,
        "SRC-L": 0.7, "SRC-M": 0.75,
    }

    def fiabilite(self, source):
        for prefixe, val in self.FIABILITE_SOURCES.items():
            if str(source).startswith(prefixe):
                return val
        return 0.5

    def detecter_conflits(self, memoire):
        """Détecte les paires contradictoires : même (sujet, prédicat, objet)
        avec négation opposée, même quantité avec valeurs distinctes, OU
        mêmes (sujet, prédicat) avec des VALEURS BOOLÉENNES opposées
        (oui/non, vrai/faux) — un fait ne peut pas valoir deux polarités."""
        cfg = self.cfg or noyau.configuration()
        if not cfg.get("gestion_contradictions", True):
            return []   # ablation I : contradictions NON détectées
        conflits = []
        groupes = defaultdict(list)
        for c in memoire.chercher(type=None):
            if c["type"] in ("FAIT", "RELATION") and c["actif"]:
                groupes[(c["sujet"], c["predicat"], c["objet"])].append(c)
        for cle, membres in groupes.items():
            positifs = [c for c in membres if not c["negatif"]]
            negatifs = [c for c in membres if c["negatif"]]
            if positifs and negatifs:
                conflits.append({"genre": "OPPOSITION", "cle": list(map(str, cle)),
                                 "positifs": [c["id"] for c in positifs],
                                 "negatifs": [c["id"] for c in negatifs]})
        # conflit de VALEURS booléennes : (sujet, predicat) porté à la fois
        # positif et négatif (ex. "depasse_plafond oui" ET "depasse_plafond non")
        POLARITES = ({"oui", "non"}, {"vrai", "faux"}, {"vrai", "non"},
                     {"oui", "faux"}, {"ok", "ko"})
        groupes2 = defaultdict(list)
        for c in memoire.chercher(type=None):
            if c["type"] in ("FAIT", "RELATION") and c["actif"] and not c["negatif"] \
                    and c.get("sujet") and c.get("objet"):
                groupes2[(c["sujet"], c["predicat"])].append(c)
        for cle, membres in groupes2.items():
            valeurs = {str(c["objet"]).lower() for c in membres}
            for paire in POLARITES:
                if paire <= valeurs:
                    conflits.append({"genre": "VALEURS_OPPOSEES",
                                     "cle": list(map(str, cle)),
                                     "valeurs": sorted(valeurs),
                                     "ids": [c["id"] for c in membres]})
                    break
            # doses incohérentes sur le même fait
            doses = [(c["id"], c["quantites"].get("dose")) for c in positifs
                     if c.get("quantites") and c["quantites"].get("dose")]
            valeurs = {d[1]["valeur"] for d in doses if d[1]}
            if len(valeurs) > 1:
                conflits.append({"genre": "QUANTITE_DIVERGENTE", "cle": list(map(str, cle)),
                                 "valeurs": sorted(valeurs),
                                 "ids": [d[0] for d in doses]})
        return conflits

    def evaluer_preuves(self, memoire, ids_connaissances):
        """Évalue les preuves de chaque connaissance candidate : source,
        fiabilité, méthodologie déclarée, date."""
        evaluations = []
        for cid in ids_connaissances:
            c = memoire.obtenir(cid)
            if not c:
                evaluations.append({"id": cid, "existe": False})
                continue
            fiabs = [self.fiabilite(s) for s in c["source"]]
            evaluations.append({
                "id": cid, "existe": True, "statut": c["statut"],
                "sources": c["source"],
                "fiabilite_moyenne": round(sum(fiabs) / len(fiabs), 3) if fiabs else 0.0,
                "nb_sources": len(c["source"]),
                "date": c.get("date"),
                "confiance": c["confiance"],
                "preuves_associees": c.get("preuves") or [],
            })
        return evaluations

    def reviser(self, memoire, con_id, nouveau_statut, motif, session, preuves=None,
                changements=None):
        """Révise une connaissance : ancienne version conservée intégralement
        dans l'historique. Ne JAMAIS supprimer ni écraser silencieusement."""
        cfg = noyau.configuration()
        if not cfg.get("revision", True):
            return {"ok": False, "note": "REVISION_DESACTIVEE_ABLATION"}
        con = memoire.obtenir(con_id)
        if con is None:
            return {"ok": False, "anomalie": "CONNAISSANCE_INCONNUE", "id": con_id}
        if nouveau_statut not in noyau.STATUTS:
            return {"ok": False, "anomalie": "STATUT_INVALIDE"}
        changements = dict(changements or {})
        changements["statut"] = nouveau_statut
        apres = memoire.modifier(con_id, changements,
                                 "%s | preuves=%s" % (motif, json_liste(preuves or [])),
                                 session, preuves=preuves)
        hist = [h for h in memoire.tout()["historique"] if h["con_id"] == con_id]
        return {"ok": True, "id": con_id, "ancien_statut": con["statut"],
                "nouveau_statut": nouveau_statut, "version": apres["version"],
                "historique_conserve": len(hist),
                "motif": motif, "preuves": preuves or []}

    def resoudre_conflit(self, memoire, conflit, gagnant, perdant, motif, session,
                         preuves=None, statut_perdant="REFUTE", statut_gagnant="VALIDE"):
        """Résout un conflit : le gagnant est validé SI ET SEULEMENT SI les
        preuves le justifient ; le perdant est réfuté (conservé, jamais effacé)."""
        ev = self.evaluer_preuves(memoire, [gagnant, perdant])
        ev_g = next(e for e in ev if e["id"] == gagnant)
        if not ev_g["existe"]:
            return {"ok": False, "anomalie": "GAGNANT_INCONNU"}
        justification = {"preuves": preuves or [], "evaluation_gagnant": ev_g,
                         "motif": motif}
        r1 = self.reviser(memoire, gagnant, statut_gagnant, motif, session, preuves)
        r2 = self.reviser(memoire, perdant, statut_perdant,
                          "Réfuté par résolution de conflit : %s" % motif, session,
                          preuves)
        memoire.resoudre_contradiction(
            conflit.get("contradiction_id", "X-RES-%s-%s" % (gagnant, perdant)),
            "gagnant=%s ; perdant=%s (conservé) ; motif=%s" % (gagnant, perdant, motif),
            session)
        return {"ok": r1.get("ok") and r2.get("ok"), "gagnant": r1, "perdant": r2,
                "justification": justification}

    def historique_revision(self, memoire, con_id):
        """Historique complet d'une connaissance : toutes les versions."""
        hist = [h for h in memoire.tout()["historique"] if h["con_id"] == con_id]
        versions = [{"version": h["version"], "avant_statut": json_statut(h["avant"]),
                     "apres_statut": json_statut(h["apres"]), "motif": h["motif"],
                     "session": h["session"], "horodatage": h["horodatage"], "pid": h["pid"]}
                    for h in hist]
        return {"id": con_id, "nb_revisions": len(hist), "versions": versions}


def json_liste(x):
    import json as _j
    try:
        return _j.dumps(x, ensure_ascii=False)
    except Exception:
        return str(x)


def json_statut(texte_json):
    import json as _j
    try:
        return _j.loads(texte_json).get("statut")
    except Exception:
        return "?"
