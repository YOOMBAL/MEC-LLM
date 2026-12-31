# -*- coding: utf-8 -*-
"""
MEC-LLM V59 — M06 : Raisonnement intégré (chaînage avant avec exceptions).

Capacités :
  - Déduire des conclusions à partir des règles dont le statut permet
    l'application (ACQUIS, VALIDE) et des faits utilisables (statuts
    OBSERVATION/ACQUIS/VALIDE/DEDUIT/PARTIEL).
  - Bloquer une déduction si une exception connue s'applique (avec référence).
  - Refuser une conclusion si les preuves sont insuffisantes (abstention
    motivée : PREUVES_INSUFFISANTES / CONTRADICTION_NON_RESOLUE /
    ENTITE_INCONNUE / HORS_DOMAINE).
  - Comparer plusieurs hypothèses sur leurs preuves.
  - Distinguer fait / hypothèse / déduction dans chaque sortie.
  - Respecter les contraintes quantitatives (unités cohérentes obligatoires).
"""
from collections import defaultdict

import mec_noyau_v60 as noyau


class MoteurRaisonnement:

    def __init__(self, memoire, cfg=None):
        self.memoire = memoire
        self.cfg = cfg or noyau.configuration()
        self.base = []            # faits utilisables
        self.derives = []         # conclusions déduites cette exécution
        self.regles = []
        self.exceptions_appliquees = []
        self.blocages = []
        self.conflits_rencontres = []
        self.charger_base()

    # ------------------------------------------------------------------ chargement
    def charger_base(self):
        if not self.cfg.get("raisonnement", True):
            self.base, self.base_tout, self.regles = [], [], []
            return
        self.base = []
        self.base_tout = []   # toutes les entrées actives, y compris CONTREDIT/REFUTE :
                              # visibles pour diagnostiquer les contradictions, mais
                              # jamais utilisées pour déduire.
        cons = self.memoire.chercher()
        for c in cons:
            # Les CONCEPT (prédicat est_un) participent au raisonnement
            # (conditions de catégorie dans les règles).
            if c["type"] in ("FAIT", "RELATION", "CONCEPT") and c["actif"]:
                entree = {
                    "sujet": c.get("sujet"), "predicat": c.get("predicat"),
                    "objet": c.get("objet"), "negatif": c["negatif"],
                    "quantites": c.get("quantites") or {}, "id": c["id"],
                    "statut": c["statut"], "confiance": c["confiance"],
                    "origine": "fait"}
                self.base_tout.append(entree)
                if c["statut"] in noyau.STATUTS_UTILISABLES:
                    self.base.append(entree)
        self.regles = [c for c in cons if c["type"] == "REGLE" and c["actif"]
                       and c["statut"] in ("ACQUIS", "VALIDE")]
        # Les règles VALIDE s'appliquent avant les ACQUIS.
        self.regles.sort(key=lambda r: 0 if r["statut"] == "VALIDE" else 1)

    # ------------------------------------------------------------------ chaînage
    def chainer(self, max_profondeur=6):
        if not self.cfg.get("raisonnement", True):
            return []
        entrees = list(self.base)
        connus = {(e["sujet"], e["predicat"], e["objet"], e["negatif"]) for e in entrees}
        self.derives, self.exceptions_appliquees = [], []
        self.blocages, self.conflits_rencontres = [], []
        for profondeur in range(max_profondeur):
            nouveau = []
            for regle in self.regles:
                structure = regle.get("conditions") or {}
                if not isinstance(structure, dict) or "si" not in structure:
                    continue
                for liaisons in self._lier(structure["si"], entrees):
                    # 1. Exceptions : bloquent la règle pour cette liaison.
                    bloque = False
                    for cond in structure.get("sauf", []):
                        if self._condition_satisfaite(cond, liaisons, entrees):
                            bloque = True
                            self.exceptions_appliquees.append({
                                "regle": regle["id"], "condition": " ".join(str(x) for x in cond),
                                "liaisons": {k: str(v) for k, v in liaisons.items()},
                                "exception_id": self._id_exception(cond, liaisons)})
                    if bloque:
                        continue
                    # 2. Conflit négatif connu : déduction refusée, pas masquée.
                    cible = self._instantier(structure["alors"], liaisons)
                    if self._negatif_connu(cible, entrees):
                        self.conflits_rencontres.append({
                            "regle": regle["id"], "cible": list(map(str, cible)),
                            "motif": "FAIT_NEGATIF_CONNU"})
                        continue
                    cle = (cible[0], cible[1], cible[2], False)
                    if cle in connus:
                        continue
                    derive = self._fabriquer_derive(regle, structure, liaisons, cible, entrees)
                    if derive is None:
                        continue
                    nouveau.append(derive)
                    connus.add(cle)
            if not nouveau:
                break
            entrees.extend(nouveau)
            self.derives.extend(nouveau)
        return self.derives

    def _lier(self, conditions, entrees, liaisons=None):
        """Produit toutes les liaisons de variables satisfaisant les conditions."""
        liaisons = dict(liaisons or {})
        if not conditions:
            yield dict(liaisons)
            return
        cond = conditions[0]
        var_s, pred, var_o = cond[0], cond[1], cond[2]
        reste = conditions[1:]
        for e in entrees:
            if e["predicat"] != pred or e["negatif"]:
                continue
            loc = dict(liaisons)
            ok = True
            for var, val in ((var_s, e["sujet"]), (var_o, e["objet"])):
                if self._est_variable(var):
                    if var in loc and loc[var] != val:
                        ok = False
                        break
                    loc[var] = val
                elif var != val:
                    ok = False
                    break
            if not ok:
                continue
            yield from self._lier(reste, entrees, loc)

    def _condition_satisfaite(self, cond, liaisons, entrees):
        var_s, pred, var_o = cond
        s = liaisons.get(var_s, var_s) if self._est_variable(var_s) else var_s
        o = liaisons.get(var_o, var_o) if self._est_variable(var_o) else var_o
        for e in entrees:
            if e["predicat"] == pred and not e["negatif"] and e["sujet"] == s and e["objet"] == o:
                return True
        return False

    def _est_variable(self, token):
        return isinstance(token, str) and len(token) == 1 and token.isupper()

    def _instantier(self, alors, liaisons):
        return [liaisons.get(t, t) if self._est_variable(t) else t for t in alors]

    def _negatif_connu(self, cible, entrees):
        for e in entrees:
            if e["predicat"] == cible[1] and e["negatif"] and e["sujet"] == cible[0] \
               and e["objet"] == cible[2]:
                return e
        return None

    def _id_exception(self, cond, liaisons):
        s = liaisons.get(cond[0], cond[0]) if self._est_variable(cond[0]) else cond[0]
        o = liaisons.get(cond[2], cond[2]) if self._est_variable(cond[2]) else cond[2]
        for e in self.base:
            if e["predicat"] == cond[1] and e["sujet"] == s and e["objet"] == o:
                return e["id"]
        return None

    def _fabriquer_derive(self, regle, structure, liaisons, cible, entrees):
        preuves, chemin, quantites = [regle["id"]], [], {}
        confiance = regle["confiance"] * (1.0 if regle["statut"] == "VALIDE" else 0.85)
        # Contribue les entrées ayant servi à la liaison
        for cond in structure["si"]:
            s = liaisons.get(cond[0], cond[0]) if self._est_variable(cond[0]) else cond[0]
            o = liaisons.get(cond[2], cond[2]) if self._est_variable(cond[2]) else cond[2]
            for e in entrees:
                if e["predicat"] == cond[1] and e["sujet"] == s and e["objet"] == o and not e["negatif"]:
                    preuves.append(e["id"])
                    chemin.append("%s: %s %s %s" % (e["id"], e["sujet"], e["predicat"], e["objet"]))
                    if e["quantites"].get("dose"):
                        quantites.setdefault("dose", dict(e["quantites"]["dose"]))
                    confiance = min(confiance, e["confiance"])
        chemin.append("%s (%s): %s %s %s" % (regle["id"], regle["statut"], cible[0], cible[1], cible[2]))
        # Règle quantitative dose_vs_seuil : comparaison stricte avec unités.
        quant = structure.get("quantitatif")
        limites = []
        if quant == "dose_vs_seuil":
            dose = quantites.get("dose")
            seuil = self._seuil_de(cible[2])
            if not dose or "unite" not in dose:
                self.blocages.append({"cible": list(map(str, cible)),
                                      "motif": "DOSE_ABSENTE_OU_SANS_UNITE"})
                return None
            if seuil is None:
                self.blocages.append({"cible": list(map(str, cible)), "motif": "SEUIL_INCONNU"})
                return None
            if dose["unite"] != seuil["unite"]:
                self.blocages.append({"cible": list(map(str, cible)),
                                      "motif": "UNITES_INCOHERENTES: %s vs %s" %
                                               (dose["unite"], seuil["unite"])})
                return None
            if not (dose["valeur"] > seuil["valeur"]):
                self.blocages.append({"cible": list(map(str, cible)),
                                      "motif": "DOSE_SOUS_SEUIL (%s <= %s)" %
                                               (dose["valeur"], seuil["valeur"])})
                return None
            preuves.append(self._id_seuil(cible[2]))
            chemin.append("comparaison: dose %s %s > seuil %s %s" %
                          (dose["valeur"], dose["unite"], seuil["valeur"], seuil["unite"]))
        return {
            "sujet": cible[0], "predicat": cible[1], "objet": cible[2], "negatif": False,
            "quantites": quantites, "id": "D-%s-%s-%s" % (cible[1], cible[0], cible[2]),
            "statut": "DEDUIT", "confiance": round(confiance, 4), "origine": "deduction",
            "regle": regle["id"], "preuves": preuves, "chemin": chemin,
            "statut_regle": regle["statut"], "limites": limites}

    def _seuil_de(self, substance):
        for e in self.base:
            if e["predicat"] == "a_pour_seuil" and e["sujet"] == substance:
                return e["quantites"].get("seuil")
        return None

    def _id_seuil(self, substance):
        for e in self.base:
            if e["predicat"] == "a_pour_seuil" and e["sujet"] == substance:
                return e["id"]
        return None

    # ------------------------------------------------------------------ consultation
    def connaitre(self, sujet=None, predicat=None, objet=None):
        res = [e for e in (self.base + self.derives)
               if (sujet is None or e["sujet"] == sujet)
               and (predicat is None or e["predicat"] == predicat)
               and (objet is None or e["objet"] == objet)]
        positifs = [e for e in res if not e["negatif"]]
        negatifs = [e for e in res if e["negatif"]]
        return positifs, negatifs

    def deduire_cible(self, sujet, predicat, objet=None):
        """Déduit la cible. Retourne soit une conclusion motivée, soit une
        abstention motivée. Ne déduit JAMAIS depuis des statuts interdits."""
        if not self.cfg.get("raisonnement", True):
            return {"abstention": True, "motif": "RAISONNEMENT_DESACTIVE_ABLATION",
                    "statut": "INSUFFISANT"}
        self.chainer()
        positifs, negatifs = self.connaitre(sujet, predicat, objet)
        # Entité connue ? = apparaît dans la base (CONCEPT est_un, faits) ou dérivations
        entites = {c.get("sujet") for c in self.memoire.chercher(type="CONCEPT")}
        for e in self.base_tout + self.base:
            if e.get("sujet"):
                entites.add(e["sujet"])
            if e.get("objet"):
                entites.add(e["objet"])
        if sujet is not None and sujet not in entites:
            return {"abstention": True, "motif": "ENTITE_INCONNUE", "entite": sujet,
                    "statut": "INCONNU",
                    "explication": "aucun concept identifié ne porte ce nom ; "
                                   "aucune source ne le mentionne ; réponse refusée"}
        if positifs and negatifs:
            # Portées disjointes ? Un fait conditionné (ex. saison humide) et un
            # fait inconditionné ne se contredisent pas : ils se complètent.
            cond_pos = [e for e in positifs if e.get("conditions")]
            # les entrées base ne portent pas "conditions" : recharger depuis la mémoire
            con_pos = [c for c in self.memoire.chercher(sujet=sujet, predicat=predicat)
                       if c.get("conditions") and not c["negatif"]]
            con_neg = [c for c in self.memoire.chercher(sujet=sujet, predicat=predicat)
                       if c.get("conditions") and c["negatif"]]
            if con_pos and not con_neg:
                return {"abstention": False, "conditionnel": True,
                        "conclusion": "%s %s %s SOUS CONDITION (%s) ; hors condition : "
                                      "valeur négative documentée" %
                                      (sujet, predicat, objet or positifs[0]["objet"],
                                       "; ".join(con_pos[0]["conditions"])),
                        "valeur": positifs[0]["objet"], "negatif": False,
                        "statut": "PARTIEL", "nature": "fait_conditionnel",
                        "preuves": [positifs[0]["id"], negatifs[0]["id"]],
                        "limites": ["réponse limitée aux conditions citées"]}
        # Contradiction brute : les deux côtés inconditionnés et utilisables
        if positifs and negatifs:
            return {"abstention": True, "motif": "CONTRADICTION_NON_RESOLUE",
                    "statut": "CONTREDIT",
                    "preuves_positives": [e["id"] for e in positifs],
                    "preuves_negatives": [e["id"] for e in negatifs]}
        # Conflit de VALEURS booléennes (ex. "X p oui" ET "X p non" en sources
        # positives) : deux polarités opposées pour la même propriété -> aucune
        # réponse affirmée tant que le conflit n'est pas résolu.
        _POLARITES = ({"oui", "non"}, {"vrai", "faux"}, {"vrai", "non"},
                      {"oui", "faux"}, {"ok", "ko"})
        if positifs and objet is None:
            valeurs = {str(e["objet"]).lower() for e in positifs if e.get("objet") is not None}
            for paire in _POLARITES:
                if paire <= valeurs:
                    return {"abstention": True, "motif": "CONTRADICTION_NON_RESOLUE",
                            "statut": "CONTREDIT",
                            "valeurs_en_conflit": sorted(valeurs),
                            "preuves_positives": [e["id"] for e in positifs],
                            "explication": "deux sources donnent des valeurs booléennes "
                                           "opposées pour la même propriété : aucune "
                                           "réponse affirmée tant que le conflit est ouvert"}
        # Contradiction masquée par les statuts : des versions opposées existent
        # (CONTREDIT/REFUTE...) mais aucune n'est utilisable pour déduire.
        ex_pos = [e for e in self.base_tout if e["sujet"] == sujet and e["predicat"] == predicat
                  and (objet is None or e["objet"] == objet) and not e["negatif"]
                  and e["statut"] not in noyau.STATUTS_UTILISABLES]
        ex_neg = [e for e in self.base_tout if e["sujet"] == sujet and e["predicat"] == predicat
                  and (objet is None or e["objet"] == objet) and e["negatif"]]
        if ex_pos and ex_neg:
            return {"abstention": True, "motif": "CONTRADICTION_NON_RESOLUE",
                    "statut": "CONTREDIT",
                    "versions_positives_exclues": [{"id": e["id"], "statut": e["statut"]}
                                                   for e in ex_pos],
                    "versions_negatives_exclues": [{"id": e["id"], "statut": e["statut"]}
                                                   for e in ex_neg],
                    "explication": "des sources opposées existent mais aucune preuve "
                                   "tranchante n'est disponible : déduction refusée"}
        if positifs:
            e = positifs[0]
            # Fait incomplet (objet absent, champ manquant détecté à l'acquisition) :
            # pas de réponse démontrable.
            if e["objet"] is None and objet is None:
                return {"abstention": True, "motif": "PREUVES_INSUFFISANTES",
                        "statut": "INSUFFISANT",
                        "explication": "la connaissance %s existe mais son champ est "
                                       "manquant (information incomplète identifiée à "
                                       "l'acquisition)" % e["id"],
                        "connaissance_incomplete": e["id"]}
            return {"abstention": False, "conclusion": "%s %s %s" % (sujet, predicat, objet or e["objet"]),
                    "valeur": e["objet"], "negatif": False, "quantites": e.get("quantites"),
                    "statut": e["statut"], "nature": ("fait_source" if e["origine"] == "fait"
                                                      else "deduction"),
                    "preuves": e.get("preuves") or [e["id"]], "chemin": e.get("chemin", []),
                    "confiance": e["confiance"], "regle": e.get("regle"),
                    "limites": e.get("limites", []) + (["conclusion issue d'une règle ACQUIS "
                                                        "(non encore validée expérimentalement)"]
                                                       if e.get("statut_regle") == "ACQUIS" else [])}
        if negatifs:
            e = negatifs[0]
            return {"abstention": False, "conclusion": "%s ne %s pas %s" % (sujet, predicat, objet or e["objet"]),
                    "valeur": e["objet"], "negatif": True, "statut": e["statut"],
                    "nature": "fait_negatif_source", "preuves": [e["id"]],
                    "confiance": e["confiance"]}
        blocs = [b for b in self.blocages if b["cible"][0] == str(sujet)]
        # Conclusion NÉGATIVE quantitativement démontrable : une dose connue
        # sous le seuil établit "pas en danger" (négation démontrée, pas
        # simple absence de preuve).
        if predicat == "en_danger":
            sous_seuil = [b for b in blocs if b["motif"].startswith("DOSE_SOUS_SEUIL")]
            if sous_seuil:
                b0 = sous_seuil[0]
                details = b0["motif"].replace("DOSE_SOUS_SEUIL (", "").rstrip(")").split(" <= ")
                try:
                    dose_prouvee = float(details[0])
                except Exception:
                    dose_prouvee = None
                return {"abstention": False, "negatif": True,
                        "conclusion": "NON — %s n'est pas en danger : dose connue %s %s "
                                      "sous le seuil (%s)" % (sujet, details[0], "mg/kg",
                                                              details[1] if len(details) > 1 else ""),
                        "valeur": None, "negatif_prouve": True, "statut": "DEDUIT",
                        "quantites": {"dose": {"valeur": dose_prouvee, "unite": "mg/kg"}}
                        if dose_prouvee is not None else {},
                        "nature": "deduction", "preuves": self._preuves_dose_et_seuil(sujet),
                        "chemin": ["blocage quantitatif : %s" % b0["motif"]],
                        "confiance": 0.8,
                        "limites": ["négation valable pour la dose documentée ; une dose "
                                    "supérieure changerait la conclusion"]}
        return {"abstention": True, "motif": "PREUVES_INSUFFISANTES", "statut": "INSUFFISANT",
                "explication": "aucune chaîne de preuves disponible pour %s %s %s" %
                               (sujet, predicat, objet),
                "blocages_quantitatifs": blocs}

    def _preuves_dose_et_seuil(self, sujet):
        ids = []
        for e in self.base + self.derives:
            if e["sujet"] == sujet and e["predicat"] in ("accumule", "contient") \
               and e.get("quantites", {}).get("dose"):
                ids.append(e["id"])
        for e in self.base:
            if e["predicat"] == "a_pour_seuil":
                ids.append(e["id"])
        return ids[:6]

    def comparer_hypotheses(self, ids_hypotheses):
        """Compare plusieurs hypothèses : preuves pour (preuves propres citées
        par l'hypothèse + connaissances qui s'y réfèrent), preuves contre."""
        scores = []
        cons = self.memoire.chercher()
        for hid in ids_hypotheses:
            h = self.memoire.obtenir(hid)
            pour, contre = 0, 0
            if h is not None:
                pour += len(h.get("preuves") or [])
            for c in cons:
                if hid in (c.get("preuves") or []) and c["statut"] not in ("REFUTE",):
                    pour += 1
                if hid in (c.get("preuves") or []) and c["statut"] == "REFUTE":
                    contre += 1
            scores.append({"hypothese": hid, "existe": h is not None,
                           "contenu": h["contenu"] if h else None,
                           "preuves_pour": pour, "preuves_contre": contre,
                           "statut": h["statut"] if h else "INCONNU"})
        classees = sorted(scores, key=lambda s: (s["preuves_pour"], -s["preuves_contre"]),
                          reverse=True)
        return {"scores": scores, "classement": [s["hypothese"] for s in classees],
                "note": "aucun classement arbitraire : uniquement preuves pour/contre"}
