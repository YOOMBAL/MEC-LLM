# -*- coding: utf-8 -*-
"""D5-P04 — résolution prudente des correspondances de rôles.

P04 ne prétend pas comprendre les rôles. Il rend explicites l'ambiguïté,
l'absence d'information et les collisions d'alignement avant tout transfert.
"""
from __future__ import annotations

from collections import defaultdict
from pathlib import Path
import sys
from typing import Sequence

_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_ROOT / "d5_p02"))
sys.path.insert(0, str(_ROOT / "d5_p03"))

from abstraction_d5_p02 import (
    Fait, Regle, Resultat, _resoudre_premisses, _types_variables, empreinte,
)
from transfert_interdomaines_d5_p03 import (
    CasCible, CorrespondanceRole, proposer_transfert_interdomaines,
)


def proposer_transfert_avec_resolution(
    regle: Regle,
    domaine_source: str,
    faits_source: Sequence[Fait],
    cas_cible: CasCible,
    candidats_correspondances: Sequence[CorrespondanceRole],
) -> Resultat:
    """Résout les mappings seulement s'ils sont uniques et non contradictoires.

    Statuts préalables possibles : INDETERMINE, AMBIGUE, REFUS.
    Si chaque rôle requis possède exactement une correspondance admissible,
    délègue à P03 : le résultat reste alors un candidat hypothétique.
    """
    empreinte_regle = empreinte(regle)
    if not domaine_source or domaine_source == cas_cible.domaine:
        return Resultat(
            "REFUS", regle=regle.identifiant,
            raisons=["domaines_source_cible_invalides_ou_identiques"],
            empreinte_regle=empreinte_regle,
        )
    if any(f.domaine != domaine_source for f in faits_source):
        return Resultat(
            "REFUS", regle=regle.identifiant,
            raisons=["fait_hors_domaine_source"],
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
    entites_requises = set(liaison_source.values())

    groupes = defaultdict(list)
    for candidat in candidats_correspondances:
        if candidat.entite_source in entites_requises:
            groupes[candidat.entite_source].append(candidat)

    absentes = sorted(entite for entite in entites_requises if not groupes[entite])
    if absentes:
        return Resultat(
            "INDETERMINE", regle=regle.identifiant,
            raisons=["correspondance_non_documentee:" + ",".join(absentes)],
            sources=sorted({f.source for f in (faits_source[i] for i in indices) if f.source}),
            empreinte_regle=empreinte_regle,
        )

    ambigues = []
    uniques = {}
    for entite_source in sorted(entites_requises):
        options = groupes[entite_source]
        cibles = {option.entite_cible for option in options}
        if len(options) != len(cibles):
            return Resultat(
                "REFUS", regle=regle.identifiant,
                raisons=["propositions_correspondance_dupliquees:" + entite_source],
                empreinte_regle=empreinte_regle,
            )
        if len(cibles) > 1:
            ambigues.append(entite_source)
        else:
            uniques[entite_source] = options[0]

    if ambigues:
        return Resultat(
            "AMBIGUE", regle=regle.identifiant,
            correspondance={k: v.entite_cible for k, v in uniques.items()},
            raisons=["plusieurs_cibles_possibles:" + ",".join(ambigues)],
            sources=sorted({v.source_justification for v in candidats_correspondances
                            if v.entite_source in entites_requises and v.source_justification}),
            empreinte_regle=empreinte_regle,
        )

    # Deux rôles source distincts ne peuvent être fusionnés silencieusement
    # vers une même entité cible dans ce contrat de transfert.
    cible_vers_sources = defaultdict(list)
    for source, mapping in uniques.items():
        cible_vers_sources[mapping.entite_cible].append(source)
    collisions = sorted(
        cible for cible, sources in cible_vers_sources.items() if len(sources) > 1
    )
    if collisions:
        return Resultat(
            "AMBIGUE", regle=regle.identifiant,
            correspondance={k: v.entite_cible for k, v in uniques.items()},
            raisons=["collision_roles_vers_meme_cible:" + ",".join(collisions)],
            empreinte_regle=empreinte_regle,
        )

    # Le moteur P03 reste responsable des types, preuves déclarées,
    # préconditions, exceptions et contre-exemples.
    return proposer_transfert_interdomaines(
        regle=regle,
        domaine_source=domaine_source,
        faits_source=faits_source,
        cas_cible=cas_cible,
        correspondances=tuple(uniques.values()),
    )
