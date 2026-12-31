# -*- coding: utf-8 -*-
"""
MEC-LLM V59 — M04 : Consolidation des connaissances.

Capacités :
  - Regrouper les connaissances compatibles, identifier les doublons (fusion
    avec historique conservé, jamais d'effacement silencieux).
  - Détecter les relations récurrentes -> principes candidats (statut
    HYPOTHESE / A_VERIFIER uniquement).
  - Distinguer les règles des simples observations.
  - Conserver les connaissances incertaines.
  - Ne JAMAIS transformer automatiquement une hypothèse en connaissance
    validée (la validation passe par l'expérimentation M07 ou la révision
    fondée sur preuves M08).
  - Produire des principes réutilisables (PRINCIPE, statut hérité de la règle).
"""
from collections import Counter, defaultdict

import mec_noyau_v59 as noyau


class Consolidateur:

    def consolider(self, memoire, cfg=None):
        cfg = cfg or noyau.configuration()
        if not cfg.get("consolidation", True):
            return {"ok": False, "note": "CONSOLIDATION_DESACTIVEE_ABLATION"}
        rapport = {"doublons_fusionnes": [], "relations_recurrentes": [],
                   "principes_produits": [], "incertaines_conservees": [],
                   "promotions_auto": [], "regles_vs_observations": {}}
        cons = memoire.chercher()

        # --- 1. Doublons / corroborations ---------------------------------
        # Le "gardien" est l'élément au statut le plus fort (une fusion ne doit
        # jamais désactiver une connaissance VALIDÉE au profit d'une ACQUISE).
        PRIORITE_STATUT = {"VALIDE": 6, "ACQUIS": 5, "DEDUIT": 4, "OBSERVATION": 3,
                           "PARTIEL": 2, "A_VERIFIER": 1, "INSUFFISANT": 0}
        groupes = defaultdict(list)
        for c in cons:
            if c["type"] in ("FAIT", "RELATION") and c["actif"]:
                cle = (c["type"], c.get("sujet"), c.get("predicat"), c.get("objet"), c["negatif"])
                groupes[cle].append(c)
        contradictions_ouvertes = [x for x in memoire.contradictions() if x["statut"] == "OUVERTE"]
        for cle, membres in groupes.items():
            if len(membres) < 2:
                continue
            # Une contradiction quantitative OUVERTE bloque la fusion : les
            # deux valeurs divergentes doivent rester actives jusqu'à résolution.
            cle_str = str([c["sujet"], c["predicat"], c["objet"]])
            bloquee = any(cle_str in (x.get("description") or "") for x in contradictions_ouvertes)
            if bloquee:
                rapport["non_fusionnes_contradiction_ouverte"] = rapport.get(
                    "non_fusionnes_contradiction_ouverte", []) + [list(map(str, cle))]
                continue
            membres_tries = sorted(membres,
                                   key=lambda c: (-PRIORITE_STATUT.get(c["statut"], 0), c["id"]))
            garde_ = membres_tries[0]
            sources = list(garde_["source"])
            confiance = garde_["confiance"]
            annotations = []
            for autre in membres_tries[1:]:
                for s in autre["source"]:
                    if s not in sources:
                        sources.append(s)
                # noisy-or : deux sources indépendantes renforcent la confiance
                confiance = 1.0 - (1.0 - confiance) * (1.0 - autre["confiance"])
                # traçabilité systématique de la fusion dans le gardien
                annotations.append("FUSION (%s, source %s)" % (autre["id"], autre["source"]))
                if autre.get("contenu") and autre["contenu"] != garde_.get("contenu"):
                    annotations.append("CORROBORATION (%s) : %s" % (autre["id"], autre["contenu"]))
                memoire.modifier(autre["id"], {"actif": False},
                                 "FUSION dans %s (statut gardien=%s ; sources réunies ; "
                                 "historique conservé)" % (garde_["id"], garde_["statut"]),
                                 autre["session"])
                rapport["doublons_fusionnes"].append({
                    "gardien": garde_["id"], "fusionne": autre["id"], "cle": list(map(str, cle))})
            changements = {"source": sources, "confiance": round(min(confiance, 0.99), 4)}
            if annotations:
                changements["limites"] = list(garde_.get("limites") or []) + annotations
            memoire.modifier(garde_["id"], changements,
                             "CONSOLIDATION : sources réunies et corroborations conservées",
                             "consolidation")

        # --- 2. Relations récurrentes -> principes candidats -------------
        compteur = Counter(c["predicat"] for c in cons
                           if c["type"] in ("FAIT", "RELATION") and c["actif"] and c["predicat"])
        for predicat, n in compteur.items():
            if n >= 3:
                rapport["relations_recurrentes"].append({"predicat": predicat, "occurrences": n})
                # Une relation récurrente NE devient PAS une règle validée :
                # c'est au mieux une hypothèse à vérifier.
                hyp_id = "H-REC-%s" % predicat.upper()
                if not memoire.obtenir(hyp_id):
                    hyp = noyau.creer_connaissance(
                        hyp_id, "HYPOTHESE", "CONSOLIDATION_M04", "consolidation",
                        statut="A_VERIFIER", sujet=None, predicat=predicat, objet=None,
                        contenu="Hypothèse issue de la récurrence (%d occurrences) du prédicat '%s' : "
                                "la relation semble structurelle mais reste à vérifier." % (n, predicat),
                        confiance=0.4)
                    memoire.ajouter(hyp)

        # --- 3. Règles vs observations ------------------------------------
        rapport["regles_vs_observations"] = {
            "regles": sum(1 for c in cons if c["type"] == "REGLE"),
            "observations": sum(1 for c in cons if c["statut"] == "OBSERVATION"),
            "note": "une REGLE ne peut provenir que d'une source explicite (ACQUIS) "
                    "ou d'une validation expérimentale ; jamais d'une seule observation"}

        # --- 4. Connaissances incertaines conservées -----------------------
        # Re-lecture APRÈS consolidation : inclut les hypothèses de récurrence
        # créées en section 2, conservées à A_VERIFIER sans promotion.
        cons_fraiche = memoire.chercher()
        rapport["incertaines_conservees"] = [
            {"id": c["id"], "statut": c["statut"]} for c in cons_fraiche
            if c["statut"] in ("A_VERIFIER", "PARTIEL", "INSUFFISANT", "HYPOTHESE", "INCONNU")]

        # --- 5. Principes réutilisables -------------------------------------
        numero = 1
        for c in cons:
            if c["type"] == "REGLE" and c["actif"] and c["statut"] in ("ACQUIS", "VALIDE"):
                pid_ = "PRIN-%02d" % numero
                numero += 1
                if memoire.obtenir(pid_):
                    continue
                principe = noyau.creer_connaissance(
                    pid_, "PRINCIPE", c["source"], "consolidation",
                    statut=c["statut"], contenu=c["contenu"],
                    conditions=c["conditions"], exceptions=c["exceptions"],
                    confiance=c["confiance"], preuves=[c["id"]],
                    domaine_validite=c.get("domaine_validite") or [],
                    limites=["principe dérivé de la règle %s : réutilisable uniquement "
                             "si la structure correspond (M09)" % c["id"]])
                memoire.ajouter(principe)
                rapport["principes_produits"].append({"id": pid_, "regle": c["id"],
                                                      "statut": c["statut"]})

        # --- 6. Contrôle anti-promotion automatique --------------------------
        # Une hypothèse reste hypothèse : consolidation ne change JAMAIS un
        # statut HYPOTHESE / A_VERIFIER vers VALIDE.
        promotions = [c["id"] for c in memoire.chercher()
                      if c["statut"] == "VALIDE" and c["id"].startswith("H-REC-")]
        rapport["promotions_auto"] = promotions  # doit rester vide
        rapport["garde_anti_promotion"] = "OK" if not promotions else "VIOLATION_DETECTED"
        return {"ok": True, "rapport": rapport}
