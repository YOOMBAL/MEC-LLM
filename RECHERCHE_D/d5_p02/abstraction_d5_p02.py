# -*- coding: utf-8 -*-
"""MEC-LLM D5-P02 — transfert structurel prudent, sans promotion de faits.

Prototype experimental autonome. Il ne comprend pas le langage naturel,
ne valide pas la verite des faits et ne modifie aucune memoire e1.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
import hashlib
import json
from typing import Mapping, Sequence


class ErreurContrat(ValueError):
    """Contrat d'abstraction invalide."""


@dataclass(frozen=True)
class Variable:
    nom: str
    type: str


@dataclass(frozen=True)
class Atome:
    predicat: str
    arguments: tuple[str, ...]


@dataclass(frozen=True)
class Fait:
    atome: Atome
    types_arguments: Mapping[str, str]
    source: str
    domaine: str
    statut: str = "hypothese"


@dataclass(frozen=True)
class Regle:
    identifiant: str
    variables: tuple[Variable, ...]
    premisses: tuple[Atome, ...]
    conclusion: Atome
    domaines_valides: tuple[str, ...]
    provenance: tuple[str, ...]
    preconditions: tuple[str, ...] = ()
    exceptions: tuple[str, ...] = ()
    contre_exemples: tuple[Atome, ...] = ()
    version: str = "D5-P02"
    confiance_declarative: float = 0.0

    def __post_init__(self) -> None:
        if not self.identifiant.strip():
            raise ErreurContrat("identifiant_obligatoire")
        if not self.variables or not self.premisses:
            raise ErreurContrat("variables_et_premisses_obligatoires")
        if not self.domaines_valides or not self.provenance:
            raise ErreurContrat("domaine_et_provenance_obligatoires")
        if not 0.0 <= self.confiance_declarative <= 1.0:
            raise ErreurContrat("confiance_hors_intervalle")
        noms = [v.nom for v in self.variables]
        if any(not v.nom or not v.type for v in self.variables):
            raise ErreurContrat("variable_ou_type_vide")
        if len(noms) != len(set(noms)):
            raise ErreurContrat("variable_dupliquee")
        types = {v.nom: v.type for v in self.variables}
        for atome in (*self.premisses, self.conclusion, *self.contre_exemples):
            if not atome.predicat:
                raise ErreurContrat("predicat_vide")
            for argument in atome.arguments:
                if argument not in types:
                    raise ErreurContrat(f"variable_non_declaree:{argument}")
        variables_premisses = {
            argument for atome in self.premisses for argument in atome.arguments
        }
        variables_conclusion = set(self.conclusion.arguments)
        if not variables_conclusion.issubset(variables_premisses):
            raise ErreurContrat("conclusion_variable_non_liee_par_premisses")


@dataclass
class Resultat:
    statut: str
    statut_epistemique: str = "hypothese"
    regle: str = ""
    correspondance: dict[str, str] = field(default_factory=dict)
    conclusion_candidate: dict[str, object] | None = None
    raisons: list[str] = field(default_factory=list)
    sources: list[str] = field(default_factory=list)
    empreinte_regle: str = ""


def empreinte(regle: Regle) -> str:
    contenu = json.dumps(asdict(regle), ensure_ascii=False, sort_keys=True,
                         separators=(",", ":"))
    return hashlib.sha256(contenu.encode("utf-8")).hexdigest()


def _types_variables(regle: Regle) -> dict[str, str]:
    return {v.nom: v.type for v in regle.variables}


def _lier(atome: Atome, fait: Fait, types: Mapping[str, str],
          liaison: Mapping[str, str]) -> dict[str, str] | None:
    """Unifie un atome et un fait sans modifier la liaison reçue."""
    if atome.predicat != fait.atome.predicat:
        return None
    if len(atome.arguments) != len(fait.atome.arguments):
        return None
    if not fait.source.strip() or fait.statut not in {"hypothese", "validee"}:
        return None
    essai = dict(liaison)
    for variable, entite in zip(atome.arguments, fait.atome.arguments):
        if not entite or fait.types_arguments.get(entite) != types[variable]:
            return None
        if variable in essai and essai[variable] != entite:
            return None
        essai[variable] = entite
    return essai


