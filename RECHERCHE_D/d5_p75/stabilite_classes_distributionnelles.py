# -*- coding: utf-8 -*-
"""D5-P75 — stabilité des classes distributionnelles et contrôle par permutation.

P74 est appliqué séparément à TRAIN et à TEST. TEST ne modifie jamais le
modèle TRAIN : une seconde induction indépendante sert uniquement à mesurer
si les mêmes paires réapparaissent. Un contrôle permute l'ordre des tokens
dans chaque phrase tout en conservant son sac de mots et sa longueur.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
from pathlib import Path
import sys
from typing import Iterable

_D5_DIR = Path(__file__).resolve().parent.parent
_P74_DIR = _D5_DIR / "d5_p74"
_P63_DIR = _D5_DIR / "d5_p63"
for _path in (_P74_DIR, _P63_DIR):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

from induction_cadre_surface import tokeniser_phrase
from induction_classes_distributionnelles import induire_classes_distributionnelles


class ErreurStabiliteClasses(ValueError):
    """Partitions ou paramètres invalides pour l'évaluation P75."""


@dataclass(frozen=True)
class ResultatStabiliteClasses:
    paires_train: tuple[tuple[str, str], ...]
    paires_test: tuple[tuple[str, str], ...]
    paires_stables: tuple[tuple[str, str], ...]
    paires_train_seulement: tuple[tuple[str, str], ...]
    paires_test_seulement: tuple[tuple[str, str], ...]
    jaccard_stabilite: float | None
    paires_controle_train: tuple[tuple[str, str], ...]
    paires_controle_test: tuple[tuple[str, str], ...]
    jaccard_controle_permute: float | None
    ecart_stabilite_sur_controle: float | None
    empreinte_train: str
    empreinte_test: str
    empreinte_controle_train: str
    empreinte_controle_test: str
    graine_permutation: str
    classes_train: tuple[dict, ...]
    classes_test: tuple[dict, ...]

    def vers_dict(self) -> dict:
        def convertir(paires):
            return [list(paire) for paire in paires]
        return {
            "paires_train": convertir(self.paires_train),
            "paires_test": convertir(self.paires_test),
            "paires_stables": convertir(self.paires_stables),
            "paires_train_seulement": convertir(self.paires_train_seulement),
            "paires_test_seulement": convertir(self.paires_test_seulement),
            "jaccard_stabilite": self.jaccard_stabilite,
            "paires_controle_train": convertir(self.paires_controle_train),
            "paires_controle_test": convertir(self.paires_controle_test),
            "jaccard_controle_permute": self.jaccard_controle_permute,
            "ecart_stabilite_sur_controle": self.ecart_stabilite_sur_controle,
            "empreinte_train": self.empreinte_train,
            "empreinte_test": self.empreinte_test,
            "empreinte_controle_train": self.empreinte_controle_train,
            "empreinte_controle_test": self.empreinte_controle_test,
            "graine_permutation": self.graine_permutation,
            "classes_train": list(self.classes_train),
            "classes_test": list(self.classes_test),
            "statut": "MESURE_DE_STABILITE_DISTRIBUTIONNELLE_SANS_VERITE_GRAMMATICALE",
            "limite": (
                "La réapparition de paires mesure une stabilité de contextes ; "
                "elle ne prouve ni l'exactitude d'une catégorie grammaticale, "
                "ni une signification commune."
            ),
        }


def _preparer(phrases: Iterable[str], nom: str) -> tuple[list[str], set[tuple[str, ...]]]:
    brutes = list(phrases)
    if len(brutes) < 2:
        raise ErreurStabiliteClasses(f"au_moins_deux_phrases_{nom}_requises")
    uniques: dict[tuple[str, ...], str] = {}
    for phrase in brutes:
        if not isinstance(phrase, str) or not phrase.strip():
            raise ErreurStabiliteClasses(f"phrase_{nom}_vide_ou_invalide")
        tokens = tokeniser_phrase(phrase)
        if not tokens:
            raise ErreurStabiliteClasses(f"phrase_{nom}_sans_token")
        uniques.setdefault(tokens, " ".join(tokens))
    if len(uniques) < 2:
        raise ErreurStabiliteClasses(f"au_moins_deux_phrases_distinctes_{nom}_requises")
    return list(uniques.values()), set(uniques)


def _paires_classes(classes: tuple[dict, ...]) -> tuple[tuple[str, str], ...]:
    paires = set()
    for classe in classes:
        formes = classe.get("formes", [])
        for i, a in enumerate(formes):
            for b in formes[i + 1:]:
                paires.add(tuple(sorted((a, b))))
    return tuple(sorted(paires))


def _jaccard_paires(
    paires_a: tuple[tuple[str, str], ...],
    paires_b: tuple[tuple[str, str], ...],
) -> float | None:
    a, b = set(paires_a), set(paires_b)
    union = a | b
    if not union:
        return None
    return len(a & b) / len(union)


