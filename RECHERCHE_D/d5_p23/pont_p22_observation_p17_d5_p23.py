# -*- coding: utf-8 -*-
"""D5-P23 — convertir une phrase P22 en observation P17 sourcée.

La conversion ne crée aucun fait E1, aucun label humain et aucune décision.
Elle transporte uniquement la proposition grammaticale P22, son domaine
déclaré, les types du lexique et la provenance textuelle exacte vers l'interface
ObservationRelation utilisée par P17.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
from pathlib import Path
import sys
from typing import Mapping, Sequence

_ROOT = Path(__file__).resolve().parents[1]
for _dossier in ("d5_p15", "d5_p22"):
    _chemin = str(_ROOT / _dossier)
    if _chemin not in sys.path:
        sys.path.insert(0, _chemin)

from apprentissage_contrastif_d5_p15 import ObservationRelation
from parseur_francais_prudent_d5_p22 import (
    EntreeEntiteP22,
    EntreeVerbeP22,
    ResultatParseP22,
    analyser_phrase_francaise,
)


class ErreurPontP23(ValueError):
    """Contrat de provenance ou de conversion P22/P17 violé."""


@dataclass(frozen=True)
class RequeteObservationP23:
    identifiant_observation: str
    domaine: str
    preuve_id: str
    localisateur: str
    contexte: tuple[str, ...] = ()

    def __post_init__(self):
        for nom in ("identifiant_observation", "domaine", "preuve_id", "localisateur"):
            if not getattr(self, nom).strip():
                raise ErreurPontP23(nom + "_obligatoire")


@dataclass(frozen=True)
class ResultatObservationP23:
    statut: str
    observation: ObservationRelation | None = None
    resultat_p22: ResultatParseP22 | None = None
    empreinte_extrait: str | None = None
    raisons: tuple[str, ...] = ()


def convertir_phrase_en_observation_p17(
    texte: str,
    requete: RequeteObservationP23,
    lexique_entites: Mapping[
        str, EntreeEntiteP22 | Sequence[EntreeEntiteP22]
    ],
    lexique_verbes: Sequence[EntreeVerbeP22],
    *,
    verifier_accord_passif: bool = False,
) -> ResultatObservationP23:
    """Parse et prépare une ObservationRelation P17, sans la persister.

    Le résultat n'est proposé que si P22 a reconnu la microgrammaire sans
    ambiguïté et que chaque argument possède une identité et un type explicites.
    Le domaine, la référence de preuve, le localisateur et le contexte sont
    fournis par l'appelant; P23 ne les déduit pas du texte.
    """
    if not isinstance(requete, RequeteObservationP23):
        raise ErreurPontP23("requete_de_provenance_p23_requise")
    resultat = analyser_phrase_francaise(
        texte, lexique_entites=lexique_entites, lexique_verbes=lexique_verbes,
        verifier_accord_passif=verifier_accord_passif,
    )
    if resultat.statut != "CANDIDAT_A_VALIDER" or resultat.proposition is None:
        return ResultatObservationP23(
            resultat.statut, None, resultat, None,
            resultat.raisons + ("aucune_observation_P17_creee",),
        )

    proposition = resultat.proposition
    if len(proposition.arguments) != 2:
        return ResultatObservationP23(
            "REFUS", None, resultat, None,
            ("P17_exige_deux_roles_dans_ce_contrat",),
        )
    if tuple(a.role for a in proposition.arguments) != ("agent", "patient"):
        return ResultatObservationP23(
            "REFUS", None, resultat, None,
            ("roles_P22_incompatibles_avec_le_contrat_P17",),
        )
    if any(not a.type_entite.strip() for a in proposition.arguments):
        return ResultatObservationP23(
            "INDETERMINE", None, resultat, None,
            ("type_argument_non_documente",),
        )

    extrait = proposition.texte_source
    empreinte = hashlib.sha256(extrait.encode("utf-8")).hexdigest()
    types = tuple(
        (argument.role, argument.type_entite)
        for argument in proposition.arguments
    )
    observation = ObservationRelation(
        identifiant=requete.identifiant_observation,
        domaine=requete.domaine,
        predicat=proposition.predicat,
        definition_fr=extrait,
        roles=("agent", "patient"),
        types_par_role=types,
        polarite=proposition.polarite,
        contexte=tuple(requete.contexte) + (
            "voix_grammaticale:" + getattr(proposition, "voix", "active"),
            "temps_grammatical:" + getattr(proposition, "temps_grammatical", "present"),
        ) + tuple(
            element for element in proposition.justification
            if element.startswith("accord_grammatical_")
        ),
        preuve_id=requete.preuve_id,
        extrait_preuve=extrait,
        localisateur=requete.localisateur,
        sha256_extrait=empreinte,
    )
    return ResultatObservationP23(
        "CANDIDAT_A_VALIDER",
        observation,
        resultat,
        empreinte,
        (
            "relation_extraite_par_microgrammaire_P22",
            "domaines_et_provenance_declares_par_appelant",
            "types_repris_du_lexique_explicite",
            "extrait_exact_conserve_et_hash_SHA256_calcule",
            "aucune_ecriture_E1_ni_label_P17_cree",
            "validation_humaine_requise",
        ),
    )
