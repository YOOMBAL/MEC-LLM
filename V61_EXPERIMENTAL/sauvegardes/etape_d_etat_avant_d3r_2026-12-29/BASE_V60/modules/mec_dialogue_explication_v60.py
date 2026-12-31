# -*- coding: utf-8 -*-
"""
MEC-LLM V59 — M11 : Dialogue et explication.

Capacités :
  - Comprendre des questions structurées (patrons de questions déclarés).
  - Répondre UNIQUEMENT à partir de la mémoire persistante (M03) et du
    raisonnement (M06) — ne jamais inventer de source ou de connaissance.
  - Citer les identifiants et les sources des connaissances utilisées.
  - Signaler les incertitudes et les limites.
  - Demander des précisions quand l'entité est inconnue.
  - Distinguer fait / déduction / hypothèse dans chaque réponse.
"""
import re

import mec_noyau_v60 as noyau

PATRONS = [
    (re.compile(r"[Qq]uelle toxine (.+?) contient"), "propriete_contient"),
    (re.compile(r"[Qq]ue mange (\S+)"), "propriete_mange"),
    (re.compile(r"[Oo]ù vit (\S+)"), "propriete_vit_dans"),
    (re.compile(r"(.+?) contient[- ](?:t[- ])?(?:il|elle) (.+)\s*\?*$"), "oui_non_contient"),
    (re.compile(r"(.+?) mange[- ](?:t[- ])?(?:il|elle) (.+)\s*\?*$"), "oui_non_mange"),
    (re.compile(r"(.+?) vit[- ](?:t[- ])?(?:il|elle) (?:dans|en) (.+)\s*\?*$"), "oui_non_vit_dans"),
    (re.compile(r"[Qq]uelle est la dose de (.+?) chez (\S+)"), "quantite_dose"),
    (re.compile(r"(.+?) est[- ](?:t[- ])?(?:il|elle) en danger"), "danger"),
    (re.compile(r"[Qq]uel(?:s|les)? (.+?) (?:sont|est) en danger"), "danger_generique"),
    (re.compile(r"[Pp]ourquoi (.+?) (accumule|est en danger|ne mange pas)"), "pourquoi"),
    (re.compile(r"[Ee]xplique(?:r)? (.+)"), "explication"),
]


