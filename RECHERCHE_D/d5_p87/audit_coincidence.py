# -*- coding: utf-8 -*-
"""D5-P87 — contrôle de coïncidence par réplication documentaire et permutation.

Les documents doivent être réellement indépendants et leur provenance vérifiée
par l'appelant. Le module ne déduit aucune signification ni catégorie grammaticale.
"""
from __future__ import annotations

import hashlib
import random
from typing import Any, Mapping, Iterable
from pathlib import Path
import sys

_P86_DIR = str(Path(__file__).resolve().parent.parent / "d5_p86")
if _P86_DIR not in sys.path:
    sys.path.insert(0, _P86_DIR)

from confrontation_concepts import ErreurConfrontation, _profils


SCHEMA_P87 = "MEC-LLM-D5-P87-1"


def _normaliser_documents(documents: Iterable[Mapping[str, Any]]) -> list[dict]:
    bruts = list(documents)
    if len(bruts) < 2:
        raise ErreurConfrontation("au_moins_deux_documents_requis")
    resultat = []
    ids = set()
    phrases_globales = set()
    for doc in bruts:
        if not isinstance(doc, Mapping):
            raise ErreurConfrontation("document_invalide")
        identifiant = doc.get("document_id")
        phrases = doc.get("phrases")
        if not isinstance(identifiant, str) or not identifiant.strip() or identifiant in ids:
            raise ErreurConfrontation("identifiant_document_absent_ou_duplique")
        if not isinstance(phrases, list) or not phrases:
            raise ErreurConfrontation("phrases_document_absentes")
        normalisees = []
        for phrase in phrases:
            if not isinstance(phrase, str) or not phrase.strip():
                raise ErreurConfrontation("phrase_document_invalide")
            normalisees.append(" ".join(phrase.lower().split()))
        if len(set(normalisees)) != len(normalisees):
            raise ErreurConfrontation("doublon_dans_document")
        overlap = phrases_globales.intersection(normalisees)
        if overlap:
            raise ErreurConfrontation("phrase_repetee_entre_documents")
        phrases_globales.update(normalisees)
        ids.add(identifiant)
        resultat.append({"document_id": identifiant, "phrases": phrases})
    return resultat


def _score_paire(phrases: list[str], a: str, b: str) -> tuple[float | None, bool]:
    profils, support = _profils(phrases)
    if a not in profils or b not in profils:
        return None, False
    union = profils[a] | profils[b]
    score = len(profils[a] & profils[b]) / len(union) if union else 0.0
    return score, support.get(a, 0) > 0 and support.get(b, 0) > 0


def _permuter(phrases: list[str], rng: random.Random) -> list[str]:
    sorties = []
    for phrase in phrases:
        mots = phrase.split()
        rng.shuffle(mots)
        sorties.append(" ".join(mots))
    return sorties


