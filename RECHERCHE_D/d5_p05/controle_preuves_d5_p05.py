# -*- coding: utf-8 -*-
"""D5-P05 — contrôle de traçabilité et d'intégrité des extraits de preuve.

Ce module vérifie des identifiants, des localisateurs, des domaines et les
empreintes SHA-256 des extraits fournis. Il ne démontre PAS que l'extrait
soutient sémantiquement le fait ou la règle auquel il est associé.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
import hashlib
from pathlib import Path
import re
import sys
from typing import Sequence

_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_ROOT / "d5_p02"))
sys.path.insert(0, str(_ROOT / "d5_p03"))
sys.path.insert(0, str(_ROOT / "d5_p04"))

from abstraction_d5_p02 import Fait, Regle, Resultat, _resoudre_premisses, _types_variables, empreinte
from transfert_interdomaines_d5_p03 import CasCible, CorrespondanceRole, proposer_transfert_interdomaines


@dataclass(frozen=True)
class PiecePreuve:
    identifiant: str
    nature: str
    domaine: str
    extrait: str
    sha256_declare: str
    localisateur: str


def sha256_extrait(extrait: str) -> str:
    return hashlib.sha256(extrait.encode("utf-8")).hexdigest()


def _refus(regle: Regle, raisons: list[str]) -> Resultat:
    return Resultat(
        "REFUS", regle=regle.identifiant, raisons=raisons,
        empreinte_regle=empreinte(regle),
    )


def proposer_transfert_avec_preuves(
    regle: Regle,
    domaine_source: str,
    faits_source: Sequence[Fait],
    cas_cible: CasCible,
    correspondances: Sequence[CorrespondanceRole],
    pieces_preuves: Sequence[PiecePreuve],
) -> Resultat:
    """Contrôle les pièces utilisées avant de demander le transfert P03.

    Les preuves manquantes produisent INDETERMINE ; les empreintes incorrectes
    ou les identifiants dupliqués produisent REFUS. Une sortie positive reste
    un candidat hypothétique et ne constitue pas une validation sémantique.
    """
    if not domaine_source or domaine_source == cas_cible.domaine:
        return _refus(regle, ["domaines_source_cible_invalides_ou_identiques"])

    types_variables = _types_variables(regle)
    # Une prémisse structurellement compatible mais privée de source ne doit
    # pas être confondue avec une prémisse fausse : le statut est INDETERMINE.
    for fait in faits_source:
        if fait.domaine != domaine_source or fait.source.strip():
            continue
        for atome in regle.premisses:
            if (atome.predicat == fait.atome.predicat
                    and len(atome.arguments) == len(fait.atome.arguments)
                    and all(fait.types_arguments.get(entite) == types_variables[var]
                            for var, entite in zip(atome.arguments, fait.atome.arguments))):
                return Resultat(
                    "INDETERMINE", regle=regle.identifiant,
                    raisons=["source_fait_utilise_absente"],
                    empreinte_regle=empreinte(regle),
                )

    solution = _resoudre_premisses(
        regle.premisses, faits_source, types_variables, domaine_source
    )
    if solution is None:
        return _refus(regle, ["premisses_non_etablies_dans_exemple_source"])
    liaison_source, indices = solution
    faits_utilises = [faits_source[i] for i in indices]

    par_id: dict[str, PiecePreuve] = {}
    doublons: set[str] = set()
    for piece in pieces_preuves:
        if piece.identifiant in par_id:
            doublons.add(piece.identifiant)
        par_id[piece.identifiant] = piece
    if doublons:
        return _refus(regle, ["piece_preuve_dupliquee:" + ",".join(sorted(doublons))])

    requis: dict[str, tuple[str, str]] = {}
    collisions_sources: set[str] = set()

    def ajouter_requis(identifiant: str, nature: str, domaine: str) -> None:
        attendu = (nature, domaine)
        if identifiant in requis and requis[identifiant] != attendu:
            collisions_sources.add(identifiant)
        else:
            requis[identifiant] = attendu

    for identifiant in regle.provenance:
        ajouter_requis(identifiant, "regle", domaine_source)
    for fait in faits_utilises:
        if fait.source:
            ajouter_requis(fait.source, "fait", fait.domaine)
        else:
            return Resultat(
                "INDETERMINE", regle=regle.identifiant,
                raisons=["source_fait_utilise_absente"],
                empreinte_regle=empreinte(regle),
            )
    entites_source_utilisees = set(liaison_source.values())
    for mapping in correspondances:
        if mapping.entite_source in entites_source_utilisees:
            if not mapping.source_justification.strip():
                return Resultat(
                    "INDETERMINE", regle=regle.identifiant,
                    raisons=["source_justification_correspondance_absente:"
                             + mapping.entite_source],
                    empreinte_regle=empreinte(regle),
                )
            ajouter_requis(mapping.source_justification, "correspondance",
                           cas_cible.domaine)

    if collisions_sources:
        return _refus(regle, ["identifiant_source_reutilise_avec_natures_ou_domaines_differents:"
                              + ",".join(sorted(collisions_sources))])

    manquantes = sorted(set(requis) - set(par_id))
    if manquantes:
        return Resultat(
            "INDETERMINE", regle=regle.identifiant,
            raisons=["pieces_preuves_manquantes:" + ",".join(manquantes)],
            sources=sorted(requis),
            empreinte_regle=empreinte(regle),
        )

    erreurs: list[str] = []
    for identifiant, (nature_attendue, domaine_attendu) in requis.items():
        piece = par_id[identifiant]
        if piece.nature != nature_attendue:
            erreurs.append("nature_piece_incompatible:" + identifiant)
        if piece.domaine != domaine_attendu:
            erreurs.append("domaine_piece_incompatible:" + identifiant)
        if not piece.extrait.strip():
            erreurs.append("extrait_vide:" + identifiant)
        if not piece.localisateur.strip():
            erreurs.append("localisateur_absent:" + identifiant)
        if not re.fullmatch(r"[0-9a-f]{64}", piece.sha256_declare):
            erreurs.append("format_sha256_invalide:" + identifiant)
        elif sha256_extrait(piece.extrait) != piece.sha256_declare:
            erreurs.append("empreinte_sha256_incorrecte:" + identifiant)

    if erreurs:
        return _refus(regle, sorted(set(erreurs)))

    resultat = proposer_transfert_interdomaines(
        regle=regle,
        domaine_source=domaine_source,
        faits_source=faits_source,
        cas_cible=cas_cible,
        correspondances=correspondances,
    )
    if resultat.statut == "CANDIDAT_A_VERIFIER":
        resultat.raisons.extend([
            "integrite_sha256_des_extraits_verifiee",
            "tracabilite_documentaire_des_sources_requise_verifiee",
            "pertinence_semantique_des_extraits_non_verifiee",
            "validation_exterieure_independante_requise",
        ])
        resultat.sources = sorted(set(resultat.sources) | set(requis))
    return resultat
