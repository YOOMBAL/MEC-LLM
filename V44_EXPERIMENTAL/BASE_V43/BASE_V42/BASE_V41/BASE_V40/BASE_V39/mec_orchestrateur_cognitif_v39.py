"""
mec_orchestrateur_cognitif_v39.py — MEC-LLM V39 : Orchestrateur cognitif central
=================================================================================
Exécute le cycle complet :
  PERCEPTION -> COMPREHENSION -> CONTEXTE -> MEMOIRE -> RAISONNEMENT ->
  PLANIFICATION -> DECISION -> ACTION CONTROLEE -> OBSERVATION ->
  APPRENTISSAGE -> REVISION -> COMMUNICATION

Réutilise réellement les modules vérifiés de BASE_V38/ et supporte des
drapeaux d'ablation pour mesurer l'impact réel de chaque capacité.
"""
from __future__ import annotations

import os
import sys
from typing import Any

DOSSIER = os.path.dirname(os.path.abspath(__file__))
BASE_V38 = os.path.join(DOSSIER, "BASE_V38")
if BASE_V38 not in sys.path:
    sys.path.insert(0, BASE_V38)

from mec_contexte_conversationnel_v38 import ContexteConversationnelV38  # noqa: E402
from mec_demandes_v38 import analyser_demande  # noqa: E402
from mec_intentions_v38 import detecter_intentions  # noqa: E402

from mec_apprentissage_integre_v39 import comparer_et_apprendre  # noqa: E402
from mec_controleur_action_v39 import controler_et_simuler  # noqa: E402
from mec_etat_cognitif_v39 import EtatCognitifV39  # noqa: E402
from mec_planificateur_v39 import planifier  # noqa: E402
from mec_trace_cognitive_v39 import construire_trace  # noqa: E402


class OrchestrateurCognitifV39:
    def __init__(self, ablations: set[str] | None = None) -> None:
        self.ablations = set(ablations or ())
        self.ctx = ContexteConversationnelV38()

    def executer_mission(
        self,
        demande: str,
        faits: dict[str, Any] | None = None,
        requis: list[str] | None = None,
        contraintes: list[str] | None = None,
        ressources: set[str] | None = None,
        etapes_candidates: list[dict[str, Any]] | None = None,
        action_a_simuler: str | None = None,
        prediction: Any = None,
        observation: Any = None,
        cle_apprentissage: str | None = None,
        environnement: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        etat = EtatCognitifV39(objectif=demande)
        faits = faits or {}
        contraintes = contraintes or []
        etat.contraintes = list(contraintes)

        # 1. PERCEPTION & COMPRÉHENSION
        if "langage" not in self.ablations:
            intent = detecter_intentions(demande)
            etat.intentions = intent["intentions"]
        else:
            intent = {"intentions": ["INCONNU_ABLAT"], "multiple": False}

        # 2. CONTEXTE & MÉMOIRE
        if "memoire" not in self.ablations:
            tour = self.ctx.ajouter_tour("utilisateur", demande)
            for k, info in self.ctx.faits_dialogue.items():
                if k not in faits:
                    etat.enregistrer(k, info["valeur"], "INFORMATION_MEMORISEE", f"memoire_tour:{info['tour_id']}")
            for k, v in faits.items():
                self.ctx.memoriser_fait(k, v, tour["tour_id"])
                etat.enregistrer(k, v, "OBSERVATION_DIRECTE", f"tour:{tour['tour_id']}")
        else:
            for k, v in faits.items():
                etat.enregistrer(k, v, "NON_VERIFIE", "sans_memoire")

        # 3. VÉRIFICATION DES INFORMATIONS REQUISES (abstention si manquant)
        if requis and "langage" not in self.ablations:
            disponibles = {k: v["valeur"] for k, v in etat.elements.items()}
            analyse = analyser_demande(requis, disponibles)
            if analyse["statut"] == "INCOMPLETE":
                etat.abstention_raison = "information_indispensable_manquante"
                etat.questions_en_attente.append(analyse["question_clarification"])
                return construire_trace(
                    demande, intent, etat.snapshot(), None, None, None,
                    analyse["question_clarification"], "ABSTENTION_JUSTIFIEE",
                )

        # 4. CONTRADICTIONS
        if etat.contradictions:
            etat.abstention_raison = "contradiction_detectee"
            return construire_trace(
                demande, intent, etat.snapshot(), None, None, None,
                "Contradiction détectée : je m'abstiens de conclure.", "CONTRADICTION",
            )

        # 5. PLANIFICATION
        plan = None
        if etapes_candidates is not None and "planification" not in self.ablations:
            plan = planifier(demande, etapes_candidates, contraintes, set(ressources or set()))
            etat.plan = plan["plan"]

        # 6. CONTRÔLE D'ACTION & SIMULATION
        action_res = None
        if action_a_simuler is not None and "controle_action" not in self.ablations:
            pre_ok = (plan is None) or (plan["statut"] == "PLANIFIE")
            action_res = controler_et_simuler(action_a_simuler, preconditions_ok=pre_ok, environnement=environnement)
            etat.actions.append(action_res)

        # 7. APPRENTISSAGE & RÉVISION
        appr = None
        if cle_apprentissage is not None and "apprentissage" not in self.ablations:
            appr = comparer_et_apprendre(etat, cle_apprentissage, prediction, observation)

        # 8. COMMUNICATION
        statut = "REUSSITE"
        if action_res and action_res["statut"] in ("REFUSEE", "IMPOSSIBLE"):
            statut = "ACTION_BLOQUEE"
        elif plan and plan["statut"] == "IMPOSSIBLE":
            statut = "PLAN_IMPOSSIBLE"
        reponse = f"Mission traitée ({statut})."
        if appr and appr["statut"] == "CORRIGE":
            reponse = f"Mission traitée avec correction : {appr['correction']}."
        return construire_trace(demande, intent, etat.snapshot(), plan, action_res, appr, reponse, statut)
