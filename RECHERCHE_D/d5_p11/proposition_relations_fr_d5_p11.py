# -*- coding: utf-8 -*-
"""D5-P11 — proposition prudente de correspondances de prédicats en français.

Le prototype compare les mots de contenu de définitions françaises et les
rôles argumentaux explicitement annotés. Il ne fait ni lemmatisation, ni
compréhension grammaticale générale. Les candidats sont vérifiés par P10.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re
import sys
import unicodedata
from typing import Sequence

_ROOT = Path(__file__).resolve().parents[1]
for _dossier in ("d5_p02", "d5_p03", "d5_p06", "d5_p07", "d5_p09", "d5_p10"):
    sys.path.insert(0, str(_ROOT / _dossier))

from abstraction_d5_p02 import Regle
from transfert_interdomaines_d5_p03 import CasCible
from ontologie_types_d5_p06 import OntologieTypes
from ancrage_relations_d5_p10 import (
    CorrespondancePredicat, ResultatP10, proposer_transfert_avec_ancrage_relations,
)
from abstraction_d5_p02 import Fait


@dataclass(frozen=True)
class DescriptionRelation:
    predicat: str
    domaine: str
    definition_fr: str
    roles: tuple[str, ...]
    polarite: str
    extrait_source: str
    localisateur_source: str


@dataclass(frozen=True)
class ResultatP11:
    statut: str
    correspondances: tuple[CorrespondancePredicat, ...] = ()
    scores: tuple[tuple[str, str, float], ...] = ()
    verification_p10: ResultatP10 | None = None
    raisons: tuple[str, ...] = ()


_MOTS_VIDES = {
    "a", "au", "aux", "avec", "ce", "ces", "dans", "de", "des", "du", "elle",
    "en", "et", "eux", "il", "ils", "la", "le", "les", "leur", "lui", "ma",
    "mais", "me", "meme", "mes", "moi", "mon", "ne", "nos", "notre", "nous",
    "on", "ou", "par", "pas", "pour", "qu", "que", "qui", "sa", "se", "ses",
    "son", "sur", "ta", "te", "tes", "toi", "ton", "tu", "un", "une", "vos",
    "votre", "vous", "y", "est", "sont", "etre", "etre", "permet", "permettent",
}
_NEGATIONS = {"ne", "n", "pas", "plus", "jamais", "aucun", "aucune", "sans",
              "absence", "non", "ni"}


def _normaliser(texte: str) -> str:
    decompose = unicodedata.normalize("NFD", texte.casefold())
    return "".join(c for c in decompose if unicodedata.category(c) != "Mn")


def _mots(texte: str) -> set[str]:
    return {
        mot for mot in re.findall(r"[a-z0-9]+", _normaliser(texte))
        if mot and mot not in _MOTS_VIDES
    }


def _negation_explicite(texte: str) -> bool:
    return bool(set(re.findall(r"[a-z0-9]+", _normaliser(texte))) & _NEGATIONS)


def _similarite(a: set[str], b: set[str]) -> tuple[float, int]:
    communs = len(a & b)
    union = len(a | b)
    return (communs / union if union else 0.0, communs)


def _valider_description(d: DescriptionRelation) -> str | None:
    if not d.predicat.strip() or not d.domaine.strip() or not d.definition_fr.strip():
        return "description_relation_incomplete"
    if not d.roles or any(not x.strip() for x in d.roles):
        return "roles_semantiques_absents"
    if len(d.roles) != len(set(d.roles)):
        return "role_semantique_duplique"
    if d.polarite not in {"positive", "negative"}:
        return "polarite_invalide"
    negation = _negation_explicite(d.definition_fr)
    if (d.polarite == "negative") != negation:
        return "polarite_incoherente_avec_negation_linguistique"
    if not d.extrait_source.strip() or not d.localisateur_source.strip():
        return "preuve_documentaire_absente"
    return None


def proposer_transfert_depuis_definitions_francaises(
    regle: Regle,
    domaine_source: str,
    faits_source: Sequence[Fait],
    cas_cible: CasCible,
    ontologie: OntologieTypes,
    descriptions_source: Sequence[DescriptionRelation],
    descriptions_cible: Sequence[DescriptionRelation],
    seuil_minimal: float = 0.4,
) -> ResultatP11:
    """Propose les correspondances de prédicats puis les fait contrôler par P10."""
    if not 0.0 < seuil_minimal <= 1.0:
        return ResultatP11("REFUS", raisons=("seuil_minimal_hors_intervalle",))
    contrats = []
    scores = []
    cibles_deja_utilisees = set()

    for premisse in regle.premisses:
        sources = [d for d in descriptions_source
                   if d.domaine == domaine_source and d.predicat == premisse.predicat]
        if not sources:
            return ResultatP11("INDETERMINE", scores=tuple(sorted(scores)),
                               raisons=("description_source_absente:" + premisse.predicat,))
        if len(sources) > 1:
            return ResultatP11("AMBIGUE", scores=tuple(sorted(scores)),
                               raisons=("descriptions_source_multiples:" + premisse.predicat,))
        source = sources[0]
        erreur = _valider_description(source)
        if erreur:
            return ResultatP11("REFUS" if erreur.startswith("polarite") else "INDETERMINE",
                               scores=tuple(sorted(scores)),
                               raisons=(erreur + ":" + premisse.predicat,))

        mots_source = _mots(source.definition_fr)
        if len(mots_source) < 2:
            return ResultatP11("INDETERMINE", scores=tuple(sorted(scores)),
                               raisons=("definition_source_trop_pauvre:" + premisse.predicat,))

        candidats = []
        contradiction_negation = False
        for cible in descriptions_cible:
            if cible.domaine != cas_cible.domaine or len(cible.roles) != len(source.roles):
                continue
            erreur_cible = _valider_description(cible)
            if erreur_cible:
                continue
            score, communs = _similarite(mots_source, _mots(cible.definition_fr))
            scores.append((source.predicat, cible.predicat, score))
            if score < seuil_minimal or communs < 2:
                continue
            if source.polarite != cible.polarite:
                contradiction_negation = True
                continue
            if set(source.roles) != set(cible.roles):
                continue
            permutation = tuple(cible.roles.index(role) for role in source.roles)
            candidats.append((score, cible, permutation))

        if not candidats:
            if contradiction_negation:
                return ResultatP11(
                    "REFUS", scores=tuple(sorted(scores)),
                    raisons=("contradiction_de_negation:" + premisse.predicat,),
                )
            return ResultatP11(
                "INDETERMINE", scores=tuple(sorted(scores)),
                raisons=("aucune_correspondance_lexicale_et_role_suffisante:"
                         + premisse.predicat,),
            )
        meilleur = max(x[0] for x in candidats)
        meilleurs = [x for x in candidats if x[0] == meilleur]
        if len(meilleurs) != 1:
            return ResultatP11(
                "AMBIGUE", scores=tuple(sorted(scores)),
                raisons=("plusieurs_predicats_cibles_equivalents_au_score:"
                         + premisse.predicat,),
            )
        score, cible, permutation = meilleurs[0]
        if cible.predicat in cibles_deja_utilisees:
            return ResultatP11(
                "AMBIGUE", scores=tuple(sorted(scores)),
                raisons=("plusieurs_predicats_source_vers_un_predicat_cible:"
                         + cible.predicat,),
            )
        cibles_deja_utilisees.add(cible.predicat)
        contrats.append(CorrespondancePredicat(
            predicat_source=source.predicat,
            predicat_cible=cible.predicat,
            permutation_arguments=permutation,
            justification=(
                "Proposition lexicale française; Jaccard="
                + format(score, ".6f")
                + "; rôles argumentaux canoniques identiques; sens non prouvé"
            ),
            extrait_source=source.extrait_source,
            localisateur_source=source.localisateur_source,
            extrait_cible=cible.extrait_source,
            localisateur_cible=cible.localisateur_source,
        ))

    verification = proposer_transfert_avec_ancrage_relations(
        regle, domaine_source, faits_source, cas_cible, ontologie, tuple(contrats),
    )
    return ResultatP11(
        verification.statut, tuple(contrats), tuple(sorted(scores)), verification,
        ("correspondances_predicats_proposees_depuis_definitions_francaises",
         "similarite_lexicale_sans_lemmatisation",
         "roles_argumentaux_et_negation_controles",
         "verification_des_faits_cibles_par_p10",
         "definitions_et_roles_fournis_par_des_sources_externes",
         "aucune_comprehension_generale_demontree"),
    )
