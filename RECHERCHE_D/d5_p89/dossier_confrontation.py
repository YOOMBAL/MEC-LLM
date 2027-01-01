# -*- coding: utf-8 -*-
"""D5-P89 — chaîne reproductible P83 → P87 → P88 pour hypothèses concurrentes.

Le même corpus documentaire d'évaluation est fourni à chaque hypothèse.
Aucun texte source n'est copié dans le dossier de résultats.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any, Iterable, Mapping
import hashlib
import json
import sys

_D5_DIR = Path(__file__).resolve().parent.parent
for _nom in ("d5_p86", "d5_p87", "d5_p88"):
    _dossier = str(_D5_DIR / _nom)
    if _dossier not in sys.path:
        sys.path.insert(0, _dossier)

from audit_coincidence import auditer_coincidence
from comparer_hypotheses import comparer_hypotheses


SCHEMA_P89 = "MEC-LLM-D5-P89-1"


class ErreurDossierConfrontation(ValueError):
    """Dossier de confrontation impossible à construire ou incohérent."""


def _canonique(objet: Any) -> bytes:
    return json.dumps(objet, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def construire_dossier_confrontation(
    hypotheses: Iterable[Mapping[str, Any]],
    documents_evaluation: Iterable[Mapping[str, Any]],
    *,
    repetitions_permutation: int = 199,
    graine: int = 8901,
    support_documents_minimal: int = 2,
) -> dict:
    """Exécute P87 pour chaque hypothèse, puis confronte les rapports avec P88."""
    liste_hypotheses = list(hypotheses)
    documents = list(documents_evaluation)
    if len(liste_hypotheses) < 2:
        raise ErreurDossierConfrontation("au_moins_deux_hypotheses_requises")
    if len(documents) < 2:
        raise ErreurDossierConfrontation("au_moins_deux_documents_requis")
    ids = []
    rapports = []
    for entree in liste_hypotheses:
        if not isinstance(entree, Mapping):
            raise ErreurDossierConfrontation("hypothese_invalide")
        identifiant = entree.get("hypothese_id")
        rapport_p83 = entree.get("rapport_p83")
        if not isinstance(identifiant, str) or not identifiant.strip():
            raise ErreurDossierConfrontation("identifiant_hypothese_absent")
        if identifiant in ids:
            raise ErreurDossierConfrontation("identifiant_hypothese_duplique")
        ids.append(identifiant)
        rapport_p87 = auditer_coincidence(
            rapport_p83,
            documents,
            repetitions_permutation=repetitions_permutation,
            graine=graine,
            support_documents_minimal=support_documents_minimal,
        )
        rapports.append({
            "hypothese_id": identifiant,
            "rapport_p87": rapport_p87,
        })

    comparaison = comparer_hypotheses(
        rapports,
        support_documents_minimal=support_documents_minimal,
    )
    empreinte_documents = comparaison["empreinte_evaluation_commune"]
    corps = {
        "schema": SCHEMA_P89,
        "configuration": {
            "repetitions_permutation": repetitions_permutation,
            "graine": graine,
            "support_documents_minimal": support_documents_minimal,
        },
        "corpus_evaluation": {
            "empreinte_sha256": empreinte_documents,
            "nombre_documents": len(documents),
            "identifiants_documents": sorted(d.get("document_id") for d in documents
                                             if isinstance(d, Mapping)),
            "textes_sources_inclus": False,
        },
        "rapports_hypotheses": rapports,
        "comparaison_p88": comparaison,
        "decision_automatique": None,
        "interpretation_semantique": None,
        "limites": [
            "Les identifiants de documents ne prouvent pas leur indépendance éditoriale.",
            "Toutes les hypothèses sont confrontées au même corpus d'évaluation.",
            "Les résultats dépendent des paramètres et du contrôle nul de P87.",
            "P88 produit une domination exploratoire, jamais une validation de vérité.",
            "Une expertise humaine indépendante reste nécessaire.",
        ],
    }
    return {
        **corps,
        "empreinte_dossier_sha256": hashlib.sha256(_canonique(corps)).hexdigest(),
    }


def verifier_dossier_confrontation(dossier: object) -> bool:
    if not isinstance(dossier, dict):
        raise ErreurDossierConfrontation("dossier_objet_requis")
    empreinte = dossier.get("empreinte_dossier_sha256")
    if not isinstance(empreinte, str) or len(empreinte) != 64:
        raise ErreurDossierConfrontation("empreinte_dossier_absente_ou_invalide")
    corps = {k: v for k, v in dossier.items() if k != "empreinte_dossier_sha256"}
    calculee = hashlib.sha256(_canonique(corps)).hexdigest()
    if calculee != empreinte:
        raise ErreurDossierConfrontation("empreinte_dossier_non_conforme")
    if dossier.get("schema") != SCHEMA_P89:
        raise ErreurDossierConfrontation("schema_dossier_inconnu")
    if dossier.get("corpus_evaluation", {}).get("textes_sources_inclus") is not False:
        raise ErreurDossierConfrontation("politique_export_textes_non_respectee")
    return True