def auditer_coincidence(
    rapport_p83: Mapping[str, Any],
    documents_evaluation: Iterable[Mapping[str, Any]],
    *,
    repetitions_permutation: int = 199,
    graine: int = 8701,
    support_documents_minimal: int = 2,
) -> dict:
    """Mesure réplication entre documents et comparaison à un nul par permutation."""
    if not isinstance(rapport_p83, Mapping) or rapport_p83.get("schema") != "MEC-LLM-D5-P83-1":
        raise ErreurConfrontation("rapport_p83_invalide")
    if type(repetitions_permutation) is not int or not 19 <= repetitions_permutation <= 9999:
        raise ErreurConfrontation("repetitions_permutation_hors_limites")
    if type(graine) is not int:
        raise ErreurConfrontation("graine_invalide")
    if type(support_documents_minimal) is not int or support_documents_minimal < 2:
        raise ErreurConfrontation("support_documents_minimal_invalide")
    documents = _normaliser_documents(documents_evaluation)
    toutes = [p for d in documents for p in d["phrases"]]
    empreinte = hashlib.sha256("\n".join(sorted(" ".join(p.lower().split()) for p in toutes)).encode()).hexdigest()
    if empreinte == rapport_p83.get("empreinte_train"):
        raise ErreurConfrontation("empreinte_train_evaluation_identique")
    concepts = rapport_p83.get("concepts")
    if not isinstance(concepts, list):
        raise ErreurConfrontation("concepts_absents")

    rng = random.Random(graine)
    sorties = []
    for concept in concepts:
        if not isinstance(concept, Mapping):
            raise ErreurConfrontation("concept_invalide")
        formes = concept.get("formes")
        cid = concept.get("identifiant")
        preuves = concept.get("paires_evidence")
        if not isinstance(cid, str) or not isinstance(formes, list) or len(formes) < 2 or not isinstance(preuves, list):
            raise ErreurConfrontation("structure_concept_invalide")
        attendues = {tuple(sorted((a, b))) for i, a in enumerate(formes) for b in formes[i + 1:]}
        scores_train = {}
        for preuve in preuves:
            if not isinstance(preuve, Mapping):
                raise ErreurConfrontation("preuve_invalide")
            a, b = preuve.get("forme_a"), preuve.get("forme_b")
            score = preuve.get("similarite_jaccard")
            if (a, b) == (None, None) or a not in formes or b not in formes or a == b:
                raise ErreurConfrontation("paire_invalide")
            if isinstance(score, bool) or not isinstance(score, (int, float)) or not 0 <= score <= 1:
                raise ErreurConfrontation("score_train_invalide")
            key = tuple(sorted((a, b)))
            if key in scores_train:
                raise ErreurConfrontation("paire_dupliquee")
            scores_train[key] = float(score)
        if set(scores_train) != attendues:
            raise ErreurConfrontation("preuves_internes_incompletes")

        paires = []
        for a, b in sorted(attendues):
            par_doc = []
            for doc in documents:
                score, present = _score_paire(doc["phrases"], a, b)
                par_doc.append({"document_id": doc["document_id"], "score": score, "present": present})
            valides = [x["score"] for x in par_doc if x["score"] is not None]
            support_docs = len(valides)
            observe = sum(valides) / len(valides) if valides else None
            null = []
            for _ in range(repetitions_permutation):
                scores_rep = []
                for doc in documents:
                    perm = _permuter(doc["phrases"], rng)
                    score, _ = _score_paire(perm, a, b)
                    if score is not None:
                        scores_rep.append(score)
                if scores_rep:
                    null.append(sum(scores_rep) / len(scores_rep))
            null_moyenne = sum(null) / len(null) if null else None
            null_95 = sorted(null)[min(len(null)-1, int(0.95 * (len(null)-1)))] if null else None
            similarite_train = scores_train[(a, b)]
            ecart_train_evaluation = None if observe is None else abs(similarite_train - observe)
            fidelite_train_evaluation = None if ecart_train_evaluation is None else max(0.0, 1.0 - ecart_train_evaluation)
            paires.append({
                "forme_a": a, "forme_b": b,
                "support_documents_independants": support_docs,
                "scores_par_document": par_doc,
                "similarite_train": similarite_train,
                "similarite_observee_moyenne": observe,
                "ecart_absolu_train_evaluation": ecart_train_evaluation,
                "fidelite_train_evaluation": fidelite_train_evaluation,
                "moyenne_controle_permutation": null_moyenne,
                "quantile_95_controle_permutation": null_95,
                "ecart_observe_moins_nul": None if observe is None or null_moyenne is None else observe-null_moyenne,
                "replication_suffisante": support_docs >= support_documents_minimal,
                "depasse_controle_95": observe is not None and null_95 is not None and observe > null_95,
            })
        if any(not p["replication_suffisante"] for p in paires):
            statut = "REPLICATION_DOCUMENTAIRE_INSUFFISANTE"
        elif all(p["depasse_controle_95"] for p in paires):
            statut = "SIGNAL_SUPERIEUR_AU_CONTROLE_A_REEXAMINER"
        else:
            statut = "COINCIDENCE_POSSIBLE_OU_SIGNAL_NON_DISTINGUE"
        sorties.append({
            "concept_id": cid, "statut_audit": statut,
            "paires": paires, "interpretation_semantique": None,
        })
    return {
        "schema": SCHEMA_P87, "empreinte_evaluation": empreinte,
        "nombre_documents": len(documents),
        "repetitions_permutation": repetitions_permutation, "graine": graine,
        "concepts": sorties,
        "limites": [
            "L'indépendance réelle des documents est une attestation externe, non vérifiable par ce module.",
            "La permutation détruit l'ordre local mais ne constitue pas un modèle nul universel.",
            "Le quantile empirique n'est pas une preuve statistique générale ni une validation sémantique.",
            "Les résultats restent exploratoires et exigent réplication et annotation indépendantes.",
        ],
    }
