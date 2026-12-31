# -*- coding: utf-8 -*-
"""D5-P20 — retour contrôlé d'un arbitrage E6 vers la supervision P17.

P20 importe un jugement uniquement si E6 porte une décision humaine appliquée,
liée à la proposition P18, ancrée par P19 et soutenue par deux extraits dont les
empreintes et les références concordent. ABSTENTION ne devient jamais un label.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import os
from pathlib import Path

from apprentissage_contrastif_d5_p15 import JugementContrastif, ObservationRelation
from adaptateur_memoire_e1_e7_d5_p17 import (
    SCHEMA as SCHEMA_P17,
    enregistrer_jugement_humain,
)


class ErreurRetourE6P20(ValueError):
    """Arbitrage E6 non admissible comme supervision P17."""


@dataclass(frozen=True)
class ResultatRetourP20:
    statut: str
    decision_e6_id: str
    proposition_e6_id: str
    jugement_p17_id: str | None
    entree_e1_p17: str | None
    empreinte_ancrage_p19: str
    raisons: tuple[str, ...]


def _sha256_fichier(chemin: str) -> str:
    h = hashlib.sha256()
    with open(chemin, "rb") as fichier:
        for bloc in iter(lambda: fichier.read(1024 * 1024), b""):
            h.update(bloc)
    return h.hexdigest()


def _verifier_observation_et_preuve(observation: ObservationRelation, preuves: list[dict]) -> None:
    if not observation.identifiant.strip() or not observation.preuve_id.strip():
        raise ErreurRetourE6P20("observation sans identifiant ou preuve")
    extrait_hash = hashlib.sha256(observation.extrait_preuve.encode("utf-8")).hexdigest()
    if extrait_hash != observation.sha256_extrait:
        raise ErreurRetourE6P20(
            f"empreinte de l'extrait P17 incorrecte : {observation.identifiant}"
        )
    matches = [
        p for p in preuves
        if p.get("description") == observation.extrait_preuve
        and p.get("source") == observation.localisateur
        and p.get("empreinte") == observation.sha256_extrait
    ]
    if len(matches) != 1:
        raise ErreurRetourE6P20(
            f"preuve E6 absente, dupliquée ou différente : {observation.identifiant}"
        )


def _verifier_ancrage_et_proposition(e6, proposition_id: str, ancrage_p19) -> str:
    if getattr(ancrage_p19, "statut_ancrage", None) != "OK":
        raise ErreurRetourE6P20("résultat P19 non ancré")
    orchestration = getattr(ancrage_p19, "orchestration_p18", None)
    if orchestration is None or orchestration.proposition_e6_id != proposition_id:
        raise ErreurRetourE6P20("la proposition E6 ne correspond pas au résultat P19")
    fingerprint = getattr(ancrage_p19, "empreinte_ancrage", None)
    if not isinstance(fingerprint, str) or len(fingerprint) != 64:
        raise ErreurRetourE6P20("empreinte P19 absente ou invalide")

    proposition = e6.consulter(proposition_id)
    if proposition.get("statut") != "proposee":
        raise ErreurRetourE6P20("la proposition P18 ne porte plus le statut proposee")
    marqueur = "D5-P19-ANCRAGE=" + fingerprint
    if marqueur not in (proposition.get("contexte") or ""):
        raise ErreurRetourE6P20("la proposition P18 ne conserve pas l'ancrage P19")
    return fingerprint


def _verifier_fichiers(decision: dict) -> tuple[str, ...]:
    hashes = decision.get("empreintes_fichiers") or {}
    if not isinstance(hashes, dict) or not hashes:
        raise ErreurRetourE6P20("décision E6 appliquée sans empreinte de fichier")
    chemins = []
    for chemin, attendu in hashes.items():
        if not isinstance(chemin, str) or not chemin or not isinstance(attendu, str):
            raise ErreurRetourE6P20("entrée d'empreinte de fichier invalide")
        if not os.path.isfile(chemin):
            raise ErreurRetourE6P20(f"fichier de preuve E6 introuvable : {chemin}")
        reel = _sha256_fichier(chemin)
        if reel != attendu:
            raise ErreurRetourE6P20(f"fichier de preuve E6 altéré : {chemin}")
        chemins.append(chemin)
    return tuple(sorted(chemins))


def _jugement_deja_enregistre(e1, jugement_id: str):
    for entree in e1.chercher(type_entree="decision"):
        contenu = entree.get("contenu", {})
        if not isinstance(contenu, dict) or contenu.get("schema") != SCHEMA_P17:
            continue
        data = contenu.get("jugement")
        if isinstance(data, dict) and data.get("identifiant") == jugement_id:
            return data
    return None


def importer_arbitrage_humain_e6_vers_p17(
    e1,
    e6,
    e7,
    decision_e6_id: str,
    proposition_e6_id: str,
    ancrage_p19,
    relation_gauche: ObservationRelation,
    relation_droite: ObservationRelation,
) -> ResultatRetourP20:
    """Convertit une décision E6 appliquée en jugement supervisé P17.

    Préconditions :
    - une décision E6 de type correctif, statut appliquee, auteur humain déclaré;
    - option EQUIVALENT ou DISTINCT (ABSTENTION n'apprend rien);
    - lien E6 explicite vers la proposition P18 encore proposée;
    - même fingerprint d'ancrage P19 dans la proposition et la décision;
    - deux preuves E6 correspondant exactement aux extraits P17;
    - fichiers référencés par E6 présents et empreintes SHA-256 correctes.

    L'auteur E6 est une déclaration administrative; P20 ne l'authentifie pas
    cryptographiquement. Les extraits prouvent l'intégrité des octets contrôlés,
    pas la vérité de l'assertion. Toute sortie reste un label supervisé humain.
    """
    if getattr(e7, "memoire", None) is not e1:
        raise ErreurRetourE6P20("E7 et E1 ne partagent pas la même mémoire")
    fingerprint = _verifier_ancrage_et_proposition(
        e6, proposition_e6_id, ancrage_p19
    )
    decision = e6.consulter(decision_e6_id)
    if decision.get("statut") != "appliquee":
        raise ErreurRetourE6P20("la décision E6 doit être explicitement appliquee")
    if decision.get("type") != "correctif":
        raise ErreurRetourE6P20("type E6 attendu : correctif")
    auteur = decision.get("auteur")
    if not isinstance(auteur, str) or not auteur.strip():
        raise ErreurRetourE6P20("auteur humain E6 absent")
    if auteur.strip().casefold().startswith(("mec-llm", "agent", "systeme")):
        raise ErreurRetourE6P20("source déclarée comme moteur, pas comme décideur humain")
    if proposition_e6_id not in (decision.get("liens") or []):
        raise ErreurRetourE6P20("la décision E6 n'est pas liée à la proposition P18")

    marqueur = "D5-P19-ANCRAGE=" + fingerprint
    if marqueur not in (decision.get("contexte") or ""):
        raise ErreurRetourE6P20("la décision E6 ne reprend pas le même ancrage P19")

    contexte_decision = decision.get("contexte") or ""
    for observation in (relation_gauche, relation_droite):
        marqueur_hash = (
            "D5-P20-PROOF-HASH=" + observation.identifiant + ":"
            + observation.sha256_extrait
        )
        if marqueur_hash not in contexte_decision:
            raise ErreurRetourE6P20(
                f"hash de preuve d'observation absent du contexte E6 : {observation.identifiant}"
            )

    option = decision.get("option_retenue")
    if option not in ("EQUIVALENT", "DISTINCT", "ABSTENTION"):
        raise ErreurRetourE6P20("option E6 invalide ou non explicitement choisie")

    preuves = decision.get("preuves") or []
    _verifier_observation_et_preuve(relation_gauche, preuves)
    _verifier_observation_et_preuve(relation_droite, preuves)
    fichiers = _verifier_fichiers(decision)

    if option == "ABSTENTION":
        return ResultatRetourP20(
            "ABSTENTION_NON_APPRENDUE", decision_e6_id, proposition_e6_id,
            None, None, fingerprint,
            (
                "arbitrage_humain_abstention_conserve_dans_E6",
                "aucune_etiquette_P17_creee",
                "preuves_et_fichiers_controles",
            ),
        )

    jugement_id = "J-E6-" + decision_e6_id
    existant = _jugement_deja_enregistre(e1, jugement_id)
    if existant is not None:
        if existant.get("decision") != option:
            raise ErreurRetourE6P20(
                "identifiant E6 déjà importé avec une décision P17 différente"
            )
        entree_e1 = next(
            entree["id"] for entree in e1.chercher(type_entree="decision")
            if (entree.get("contenu") or {}).get("schema") == SCHEMA_P17
            and ((entree.get("contenu") or {}).get("jugement") or {}).get("identifiant")
            == jugement_id
        )
        return ResultatRetourP20(
            "DEJA_INGEREE", decision_e6_id, proposition_e6_id,
            jugement_id, entree_e1, fingerprint,
            ("import_P17_idempotent",),
        )

    reference = (
        f"E6:{decision_e6_id};E1:{decision.get('id_entree')};"
        f"P18:{proposition_e6_id};P19:{fingerprint};"
        f"FICHIERS:{'|'.join(fichiers)}"
    )
    justification = (
        f"Arbitrage humain E6 appliqué : {option}. "
        f"{decision.get('justification') or ''} "
        f"Référence de la proposition P18 : {proposition_e6_id}. "
        "Importé comme supervision humaine explicite, sans validation universelle."
    )
    jugement = JugementContrastif(
        identifiant=jugement_id,
        gauche=relation_gauche,
        droite=relation_droite,
        decision=option,
        decideur=auteur,
        justification=justification.strip(),
        reference_jugement=reference,
    )
    enregistrement = enregistrer_jugement_humain(e1, e7, jugement)
    return ResultatRetourP20(
        "INGEREE", decision_e6_id, proposition_e6_id,
        jugement_id, enregistrement.entree_e1, fingerprint,
        (
            "decision_E6_appliquee_par_un_auteur_humain_declare",
            "deux_preuves_documentaires_exactement_liees",
            "empreintes_de_fichiers_recalculees",
            "supervision_P17_enregistree_dans_E1",
            "aucune_decision_du_moteur_n_est_promue_automatiquement",
        ),
    )
