# -*- coding: utf-8 -*-
"""D5-P14 — intégrité documentaire des ancrages de sens P13.

P14 vérifie que chaque ancrage de sens est relié à une pièce de preuve unique,
dans le bon domaine, avec extrait/localisateur identiques et SHA-256 exact.
Il réutilise le contrat PiecePreuve de P05 sans prétendre authentifier la source.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import sys
from typing import Sequence

_ROOT = Path(__file__).resolve().parents[1]
for _dossier in ("d5_p02", "d5_p03", "d5_p05", "d5_p06", "d5_p07",
                 "d5_p09", "d5_p10", "d5_p11", "d5_p13"):
    sys.path.insert(0, str(_ROOT / _dossier))

from abstraction_d5_p02 import Fait, Regle
from transfert_interdomaines_d5_p03 import CasCible
from controle_preuves_d5_p05 import PiecePreuve, sha256_extrait
from ontologie_types_d5_p06 import OntologieTypes
from proposition_relations_fr_d5_p11 import DescriptionRelation
from ancrage_sens_relationnel_d5_p13 import (
    AncrageSensRelation, ResultatP13, proposer_transfert_par_sens_relationnel,
)


@dataclass(frozen=True)
class ResultatP14:
    statut: str
    verification_p13: ResultatP13 | None = None
    raisons: tuple[str, ...] = ()


def verifier_pieces_ancrages_sens(
    ancrages_source: Sequence[AncrageSensRelation],
    ancrages_cible: Sequence[AncrageSensRelation],
    pieces: Sequence[PiecePreuve],
) -> tuple[str, tuple[str, ...]]:
    requis = tuple(ancrages_source) + tuple(ancrages_cible)
    par_id = {}
    for piece in pieces:
        if piece.identifiant in par_id:
            return "REFUS", ("piece_preuve_dupliquee:" + piece.identifiant,)
        par_id[piece.identifiant] = piece

    if not requis:
        return "INDETERMINE", ("aucun_ancrage_de_sens_a_verifier",)

    erreurs = []
    manquantes = []
    for ancrage in requis:
        if not ancrage.identifiant_preuve.strip():
            manquantes.append(ancrage.predicat + ":identifiant_preuve_absent")
            continue
        piece = par_id.get(ancrage.identifiant_preuve)
        if piece is None:
            manquantes.append(ancrage.identifiant_preuve)
            continue
        if piece.nature != "correspondance":
            erreurs.append("nature_piece_incompatible:" + piece.identifiant)
        if piece.domaine != ancrage.domaine:
            erreurs.append("domaine_piece_incompatible:" + piece.identifiant)
        if piece.extrait != ancrage.extrait_source:
            erreurs.append("extrait_piece_different_de_l_ancrage:" + piece.identifiant)
        if piece.localisateur != ancrage.localisateur_source:
            erreurs.append("localisateur_piece_different_de_l_ancrage:" + piece.identifiant)
        if not piece.extrait.strip() or not piece.localisateur.strip():
            erreurs.append("piece_incomplete:" + piece.identifiant)
        if sha256_extrait(piece.extrait) != piece.sha256_declare:
            erreurs.append("empreinte_sha256_incorrecte:" + piece.identifiant)

    if erreurs:
        return "REFUS", tuple(sorted(set(erreurs)))
    if manquantes:
        return "INDETERMINE", ("pieces_preuves_manquantes:" + ",".join(sorted(manquantes)),)
    return "OK", ("integrite_sha256_et_liaison_des_ancrages_verifiees",)


def proposer_transfert_avec_preuves_de_sens(
    regle: Regle,
    domaine_source: str,
    faits_source: Sequence[Fait],
    cas_cible: CasCible,
    ontologie: OntologieTypes,
    descriptions_source: Sequence[DescriptionRelation],
    descriptions_cible: Sequence[DescriptionRelation],
    ancrages_source: Sequence[AncrageSensRelation],
    ancrages_cible: Sequence[AncrageSensRelation],
    pieces_preuves: Sequence[PiecePreuve],
    seuil_contextuel: float = 0.5,
) -> ResultatP14:
    statut, raisons = verifier_pieces_ancrages_sens(
        ancrages_source, ancrages_cible, pieces_preuves
    )
    if statut != "OK":
        return ResultatP14(statut, raisons=raisons)
    resultat = proposer_transfert_par_sens_relationnel(
        regle, domaine_source, faits_source, cas_cible, ontologie,
        descriptions_source, descriptions_cible, ancrages_source, ancrages_cible,
        seuil_contextuel,
    )
    if resultat.statut != "CANDIDAT_A_VERIFIER":
        return ResultatP14(resultat.statut, resultat, resultat.raisons)
    return ResultatP14(
        "CANDIDAT_A_VERIFIER", resultat,
        raisons + (
            "preuves_des_ancrages_de_sens_controlees_par_sha256",
            "authenticite_des_documents_originaux_non_verifiee",
            "pertinence_semantique_des_extraits_non_verifiee",
            "validation_exterieure_requise",
        ),
    )
