# -*- coding: utf-8 -*-
"""D5-P58 — pont expérimental P22 -> caractéristiques neutres -> P57.

Les labels restent des annotations externes fournies par l'expérimentateur.
Le prédicat lexical et les identifiants d'entités sont volontairement exclus
des caractéristiques afin d'éviter une mémorisation triviale du vocabulaire.
Ce pont teste une abstraction sur les types/structures déjà extraits par P22 ;
il ne démontre ni apprentissage autonome de la grammaire ni compréhension.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
from pathlib import Path
import sys
from typing import Mapping, Sequence, Any

_ROOT = Path(__file__).resolve().parents[1]
for _dossier in ("d5_p22", "d5_p57"):
    _chemin = str(_ROOT / _dossier)
    if _chemin not in sys.path:
        sys.path.insert(0, _chemin)

from parseur_francais_prudent_d5_p22 import (
    EntreeEntiteP22,
    EntreeVerbeP22,
    analyser_phrase_francaise,
)
from inducteur_regles import ErreurInduction


class ErreurAdaptateurP58(ValueError):
    """Entrée non conforme ou phrase non analysable par le contrat P22."""


@dataclass(frozen=True)
class TraceP58:
    identifiant: str
    sha256_texte: str
    statut_parseur: str
    raisons_parseur: tuple[str, ...]


def extraire_caracteristiques_p58(
    texte: str,
    lexique_entites: Mapping[str, EntreeEntiteP22],
    lexique_verbes: Sequence[EntreeVerbeP22],
) -> tuple[dict[str, Any], TraceP58]:
    """Extrait des attributs structuraux sans exporter mots, lemmes ou IDs."""
    if not isinstance(texte, str) or not texte.strip():
        raise ErreurAdaptateurP58("texte_non_vide_requis")
    resultat = analyser_phrase_francaise(
        texte, lexique_entites=lexique_entites,
        lexique_verbes=lexique_verbes,
    )
    if resultat.statut != "CANDIDAT_A_VALIDER" or resultat.proposition is None:
        raise ErreurAdaptateurP58(
            "phrase_non_candidate_P22:" + resultat.statut + ":" + "|".join(resultat.raisons)
        )

    proposition = resultat.proposition
    arguments = proposition.arguments
    if len(arguments) != 2 or tuple(a.role for a in arguments) != ("agent", "patient"):
        raise ErreurAdaptateurP58("contrat_deux_roles_agent_patient_requis")

    # Aucune surface, identité d'entité, forme verbale, lemme ou prédicat lexical.
    features = {
        "voix": proposition.voix,
        "temps": proposition.temps_grammatical,
        "polarite": proposition.polarite,
        "nombre_arguments": len(arguments),
        "ordre_roles": "agent_patient",
        "type_agent": arguments[0].type_entite,
        "type_patient": arguments[1].type_entite,
    }
    trace = TraceP58(
        identifiant="",
        sha256_texte=hashlib.sha256(texte.encode("utf-8")).hexdigest(),
        statut_parseur=resultat.statut,
        raisons_parseur=tuple(resultat.raisons),
    )
    return features, trace


def construire_lot_p58(
    annotations: Sequence[dict[str, str]],
    lexique_entites: Mapping[str, EntreeEntiteP22],
    lexique_verbes: Sequence[EntreeVerbeP22],
) -> tuple[list[dict[str, Any]], list[TraceP58]]:
    """Construit les exemples P57 depuis des annotations indépendantes.

    Chaque annotation doit contenir exactement id, texte et label.
    Le label n'est jamais calculé par P22 ni ajouté aux features.
    """
    if not annotations:
        raise ErreurAdaptateurP58("lot_vide")
    exemples: list[dict[str, Any]] = []
    traces: list[TraceP58] = []
    ids: set[str] = set()
    for numero, annotation in enumerate(annotations, 1):
        if not isinstance(annotation, dict) or set(annotation) != {"id", "texte", "label"}:
            raise ErreurAdaptateurP58(f"annotation_{numero}_champs_id_texte_label_requis")
        identifiant = annotation["id"]
        texte = annotation["texte"]
        label = annotation["label"]
        if not all(isinstance(x, str) and x.strip() for x in (identifiant, texte, label)):
            raise ErreurAdaptateurP58(f"annotation_{numero}_valeurs_textuelles_requises")
        if identifiant in ids:
            raise ErreurAdaptateurP58("identifiant_annotation_duplique:" + identifiant)
        ids.add(identifiant)
        features, trace = extraire_caracteristiques_p58(
            texte, lexique_entites, lexique_verbes
        )
        exemples.append({"features": features, "label": label})
        traces.append(TraceP58(
            identifiant=identifiant,
            sha256_texte=trace.sha256_texte,
            statut_parseur=trace.statut_parseur,
            raisons_parseur=trace.raisons_parseur,
        ))
    return exemples, traces


def induire_depuis_annotations_p58(
    annotations: Sequence[dict[str, str]],
    lexique_entites: Mapping[str, EntreeEntiteP22],
    lexique_verbes: Sequence[EntreeVerbeP22],
    **parametres_induction,
):
    """Retourne règles, exemples structurés et traces ; aucune persistance."""
    from inducteur_regles import induire_regles

    exemples, traces = construire_lot_p58(
        annotations, lexique_entites, lexique_verbes
    )
    regles = induire_regles(exemples, **parametres_induction)
    return regles, exemples, traces
