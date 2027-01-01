# -*- coding: utf-8 -*-
"""D5-P90 — sensibilité des confrontations au retrait d'un document.

Chaque pli retire exactement un document d'évaluation, puis reconstruit
la chaîne P89 complète. Les hypothèses sont comparées sur le même corpus
réduit à l'intérieur de chaque pli. Aucune décision sémantique n'est prise.
"""
from __future__ import annotations

from collections import defaultdict
from pathlib import Path
from typing import Any, Iterable, Mapping
import hashlib
import json
import sys

_D5_DIR = Path(__file__).resolve().parent.parent
_DOSSIER_P89 = str(_D5_DIR / "d5_p89")
if _DOSSIER_P89 not in sys.path:
    sys.path.insert(0, _DOSSIER_P89)

from dossier_confrontation import (
    construire_dossier_confrontation,
    verifier_dossier_confrontation,
    ErreurDossierConfrontation,
)

SCHEMA_P90 = "MEC-LLM-D5-P90-1"


class ErreurSensibiliteDocuments(ValueError):
    """Entrée invalide pour l'analyse de sensibilité documentaire."""


def _canonique(objet: Any) -> bytes:
    return json.dumps(objet, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def analyser_sensibilite_documents(
    hypotheses: Iterable[Mapping[str, Any]],
    documents_evaluation: Iterable[Mapping[str, Any]],
    *,
    repetitions_permutation: int = 199,
    graine: int = 9001,
    support_documents_minimal: int = 2,
) -> dict:
    """Répète P89 en retirant chaque document une fois, sans réentraîner P83."""
    liste_hypotheses = list(hypotheses)
    documents = list(documents_evaluation)
    if len(documents) < 3:
        raise ErreurSensibiliteDocuments("au_moins_trois_documents_requis")
    ids = []
    for document in documents:
        if not isinstance(document, Mapping):
            raise ErreurSensibiliteDocuments("document_invalide")
        identifiant = document.get("document_id")
        if not isinstance(identifiant, str) or not identifiant.strip():
            raise ErreurSensibiliteDocuments("identifiant_document_absent")
        ids.append(identifiant)
    if len(set(ids)) != len(ids):
        raise ErreurSensibiliteDocuments("identifiant_document_duplique")

    plis = []
    for retire_id in sorted(ids):
        corpus_reduit = [d for d in documents if d["document_id"] != retire_id]
        try:
            dossier = construire_dossier_confrontation(
                liste_hypotheses,
                corpus_reduit,
                repetitions_permutation=repetitions_permutation,
                graine=graine,
                support_documents_minimal=support_documents_minimal,
            )
            verifier_dossier_confrontation(dossier)
        except ErreurDossierConfrontation as exc:
            raise ErreurSensibiliteDocuments(
                f"echec_pli_retrait_{retire_id}:{exc}"
            ) from exc
        plis.append({
            "document_retire": retire_id,
            "nombre_documents_restants": len(corpus_reduit),
            "empreinte_corpus_reduit": dossier["corpus_evaluation"]["empreinte_sha256"],
            "empreinte_dossier_p89": dossier["empreinte_dossier_sha256"],
            "comparaisons": dossier["comparaison_p88"]["comparaisons"],
        })

    agregats = defaultdict(list)
    for pli in plis:
        for comparaison in pli["comparaisons"]:
            cle = tuple(sorted((comparaison["hypothese_a"], comparaison["hypothese_b"])))
            agregats[cle].append({
                "statut": comparaison["statut"],
                "dominante": comparaison["hypothese_dominante_exploratoire"],
                "document_retire": pli["document_retire"],
            })

    synthese = []
    for paire, observations in sorted(agregats.items()):
        statuts = {o["statut"] for o in observations}
        dominantes = {o["dominante"] for o in observations
                      if o["statut"] == "DOMINATION_EXPLORATOIRE"}
        if "COMPARAISON_INSUFFISANTE" in statuts:
            statut_global = "DONNEES_INSUFFISANTES_SUR_AU_MOINS_UN_PLI"
        elif statuts == {"DOMINATION_EXPLORATOIRE"} and len(dominantes) == 1:
            statut_global = "DOMINATION_EXPLORATOIRE_STABLE"
        elif statuts == {"NON_DEPARTAGE"}:
            statut_global = "NON_DEPARTAGE_STABLE"
        else:
            statut_global = "RESULTAT_VARIABLE_SELON_DOCUMENT"
        synthese.append({
            "hypothese_a": paire[0],
            "hypothese_b": paire[1],
            "statut_sensibilite": statut_global,
            "hypothese_dominante_stable": (
                next(iter(dominantes))
                if statut_global == "DOMINATION_EXPLORATOIRE_STABLE" else None
            ),
            "observations_par_pli": observations,
        })

    corps = {
        "schema": SCHEMA_P90,
        "configuration": {
            "repetitions_permutation": repetitions_permutation,
            "graine": graine,
            "support_documents_minimal": support_documents_minimal,
            "methode": "retrait_un_document_a_la_fois",
            "reinduction_train": False,
        },
        "nombre_documents_initial": len(documents),
        "identifiants_documents": sorted(ids),
        "plis": plis,
        "synthese": synthese,
        "decision_automatique": None,
        "interpretation_semantique": None,
        "limites": [
            "Les documents d'évaluation sont retirés un à un ; P83 n'est pas réentraîné.",
            "Les plis se chevauchent et ne sont pas des réplications indépendantes.",
            "La stabilité ne prouve ni la vérité ni la compréhension sémantique.",
            "L'indépendance éditoriale des documents doit être vérifiée séparément.",
            "Une domination reste exploratoire et dépend des métriques et contrôles P87/P88.",
        ],
    }
    return {
        **corps,
        "empreinte_sensibilite_sha256": hashlib.sha256(_canonique(corps)).hexdigest(),
    }


def verifier_sensibilite_documents(rapport: object) -> bool:
    if not isinstance(rapport, dict):
        raise ErreurSensibiliteDocuments("rapport_objet_requis")
    empreinte = rapport.get("empreinte_sensibilite_sha256")
    if not isinstance(empreinte, str) or len(empreinte) != 64:
        raise ErreurSensibiliteDocuments("empreinte_absente_ou_invalide")
    corps = {k: v for k, v in rapport.items() if k != "empreinte_sensibilite_sha256"}
    calculee = hashlib.sha256(_canonique(corps)).hexdigest()
    if calculee != empreinte:
        raise ErreurSensibiliteDocuments("empreinte_non_conforme")
    if rapport.get("schema") != SCHEMA_P90:
        raise ErreurSensibiliteDocuments("schema_inconnu")
    ids = rapport.get("identifiants_documents")
    plis = rapport.get("plis")
    if not isinstance(ids, list) or len(ids) < 3 or len(set(ids)) != len(ids):
        raise ErreurSensibiliteDocuments("liste_documents_invalide")
    if not isinstance(plis, list) or len(plis) != len(ids):
        raise ErreurSensibiliteDocuments("nombre_plis_invalide")
    retires = [p.get("document_retire") for p in plis if isinstance(p, Mapping)]
    if len(retires) != len(ids) or set(retires) != set(ids):
        raise ErreurSensibiliteDocuments("couverture_retraits_incomplete")
    return True
