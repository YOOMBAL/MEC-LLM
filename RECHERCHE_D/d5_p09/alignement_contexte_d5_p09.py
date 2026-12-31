# -*- coding: utf-8 -*-
"""D5-P09 — alignement par contexte relationnel typé.

Contrairement à P08, P09 compare aussi les types des autres participants à
chaque relation. Les noms de prédicats restent ignorés. Un seul fait ne suffit
pas : l'alignement exige un contexte relationnel multi-faits.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from pathlib import Path
import sys
from typing import Sequence

_ROOT = Path(__file__).resolve().parents[1]
for _dossier in ("d5_p02", "d5_p03", "d5_p06", "d5_p07", "d5_p08"):
    sys.path.insert(0, str(_ROOT / _dossier))

from abstraction_d5_p02 import Fait, Regle, _types_variables
from transfert_interdomaines_d5_p03 import CasCible, CorrespondanceRole
from ontologie_types_d5_p06 import OntologieTypes
from transfert_ontologie_d5_p07 import proposer_transfert_avec_ontologie
from alignement_structurel_d5_p08 import _lier_premisses


@dataclass(frozen=True)
class ResultatP09:
    statut: str
    correspondances: tuple[CorrespondanceRole, ...] = ()
    transfert: object | None = None
    scores: tuple[tuple[str, str, float], ...] = ()
    raisons: tuple[str, ...] = ()


def _profil_contextuel(entite: str, faits: Sequence[Fait], domaine: str):
    profil = Counter()
    for fait in faits:
        if (fait.domaine != domaine or not fait.source.strip()
                or fait.statut not in {"hypothese", "validee"}
                or entite not in fait.atome.arguments):
            continue
        args = fait.atome.arguments
        for position, participant in enumerate(args):
            if participant != entite:
                continue
            voisins = tuple(
                fait.types_arguments.get(x, "?")
                for i, x in enumerate(args) if i != position
            )
            profil[(len(args), position, voisins)] += 1
    return profil


def _similarite(a: Counter, b: Counter) -> float:
    union = set(a) | set(b)
    denominateur = sum(max(a[k], b[k]) for k in union)
    if not denominateur:
        return 0.0
    numerateur = sum(min(a[k], b[k]) for k in union)
    return numerateur / denominateur


def proposer_transfert_contexte(
    regle: Regle,
    domaine_source: str,
    faits_source: Sequence[Fait],
    cas_cible: CasCible,
    ontologie: OntologieTypes,
    seuil_minimal: float = 0.5,
) -> ResultatP09:
    """Produit des mappings depuis des voisinages typés, sans preuve sémantique."""
    if not 0.0 < seuil_minimal <= 1.0:
        return ResultatP09("REFUS", raisons=("seuil_minimal_hors_intervalle",))
    statut, solution = _lier_premisses(regle, faits_source, domaine_source, ontologie)
    if statut != "OK":
        return ResultatP09(statut, raisons=("liaison_source:" + statut,))
    liaison, _ = solution
    types_roles = _types_variables(regle)

    admissibles_source = tuple(
        f for f in faits_source if f.domaine == domaine_source and f.source.strip()
        and f.statut in {"hypothese", "validee"}
    )
    admissibles_cible = tuple(
        f for f in cas_cible.faits if f.domaine == cas_cible.domaine and f.source.strip()
        and f.statut in {"hypothese", "validee"}
    )
    cibles = sorted({x for f in admissibles_cible for x in f.atome.arguments})

    # Refuser les métadonnées de types contradictoires avant toute comparaison.
    for entite in set(liaison.values()):
        types = {f.types_arguments.get(entite) for f in admissibles_source
                 if entite in f.atome.arguments and f.types_arguments.get(entite)}
        if len(types) != 1:
            return ResultatP09("INDETERMINE" if not types else "REFUS",
                               raisons=("type_source_absent_ou_contradictoire:" + entite,))
    for entite in cibles:
        types = {f.types_arguments.get(entite) for f in admissibles_cible
                 if entite in f.atome.arguments and f.types_arguments.get(entite)}
        declare = cas_cible.types_entites.get(entite)
        if len(types) != 1 or not declare:
            return ResultatP09("INDETERMINE" if not types or not declare else "REFUS",
                               raisons=("type_cible_absent_ou_contradictoire:" + entite,))
        if declare not in types:
            return ResultatP09("REFUS", raisons=("type_cible_declare_incoherent:" + entite,))

    propositions = []
    scores = []
    for variable, entite_source in liaison.items():
        profil_source = _profil_contextuel(entite_source, admissibles_source, domaine_source)
        if sum(profil_source.values()) < 2:
            return ResultatP09(
                "INDETERMINE", scores=tuple(sorted(scores)),
                raisons=("contexte_source_insuffisant:" + entite_source,),
            )
        type_source = next(iter({
            f.types_arguments[entite_source] for f in admissibles_source
            if entite_source in f.atome.arguments
            and f.types_arguments.get(entite_source)
        }))
        candidats = []
        for entite_cible in cibles:
            type_cible = cas_cible.types_entites[entite_cible]
            compat_source = ontologie.verifier_instance(type_source, types_roles[variable])
            compat_cible = ontologie.verifier_instance(type_cible, types_roles[variable])
            if "INDETERMINE" in (compat_source, compat_cible):
                continue
            if compat_source != "COMPATIBLE" or compat_cible != "COMPATIBLE":
                continue
            profil_cible = _profil_contextuel(entite_cible, admissibles_cible, cas_cible.domaine)
            if sum(profil_cible.values()) < 2:
                continue
            score = _similarite(profil_source, profil_cible)
            scores.append((entite_source, entite_cible, score))
            if score >= seuil_minimal:
                candidats.append((score, entite_cible, type_cible))
        if not candidats:
            return ResultatP09(
                "INDETERMINE", scores=tuple(sorted(scores)),
                raisons=("aucun_voisinage_type_compatible:" + variable,),
            )
        meilleur = max(x[0] for x in candidats)
        meilleurs = [x for x in candidats if x[0] == meilleur]
        if len(meilleurs) != 1:
            return ResultatP09(
                "AMBIGUE", scores=tuple(sorted(scores)),
                raisons=("plusieurs_voisinages_au_meilleur_score:" + variable,),
            )
        score, cible, type_cible = meilleurs[0]
        sources_justif = sorted({
            f.source for f in admissibles_cible if cible in f.atome.arguments and f.source
        })
        propositions.append(CorrespondanceRole(
            entite_source, cible, type_source, type_cible,
            "Alignement automatique par voisinages typés; Jaccard="
            + format(score, ".6f") + "; sens non démontré",
            ";".join(sources_justif),
        ))

    cibles_choisies = [c.entite_cible for c in propositions]
    if len(cibles_choisies) != len(set(cibles_choisies)):
        return ResultatP09("AMBIGUE", tuple(propositions), scores=tuple(sorted(scores)),
                           raisons=("collision_de_roles",))

    transfert = proposer_transfert_avec_ontologie(
        regle, domaine_source, faits_source, cas_cible, tuple(propositions), ontologie
    )
    return ResultatP09(
        transfert.statut, tuple(propositions), transfert, tuple(sorted(scores)),
        ("alignement_par_voisinage_relationnel_type",
         "predicats_non_compares",
         "similarite_non_probabiliste",
         "plusieurs_faits_exiges_par_entite",
         "equivalence_semantique_non_demon treee".replace(" ", "")),
    )
