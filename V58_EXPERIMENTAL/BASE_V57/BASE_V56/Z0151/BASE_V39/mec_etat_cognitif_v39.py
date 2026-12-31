"""
mec_etat_cognitif_v39.py — MEC-LLM V39 : État cognitif explicite
=================================================================
Distingue strictement 7 statuts épistémiques :
  1. OBSERVATION_DIRECTE
  2. SOURCE_EXTERNE
  3. INFORMATION_MEMORISEE
  4. HYPOTHESE
  5. DEDUCTION
  6. RESULTAT_EXPERIMENTAL
  7. NON_VERIFIE
"""
from __future__ import annotations

from typing import Any

STATUTS_EPISTEMIQUES = frozenset({
    "OBSERVATION_DIRECTE", "SOURCE_EXTERNE", "INFORMATION_MEMORISEE",
    "HYPOTHESE", "DEDUCTION", "RESULTAT_EXPERIMENTAL", "NON_VERIFIE",
})


class EtatCognitifV39:
    def __init__(self, objectif: str = "") -> None:
        self.objectif = objectif
        self.intentions: list[str] = []
        self.contraintes: list[str] = []
        self.elements: dict[str, dict[str, Any]] = {}
        self.contradictions: list[dict[str, Any]] = []
        self.questions_en_attente: list[str] = []
        self.plan: list[dict[str, Any]] = []
        self.actions: list[dict[str, Any]] = []
        self.erreurs: list[dict[str, Any]] = []
        self.abstention_raison: str | None = None
        self.journal_modifications: list[dict[str, Any]] = []

    def enregistrer(self, cle: str, valeur: Any, statut: str, source: str) -> None:
        if statut not in STATUTS_EPISTEMIQUES:
            raise ValueError(f"Statut épistémique invalide : {statut}")
        existant = self.elements.get(cle)
        if existant and existant["statut"] == "OBSERVATION_DIRECTE" and existant["valeur"] != valeur and statut != "RESULTAT_EXPERIMENTAL":
            self.contradictions.append({
                "cle": cle, "valeur_existante": existant["valeur"],
                "nouvelle_valeur": valeur, "nouvelle_source": source,
            })
        self.elements[cle] = {"valeur": valeur, "statut": statut, "source": source}
        self.journal_modifications.append({"cle": cle, "valeur": valeur, "statut": statut, "source": source})

    def promouvoir_si_autorise(self, cle: str, nouvelle_statut: str, preuve: str) -> bool:
        """Aucune hypothèse ne devient automatiquement un fait sans preuve explicite."""
        if not preuve or cle not in self.elements:
            return False
        if self.elements[cle]["statut"] == "HYPOTHESE" and nouvelle_statut == "RESULTAT_EXPERIMENTAL":
            self.elements[cle]["statut"] = nouvelle_statut
            self.elements[cle]["source"] = f"preuve:{preuve}"
            return True
        return False

    def snapshot(self) -> dict[str, Any]:
        return {
            "objectif": self.objectif,
            "intentions": list(self.intentions),
            "contraintes": list(self.contraintes),
            "elements": {k: dict(v) for k, v in self.elements.items()},
            "contradictions": list(self.contradictions),
            "questions_en_attente": list(self.questions_en_attente),
            "plan": list(self.plan),
            "actions": list(self.actions),
            "erreurs": list(self.erreurs),
            "abstention_raison": self.abstention_raison,
        }
