# -*- coding: utf-8 -*-
"""D5-P77 — robustesse du transfert sous changements de contexte et de construction.

Les classes P74 restent gelées sur un TRAIN unique. Plusieurs lots TEST séparés
sont évalués indépendamment par P76 : variation lexicale, longueur et construction.
Aucune classe n'est réinduite sur TEST et aucun label grammatical n'est utilisé.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
from pathlib import Path
import sys
from typing import Iterable, Mapping

_D5_DIR = Path(__file__).resolve().parent.parent
_P76_DIR = _D5_DIR / "d5_p76"
_P63_DIR = _D5_DIR / "d5_p63"
for _path in (_P76_DIR, _P63_DIR):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

from induction_cadre_surface import tokeniser_phrase
from transfert_classes_distributionnelles import (
    ErreurTransfertClasses,
    evaluer_transfert_classes,
)


class ErreurRobustesseClasses(ValueError):
    """Entrées incompatibles avec le protocole de robustesse P77."""


@dataclass(frozen=True)
class ResultatRobustesseClasses:
    empreinte_train: str
    conditions: tuple[dict, ...]
    nombre_conditions: int
    nombre_phrases_test_total: int
    graine_permutation: str
    seuil_similarite: float
    contextes_communs_minimaux: int

    def vers_dict(self) -> dict:
        return {
            "schema": "MEC-LLM-D5-P77-1",
            "empreinte_train": self.empreinte_train,
            "nombre_conditions": self.nombre_conditions,
            "nombre_phrases_test_total": self.nombre_phrases_test_total,
            "graine_permutation": self.graine_permutation,
            "seuil_similarite": self.seuil_similarite,
            "contextes_communs_minimaux": self.contextes_communs_minimaux,
            "conditions": list(self.conditions),
            "statut": "ROBUSTESSE_DE_TRANSFERT_SUR_CONDITIONS_SEPAREES",
            "limite": (
                "Les mesures portent sur la stabilité des contextes des classes "
                "gelées. Elles ne démontrent ni catégories grammaticales, ni sens, "
                "ni compréhension générale du français."
            ),
        }


def _normaliser(phrase: str) -> tuple[str, ...]:
    return tuple(tokeniser_phrase(phrase))


def _preparer_lot(
    phrases: Iterable[str],
    nom: str,
) -> tuple[list[str], set[tuple[str, ...]]]:
    uniques: dict[tuple[str, ...], str] = {}
    for phrase in phrases:
        if not isinstance(phrase, str) or not phrase.strip():
            raise ErreurRobustesseClasses(f"phrase_vide_ou_invalide:{nom}")
        tokens = _normaliser(phrase)
        if not tokens:
            raise ErreurRobustesseClasses(f"phrase_sans_token:{nom}")
        uniques.setdefault(tokens, " ".join(tokens))
    if len(uniques) < 2:
        raise ErreurRobustesseClasses(f"au_moins_deux_phrases_distinctes:{nom}")
    return list(uniques.values()), set(uniques)


def _empreinte(phrases: list[str]) -> str:
    brut = "\n".join(sorted(" ".join(_normaliser(p)) for p in phrases))
    return hashlib.sha256(brut.encode("utf-8")).hexdigest()


def _mesurer_lot(
    nom: str,
    phrases_train: list[str],
    phrases_brutes: list[str],
    phrases: list[str],
    vocabulaire_train: set[str],
    *,
    graine_permutation: str,
    seuil_similarite: float,
    contextes_communs_minimaux: int,
    support_forme_minimal: int,
    taille_classe_minimale: int,
) -> dict:
    try:
        transfert = evaluer_transfert_classes(
            phrases_train,
            phrases_brutes,
            graine_permutation=graine_permutation + ":" + nom,
            seuil_similarite=seuil_similarite,
            contextes_communs_minimaux=contextes_communs_minimaux,
            support_forme_minimal=support_forme_minimal,
            taille_classe_minimale=taille_classe_minimale,
        )
    except ErreurTransfertClasses as exc:
        raise ErreurRobustesseClasses(f"echec_transfert:{nom}:{exc}") from exc

    tous_tokens = [
        token
        for phrase in phrases_brutes
        for token in _normaliser(phrase)
    ]
    vocabulaire_test = set(tous_tokens)
    nouveaux = vocabulaire_test - vocabulaire_train
    longueurs = [len(_normaliser(phrase)) for phrase in phrases_brutes]
    details = list(transfert.paires_train)
    return {
        "condition": nom,
        "nombre_phrases_brutes": len(phrases_brutes),
        "nombre_phrases_distinctes": len(phrases),
        "longueur_min_tokens": min(longueurs),
        "longueur_max_tokens": max(longueurs),
        "longueur_moyenne_tokens": sum(longueurs) / len(longueurs),
        "vocabulaire_unique_test": len(vocabulaire_test),
        "vocabulaire_nouveau_vs_train": len(nouveaux),
        "proportion_vocabulaire_nouveau": (
            len(nouveaux) / len(vocabulaire_test) if vocabulaire_test else 0.0
        ),
        "nombre_paires_apprises_train": len(details),
        "nombre_paires_evaluables_test": transfert.nombre_paires_evaluables,
        "paires_non_couvertes_test": [
            list(paire) for paire in transfert.paires_non_couvertes_test
        ],
        "nombre_paires_transferees": transfert.nombre_paires_transferees,
        "taux_transfert": transfert.taux_transfert,
        "jaccard_test_moyen": transfert.jaccard_test_moyen,
        "nombre_paires_transferees_controle": (
            transfert.nombre_paires_transferees_controle
        ),
        "taux_transfert_controle": transfert.taux_transfert_controle,
        "ecart_taux_transfert": transfert.ecart_taux_transfert,
        "paires": details,
        "empreinte_test": transfert.empreinte_test,
        "empreinte_test_permute": transfert.empreinte_test_permute,
        "empreinte_train": transfert.empreinte_train,
        "statut": "MESURE_SUR_LOT_TEST_SEPARE",
    }


def evaluer_robustesse_classes(
    phrases_train: Iterable[str],
    jeux_test: Mapping[str, Iterable[str]],
    *,
    graine_permutation: str = "MEC-LLM-D5-P77-v1",
    seuil_similarite: float = 0.35,
    contextes_communs_minimaux: int = 2,
    support_forme_minimal: int = 2,
    taille_classe_minimale: int = 2,
) -> ResultatRobustesseClasses:
    """Évalue des classes TRAIN gelées sur plusieurs conditions TEST disjointes.

    Les noms de conditions servent uniquement à décrire les lots expérimentaux.
    Ils ne sont pas transmis à P74/P76. Chaque lot TEST est évalué séparément.
    """
    if not isinstance(graine_permutation, str) or not graine_permutation.strip():
        raise ErreurRobustesseClasses("graine_permutation_invalide")
    if not isinstance(jeux_test, Mapping) or len(jeux_test) < 2:
        raise ErreurRobustesseClasses("au_moins_deux_conditions_test_requises")

    train_brut = list(phrases_train)
    train, phrases_train_norm = _preparer_lot(train_brut, "train")
    vocabulaire_train = {
        token for phrase in train for token in _normaliser(phrase)
    }

    noms = list(jeux_test.keys())
    if any(not isinstance(nom, str) or not nom.strip() for nom in noms):
        raise ErreurRobustesseClasses("nom_condition_vide_ou_invalide")
    if len(set(noms)) != len(noms):
        raise ErreurRobustesseClasses("nom_condition_duplique")

    conditions = []
    phrases_test_vues: set[tuple[str, ...]] = set()
    empreinte_train_reference = None
    total_phrases = 0
    for nom in sorted(noms):
        lot_brut = list(jeux_test[nom])
        lot, lot_norm = _preparer_lot(lot_brut, nom)
        if lot_norm & phrases_train_norm:
            raise ErreurRobustesseClasses(f"fuite_train_test:{nom}")
        if lot_norm & phrases_test_vues:
            raise ErreurRobustesseClasses(f"fuite_entre_conditions_test:{nom}")
        phrases_test_vues.update(lot_norm)

        resultat = _mesurer_lot(
            nom,
            train,
            lot_brut,
            lot,
            vocabulaire_train,
            graine_permutation=graine_permutation,
            seuil_similarite=seuil_similarite,
            contextes_communs_minimaux=contextes_communs_minimaux,
            support_forme_minimal=support_forme_minimal,
            taille_classe_minimale=taille_classe_minimale,
        )
        if empreinte_train_reference is None:
            empreinte_train_reference = resultat["empreinte_train"]
        elif resultat["empreinte_train"] != empreinte_train_reference:
            raise ErreurRobustesseClasses("modele_train_non_constant_entre_conditions")
        conditions.append(resultat)
        total_phrases += len(lot_brut)

    if empreinte_train_reference is None:
        raise ErreurRobustesseClasses("aucune_condition_evaluee")

    return ResultatRobustesseClasses(
        empreinte_train=empreinte_train_reference,
        conditions=tuple(conditions),
        nombre_conditions=len(conditions),
        nombre_phrases_test_total=total_phrases,
        graine_permutation=graine_permutation,
        seuil_similarite=float(seuil_similarite),
        contextes_communs_minimaux=contextes_communs_minimaux,
    )
