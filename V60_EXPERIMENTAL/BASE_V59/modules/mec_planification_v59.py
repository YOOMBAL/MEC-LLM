# -*- coding: utf-8 -*-
"""
MEC-LLM V59 — M10 : Planification cognitive.

Capacités :
  - Décomposer un problème en étapes avec objectifs et ressources.
  - Anticiper les difficultés.
  - Vérifier les résultats de chaque étape.
  - Adapter le plan quand une observation contredit la prévision
    (ré-planification enregistrée, jamais silencieuse).
"""
import mec_noyau_v59 as noyau


class Planificateur:

    ETAPES_DEFAUT = [
        ("identifier_donnees", "recenser les données du problème",
         "problème fourni", "données incomplètes",
         "toute donnée manquante est listée (M01)"),
        ("identifier_connaissances", "sélectionner les connaissances pertinentes en mémoire",
         "mémoire persistante M03", "connaissances contradictoires",
         "statuts et provenance contrôlés"),
        ("construire_modele", "construire le modèle applicable (M05)",
         "règles et principes M03/M04", "plusieurs modèles concurrents",
         "comparaison sur preuves"),
        ("deriver_predictions", "déduire les réponses au problème (M06/M09)",
         "moteur M06", "exceptions ou doses manquantes",
         "chaque déduction cite ses preuves"),
        ("sceller", "sceller les prédictions avant toute révélation",
         "mémoire M03 (sceaux)", "fuite de vérité",
         "sceau SHA-256 horodaté vérifié"),
        ("expliquer", "expliquer raisonnement, limites, incertitudes (M11)",
         "chemins de déduction", "chaînes trop courtes",
         "chaque réponse porte citations + limites"),
    ]

    def planifier(self, probleme, session):
        plan = {
            "probleme": probleme.get("nom", "sans_nom"),
            "session": session,
            "objectif": probleme.get("objectif", "résoudre le problème inédit"),
            "etapes": [],
            "adaptations": [],
        }
        for i, (nom, objectif, ressources, difficulte, verification) in enumerate(self.ETAPES_DEFAUT, 1):
            plan["etapes"].append({
                "numero": i, "nom": nom, "objectif": objectif,
                "ressources": ressources,
                "difficulte_anticipee": difficulte,
                "verification": verification,
                "statut": "A_FAIRE"})
        return plan

    def marquer_etape(self, plan, nom, ok, observation=None):
        for e in plan["etapes"]:
            if e["nom"] == nom:
                e["statut"] = "FAITE" if ok else "ECHEC"
                e["observation"] = observation
                return True
        return False

    def adapter(self, plan, observation_contradictoire, raison):
        """Ré-planification : l'adaptation est enregistrée, jamais silencieuse."""
        adaptation = {
            "declencheur": observation_contradictoire,
            "raison": raison,
            "action": "insérer une étape de révision de l'hypothèse (M08) puis re-dériver (M06)",
            "horodatage": noyau.horodatage(),
        }
        plan["adaptations"].append(adaptation)
        numero = len(plan["etapes"]) + 1
        plan["etapes"].append({
            "numero": numero, "nom": "reviser_hypothese",
            "objectif": "réviser l'hypothèse contredite puis re-déduire",
            "ressources": "M08 + M06", "difficulte_anticipee": "preuves contradictoires",
            "verification": "nouvelle déduction conforme à l'observation",
            "statut": "A_FAIRE"})
        return plan

    def verifier_plan(self, plan):
        faites = sum(1 for e in plan["etapes"] if e["statut"] == "FAITE")
        echecs = [e["nom"] for e in plan["etapes"] if e["statut"] == "ECHEC"]
        return {"etapes_faites": faites, "etapes_total": len(plan["etapes"]),
                "echecs": echecs, "complet": faites == len(plan["etapes"]),
                "adaptations": len(plan["adaptations"])}
