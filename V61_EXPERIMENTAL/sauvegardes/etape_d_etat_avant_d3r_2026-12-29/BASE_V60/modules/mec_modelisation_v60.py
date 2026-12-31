# -*- coding: utf-8 -*-
"""
MEC-LLM V59 — M05 : Modélisation interne.

Capacités :
  - Construire des modèles (variables, dépendances, contraintes).
  - Construire plusieurs modèles concurrents et les comparer sur les preuves.
  - Distinguer corrélation et causalité (provenance SRC-P = mécanisme déclaré,
    source d'observation = corrélation).
  - Identifier les domaines de validité et les limites.
"""
import mec_noyau_v60 as noyau


class Modeleur:

    def __init__(self, cfg=None):
        self.cfg = cfg or noyau.configuration()

    def construire_modeles(self, memoire, cible="danger_toxique"):
        if not (self.cfg or noyau.configuration()).get("modelisation", True):
            return []   # ablation J : aucun modèle construit
        return self._construire(memoire, cible)

    def _construire(self, memoire, cible):
        cons = memoire.chercher()
        actifs = [c for c in cons if c["actif"] and c["statut"] in noyau.STATUTS_UTILISABLES]
        regles = [c for c in cons if c["type"] == "REGLE" and c["actif"]
                  and c["statut"] in ("ACQUIS", "VALIDE")]

        especes = sorted({c["sujet"] for c in actifs if c.get("predicat") == "mange"
                          and c.get("sujet")})
        substances = sorted({c["objet"] for c in actifs if c.get("predicat") == "contient"
                             and not c["negatif"] and c["objet"]
                             and "toxine" in str(c["objet"])})
        seuils = {c["sujet"]: c["quantites"].get("seuil") for c in actifs
                  if c.get("predicat") == "a_pour_seuil" and c.get("quantites")}
        filtres = sorted({c["sujet"] for c in actifs if c.get("predicat") == "possede_filtre"
                          and c.get("sujet")})

        modeles = []
        regles_acc = [r for r in regles if any(cond and cond[1] in ("mange", "accumule")
                                               for cond in self._si(r))]
        if regles_acc:
            modeles.append({
                "id": "MOD-A", "nom": "bioaccumulation_alimentaire",
                "cible": cible,
                "variables": {"consommateurs": especes, "ressources": sorted(
                    {c["objet"] for c in actifs if c.get("predicat") == "mange"
                     and c.get("objet")}),
                    "substances": substances, "doses": sorted(
                    {c["sujet"] for c in actifs if c.get("predicat") == "contient"
                     and c.get("quantites")}), "seuils": sorted(seuils),
                    "filtres": filtres},
                "dependances": [["mange -> accumule (règle bioaccumulation)"],
                                ["accumule (dose) -> en_danger (comparaison au seuil)"]],
                "contraintes": ["unité de dose et de seuil identiques pour la comparaison",
                                "dose connue requise pour conclure un danger",
                                "exception : espèce pourvue d'un filtre pour la substance"],
                "hypothese": [r["id"] for r in regles_acc],
                "domaine_validite": especes,
                "limites": ["espèces sans régime documenté : non couvertes",
                            "doses propagées par défaut = dose de la ressource (conservatif)"],
            })
        def _milieu(cond):
            # reconnaît aussi la forme historique ['X', 'vit', 'dans M']
            return (cond and len(cond) >= 3 and
                    (cond[1] == "vit_dans" or
                     (cond[1] == "vit" and str(cond[2]).startswith("dans"))))
        regles_milieu = [r for r in regles if any(_milieu(cond) for cond in self._si(r))]
        if regles_milieu:
            milieux = sorted({str(c["objet"]) for c in actifs
                              if c.get("predicat") == "vit_dans" and c.get("objet") is not None})
            modeles.append({
                "id": "MOD-B", "nom": "exposition_par_milieu",
                "cible": cible,
                "variables": {"milieux": milieux, "substances": substances},
                "dependances": [["vit_dans -> exposé (milieu contaminé)"]],
                "contraintes": ["contamination du milieu documentée requise"],
                "hypothese": [r["id"] for r in regles_milieu],
                "domaine_validite": milieux,
                "limites": ["n'explique pas l'accumulation par chaîne alimentaire"],
            })
        return modeles

    def _si(self, regle):
        st = regle.get("conditions") or {}
        return st.get("si", []) if isinstance(st, dict) else []

    def comparer_modeles(self, modeles, memoire):
        """Compare les modèles concurrents sur les preuves disponibles.
        Ne choisit jamais par préférence interne : seul le nombre et la
        nature des preuves tranchent ; si égalité -> incertitude déclarée."""
        comparaison = []
        for m in modeles:
            preuves = 0
            mecanisme = 0
            correlation = 0
            for rid in m["hypothese"]:
                r = memoire.obtenir(rid)
                if not r:
                    continue
                preuves += len(r.get("preuves") or [])
                if any(str(s).startswith("SRC-P") for s in r.get("source", [])):
                    mecanisme += 1
                else:
                    correlation += 1
            comparaison.append({"modele": m["id"], "nom": m["nom"], "preuves": preuves,
                                "regles_mecanisme_declare": mecanisme,
                                "regles_correlation_observationnelle": correlation,
                                "nature_causale": "MECANISME_DECLARE" if mecanisme else
                                                  "CORRELATION_A_CONFIRMER"})
        if len(comparaison) > 1:
            meilleur = max(comparaison, key=lambda c: (c["preuves"],
                                                       c["regles_mecanisme_declare"]))
            exaequo = [c for c in comparaison
                       if (c["preuves"], c["regles_mecanisme_declare"]) ==
                       (meilleur["preuves"], meilleur["regles_mecanisme_declare"])]
            verdict = {"modele_prefere": meilleur["modele"] if len(exaequo) == 1 else None,
                       "exaequo": [c["modele"] for c in exaequo] if len(exaequo) > 1 else [],
                       "note": "si ex æquo, incertitude déclarée — aucune décision arbitraire"}
        else:
            verdict = {"modele_prefere": comparaison[0]["modele"] if comparaison else None,
                       "exaequo": []}
        return {"comparaison": comparaison, "verdict": verdict}