def _resoudre_premisses(
    premisses: Sequence[Atome],
    faits: Sequence[Fait],
    types: Mapping[str, str],
    domaine: str,
) -> tuple[dict[str, str], tuple[int, ...]] | None:
    """Recherche exhaustive avec retour-arriere et faits distincts."""
    def chercher(position: int, liaison: dict[str, str],
                 utilises: tuple[int, ...]):
        if position == len(premisses):
            return liaison, utilises
        atome = premisses[position]
        for index, fait in enumerate(faits):
            if index in utilises or fait.domaine != domaine:
                continue
            suivante = _lier(atome, fait, types, liaison)
            if suivante is None:
                continue
            resultat = chercher(position + 1, suivante, utilises + (index,))
            if resultat is not None:
                return resultat
        return None
    return chercher(0, {}, ())


def _contre_exemple_compatible(
    motif: Atome, fait: Fait, liaison: Mapping[str, str]
) -> bool:
    """Détecte une contradiction structurelle même si sa métadonnée est invalide.

    Un contre-exemple ne doit pas être écarté simplement parce que sa source
    ou son statut est incomplet : ces métadonnées déterminent sa traçabilité,
    pas l'existence possible d'un signal contradictoire.
    Les variables non liées sont traitées comme des jokers conservateurs.
    """
    if motif.predicat != fait.atome.predicat:
        return False
    if len(motif.arguments) != len(fait.atome.arguments):
        return False
    for variable, entite in zip(motif.arguments, fait.atome.arguments):
        if variable in liaison and liaison[variable] != entite:
            return False
    return True


def proposer_transfert(
    regle: Regle,
    faits: Sequence[Fait],
    domaine_cible: str,
    conditions_presentes: Sequence[str] = (),
    exceptions_presentes: Sequence[str] = (),
) -> Resultat:
    """Retourne REFUS ou CANDIDAT_A_VERIFIER ; jamais un fait valide."""
    empreinte_regle = empreinte(regle)
    refus: list[str] = []
    if domaine_cible not in regle.domaines_valides:
        refus.append("domaine_hors_validite")
    manquantes = sorted(set(regle.preconditions) - set(conditions_presentes))
    if manquantes:
        refus.append("preconditions_manquantes:" + ",".join(manquantes))
    actives = sorted(set(regle.exceptions) & set(exceptions_presentes))
    if actives:
        refus.append("exception_active:" + ",".join(actives))
    if refus:
        return Resultat("REFUS", regle=regle.identifiant, raisons=refus,
                        empreinte_regle=empreinte_regle)

    solution = _resoudre_premisses(
        regle.premisses, faits, _types_variables(regle), domaine_cible
    )
    if solution is None:
        return Resultat(
            "REFUS", regle=regle.identifiant,
            raisons=["aucune_unification_complete_des_premisses"],
            empreinte_regle=empreinte_regle,
        )
    liaison, indices = solution
    utilises = [faits[i] for i in indices]

    for motif in regle.contre_exemples:
        for fait in faits:
            if fait.domaine != domaine_cible:
                continue
            if _contre_exemple_compatible(motif, fait, liaison):
                return Resultat(
                    "REFUS", regle=regle.identifiant,
                    correspondance=liaison,
                    raisons=["contre_exemple_actif:" + motif.predicat],
                    sources=sorted({f.source for f in utilises}),
                    empreinte_regle=empreinte_regle,
                )

    raisons = ["proposition_symbolique_a_verifier_exterieurement"]
    if any(f.statut != "validee" for f in utilises):
        raisons.append("au_moins_une_premisse_non_validee")
    return Resultat(
        "CANDIDAT_A_VERIFIER",
        regle=regle.identifiant,
        correspondance=liaison,
        conclusion_candidate={
            "predicat": regle.conclusion.predicat,
            "arguments": [liaison[x] for x in regle.conclusion.arguments],
            "domaine": domaine_cible,
        },
        raisons=raisons,
        sources=sorted({f.source for f in utilises}),
        empreinte_regle=empreinte_regle,
    )


def serialiser(resultat: Resultat) -> dict[str, object]:
    return asdict(resultat)
