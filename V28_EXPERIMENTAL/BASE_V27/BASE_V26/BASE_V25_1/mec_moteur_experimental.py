"""
mec_moteur_experimental.py — VERSION V25
========================================
Facade principale du moteur symbolique MEC-LLM V25.

Assemble :
  - Memoire            (mec_memoire)
  - MoteurRaisonnement (mec_raisonnement) — corrections F1, F2, F3c, F5
  - DetecteurContradictions (mec_contradictions)
  - Inducteur          (mec_induction) — regles candidates, jamais auto-validees

Aucune dependance hors bibliotheque standard.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Optional

from mec_memoire import (
    Connaissance,
    Memoire,
    StatutConnaissance,
    TypeConnaissance,
)
from mec_raisonnement import MoteurRaisonnement, Preuve, Regle, RegleNegation
from mec_contradictions import Contradiction, DetecteurContradictions
from mec_induction import Inducteur, Observation, RegleCandidate


def _maintenant() -> str:
    return datetime.now(timezone.utc).isoformat()


class JournalExecution:
    """Journal d'execution horodate : memoire + fichier (ajout ou creation)."""

    def __init__(self, chemin: str | None = None, mode: str = "w") -> None:
        self.lignes: list[str] = []
        self.chemin = chemin
        self.mode = mode
        if chemin:
            with open(chemin, mode, encoding="utf-8") as descripteur:
                descripteur.write("")

    def ecrire(self, texte: str = "") -> None:
        ligne = f"[{_maintenant()}] {texte}"
        self.lignes.append(ligne)
        if self.chemin:
            with open(self.chemin, "a", encoding="utf-8") as descripteur:
                descripteur.write(ligne + "\n")

    def contenu(self) -> str:
        return "\n".join(self.lignes)


@dataclass
class ResultatExperience:
    nom: str
    tests_realises: int = 0
    tests_reussis: int = 0
    tests_echoues: int = 0
    tests_non_concluants: int = 0
    mesures: dict[str, Any] = None
    details: list[dict[str, Any]] = None
    resultat: str = "NON_CONCLUANT"

    def __post_init__(self) -> None:
        if self.mesures is None:
            self.mesures = {}
        if self.details is None:
            self.details = []

    def en_dict(self) -> dict[str, Any]:
        return {
            "nom": self.nom,
            "tests_realises": self.tests_realises,
            "tests_reussis": self.tests_reussis,
            "tests_echoues": self.tests_echoues,
            "tests_non_concluants": self.tests_non_concluants,
            "mesures": self.mesures, "details": self.details,
            "resultat": self.resultat,
        }


