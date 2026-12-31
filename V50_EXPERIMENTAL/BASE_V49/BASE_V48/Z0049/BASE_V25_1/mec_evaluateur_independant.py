"""
mec_evaluateur_independant.py — VERSION V25
===========================================
Evaluateur INDEPENDANT des regles candidates produites par l'inducteur.

Ce module n'utilise NI l'Inducteur NI le MoteurRaisonnement ni la Memoire :
il recalcule couverture, contre-exemples et precision a partir des donnees
brutes, avec ses propres algorithmes (fermeture transitive par BFS ecrit
ici, enumeration directe).

Il ne peut pas etre accuse de reproduire les resultats du moteur testé :
les fonctions sont differentes et les sources sont les donnees d'entree.
"""

from __future__ import annotations

from typing import Any, Iterable


class EvaluateurIndependant:
    """Recalcul independant des metriques d une regle candidate."""

    def __init__(self, hierarchie: list[list[str]],
                 observations: list[dict[str, str]]) -> None:
        self.aretes = [(h[0], h[2]) for h in hierarchie if h[1] == "est_un"]
        self.observations = observations

    # ------------------------- algorithmes propres ------------------

    def fermeture(self, depart: str) -> set[str]:
        """Fermeture transitive (BFS) — code propre a l evaluateur."""
        vus: set[str] = set()
        attente = [depart]
        while attente:
            noeud = attente.pop()
            for s, o in self.aretes:
                if s == noeud and o not in vus and o != depart:
                    vus.add(o)
                    attente.append(o)
        return vus

    def appartient(self, sujet: str, classe: str) -> bool:
        if sujet == classe:
            return True
        return classe in self.fermeture(sujet)

    def propriete_observée(self, sujet: str, propriete: str) -> str:
        """positive | negative | inconnue (apres resolution d'un eventuel conflit)."""
        positifs = 0
        negatifs = 0
        for obs in self.observations:
            if obs["sujet"] == sujet and obs["objet"] == propriete:
                if obs["relation"] == "possede_propriete":
                    positifs += 1
                elif obs["relation"] == "ne_possede_pas_propriete":
                    negatifs += 1
        if positifs and negatifs:
            return "contradictoire"
        if positifs:
            return "positive"
        if negatifs:
            return "negative"
        return "inconnue"

    # ------------------------- recalcul -----------------------------

    def recalculer(self, classe: str, propriete: str) -> dict[str, Any]:
        """Recalcule les metriques d'une candidate a partir des observations."""
        sujets = []
        for obs in self.observations:
            if obs["relation"] in ("possede_propriete",
                                   "ne_possede_pas_propriete"):
                if obs["sujet"] not in sujets:
                    sujets.append(obs["sujet"])

        membres = [s for s in sujets if self.appartient(s, classe)]
        contre = []
        pour = []
        for s in membres:
            etat = self.propriete_observée(s, propriete)
            if etat in ("negative", "contradictoire"):
                contre.append(s)
            elif etat == "positive":
                pour.append(s)
        couverture = len(pour)
        denominateur = couverture + len(contre)
        precision = couverture / denominateur if denominateur else 0.0
        support = sum(
            1 for obs in self.observations
            if obs["relation"] == "possede_propriete"
            and obs["objet"] == propriete
        )
        return {
            "classe": classe, "propriete": propriete,
            "membres_observés": sorted(membres),
            "support": support, "couverture": couverture,
            "contre_exemples": sorted(contre),
            "precision": round(precision, 4),
        }

    def comparer(self, candidate: dict[str, Any]) -> dict[str, Any]:
        """Compare une candidate de l'inducteur au recalcul independant."""
        recalc = self.recalculer(candidate["classe"], candidate["objet"])
        ecarts = []
        if recalc["couverture"] != candidate.get("couverture"):
            ecarts.append({"champ": "couverture",
                           "inducteur": candidate.get("couverture"),
                           "recalcule": recalc["couverture"]})
        if sorted(recalc["contre_exemples"]) != sorted(
                candidate.get("contre_exemples", [])):
            ecarts.append({"champ": "contre_exemples",
                           "inducteur": candidate.get("contre_exemples"),
                           "recalcule": recalc["contre_exemples"]})
        if abs(recalc["precision"] - float(candidate.get("precision", 0))) > 1e-3:
            ecarts.append({"champ": "precision",
                           "inducteur": candidate.get("precision"),
                           "recalcule": recalc["precision"]})
        return {
            "candidate": candidate.get("id"),
            "classe": candidate.get("classe"),
            "propriete": candidate.get("objet"),
            "statut_inducteur": candidate.get("statut"),
            "recalcul": recalc,
            "ecarts": ecarts,
            "verdict": "CONFORME" if not ecarts else "ECART",
        }


def evaluer_jeu(chemin_jeu: str,
                candidates: list[dict[str, Any]]) -> dict[str, Any]:
    """Evalue toutes les candidates d'un jeu avec l'évaluateur indépendant."""
    import json
    donnees = json.load(open(chemin_jeu, encoding="utf-8"))
    evaluateur = EvaluateurIndependant(donnees["hierarchie"],
                                       donnees["observations"])
    resultats = [evaluateur.comparer(c) for c in candidates]
    return {
        "jeu": donnees["id"],
        "evaluations": resultats,
        "conformes": sum(1 for r in resultats if r["verdict"] == "CONFORME"),
        "ecarts": sum(1 for r in resultats if r["verdict"] == "ECART"),
    }
