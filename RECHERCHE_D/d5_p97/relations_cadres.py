# -*- coding: utf-8 -*-
"""D5-P97 — relations candidates de substitution dans des cadres bruts.

L'inducteur reçoit uniquement des phrases TRAIN. Il repère des cadres locaux
identiques (voisin gauche/droit avec marqueurs de bord) dans lesquels plusieurs
formes apparaissent. Il propose alors une relation de co-occupation de cadre.
Ce n'est ni une relation sémantique, ni une fonction syntaxique validée.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
import hashlib
import json
import math
from pathlib import Path
import sys
from typing import Iterable

_P63 = Path(__file__).resolve().parent.parent / "d5_p63"
if str(_P63) not in sys.path:
    sys.path.insert(0, str(_P63))
from induction_cadre_surface import tokeniser_phrase

SCHEMA = "MEC-LLM-D5-P97-1"


class ErreurP97(ValueError):
    pass


def _canonique(phrases: tuple[tuple[str, ...], ...]) -> str:
    return json.dumps(phrases, ensure_ascii=False, separators=(",", ":"))


def _hash(phrases: tuple[tuple[str, ...], ...]) -> str:
    return hashlib.sha256(_canonique(phrases).encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class ModeleCadres:
    formes_par_cadre: dict[str, tuple[str, ...]]
    supports_cadre: dict[str, int]
    rayon: int
    empreinte_train: str
    nombre_phrases: int

    def vers_dict(self) -> dict:
        return {
            "schema": SCHEMA,
            "formes_par_cadre": {k: list(v) for k, v in sorted(self.formes_par_cadre.items())},
            "supports_cadre": dict(sorted(self.supports_cadre.items())),
            "rayon": self.rayon,
            "empreinte_train": self.empreinte_train,
            "nombre_phrases": self.nombre_phrases,
            "statut": "RELATIONS_DE_COOCCUPATION_NON_VALIDEES",
            "qualification": "INDUCTION_DE_CADRES_DEPUIS_TEXTE_BRUT",
        }


def _cadre(tokens: tuple[str, ...], position: int, rayon: int) -> str:
    gauche = [tokens[position-d] if position-d >= 0 else "<DEBUT>"
              for d in range(rayon, 0, -1)]
    droite = [tokens[position+d] if position+d < len(tokens) else "<FIN>"
              for d in range(1, rayon+1)]
    return json.dumps({"gauche": gauche, "droite": droite},
                      ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def apprendre_cadres(
    phrases_train: Iterable[str], *, rayon: int = 1,
    support_cadre_minimal: int = 2, formes_minimales: int = 2
) -> ModeleCadres:
    if type(rayon) is not int or not 1 <= rayon <= 3:
        raise ErreurP97("rayon_doit_etre_compris_entre_1_et_3")
    for nom, valeur in (("support_cadre_minimal", support_cadre_minimal),
                        ("formes_minimales", formes_minimales)):
        if type(valeur) is not int or valeur < 2:
            raise ErreurP97(nom + "_doit_etre_superieur_ou_egal_a_2")
    brutes = list(phrases_train)
    if len(brutes) < 2 or any(not isinstance(p, str) or not p.strip() for p in brutes):
        raise ErreurP97("au_moins_deux_phrases_non_vides_requises")
    tokenisees = tuple(sorted(set(tokeniser_phrase(p) for p in brutes)))
    if len(tokenisees) < 2:
        raise ErreurP97("au_moins_deux_phrases_distinctes_requises")

    formes = defaultdict(set)
    supports = defaultdict(set)
    for no, tokens in enumerate(tokenisees):
        for pos, forme in enumerate(tokens):
            cadre = _cadre(tokens, pos, rayon)
            formes[cadre].add(forme)
            supports[cadre].add(no)

    retenus = {
        cadre: tuple(sorted(lexique))
        for cadre, lexique in formes.items()
        if len(supports[cadre]) >= support_cadre_minimal
        and len(lexique) >= formes_minimales
    }
    return ModeleCadres(
        formes_par_cadre=dict(sorted(retenus.items())),
        supports_cadre={c: len(supports[c]) for c in retenus},
        rayon=rayon,
        empreinte_train=_hash(tokenisees),
        nombre_phrases=len(tokenisees),
    )


def proposer_relations(
    modele: ModeleCadres, *, cadres_communs_minimaux: int = 2
) -> list[dict]:
    if not isinstance(modele, ModeleCadres):
        raise ErreurP97("modele_p97_invalide")
    if type(cadres_communs_minimaux) is not int or cadres_communs_minimaux < 1:
        raise ErreurP97("cadres_communs_minimaux_invalide")
    cadres_par_forme = defaultdict(set)
    for cadre, lexique in modele.formes_par_cadre.items():
        for forme in lexique:
            cadres_par_forme[forme].add(cadre)
    formes = sorted(cadres_par_forme)
    propositions = []
    for i, a in enumerate(formes):
        for b in formes[i+1:]:
            communs = sorted(cadres_par_forme[a] & cadres_par_forme[b])
            if len(communs) < cadres_communs_minimaux:
                continue
            union = cadres_par_forme[a] | cadres_par_forme[b]
            score = len(communs) / len(union)
            propositions.append({
                "forme_a": a, "forme_b": b,
                "cadres_communs": len(communs),
                "cadres_a": len(cadres_par_forme[a]),
                "cadres_b": len(cadres_par_forme[b]),
                "jaccard_cadres": round(score, 6),
                "temoins": communs,
                "statut": "CANDIDAT_COOCCUPATION_DE_CADRE_NON_VALIDE",
            })
    return sorted(propositions, key=lambda x: (
        -x["jaccard_cadres"], -x["cadres_communs"], x["forme_a"], x["forme_b"]
    ))


def evaluer_transfert_cadres(
    modele: ModeleCadres, phrases_test: Iterable[str], *,
    cadres_communs_minimaux: int = 2
) -> dict:
    """Mesure la réapparition des paires dans TEST, sans réentraîner le modèle."""
    if not isinstance(modele, ModeleCadres):
        raise ErreurP97("modele_p97_invalide")
    if type(cadres_communs_minimaux) is not int or cadres_communs_minimaux < 1:
        raise ErreurP97("cadres_communs_minimaux_invalide")
    paires = proposer_relations(modele, cadres_communs_minimaux=cadres_communs_minimaux)
    brutes = list(phrases_test)
    if not brutes or any(not isinstance(p, str) or not p.strip() for p in brutes):
        raise ErreurP97("phrases_test_non_vides_requises")
    test = tuple(sorted(set(tokeniser_phrase(p) for p in brutes)))
    cadres_test = defaultdict(set)
    for no, tokens in enumerate(test):
        for pos, forme in enumerate(tokens):
            cadres_test[_cadre(tokens, pos, modele.rayon)].add(forme)
    observations = []
    for paire in paires:
        a, b = paire["forme_a"], paire["forme_b"]
        temoins = sorted(c for c, lexique in cadres_test.items() if a in lexique and b in lexique)
        observations.append({
            "forme_a": a, "forme_b": b,
            "cadres_communs_train": paire["cadres_communs"],
            "cadres_communs_test": len(temoins),
            "transfert_observe": bool(temoins),
            "temoins_test": temoins,
        })
    total = len(observations)
    transferts = sum(x["transfert_observe"] for x in observations)
    return {
        "schema": SCHEMA,
        "empreinte_test": _hash(test),
        "nombre_phrases_test": len(test),
        "paires_candidates_evaluees": total,
        "paires_reobservees": transferts,
        "taux_reobservation": round(transferts / total, 6) if total else None,
        "details": observations,
        "test_non_integre_au_modele": True,
        "decision_automatique": None,
        "qualification": "REAPPARITION_DE_CADRES; PAS_VALIDATION_SEMANTIQUE_OU_SYNTAXIQUE",
    }
