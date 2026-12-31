"""
mec_moteur_experimental.py
==========================
Facade principale du moteur symbolique experimental MEC-LLM.

Assemble :
  - Memoire            (mec_memoire)        : stockage et persistance
  - MoteurRaisonnement (mec_raisonnement)   : deduction et heritage
  - DetecteurContradictions (mec_contradictions) : diagnostic

Fournit en plus :
  - un journal d'evenements horodate ;
  - l'enregistrement de deductions (toujours type DEDUIT, jamais ACQUIS) ;
  - un point d'entree unique `executer()` utilisateur.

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
from mec_raisonnement import MoteurRaisonnement, Preuve, Regle
from mec_contradictions import Contradiction, DetecteurContradictions


def _maintenant() -> str:
    return datetime.now(timezone.utc).isoformat()


class JournalExecution:
    """
    Journal d'execution horodate : conserve les sorties reelles en memoire
    et les ajoute au fichier JOURNAL_EXECUTION.txt.
    """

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
    """Conteneur standard de resultat d'experience."""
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
            "mesures": self.mesures,
            "details": self.details,
            "resultat": self.resultat,
        }


class MoteurExperimental:
    """Façade du moteur symbolique MEC-LLM."""

    def __init__(self, max_profondeur: int = 50) -> None:
        self.memoire = Memoire()
        self.raisonnement = MoteurRaisonnement(self.memoire,
                                               max_profondeur=max_profondeur)
        self.detecteur = DetecteurContradictions()
        self.journal: list[dict[str, Any]] = []
        self._journaliser("MOTEUR_INITIALISE", {
            "max_profondeur": max_profondeur,
            "date": _maintenant(),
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
        """Enregistre un fait acquis."""
        fait = self.memoire.enregistrer(
            sujet=sujet, relation=relation, objet=objet, origine=origine,
            type=TypeConnaissance.ACQUIS.value,
            **kwargs,
        )
        self._journaliser("APPRENTISSAGE", {"id": fait.id, "type": "ACQUIS"})
        return fait

    def enregistrer_deduction(self, preuve: Preuve,
                              origine: str = "deduction_moteur") -> Optional[Connaissance]:
        """
        Persiste une deduction. Le type est TOUJOURS DEDUIT : une deduction
        n'est jamais enregistree comme observation.
        """
        if preuve.statut != "DEDUIT":
            return None
        try:
            fait = self.memoire.enregistrer(
                sujet=preuve.sujet, relation=preuve.relation, objet=preuve.objet,
                origine=origine,
                type=TypeConnaissance.DEDUIT.value,
                statut=StatutConnaissance.VALIDE.value,
                justification="; ".join(preuve.etapes),
                regle=preuve.regle,
                premices=list(preuve.premices),
                meta={"preuve": preuve.en_dict()},
            )
        except Exception as exc:
            self._journaliser("DEDUCTION_NON_ENREGISTRABLE", {"erreur": repr(exc)})
            return None
        self._journaliser("DEDUCTION_ENREGISTREE", {
            "id": fait.id, "regle": preuve.regle,
            "premices": list(preuve.premices),
        })
        return fait

    # ------------------------- interrogations ----------------------

    def questionner(self, sujet: str, relation: str, objet: str) -> Preuve:
        """Repond a une question avec une preuve tracable."""
        preuve = self.raisonnement.verifier(sujet, relation, objet)
        self._journaliser("QUESTION", {
            "sujet": sujet, "relation": relation, "objet": objet,
            "statut": preuve.statut, "regle": preuve.regle,
        })
        return preuve

    def diagnostics(self) -> list[Contradiction]:
        """Détecte les contradictions (sans jamais les resoudre seul)."""
        contradictions = self.detecteur.detecter(self.memoire)
        self._journaliser("DIAGNOSTIC", {
            "contradictions": len(contradictions),
            "ids": [c.id for c in contradictions],
        })
        return contradictions

    def resoudre_humain(self, contradiction: Contradiction,
                        option: str) -> dict[str, Any]:
        """Applique une resolution choisie par un humain."""
        resultat = self.detecteur.resoudre(self.memoire, contradiction, option)
        self._journaliser("RESOLUTION_HUMAINE", resultat)
        return resultat

    # ------------------------- persistance -------------------------

    def sauvegarder(self, chemin_json: str, chemin_sqlite: Optional[str] = None) -> None:
        self.memoire.sauvegarder_json(chemin_json)
        if chemin_sqlite:
            self.memoire.sauvegarder_sqlite(chemin_sqlite)
        self._journaliser("SAUVEGARDE", {"json": chemin_json,
                                          "sqlite": chemin_sqlite})

    def charger(chemin_json: str) -> "MoteurExperimental":
        moteur = MoteurExperimental()
        moteur.memoire = Memoire.charger_json(chemin_json)
        moteur.raisonnement.memoire = moteur.memoire
        moteur._journaliser("CHARGEMENT", {"json": chemin_json})
        return moteur

    # ------------------------- execution generale -----------------

    def executer(self, instructions: list[dict[str, Any]]) -> dict[str, Any]:
        """
        Execute une liste d'instructions :
          {"action": "apprendre", "sujet":..., "relation":..., "objet":..., "origine":...}
          {"action": "question", "sujet":..., "relation":..., "objet":...}
          {"action": "diagnostic"}
          {"action": "deduire_et_enregistrer", "sujet":..., "relation":..., "objet":...}
        Retourne un compte rendu. Aucune instruction inconnue n'est ignoree
        silencieusement : elle est journalisee comme NON_TRAITEE.
        """
        compte = {"apprendre": 0, "question": 0, "diagnostic": 0,
                  "deduire": 0, "non_traite": 0}
        resultats_questions: list[dict[str, Any]] = []
        contradictions_total = 0

        for instruction in instructions:
            action = instruction.get("action")
            if action == "apprendre":
                self.apprendre(instruction["sujet"], instruction["relation"],
                               instruction["objet"], instruction.get("origine", "script"))
                compte["apprendre"] += 1
            elif action == "question":
                preuve = self.questionner(instruction["sujet"],
                                          instruction["relation"],
                                          instruction["objet"])
                resultats_questions.append(preuve.en_dict())
                compte["question"] += 1
            elif action == "diagnostic":
                contradictions_total += len(self.diagnostics())
                compte["diagnostic"] += 1
            elif action == "deduire_et_enregistrer":
                preuve = self.raisonnement.verifier(
                    instruction["sujet"], instruction["relation"], instruction["objet"]
                )
                self.enregistrer_deduction(preuve)
                compte["deduire"] += 1
            else:
                compte["non_traite"] += 1
                self._journaliser("INSTRUCTION_NON_TRAITEE", {"action": action})

        return {
            "compte": compte,
            "questions": resultats_questions,
            "contradictions_detectees": contradictions_total,
            "taille_memoire": self.memoire.compte(),
            "empreinte": self.memoire.empreinte(),
        }

    # ------------------------- synthese ---------------------------

    def etat(self) -> dict[str, Any]:
        return {
            "connnaissances": self.memoire.compte(),
            "par_type": self.memoire.compte_par_type(),
            "par_statut": self.memoire.compte_par_statut(),
            "regles": len(self.raisonnement.regles),
            "evenements_journal": len(self.journal),
            "empreinte_memoire": self.memoire.empreinte(),
        }
