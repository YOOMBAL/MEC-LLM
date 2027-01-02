# -*- coding: utf-8 -*-
"""D5-P110 — extraction déterministe de caractéristiques de surface françaises.

Aucune analyse grammaticale ou sémantique n'est inférée ici. Les sorties
sont des observations formelles du texte et respectent le contrat P109.
"""
from __future__ import annotations

import re
import unicodedata
from typing import Any

SCHEMA = "MEC-LLM-D5-P110-v1"
_TOKEN = re.compile(r"\w+(?:['’]\w+)*|[^\w\s]", flags=re.UNICODE)


class ErreurP110(ValueError):
    """Texte ou enregistrement invalide pour l'extracteur P110."""


def normaliser_texte(texte: str) -> str:
    if not isinstance(texte, str):
        raise ErreurP110("texte_doit_etre_une_chaine")
    return unicodedata.normalize("NFC", texte).strip()


def tokeniser_surface(texte: str) -> list[str]:
    """Segmente mots, formes avec apostrophe et signes de ponctuation."""
    propre = normaliser_texte(texte)
    return _TOKEN.findall(propre)


def extraire_caracteristiques(texte: str) -> dict[str, Any]:
    """Retourne uniquement des caractéristiques observables et scalaires."""
    propre = normaliser_texte(texte)
    if not propre:
        raise ErreurP110("texte_vide")
    tokens = tokeniser_surface(propre)
    if not tokens:
        raise ErreurP110("aucun_token")
    mots = [t for t in tokens if any(ch.isalnum() for ch in t)]
    signes = [t for t in tokens if not any(ch.isalnum() for ch in t)]
    normalises = [unicodedata.normalize("NFC", t).casefold() for t in tokens]
    mots_norm = [unicodedata.normalize("NFC", t).casefold() for t in mots]
    return {
        "feature_schema": SCHEMA,
        "lexical_key": " ".join(normalises),
        "token_count": len(tokens),
        "word_count": len(mots),
        "character_count": len(propre),
        "punctuation_count": len(signes),
        "first_token": normalises[0],
        "last_token": normalises[-1],
        "first_word": mots_norm[0] if mots_norm else "",
        "last_word": mots_norm[-1] if mots_norm else "",
        "has_apostrophe": any("'" in t or "’" in t for t in tokens),
        "has_question_mark": "?" in tokens,
        "has_exclamation_mark": "!" in tokens,
        "starts_with_uppercase": bool(propre and propre[0].isupper()),
    }


def construire_cas(case_id: str, texte: str) -> dict[str, Any]:
    if not isinstance(case_id, str) or not case_id.strip():
        raise ErreurP110("case_id_requis")
    return {
        "case_id": case_id.strip(),
        "input": {
            "surface": normaliser_texte(texte),
            "features": extraire_caracteristiques(texte),
        },
    }


def construire_lot(textes: list[dict[str, str]]) -> list[dict[str, Any]]:
    """Transforme {case_id, surface} en cas P109 sans accepter de référence."""
    if not isinstance(textes, list):
        raise ErreurP110("textes_liste_requise")
    sorties, ids = [], set()
    for item in textes:
        if not isinstance(item, dict) or set(item) != {"case_id", "surface"}:
            raise ErreurP110("chaque_entree_doit_contenir_case_id_et_surface")
        cas = construire_cas(item["case_id"], item["surface"])
        if cas["case_id"] in ids:
            raise ErreurP110("case_id_duplique")
        ids.add(cas["case_id"])
        sorties.append(cas)
    return sorties


def construire_exemples_train(cas_train: list[dict[str, Any]],
                              etiquettes: dict[str, str]) -> list[dict[str, Any]]:
    """Prépare les exemples d'apprentissage B1 ; étiquettes uniquement TRAIN."""
    if not isinstance(etiquettes, dict):
        raise ErreurP110("etiquettes_objet_requis")
    ids = {x.get("case_id") for x in cas_train if isinstance(x, dict)}
    if set(etiquettes) != ids:
        raise ErreurP110("etiquettes_doivent_correspondre_exactement_aux_cas_train")
    exemples = []
    for cas in cas_train:
        if not isinstance(cas, dict) or not isinstance(cas.get("input"), dict):
            raise ErreurP110("cas_train_invalide")
        features = cas["input"].get("features")
        if not isinstance(features, dict) or features.get("feature_schema") != SCHEMA:
            raise ErreurP110("features_p110_requises")
        label = etiquettes[cas["case_id"]]
        if not isinstance(label, str) or not label.strip():
            raise ErreurP110("etiquette_non_vide_requise")
        exemples.append({"features": {"lexical_key": features["lexical_key"]},
                         "label": label.strip()})
    return exemples