class MoteurExperimental:
    """Façade du moteur symbolique MEC-LLM V25."""

    def __init__(self, max_profondeur: int = 50, seuil_support: int = 3) -> None:
        self.memoire = Memoire()
        self.raisonnement = MoteurRaisonnement(self.memoire,
                                               max_profondeur=max_profondeur)
        self.detecteur = DetecteurContradictions()
        self.inducteur = Inducteur(self, seuil_support=seuil_support)
        self.journal: list[dict[str, Any]] = []
        self._journaliser("MOTEUR_V25_INITIALISE", {
            "max_profondeur": max_profondeur, "seuil_support": seuil_support,
        })

    # ------------------------- journal ------------------------------

    def _journaliser(self, action: str, details: Optional[dict[str, Any]] = None) -> None:
        entree = {"date": _maintenant(), "action": action}
        if details:
            entree.update(details)
        self.journal.append(entree)

    # ------------------------- acquisitions -------------------------

    def apprendre(self, sujet: str, relation: str, objet: str,
                  origine: str, **kwargs) -> Connaissance:
        fait = self.memoire.enregistrer(
            sujet=sujet, relation=relation, objet=objet, origine=origine,
            type=TypeConnaissance.ACQUIS.value, **kwargs)
        self._journaliser("APPRENTISSAGE", {"id": fait.id, "type": "ACQUIS"})
        return fait

    def enregistrer_deduction(self, preuve: Preuve,
                              origine: str = "deduction_moteur") -> Optional[Connaissance]:
        if preuve.statut != "DEDUIT":
            return None
        try:
            fait = self.memoire.enregistrer(
                sujet=preuve.sujet, relation=preuve.relation, objet=preuve.objet,
                origine=origine, type=TypeConnaissance.DEDUIT.value,
                statut=StatutConnaissance.VALIDE.value,
                justification="; ".join(preuve.etapes), regle=preuve.regle,
                premices=list(preuve.premices),
                meta={"preuve": preuve.en_dict()})
        except Exception as exc:
            self._journaliser("DEDUCTION_NON_ENREGISTRABLE", {"erreur": repr(exc)})
            return None
        self._journaliser("DEDUCTION_ENREGISTREE", {"id": fait.id,
                                                    "regle": preuve.regle})
        return fait

    # ------------------------- interrogations ----------------------

    def questionner(self, sujet: str, relation: str, objet: str) -> Preuve:
        preuve = self.raisonnement.verifier(sujet, relation, objet)
        self._journaliser("QUESTION", {"sujet": sujet, "relation": relation,
                                       "objet": objet, "statut": preuve.statut,
                                       "regle": preuve.regle})
        return preuve

    def etat_propriete(self, sujet: str, propriete: str) -> dict[str, Any]:
        """F5 : etat d une propriete (acquise/negative/deduite/inconnue/contradiction)."""
        return self.raisonnement.etat_propriete(sujet, propriete)

    def diagnostics(self) -> list[Contradiction]:
        contradictions = self.detecteur.detecter(self.memoire)
        self._journaliser("DIAGNOSTIC", {"contradictions": len(contradictions)})
        return contradictions

    def resoudre_humain(self, contradiction: Contradiction,
                        option: str) -> dict[str, Any]:
        resultat = self.detecteur.resoudre(self.memoire, contradiction, option)
        self._journaliser("RESOLUTION_HUMAINE", resultat)
        return resultat

    # ------------------------- induction ----------------------------

    def proposer_regles(self, observations: list[dict[str, str]],
                        origine: str = "induction_v25") -> list[RegleCandidate]:
        obs = [Observation(sujet=o["sujet"], relation=o["relation"],
                           objet=o["objet"], origine=o.get("origine", origine))
               for o in observations]
        candidates = self.inducteur.proposer(obs, origine=origine)
        self._journaliser("PROPOSITIONS", {
            "candidates": [c.id for c in candidates],
            "statuts": {c.id: c.statut for c in candidates}})
        return candidates

    def tester_candidate(self, candidate_id: str,
                        observations_test: list[dict[str, str]]) -> dict[str, Any]:
        obs = [Observation(sujet=o["sujet"], relation=o["relation"],
                           objet=o["objet"]) for o in observations_test]
        return self.inducteur.tester(candidate_id, obs)

    def valider_candidate(self, candidate_id: str, decideur: str,
                          decision: str = "VALIDE") -> dict[str, Any]:
        return self.inducteur.valider(candidate_id, decideur, decision)

    def enregistrer_regle_negation(self, classe: str, propriete: str,
                                   origine: str) -> RegleNegation:
        """F5 : autorise explicitement l'heritage d'une negation."""
        return self.raisonnement.enregistrer_regle_negation(classe, propriete,
                                                            origine)

    # ------------------------- persistance -------------------------

    def sauvegarder(self, chemin_json: str, chemin_sqlite: Optional[str] = None) -> None:
        self.memoire.sauvegarder_json(chemin_json)
        if chemin_sqlite:
            self.memoire.sauvegarder_sqlite(chemin_sqlite)
        self._journaliser("SAUVEGARDE", {"json": chemin_json})

    @staticmethod
    def charger(chemin_json: str) -> "MoteurExperimental":
        moteur = MoteurExperimental()
        moteur.memoire = Memoire.charger_json(chemin_json)
        moteur.raisonnement.memoire = moteur.memoire
        moteur._journaliser("CHARGEMENT", {"json": chemin_json})
        return moteur

    # ------------------------- execution generale -----------------

    def executer(self, instructions: list[dict[str, Any]]) -> dict[str, Any]:
        compte = {"apprendre": 0, "question": 0, "diagnostic": 0,
                  "proposer": 0, "non_traite": 0}
        for instruction in instructions:
            action = instruction.get("action")
            if action == "apprendre":
                self.apprendre(instruction["sujet"], instruction["relation"],
                               instruction["objet"],
                               instruction.get("origine", "script"))
                compte["apprendre"] += 1
            elif action == "question":
                self.questionner(instruction["sujet"], instruction["relation"],
                                 instruction["objet"])
                compte["question"] += 1
            elif action == "diagnostic":
                self.diagnostics()
                compte["diagnostic"] += 1
            elif action == "proposer":
                self.proposer_regles(instruction.get("observations", []))
                compte["proposer"] += 1
            else:
                compte["non_traite"] += 1
                self._journaliser("INSTRUCTION_NON_TRAITEE", {"action": action})
        return {"compte": compte, "taille_memoire": self.memoire.compte(),
                "empreinte": self.memoire.empreinte()}

    # ------------------------- synthese ---------------------------

    def etat(self) -> dict[str, Any]:
        return {
            "connnaissances": self.memoire.compte(),
            "par_type": self.memoire.compte_par_type(),
            "par_statut": self.memoire.compte_par_statut(),
            "regles": len(self.raisonnement.regles),
            "regles_negation": len(self.raisonnement.regles_negation),
            "candidates": len(self.inducteur.candidates),
            "evenements_journal": len(self.journal),
            "empreinte_memoire": self.memoire.empreinte(),
        }