class Dialogue:

    def __init__(self, cfg=None):
        self.cfg = cfg or noyau.configuration()

    def comprendre(self, texte):
        """Analyse la question -> structure. Demande de précision si aucun
        patron ne correspond (jamais de réponse inventée)."""
        texte = texte.strip()
        for motif, kind in PATRONS:
            m = motif.search(texte)
            if m:
                q = self._structurer(kind, m, texte)
                for cle in ("cible", "substance", "valeur", "classe"):
                    if q.get(cle):
                        q[cle] = self._nettoyer_nom(q[cle])
                return q
        return {"type": "DEMANDE_PRECISION", "texte": texte,
                "demande_precision": True,
                "message": "question non comprise par les patrons déclarés ; "
                           "précisez la cible et la propriété demandées"}

    def _nettoyer_nom(self, nom):
        nom = nom.strip().rstrip("?").strip()
        nom = re.sub(r"^(le|la|les|l'|un|une|du|des)\s+", "", nom, flags=re.I)
        return nom.strip()

    def _structurer(self, kind, m, texte):
        if kind == "propriete_contient":
            return {"type": kind, "cible": m.group(1).strip(), "predicat": "contient",
                    "classe_objet": "toxine", "texte": texte}
        if kind in ("propriete_mange", "propriete_vit_dans"):
            return {"type": kind, "cible": m.group(1).strip(),
                    "predicat": kind.replace("propriete_", ""), "texte": texte}
        if kind.startswith("oui_non"):
            return {"type": kind, "cible": m.group(1).strip(), "valeur": m.group(2).strip(),
                    "predicat": kind.split("_")[-1].replace("oui_non_", ""), "texte": texte,
                    "attendu": "oui/non"}
        if kind == "quantite_dose":
            return {"type": kind, "substance": m.group(1).strip(), "cible": m.group(2).strip(),
                    "predicat": "accumule", "texte": texte}
        if kind == "danger":
            return {"type": kind, "cible": m.group(1).strip(), "predicat": "en_danger",
                    "texte": texte}
        if kind == "danger_generique":
            return {"type": kind, "classe": m.group(1).strip(), "predicat": "en_danger",
                    "texte": texte}
        if kind == "pourquoi":
            return {"type": kind, "cible": m.group(1).strip(),
                    "predicat": m.group(2).strip(), "texte": texte}
        return {"type": "explication", "cible": m.group(1).strip(), "texte": texte}

    # ------------------------------------------------------------------ réponses
    def repondre(self, question, memoire, moteur=None):
        """Répond à partir de la mémoire seule. Toute réponse porte :
        citations (ids + sources), incertitudes, nature (fait/déduction)."""
        if not self.cfg.get("analyse_linguistique", True):
            # ablation H : aucun patron linguistique — aucune question comprise
            return {"reponse": None, "abstention": True,
                    "motif": "ANALYSE_LINGUISTIQUE_DESACTIVEE",
                    "citations": [], "incertitudes": ["module M11 désactivé (ablation H)"]}
        if question.get("demande_precision"):
            return {"reponse": None, "abstention": True, "motif": "QUESTION_NON_COMPRISE",
                    "demande_precision": True,
                    "message": question.get("message"),
                    "citations": [], "incertitudes": ["question ambiguë ou non structurée"]}
        qtype = question["type"]
        if qtype in ("propriete_contient", "propriete_mange", "propriete_vit_dans"):
            return self._propriete(question, memoire, moteur)
        if qtype.startswith("oui_non"):
            return self._oui_non(question, memoire, moteur)
        if qtype == "quantite_dose":
            return self._dose(question, memoire, moteur)
        if qtype in ("danger", "danger_generique"):
            return self._danger(question, memoire, moteur)
        if qtype in ("pourquoi", "explication"):
            return self._explication(question, memoire, moteur)
        return {"reponse": None, "abstention": True, "motif": "TYPE_INCONNU",
                "citations": [], "incertitudes": ["type de question non traité"]}

    def _citations(self, memoire, ids):
        cites = []
        for cid in ids:
            c = memoire.obtenir(cid)
            if c:
                cites.append({"id": cid, "source": c["source"], "statut": c["statut"],
                              "session": c.get("session")})
        return cites

    def _propriete(self, question, memoire, moteur):
        cible, predicat = question["cible"], question["predicat"]
        if moteur is not None:
            res = moteur.deduire_cible(cible, predicat)
        else:
            faits = memoire.chercher(sujet=cible, predicat=predicat)
            res = ({"abstention": False, "valeur": faits[0]["objet"], "negatif": faits[0]["negatif"],
                    "preuves": [faits[0]["id"]], "statut": faits[0]["statut"],
                    "nature": "fait_source"} if faits else
                   {"abstention": True, "motif": "PREUVES_INSUFFISANTES"})
        return self._emballer(res, memoire, question,
                              "propriété '%s' de '%s'" % (predicat, cible))

    def _oui_non(self, question, memoire, moteur):
        cible, predicat, valeur = question["cible"], question["predicat"], question["valeur"]
        res = moteur.deduire_cible(cible, predicat, valeur) if moteur else \
            {"abstention": True, "motif": "MOTEUR_ABSENT"}
        return self._emballer(res, memoire, question,
                              "'%s' %s %s ?" % (cible, predicat, valeur))

    def _dose(self, question, memoire, moteur=None):
        substance, cible = question["substance"], question["cible"]
        for c in memoire.chercher(sujet=cible, predicat="contient"):
            if c.get("quantites") and c["quantites"].get("dose") and \
               substance.lower() in str(c["objet"]).lower():
                return {"reponse": "dose de %s chez %s : %s %s (source directe)" % (
                            substance, cible, c["quantites"]["dose"]["valeur"],
                            c["quantites"]["dose"]["unite"]),
                        "valeur": c["quantites"]["dose"], "abstention": False,
                        "nature": "fait_source", "citations": self._citations(memoire, [c["id"]]),
                        "incertitudes": []}
        # dose propagée par déduction (accumule)
        if moteur is not None:
            res = moteur.deduire_cible(cible, "accumule", substance)
            if not res.get("abstention") and res.get("quantites", {}).get("dose"):
                d = res["quantites"]["dose"]
                return {"reponse": "dose de %s chez %s : %s %s (déduite par %s, "
                                   "dose de la ressource, valeur conservative)" %
                                   (substance, cible, d["valeur"], d["unite"], res.get("regle")),
                        "valeur": d, "abstention": False, "nature": "deduction",
                        "citations": self._citations(memoire, res["preuves"]),
                        "incertitudes": ["dose déduite = dose de la ressource (pas de mesure directe)"]}
        return {"reponse": None, "abstention": True, "motif": "PREUVES_INSUFFISANTES",
                "message": "aucune dose documentée ni déductible pour %s chez %s" % (substance, cible),
                "citations": [], "incertitudes": ["information manquante identifiée"]}

    def _danger(self, question, memoire, moteur):
        if question["type"] == "danger":
            cibles = [question["cible"]]
        else:
            cibles = sorted({c["sujet"] for c in memoire.chercher(predicat="mange")
                             if c.get("sujet")})
        en_danger, hors_danger, inconnus = [], [], []
        for cible in cibles:
            res = moteur.deduire_cible(cible, "en_danger") if moteur else \
                {"abstention": True, "motif": "MOTEUR_ABSENT"}
            if not res.get("abstention"):
                en_danger.append({"cible": cible, "preuves": res["preuves"],
                                  "chemin": res.get("chemin", [])})
            elif res.get("motif") == "CONTRADICTION_NON_RESOLUE":
                inconnus.append({"cible": cible, "motif": res["motif"]})
            else:
                hors_danger.append({"cible": cible, "motif": res.get("motif")})
        # Si TOUTES les cibles sont inconnues -> refus net (entité inconnue).
        if not en_danger and hors_danger and \
           all(h["motif"] == "ENTITE_INCONNUE" for h in hors_danger) and not inconnus:
            return {"reponse": None, "abstention": True, "motif": "ENTITE_INCONNUE",
                    "message": "aucune entité connue ne correspond : réponse refusée "
                               "(aucune source ne mentionne ces noms)",
                    "citations": [], "incertitudes": ["entité inconnue"]}
        return {"reponse": "en danger : %s" % (", ".join(d["cible"] for d in en_danger) or "aucun démontré"),
                "en_danger": en_danger, "hors_danger": hors_danger,
                "indetermine": inconnus, "abstention": not en_danger and not hors_danger,
                "nature": "deduction", "citations": self._citations(
                    memoire, [p for d in en_danger for p in d["preuves"]]),
                "incertitudes": ["indéterminés : %s" % [d["cible"] for d in inconnus]] if inconnus else []}

    def _explication(self, question, memoire, moteur):
        cible, predicat = question.get("cible"), question.get("predicat", "accumule")
        res = moteur.deduire_cible(cible, predicat) if moteur else None
        if res is None or res.get("abstention"):
            motif = res.get("motif") if res else "MOTEUR_ABSENT"
            return {"reponse": None, "abstention": True, "motif": motif,
                    "message": "aucune explication démontrable : %s" % motif,
                    "citations": [], "incertitudes": ["pas de chaîne de preuves disponible"]}
        chemin = res.get("chemin", [])
        return {"reponse": {"conclusion": res.get("conclusion"),
                            "chemin": chemin,
                            "nature": res.get("nature"),
                            "statut": res.get("statut")},
                "abstention": False,
                "citations": self._citations(memoire, res["preuves"]),
                "incertitudes": res.get("limites", []) +
                (["règle encore au statut ACQUIS (non validée expérimentalement)"]
                 if res.get("regle") and memoire.obtenir(res["regle"])
                 and memoire.obtenir(res["regle"])["statut"] == "ACQUIS" else [])}

    def _emballer(self, res, memoire, question, libelle):
        if res.get("abstention"):
            return {"reponse": None, "abstention": True, "motif": res.get("motif"),
                    "message": res.get("explication", "abstention : %s" % res.get("motif")),
                    "question": libelle,
                    "citations": self._citations(memoire, res.get("preuves_positives", []) +
                                                 res.get("preuves_negatives", [])),
                    "incertitudes": ["abstention motivée — aucune invention"]}
        if res.get("negatif"):
            reponse = "NON — %s" % res.get("conclusion")
        else:
            reponse = "OUI — %s" % res.get("conclusion") if question["type"].startswith("oui_non") \
                else str(res.get("valeur") or res.get("conclusion"))
        return {"reponse": reponse, "valeur": res.get("valeur"), "negatif": res.get("negatif"),
                "abstention": False, "question": libelle,
                "nature": res.get("nature", "fait_source"),
                "statut": res.get("statut"),
                "citations": self._citations(memoire, res.get("preuves", [])),
                "incertitudes": res.get("limites", [])}
