# -*- coding: utf-8 -*-
"""D5-P18 — orchestration contrôlée C12 + P17 + arbitrage humain E6.

C12 répond à une situation structurée; P17 évalue une paire relationnelle;
E6 soumet les cas non refusés au décideur. Aucune auto-validation.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json

from adaptateur_memoire_e1_e7_d5_p17 import proposer_depuis_e1_e7


class ErreurOrchestrationP18(ValueError):
    """Violation du contrat C12/P17/E6."""


@dataclass(frozen=True)
class ResultatOrchestrationP18:
    situation_id: str
    reponse_c12: dict
    statut_p17: str
    decision_candidate_p17: str | None
    references_e1_p17: tuple[str, ...]
    empreinte_memoire_p17: str
    proposition_e6_id: str | None
    proposition_e6_statut: str | None
    fingerprint_proposition: str
    deja_proposee: bool
    raisons: tuple[str, ...]


OPTIONS_ARBITRAGE = ("EQUIVALENT", "DISTINCT", "ABSTENTION")


def _verifier_composants(e1, e6, e7, c12):
    if any(x is None for x in (e1, e6, e7, c12)):
        raise ErreurOrchestrationP18("E1, E6, E7 et C12 sont obligatoires")
    if getattr(e7, "memoire", None) is not e1:
        raise ErreurOrchestrationP18("E7 n'utilise pas le même objet E1")
    if getattr(e6, "_memoire", None) is not e1:
        raise ErreurOrchestrationP18("E6 n'utilise pas le même objet E1")
    if getattr(c12, "_memoire", None) is not e1:
        raise ErreurOrchestrationP18("C12 n'utilise pas le même objet E1")
    if getattr(c12, "_e6", None) is not e6:
        raise ErreurOrchestrationP18("C12 n'utilise pas le registre E6 fourni")
    if getattr(c12, "_e7", None) is not e7:
        raise ErreurOrchestrationP18("C12 n'utilise pas la mémoire longue E7 fournie")


def _fingerprint(situation_id, gauche, droite, reponse_c12, evaluation_p17):
    objet = {
        "schema": "D5-P18-1.0",
        "situation": situation_id,
        "paire": sorted((gauche.identifiant, droite.identifiant)),
        "modalite_c12": reponse_c12.get("modalite"),
        "statut_p17": evaluation_p17.resultat.statut,
        "decision_candidate_p17": evaluation_p17.resultat.decision_candidate,
        "empreinte_memoire_p17": evaluation_p17.empreinte_memoire,
        "references_e1_p17": sorted(evaluation_p17.references_e1),
    }
    brut = json.dumps(
        objet, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return hashlib.sha256(brut).hexdigest()


def _proposition_existante(e6, fingerprint):
    marqueur = "D5-P18-FINGERPRINT=" + fingerprint
    for did in e6.decisions_par_statut("proposee"):
        decision = e6.consulter(did)
        if marqueur in (decision.get("contexte") or ""):
            return did
    return None


def orchestrer_situation_relationnelle(
    e1, e6, e7, moteur_c12, situation, relation_gauche, relation_droite,
    *, seuil=0.62, marge_minimale=0.12, cycle="D5-P18",
):
    """Exécute C12 + P17 puis crée, au besoin, une proposition E6 non appliquée."""
    _verifier_composants(e1, e6, e7, moteur_c12)
    if not hasattr(situation, "identifiant") or not hasattr(situation, "representer"):
        raise ErreurOrchestrationP18("situation C12 structurée obligatoire")
    if not getattr(relation_gauche, "identifiant", None) or not getattr(
        relation_droite, "identifiant", None
    ):
        raise ErreurOrchestrationP18("observations P17 invalides")

    reponse_c12 = moteur_c12.repondre(situation)
    evaluation_p17 = proposer_depuis_e1_e7(
        e1, e7, relation_gauche, relation_droite,
        seuil=seuil, marge_minimale=marge_minimale,
    )
    statut = evaluation_p17.resultat.statut
    raisons = list(evaluation_p17.resultat.raisons)
    situation_id = str(situation.identifiant)
    fingerprint = _fingerprint(
        situation_id, relation_gauche, relation_droite, reponse_c12, evaluation_p17
    )

    # Une paire structurellement incompatible n'est pas transformée en débat
    # sémantique artificiel.
    if statut == "REFUS":
        raisons.append("refus_structurel_p17_non_soumis_a_arbitrage")
        return ResultatOrchestrationP18(
            situation_id, reponse_c12, statut,
            evaluation_p17.resultat.decision_candidate,
            evaluation_p17.references_e1, evaluation_p17.empreinte_memoire,
            None, None, fingerprint, False, tuple(raisons),
        )

    existante = _proposition_existante(e6, fingerprint)
    if existante is not None:
        raisons.append("proposition_e6_existante_reutilisee")
        return ResultatOrchestrationP18(
            situation_id, reponse_c12, statut,
            evaluation_p17.resultat.decision_candidate,
            evaluation_p17.references_e1, evaluation_p17.empreinte_memoire,
            existante, "proposee", fingerprint, True, tuple(raisons),
        )

    references = ", ".join(evaluation_p17.references_e1) or "aucune"
    contexte = (
        f"C12 situation={situation_id}; modalite={reponse_c12.get('modalite')}; "
        f"explication={reponse_c12.get('explication')}; P17 statut={statut}; "
        f"candidat={evaluation_p17.resultat.decision_candidate}; "
        f"references E1 P17={references}; empreinte P17="
        f"{evaluation_p17.empreinte_memoire}; "
        f"D5-P18-FINGERPRINT={fingerprint}"
    )
    did = e6.proposer_au_decideur(
        description=(
            "Arbitrage humain requis pour les relations "
            f"{relation_gauche.identifiant} et {relation_droite.identifiant}"
        ),
        options=list(OPTIONS_ARBITRAGE),
        motif=(
            "P17 produit un candidat ou une abstention supervisée. Le décideur "
            "doit choisir EQUIVALENT, DISTINCT ou ABSTENTION. Aucune prédiction "
            "automatique ne devient une étiquette humaine."
        ),
        source="MEC-LLM D5-P18 / orchestration C12-P17 / humain requis",
        confiance=0.5,
        cycle=cycle,
        contexte=contexte,
        probleme=(
            f"Statut P17={statut}; candidat="
            f"{evaluation_p17.resultat.decision_candidate}; "
            f"modalité C12={reponse_c12.get('modalite')}"
        ),
    )
    decision = e6.consulter(did)
    if decision.get("statut") != "proposee" or decision.get("option_retenue") is not None:
        raise ErreurOrchestrationP18("E6 a altéré le statut prudent de la proposition")
    raisons.extend(("arbitrage_humain_e6_requis", "proposition_non_appliquee"))
    return ResultatOrchestrationP18(
        situation_id, reponse_c12, statut,
        evaluation_p17.resultat.decision_candidate,
        evaluation_p17.references_e1, evaluation_p17.empreinte_memoire,
        did, "proposee", fingerprint, False, tuple(raisons),
    )
