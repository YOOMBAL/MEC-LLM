# -*- coding: utf-8 -*-
"""D5-P03 — contrat minimal de transfert explicite entre deux domaines.

Ce module sépare l'exemple source, le cas cible et la correspondance des rôles.
Il reste symbolique : il ne comprend pas le langage naturel et ne prouve pas
la vérité des correspondances fournies par un opérateur ou un autre système.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import sys
from typing import Mapping, Sequence

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "d5_p02"))

from abstraction_d5_p02 import (
    Atome, Fait, Regle, Resultat, _resoudre_premisses, _types_variables,
    empreinte,
)


@dataclass(frozen=True)
class CorrespondanceRole:
    entite_source: str
    entite_cible: str
    type_source: str
    type_cible: str
    justification: str
    source_justification: str


@dataclass(frozen=True)
class CasCible:
    domaine: str
    types_entites: Mapping[str, str]
    faits: tuple[Fait, ...] = ()
    conditions: tuple[str, ...] = ()
    exceptions: tuple[str, ...] = ()


def proposer_transfert_interdomaines(
    regle: Regle,
    domaine_source: str,
    faits_source: Sequence[Fait],
    cas_cible: CasCible,
    correspondances: Sequence[CorrespondanceRole],
) -> Resultat:
    """Applique une règle source à un cas cible via un alignement explicite.

    Un résultat positif est toujours CANDIDAT_A_VERIFIER. Les correspondances
    sont des déclarations d'entrée et ne sont pas validées sémantiquement.
    """
    empreinte_regle = empreinte(regle)
    refus: list[str] = []

    if not domaine_source or domaine_source == cas_cible.domaine:
        refus.append("domaines_source_cible_invalides_ou_identiques")
    if cas_cible.domaine not in regle.domaines_valides:
        refus.append("domaine_cible_hors_validite")
    if any(f.domaine != domaine_source for f in faits_source):
        refus.append("fait_hors_domaine_source")
    if any(f.domaine != cas_cible.domaine for f in cas_cible.faits):
        refus.append("fait_hors_domaine_cible")

    conditions_manquantes = sorted(
        set(regle.preconditions) - set(cas_cible.conditions)
    )
    if conditions_manquantes:
        refus.append(
            "preconditions_cible_manquantes:" + ",".join(conditions_manquantes)
        )
    exceptions_actives = sorted(
        set(regle.exceptions) & set(cas_cible.exceptions)
    )
    if exceptions_actives:
        refus.append("exception_cible_active:" + ",".join(exceptions_actives))

    if refus:
        return Resultat(
            "REFUS", regle=regle.identifiant, raisons=refus,
            empreinte_regle=empreinte_regle,
        )

    solution = _resoudre_premisses(
        regle.premisses, faits_source, _types_variables(regle), domaine_source
    )
    if solution is None:
        return Resultat(
            "REFUS", regle=regle.identifiant,
            raisons=["premisses_non_etablies_dans_exemple_source"],
            empreinte_regle=empreinte_regle,
        )
    liaison_source, indices = solution
    faits_utilises = [faits_source[i] for i in indices]

    par_source: dict[str, CorrespondanceRole] = {}
    doublons: set[str] = set()
    for correspondance in correspondances:
        if correspondance.entite_source in par_source:
            doublons.add(correspondance.entite_source)
        par_source[correspondance.entite_source] = correspondance
    if doublons:
        return Resultat(
            "REFUS", regle=regle.identifiant,
            raisons=["correspondance_source_dupliquee:" + ",".join(sorted(doublons))],
            sources=sorted({f.source for f in faits_utilises if f.source}),
            empreinte_regle=empreinte_regle,
        )

    types_variables = _types_variables(regle)
    liaison_cible: dict[str, str] = {}
    erreurs_mapping: list[str] = []
    for variable, entite_source in liaison_source.items():
        mapping = par_source.get(entite_source)
        if mapping is None:
            erreurs_mapping.append("correspondance_absente:" + variable)
            continue
        type_attendu = types_variables[variable]
        if mapping.type_source != type_attendu:
            erreurs_mapping.append("type_source_incompatible:" + variable)
        if mapping.type_cible != type_attendu:
            erreurs_mapping.append("type_cible_incompatible:" + variable)
        type_reel_cible = cas_cible.types_entites.get(mapping.entite_cible)
        if type_reel_cible != type_attendu:
            erreurs_mapping.append("entite_cible_absente_ou_type_incompatible:" + variable)
        if not mapping.justification.strip() or not mapping.source_justification.strip():
            erreurs_mapping.append("justification_mapping_absente:" + variable)
        liaison_cible[variable] = mapping.entite_cible

    if erreurs_mapping:
        return Resultat(
            "REFUS", regle=regle.identifiant,
            correspondance=liaison_cible,
            raisons=sorted(set(erreurs_mapping)),
            sources=sorted({f.source for f in faits_utilises if f.source}),
            empreinte_regle=empreinte_regle,
        )

    # Un contre-exemple cible correspondant bloque même si sa métadonnée
    # (statut/source) est incomplète : ne pas neutraliser un signal négatif.
    for motif in regle.contre_exemples:
        arguments_cibles = tuple(liaison_cible.get(x) for x in motif.arguments)
        for fait_cible in cas_cible.faits:
            if (
                fait_cible.atome.predicat == motif.predicat
                and len(fait_cible.atome.arguments) == len(arguments_cibles)
                and all(
                    attendu is None or attendu == obtenu
                    for attendu, obtenu in zip(arguments_cibles, fait_cible.atome.arguments)
                )
            ):
                return Resultat(
                    "REFUS", regle=regle.identifiant,
                    correspondance=liaison_cible,
                    raisons=["contre_exemple_present_dans_cas_cible:" + motif.predicat],
                    sources=sorted({
                        f.source for f in faits_utilises + [fait_cible] if f.source
                    }),
                    empreinte_regle=empreinte_regle,
                )

    raisons = [
        "transfert_interdomaines_symbolique",
        "correspondances_de_roles_fournies_non_verifiees_semantiquement",
        "validation_exterieure_requise",
    ]
    if any(f.statut != "validee" for f in faits_utilises):
        raisons.append("au_moins_une_premisse_source_non_validee")

    return Resultat(
        "CANDIDAT_A_VERIFIER",
        regle=regle.identifiant,
        correspondance=liaison_cible,
        conclusion_candidate={
            "predicat": regle.conclusion.predicat,
            "arguments": [liaison_cible[x] for x in regle.conclusion.arguments],
            "domaine": cas_cible.domaine,
        },
        raisons=raisons,
        sources=sorted({
            f.source for f in faits_utilises if f.source
        } | {
            c.source_justification for c in correspondances
            if c.entite_source in set(liaison_source.values())
        }),
        empreinte_regle=empreinte_regle,
    )
