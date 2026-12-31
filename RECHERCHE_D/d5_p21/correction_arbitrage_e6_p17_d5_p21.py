# -*- coding: utf-8 -*-
"""D5-P21 — corrections humaines E6 répercutées sans effacer P17/E1.

P21 accepte uniquement une nouvelle décision E6 appliquée qui référence à la
fois la proposition P18 et la décision E6 antérieure. EQUIVALENT/DISTINCT
créent un jugement P17 correctif append-only. ABSTENTION réfute l'ancien label
E1 au lieu de le laisser actif.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from apprentissage_contrastif_d5_p15 import JugementContrastif, ObservationRelation
from adaptateur_memoire_e1_e7_d5_p17 import (
    SCHEMA as SCHEMA_P17,
    enregistrer_jugement_humain,
)
from retour_arbitrage_e6_p17_d5_p20 import (
    ErreurRetourE6P20,
    _verifier_ancrage_et_proposition,
    _verifier_observation_et_preuve,
    _verifier_fichiers,
    _jugement_deja_enregistre,
)


class ErreurCorrectionE6P21(ValueError):
    """Correction humaine E6 incohérente ou non traçable."""


@dataclass(frozen=True)
class ResultatCorrectionP21:
    statut: str
    decision_e6_id: str
    decision_e6_precedente_id: str
    proposition_e6_id: str
    jugement_p17_precedent_id: str
    jugement_p17_nouveau_id: str | None
    entree_e1_p17: str | None
    empreinte_ancrage_p19: str
    raisons: tuple[str, ...]


def _entree_p17(e1, jugement_id: str):
    for entree in e1.chercher(type_entree="decision"):
        contenu = entree.get("contenu", {})
        if not isinstance(contenu, dict) or contenu.get("schema") != SCHEMA_P17:
            continue
        jugement = contenu.get("jugement")
        if isinstance(jugement, dict) and jugement.get("identifiant") == jugement_id:
            return entree, jugement
    return None, None


def _auteur_humain(decision: dict, contexte: str) -> str:
    auteur = decision.get("auteur")
    if not isinstance(auteur, str) or not auteur.strip():
        raise ErreurCorrectionE6P21(contexte + " : auteur absent")
    if auteur.strip().casefold().startswith(("mec-llm", "agent", "systeme")):
        raise ErreurCorrectionE6P21(contexte + " : source déclarée comme moteur")
    return auteur


def _verifier_decision_appliquee(
    decision: dict,
    proposition_id: str,
    fingerprint: str,
    relation_gauche: ObservationRelation,
    relation_droite: ObservationRelation,
) -> tuple[str, ...]:
    if decision.get("statut") != "appliquee":
        raise ErreurCorrectionE6P21("la décision E6 doit être explicitement appliquee")
    if decision.get("type") != "correctif":
        raise ErreurCorrectionE6P21("type E6 attendu : correctif")
    if proposition_id not in (decision.get("liens") or []):
        raise ErreurCorrectionE6P21("la décision E6 ne référence pas la proposition P18")
    marqueur = "D5-P19-ANCRAGE=" + fingerprint
    contexte = decision.get("contexte") or ""
    if marqueur not in contexte:
        raise ErreurCorrectionE6P21("empreinte d'ancrage P19 divergente")
    for observation in (relation_gauche, relation_droite):
        proof_marker = (
            "D5-P20-PROOF-HASH=" + observation.identifiant + ":"
            + observation.sha256_extrait
        )
        if proof_marker not in contexte:
            raise ErreurCorrectionE6P21(
                f"empreinte d'extrait absente : {observation.identifiant}"
            )
    preuves = decision.get("preuves") or []
    try:
        _verifier_observation_et_preuve(relation_gauche, preuves)
        _verifier_observation_et_preuve(relation_droite, preuves)
        fichiers = _verifier_fichiers(decision)
    except ErreurRetourE6P20 as exc:
        raise ErreurCorrectionE6P21(str(exc)) from exc
    return fichiers


def corriger_arbitrage_e6_dans_p17(
    e1,
    e6,
    e7,
    nouvelle_decision_e6_id: str,
    decision_e6_precedente_id: str,
    proposition_e6_id: str,
    ancrage_p19,
    relation_gauche: ObservationRelation,
    relation_droite: ObservationRelation,
) -> ResultatCorrectionP21:
    """Applique une correction humaine à un label P17 sans supprimer l'ancien.

    La nouvelle décision E6 doit être appliquee, contenir dans ses liens la
    proposition P18 et la décision E6 remplacée. Une correction EQUIVALENT ou
    DISTINCT ajoute un nouveau label P17 avec remplace=ancien_label_id.
    Une correction ABSTENTION réfute l'ancienne entrée E1 : elle n'est pas
    transformée en label d'apprentissage.
    """
    if getattr(e7, "memoire", None) is not e1:
        raise ErreurCorrectionE6P21("E7 et E1 ne partagent pas la même mémoire")
    try:
        fingerprint = _verifier_ancrage_et_proposition(
            e6, proposition_e6_id, ancrage_p19
        )
    except ErreurRetourE6P20 as exc:
        raise ErreurCorrectionE6P21(str(exc)) from exc

    if nouvelle_decision_e6_id == decision_e6_precedente_id:
        raise ErreurCorrectionE6P21(
            "une correction doit avoir un identifiant E6 distinct de l'original"
        )
    ancienne = e6.consulter(decision_e6_precedente_id)
    nouvelle = e6.consulter(nouvelle_decision_e6_id)
    if ancienne.get("statut") != "appliquee":
        raise ErreurCorrectionE6P21("la décision précédente E6 n'est pas appliquée")
    if ancienne.get("type") != "correctif":
        raise ErreurCorrectionE6P21("l'ancienne décision E6 n'est pas un correctif")
    auteur_precedent = _auteur_humain(ancienne, "ancienne décision E6")
    auteur_nouveau = _auteur_humain(nouvelle, "nouvelle décision E6")

    for decision, etiquette in ((ancienne, "ancienne"), (nouvelle, "nouvelle")):
        if proposition_e6_id not in (decision.get("liens") or []):
            raise ErreurCorrectionE6P21(
                f"{etiquette} décision E6 non liée à la proposition P18"
            )
        if "D5-P19-ANCRAGE=" + fingerprint not in (decision.get("contexte") or ""):
            raise ErreurCorrectionE6P21(
                f"{etiquette} décision E6 ne conserve pas le même ancrage P19"
            )
    if decision_e6_precedente_id not in (nouvelle.get("liens") or []):
        raise ErreurCorrectionE6P21(
            "la nouvelle décision E6 ne référence pas l'ancienne décision"
        )

    fichiers = _verifier_decision_appliquee(
        nouvelle, proposition_e6_id, fingerprint, relation_gauche, relation_droite
    )
    _verifier_decision_appliquee(
        ancienne, proposition_e6_id, fingerprint, relation_gauche, relation_droite
    )

    ancienne_option = ancienne.get("option_retenue")
    nouvelle_option = nouvelle.get("option_retenue")
    if ancienne_option not in ("EQUIVALENT", "DISTINCT"):
        raise ErreurCorrectionE6P21(
            "seul un ancien label EQUIVALENT ou DISTINCT peut être corrigé"
        )
    if nouvelle_option not in ("EQUIVALENT", "DISTINCT", "ABSTENTION"):
        raise ErreurCorrectionE6P21("nouvelle option E6 invalide")

    ancien_id_p17 = "J-E6-" + decision_e6_precedente_id
    ancienne_entree, ancien_jugement = _entree_p17(e1, ancien_id_p17)
    if ancienne_entree is None or ancien_jugement is None:
        raise ErreurCorrectionE6P21("ancien label P17 introuvable dans E1")
    if ancienne_entree.get("statut") != "validee":
        if nouvelle_option == "ABSTENTION" and ancienne_entree.get("statut") == "refutee":
            return ResultatCorrectionP21(
                "DEJA_REFUTEE", nouvelle_decision_e6_id, decision_e6_precedente_id,
                proposition_e6_id, ancien_id_p17, None, ancienne_entree.get("id"),
                fingerprint, ("abstention_P17_idempotente",),
            )
        raise ErreurCorrectionE6P21("ancien label P17 non actif ou déjà révoqué")
    if ancien_jugement.get("decision") != ancienne_option:
        raise ErreurCorrectionE6P21("label P17 antérieur différent de la décision E6")
    observations_anciennes = {
        ancien_jugement["gauche"]["identifiant"]: ancien_jugement["gauche"],
        ancien_jugement["droite"]["identifiant"]: ancien_jugement["droite"],
    }
    observations_courantes = {
        relation_gauche.identifiant: asdict(relation_gauche),
        relation_droite.identifiant: asdict(relation_droite),
    }
    if set(observations_anciennes) != set(observations_courantes):
        raise ErreurCorrectionE6P21("correction demandée sur une autre paire P17")
    for identifiant, ancienne_observation in observations_anciennes.items():
        if ancienne_observation != observations_courantes[identifiant]:
            raise ErreurCorrectionE6P21(
                "une correction d'etiquette ne peut modifier l'observation ou ses preuves : "
                + identifiant
            )

    nouveau_id_p17 = "J-E6-" + nouvelle_decision_e6_id
    deja = _jugement_deja_enregistre(e1, nouveau_id_p17)
    if nouvelle_option in ("EQUIVALENT", "DISTINCT") and deja is not None:
        if deja.get("decision") != nouvelle_option or deja.get("remplace") != ancien_id_p17:
            raise ErreurCorrectionE6P21("nouvelle correction P17 déjà enregistrée différemment")
        entree, _ = _entree_p17(e1, nouveau_id_p17)
        return ResultatCorrectionP21(
            "DEJA_CORRIGEE", nouvelle_decision_e6_id, decision_e6_precedente_id,
            proposition_e6_id, ancien_id_p17, nouveau_id_p17, entree.get("id"),
            fingerprint, ("correction_P17_idempotente",),
        )

    if nouvelle_option == "ABSTENTION":
        # Si l'ancienne étiquette a déjà été invalidée par cette correction,
        # ne pas ajouter une deuxième entrée ni réécrire l'historique.
        if ancienne_entree.get("statut") == "refutee":
            return ResultatCorrectionP21(
                "DEJA_REFUTEE", nouvelle_decision_e6_id, decision_e6_precedente_id,
                proposition_e6_id, ancien_id_p17, None, ancienne_entree.get("id"),
                fingerprint, ("abstention_P17_idempotente",),
            )
        motif = (
            f"Arbitrage humain E6 {nouvelle_decision_e6_id} : ABSTENTION. "
            f"Remplace la décision {decision_e6_precedente_id}; "
            f"ancrage P19 {fingerprint}; fichiers contrôlés : {', '.join(fichiers)}."
        )
        e1.refuter(
            ancienne_entree["id"], motif,
            auteur_nouveau,
        )
        return ResultatCorrectionP21(
            "ANCIEN_LABEL_REFUTE", nouvelle_decision_e6_id,
            decision_e6_precedente_id, proposition_e6_id, ancien_id_p17,
            None, ancienne_entree["id"], fingerprint,
            (
                "abstention_humaine_ne_devient_pas_un_label",
                "ancien_label_P17_retire_de_l_apprentissage",
                "historique_E1_conserve",
            ),
        )

    reference = (
        f"E6:{nouvelle_decision_e6_id};corrige:{decision_e6_precedente_id};"
        f"E1:{nouvelle.get('id_entree')};P18:{proposition_e6_id};"
        f"P19:{fingerprint};fichiers:{'|'.join(fichiers)}"
    )
    justification = (
        f"Correction humaine E6 : {nouvelle_option}. "
        f"{nouvelle.get('justification') or ''} "
        f"Remplace le label supervisé {ancien_id_p17}, issu de "
        f"{decision_e6_precedente_id} (auteur précédent : {auteur_precedent}). "
        "L'ancien label et son historique sont conservés."
    )
    jugement = JugementContrastif(
        identifiant=nouveau_id_p17,
        gauche=relation_gauche,
        droite=relation_droite,
        decision=nouvelle_option,
        decideur=auteur_nouveau,
        justification=justification.strip(),
        reference_jugement=reference,
        remplace=ancien_id_p17,
    )
    enregistrement = enregistrer_jugement_humain(e1, e7, jugement)
    return ResultatCorrectionP21(
        "CORRIGEE", nouvelle_decision_e6_id, decision_e6_precedente_id,
        proposition_e6_id, ancien_id_p17, nouveau_id_p17,
        enregistrement.entree_e1, fingerprint,
        (
            "correction_humaine_E6_explicitement_liee",
            "nouveau_label_P17_append_only",
            "ancien_label_pointe_comme_remplace",
            "aucune_suppression_de_l_historique",
        ),
    )
