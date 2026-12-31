# -*- coding: utf-8 -*-
"""D5-P08 — propositions de correspondance par structure relationnelle.

P08 compare des profils de position et d'arité, sans comparer les noms de
prédicats. Il propose des alignements, ne leur attribue aucune vérité
sémantique, puis délègue les contrôles finaux à P07.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from pathlib import Path
import sys
from typing import Sequence

_ROOT = Path(__file__).resolve().parents[1]
for _dossier in ("d5_p02", "d5_p03", "d5_p06", "d5_p07"):
    sys.path.insert(0, str(_ROOT / _dossier))

from abstraction_d5_p02 import Fait, Regle, _types_variables, empreinte
from transfert_interdomaines_d5_p03 import CasCible, CorrespondanceRole
from ontologie_types_d5_p06 import OntologieTypes
from transfert_ontologie_d5_p07 import proposer_transfert_avec_ontologie


@dataclass(frozen=True)
class ResultatP08:
    statut: str
    correspondances: tuple[CorrespondanceRole, ...] = ()
    transfert: object | None = None
    scores: tuple[tuple[str, str, float], ...] = ()
    raisons: tuple[str, ...] = ()


def _lier_premisses(regle: Regle, faits: Sequence[Fait], domaine: str,
                    ontologie: OntologieTypes):
    types_roles = _types_variables(regle)
    solutions = []
    inconnu = False

    def chercher(position, liaison, indices):
        nonlocal inconnu
        if position == len(regle.premisses):
            solutions.append((dict(liaison), tuple(indices)))
            return
        atome = regle.premisses[position]
        for i, fait in enumerate(faits):
            if i in indices or fait.domaine != domaine:
                continue
            if (fait.atome.predicat != atome.predicat
                    or len(fait.atome.arguments) != len(atome.arguments)
                    or not fait.source.strip()
                    or fait.statut not in {"hypothese", "validee"}):
                continue
            essai = dict(liaison)
            valide = True
            for variable, entite in zip(atome.arguments, fait.atome.arguments):
                concret = fait.types_arguments.get(entite)
                compat = ontologie.verifier_instance(concret or "", types_roles[variable])
                if compat == "INDETERMINE":
                    inconnu = True
                    valide = False
                    break
                if compat != "COMPATIBLE" or not entite:
                    valide = False
                    break
                if variable in essai and essai[variable] != entite:
                    valide = False
                    break
                essai[variable] = entite
            if valide:
                chercher(position + 1, essai, indices + [i])

    chercher(0, {}, [])
    if inconnu:
        return "INDETERMINE", None
    if not solutions:
        return "REFUS", None
    liaisons = {tuple(sorted(s[0].items())) for s in solutions}
    if len(liaisons) > 1:
        return "AMBIGUE", None
    return "OK", solutions[0]


def _profils(entites: set[str], faits: Sequence[Fait], domaine: str):
    profils = {entite: Counter() for entite in entites}
    for fait in faits:
        if (fait.domaine != domaine or not fait.source.strip()
                or fait.statut not in {"hypothese", "validee"}):
            continue
        arite = len(fait.atome.arguments)
        for position, entite in enumerate(fait.atome.arguments):
            if entite in profils:
                profils[entite][(arite, position)] += 1
    return profils


def _similarite(profil_a: Counter, profil_b: Counter) -> float:
    union = sum(max(profil_a[k], profil_b[k]) for k in set(profil_a) | set(profil_b))
    if not union:
        return 0.0
    intersection = sum(min(profil_a[k], profil_b[k]) for k in set(profil_a) | set(profil_b))
    return intersection / union


def proposer_transfert_structurel(
    regle: Regle,
    domaine_source: str,
    faits_source: Sequence[Fait],
    cas_cible: CasCible,
    ontologie: OntologieTypes,
    seuil_minimal: float = 0.5,
) -> ResultatP08:
    """Propose automatiquement des mappings structuraux, puis appelle P07.

    Les noms des prédicats sont volontairement ignorés dans les profils.
    Un score est une similarité de structure, jamais une probabilité de vérité.
    """
    if not 0.0 < seuil_minimal <= 1.0:
        return ResultatP08("REFUS", raisons=("seuil_minimal_hors_intervalle",))
    statut, solution = _lier_premisses(regle, faits_source, domaine_source, ontologie)
    if statut != "OK":
        return ResultatP08(statut, raisons=("liaison_des_premisses_source:" + statut,))
    liaison_source, _ = solution
    types_roles = _types_variables(regle)
    sources = set(liaison_source.values())
    profils_source = _profils(sources, faits_source, domaine_source)
    for entite in sources:
        types_observes = {
            fait.types_arguments.get(entite) for fait in faits_source
            if fait.domaine == domaine_source and entite in fait.atome.arguments
            and fait.types_arguments.get(entite)
        }
        if len(types_observes) > 1:
            return ResultatP08("REFUS", raisons=("types_source_contradictoires:" + entite,))
        if not types_observes:
            return ResultatP08("INDETERMINE", raisons=("type_source_absent:" + entite,))

    faits_cibles_admissibles = tuple(
        f for f in cas_cible.faits
        if f.domaine == cas_cible.domaine and f.source.strip()
        and f.statut in {"hypothese", "validee"}
    )
    cibles_observees = {
        entite for fait in faits_cibles_admissibles for entite in fait.atome.arguments
    }
    profils_cible = _profils(cibles_observees, faits_cibles_admissibles, cas_cible.domaine)
    for entite in cibles_observees:
        types_observes = {
            fait.types_arguments.get(entite) for fait in faits_cibles_admissibles
            if entite in fait.atome.arguments and fait.types_arguments.get(entite)
        }
        type_declare = cas_cible.types_entites.get(entite)
        if len(types_observes) > 1:
            return ResultatP08("REFUS", raisons=("types_cible_contradictoires:" + entite,))
        if not type_declare or not types_observes:
            return ResultatP08("INDETERMINE", raisons=("type_cible_absent:" + entite,))
        if type_declare not in types_observes:
            return ResultatP08("REFUS", raisons=("type_cible_declare_different_des_faits:" + entite,))

    propositions = []
    scores = []
    for variable, entite_source in liaison_source.items():
        type_source = next(iter({
            f.types_arguments.get(entite_source) for f in faits_source
            if f.domaine == domaine_source and entite_source in f.atome.arguments
            and f.types_arguments.get(entite_source)
        }), None)
        if not type_source:
            return ResultatP08("INDETERMINE", raisons=("type_source_absent:" + variable,))
        candidats = []
        for entite_cible in sorted(cibles_observees):
            type_cible = cas_cible.types_entites.get(entite_cible)
            if not type_cible:
                continue
            compat_source = ontologie.verifier_instance(type_source, types_roles[variable])
            compat_cible = ontologie.verifier_instance(type_cible, types_roles[variable])
            if "INDETERMINE" in (compat_source, compat_cible):
                continue
            if compat_source != "COMPATIBLE" or compat_cible != "COMPATIBLE":
                continue
            score = _similarite(profils_source[entite_source], profils_cible[entite_cible])
            scores.append((entite_source, entite_cible, score))
            if score >= seuil_minimal:
                candidats.append((score, entite_cible, type_cible))
        if not candidats:
            return ResultatP08(
                "INDETERMINE", scores=tuple(sorted(scores)),
                raisons=("aucun_candidat_structurel_suffisant:" + variable,),
            )
        meilleur = max(x[0] for x in candidats)
        meilleurs = [x for x in candidats if x[0] == meilleur]
        if len(meilleurs) != 1:
            return ResultatP08(
                "AMBIGUE", scores=tuple(sorted(scores)),
                raisons=("plusieurs_cibles_au_meilleur_score:" + variable,),
            )
        score, entite_cible, type_cible = meilleurs[0]
        source_doc = sorted({
            f.source for f in faits_cibles_admissibles
            if entite_cible in f.atome.arguments and f.source
        })
        propositions.append(CorrespondanceRole(
            entite_source=entite_source,
            entite_cible=entite_cible,
            type_source=type_source,
            type_cible=type_cible,
            justification=(
                "Proposition automatique non sémantique; similarite du profil "
                "arite-position=" + format(score, ".6f")
            ),
            source_justification=";".join(source_doc),
        ))

    cibles = [c.entite_cible for c in propositions]
    if len(cibles) != len(set(cibles)):
        return ResultatP08(
            "AMBIGUE", tuple(propositions), scores=tuple(sorted(scores)),
            raisons=("collision_plusieurs_roles_vers_une_cible",),
        )

    transfert = proposer_transfert_avec_ontologie(
        regle, domaine_source, faits_source, cas_cible,
        tuple(propositions), ontologie,
    )
    return ResultatP08(
        statut=transfert.statut,
        correspondances=tuple(propositions),
        transfert=transfert,
        scores=tuple(sorted(scores)),
        raisons=(
            "correspondances_proposees_par_structure_relationnelle",
            "noms_de_predicats_ignores_dans_le_score",
            "score_non_probabiliste_et_non_semantique",
            "validation_exterieure_requise",
        ),
    )
