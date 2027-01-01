# -*- coding: utf-8 -*-
"""D5-P91 — audit de recouvrement textuel entre documents d'évaluation.

Détecte les duplications exactes et les ressemblances lexicales locales.
Ne prétend pas détecter toutes les paraphrases ni certifier l'indépendance éditoriale.
"""
from __future__ import annotations

from collections import Counter
from itertools import combinations
from typing import Any, Iterable, Mapping
import hashlib
import json
import re
import unicodedata

SCHEMA_P91 = "MEC-LLM-D5-P91-1"


class ErreurIndependanceDocument(ValueError):
    """Entrée invalide pour l'audit de recouvrement documentaire."""


def _canonique(objet: Any) -> bytes:
    return json.dumps(objet, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def _normaliser(texte: str) -> str:
    texte = unicodedata.normalize("NFKC", texte).casefold()
    texte = "".join(c for c in unicodedata.normalize("NFKD", texte)
                    if not unicodedata.combining(c))
    return " ".join(re.findall(r"[a-z0-9]+", texte))


def _ngrams(tokens: list[str], taille: int) -> set[tuple[str, ...]]:
    if len(tokens) < taille:
        return set()
    return {tuple(tokens[i:i + taille]) for i in range(len(tokens) - taille + 1)}


def _jaccard(a: set, b: set) -> float:
    union = a | b
    return len(a & b) / len(union) if union else 0.0


def _extraire_phrases(document: Mapping[str, Any]) -> list[str]:
    phrases = document.get("phrases")
    if not isinstance(phrases, list) or not phrases:
        raise ErreurIndependanceDocument("phrases_absentes_ou_invalides")
    if any(not isinstance(p, str) or not p.strip() for p in phrases):
        raise ErreurIndependanceDocument("phrase_vide_ou_invalide")
    return phrases


def auditer_independance_documentaire(
    documents: Iterable[Mapping[str, Any]],
    *,
    taille_ngramme: int = 5,
    seuil_chevauchement_eleve: float = 0.50,
    seuil_chevauchement_modere: float = 0.20,
    minimum_tokens: int = 20,
) -> dict:
    """Compare les documents deux à deux sans fusionner ni supprimer les textes."""
    docs = list(documents)
    if len(docs) < 2:
        raise ErreurIndependanceDocument("au_moins_deux_documents_requis")
    if type(taille_ngramme) is not int or taille_ngramme < 2:
        raise ErreurIndependanceDocument("taille_ngramme_invalide")
    if not (0 <= seuil_chevauchement_modere < seuil_chevauchement_eleve <= 1):
        raise ErreurIndependanceDocument("seuils_invalides")
    if type(minimum_tokens) is not int or minimum_tokens < taille_ngramme:
        raise ErreurIndependanceDocument("minimum_tokens_invalide")

    prepares = {}
    for doc in docs:
        if not isinstance(doc, Mapping):
            raise ErreurIndependanceDocument("document_invalide")
        doc_id = doc.get("document_id")
        if not isinstance(doc_id, str) or not doc_id.strip():
            raise ErreurIndependanceDocument("identifiant_document_absent")
        if doc_id in prepares:
            raise ErreurIndependanceDocument("identifiant_document_duplique")
        phrases = _extraire_phrases(doc)
        normalisees = [_normaliser(p) for p in phrases]
        tokens_par_phrase = [phrase.split() for phrase in normalisees]
        tokens = [token for phrase_tokens in tokens_par_phrase for token in phrase_tokens]
        # Ne jamais créer de n-gramme artificiel à cheval sur deux phrases.
        ngrams_document = set()
        for phrase_tokens in tokens_par_phrase:
            ngrams_document.update(_ngrams(phrase_tokens, taille_ngramme))
        prepares[doc_id] = {
            "phrases_exactes": set(p for p in normalisees if p),
            "ngrams": ngrams_document,
            "nombre_tokens": len(tokens),
            "empreinte_contenu": hashlib.sha256(
                _canonique(normalisees)
            ).hexdigest(),
            "source_url": doc.get("source_url") if isinstance(doc.get("source_url"), str) else None,
            "createur": doc.get("createur") if isinstance(doc.get("createur"), str) else None,
        }

    comparaisons = []
    for id_a, id_b in combinations(sorted(prepares), 2):
        a, b = prepares[id_a], prepares[id_b]
        phrases_communes = sorted(a["phrases_exactes"] & b["phrases_exactes"])
        union_phrases = a["phrases_exactes"] | b["phrases_exactes"]
        jaccard_phrases = (
            len(phrases_communes) / len(union_phrases) if union_phrases else 0.0
        )
        ngrams_a, ngrams_b = a["ngrams"], b["ngrams"]
        jaccard_ngrammes = _jaccard(ngrams_a, ngrams_b)
        containment = (
            len(ngrams_a & ngrams_b) / min(len(ngrams_a), len(ngrams_b))
            if ngrams_a and ngrams_b else 0.0
        )
        assez_long = min(a["nombre_tokens"], b["nombre_tokens"]) >= minimum_tokens
        if a["empreinte_contenu"] == b["empreinte_contenu"]:
            niveau = "DOUBLON_TEXTUEL_EXACT"
        elif not assez_long:
            niveau = "DONNEES_TEXTUELLES_TROP_COURTES"
        elif jaccard_ngrammes >= seuil_chevauchement_eleve or containment >= 0.80:
            niveau = "CHEVAUCHEMENT_TEXTUEL_ELEVE_A_EXAMINER"
        elif jaccard_ngrammes >= seuil_chevauchement_modere or phrases_communes:
            niveau = "CHEVAUCHEMENT_TEXTUEL_MODERE_A_EXAMINER"
        else:
            niveau = "CHEVAUCHEMENT_TEXTUEL_FAIBLE_DETECTE"
        comparaisons.append({
            "document_a": id_a,
            "document_b": id_b,
            "niveau": niveau,
            "nombre_phrases_exactes_communes": len(phrases_communes),
            "jaccard_phrases_exactes": round(jaccard_phrases, 6),
            "jaccard_ngrams_tokens": round(jaccard_ngrammes, 6),
            "containment_ngrams": round(containment, 6),
            "nombre_ngrams_communs": len(ngrams_a & ngrams_b),
            "empreinte_contenu_a": a["empreinte_contenu"],
            "empreinte_contenu_b": b["empreinte_contenu"],
            "url_source_identique": bool(a["source_url"] and a["source_url"] == b["source_url"]),
            "createur_identique": bool(a["createur"] and a["createur"] == b["createur"]),
            "phrases_sources_exportees": False,
        })

    corps = {
        "schema": SCHEMA_P91,
        "configuration": {
            "taille_ngramme": taille_ngramme,
            "seuil_chevauchement_eleve": seuil_chevauchement_eleve,
            "seuil_chevauchement_modere": seuil_chevauchement_modere,
            "minimum_tokens": minimum_tokens,
            "normalisation": "NFKC_casefold_sans_accents_tokens_alphanumeriques",
        },
        "nombre_documents": len(docs),
        "identifiants_documents": sorted(prepares),
        "comparaisons": comparaisons,
        "statut_global": (
            "CHEVAUCHEMENT_ELEVE_A_EXAMINER"
            if any(c["niveau"] in ("DOUBLON_TEXTUEL_EXACT", "CHEVAUCHEMENT_TEXTUEL_ELEVE_A_EXAMINER")
                   for c in comparaisons)
            else "CHEVAUCHEMENT_MODERE_A_EXAMINER"
            if any(c["niveau"] == "CHEVAUCHEMENT_TEXTUEL_MODERE_A_EXAMINER"
                   for c in comparaisons)
            else "AUCUN_CHEVAUCHEMENT_TEXTUEL_SIGNIFICATIF_DETECTE"
        ),
        "independance_editoriale_certifiee": False,
        "decision_automatique_exclusion": None,
        "limites": [
            "L'absence de chevauchement lexical ne prouve pas l'indépendance éditoriale.",
            "Les paraphrases profondes, traductions et sources communes indirectes peuvent échapper au détecteur.",
            "Les seuils sont heuristiques et doivent être calibrés sur des corpus annotés.",
            "Un chevauchement détecté déclenche une revue humaine ; il ne prouve pas un plagiat.",
            "Les documents courts sont signalés comme insuffisants plutôt que déclarés indépendants.",
        ],
    }
    return {
        **corps,
        "empreinte_audit_sha256": hashlib.sha256(_canonique(corps)).hexdigest(),
    }


def verifier_audit_independance(rapport: object) -> bool:
    if not isinstance(rapport, dict):
        raise ErreurIndependanceDocument("rapport_objet_requis")
    empreinte = rapport.get("empreinte_audit_sha256")
    if not isinstance(empreinte, str) or len(empreinte) != 64:
        raise ErreurIndependanceDocument("empreinte_absente_ou_invalide")
    corps = {k: v for k, v in rapport.items() if k != "empreinte_audit_sha256"}
    try:
        calculee = hashlib.sha256(_canonique(corps)).hexdigest()
    except (TypeError, ValueError) as exc:
        raise ErreurIndependanceDocument("rapport_non_canonicalisable") from exc
    if calculee != empreinte:
        raise ErreurIndependanceDocument("empreinte_non_conforme")
    if rapport.get("schema") != SCHEMA_P91:
        raise ErreurIndependanceDocument("schema_inconnu")
    ids = rapport.get("identifiants_documents")
    comparaisons = rapport.get("comparaisons")
    if not isinstance(ids, list) or len(ids) < 2 or len(set(ids)) != len(ids):
        raise ErreurIndependanceDocument("identifiants_rapport_invalides")
    if not isinstance(comparaisons, list):
        raise ErreurIndependanceDocument("comparaisons_invalides")
    attendues = len(ids) * (len(ids) - 1) // 2
    if len(comparaisons) != attendues:
        raise ErreurIndependanceDocument("couverture_comparaisons_incomplete")
    if rapport.get("independance_editoriale_certifiee") is not False:
        raise ErreurIndependanceDocument("certification_indue")
    return True