def _permuter_ordre(phrases: list[str], graine: str) -> list[str]:
    """Permute les positions de chaque phrase, avec une permutation stable."""
    resultat = []
    for phrase in phrases:
        tokens = tokeniser_phrase(phrase)
        cle_phrase = " ".join(tokens)
        ordonnes = sorted(
            enumerate(tokens),
            key=lambda element: hashlib.sha256(
                (
                    graine + "\0" + cle_phrase + "\0"
                    + str(element[0]) + "\0" + element[1]
                ).encode("utf-8")
            ).hexdigest(),
        )
        resultat.append(" ".join(token for _, token in ordonnes))
    return resultat


def evaluer_stabilite_classes(
    phrases_train: Iterable[str],
    phrases_test: Iterable[str],
    *,
    graine_permutation: str = "MEC-LLM-D5-P75-v1",
    seuil_similarite: float = 0.35,
    contextes_communs_minimaux: int = 2,
    support_forme_minimal: int = 2,
    taille_classe_minimale: int = 2,
) -> ResultatStabiliteClasses:
    """Mesure l'accord des paires induites séparément sur TRAIN et TEST.

    Les listes doivent provenir de partitions préalablement séparées par
    document (par exemple P71). Le module refuse les phrases normalisées
    identiques entre les partitions.
    """
    if not isinstance(graine_permutation, str) or not graine_permutation.strip():
        raise ErreurStabiliteClasses("graine_permutation_invalide")

    train, normalisees_train = _preparer(phrases_train, "train")
    test, normalisees_test = _preparer(phrases_test, "test")
    if normalisees_train & normalisees_test:
        raise ErreurStabiliteClasses("fuite_phrase_identique_train_test")

    resultat_train = induire_classes_distributionnelles(
        train,
        seuil_similarite=seuil_similarite,
        contextes_communs_minimaux=contextes_communs_minimaux,
        support_forme_minimal=support_forme_minimal,
        taille_classe_minimale=taille_classe_minimale,
    )
    resultat_test = induire_classes_distributionnelles(
        test,
        seuil_similarite=seuil_similarite,
        contextes_communs_minimaux=contextes_communs_minimaux,
        support_forme_minimal=support_forme_minimal,
        taille_classe_minimale=taille_classe_minimale,
    )
    paires_train = _paires_classes(resultat_train.classes)
    paires_test = _paires_classes(resultat_test.classes)
    ensemble_train, ensemble_test = set(paires_train), set(paires_test)
    stables = tuple(sorted(ensemble_train & ensemble_test))
    train_seulement = tuple(sorted(ensemble_train - ensemble_test))
    test_seulement = tuple(sorted(ensemble_test - ensemble_train))
    jaccard_reel = _jaccard_paires(paires_train, paires_test)

    train_permute = _permuter_ordre(train, graine_permutation)
    test_permute = _permuter_ordre(test, graine_permutation)
    resultat_controle_train = induire_classes_distributionnelles(
        train_permute,
        seuil_similarite=seuil_similarite,
        contextes_communs_minimaux=contextes_communs_minimaux,
        support_forme_minimal=support_forme_minimal,
        taille_classe_minimale=taille_classe_minimale,
    )
    resultat_controle_test = induire_classes_distributionnelles(
        test_permute,
        seuil_similarite=seuil_similarite,
        contextes_communs_minimaux=contextes_communs_minimaux,
        support_forme_minimal=support_forme_minimal,
        taille_classe_minimale=taille_classe_minimale,
    )
    paires_controle_train = _paires_classes(resultat_controle_train.classes)
    paires_controle_test = _paires_classes(resultat_controle_test.classes)
    jaccard_controle = _jaccard_paires(
        paires_controle_train, paires_controle_test
    )
    ecart = (
        jaccard_reel - jaccard_controle
        if jaccard_reel is not None and jaccard_controle is not None
        else None
    )

    return ResultatStabiliteClasses(
        paires_train=paires_train,
        paires_test=paires_test,
        paires_stables=stables,
        paires_train_seulement=train_seulement,
        paires_test_seulement=test_seulement,
        jaccard_stabilite=jaccard_reel,
        paires_controle_train=paires_controle_train,
        paires_controle_test=paires_controle_test,
        jaccard_controle_permute=jaccard_controle,
        ecart_stabilite_sur_controle=ecart,
        empreinte_train=resultat_train.empreinte_train,
        empreinte_test=resultat_test.empreinte_train,
        empreinte_controle_train=resultat_controle_train.empreinte_train,
        empreinte_controle_test=resultat_controle_test.empreinte_train,
        graine_permutation=graine_permutation,
        classes_train=resultat_train.classes,
        classes_test=resultat_test.classes,
    )
