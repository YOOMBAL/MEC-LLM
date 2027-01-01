# -*- coding: utf-8 -*-
"""D5-P74 — induction prudente de classes distributionnelles candidates.

Le système reçoit uniquement des phrases TRAIN brutes. Il construit des profils
de contextes gauche/droite et regroupe les formes dont les profils sont proches.
Les groupes sont des hypothèses de distribution, jamais des étiquettes POS,
des significations ou des règles grammaticales validées.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
from pathlib import Path
import sys
from typing import Iterable

_D5_DIR = Path(__file__).resolve().parent.parent
_P63_DIR = _D5_DIR / "d5_p63"
if str(_P63_DIR) not in sys.path:
    sys.path.insert(0, str(_P63_DIR))

from induction_cadre_surface import tokeniser_phrase


class ErreurInductionClasses(ValueError):
    """Corpus ou paramètres invalides pour l'induction distributionnelle."""


@dataclass(frozen=True)
class ResultatInductionClasses:
    classes: tuple[dict, ...]
    paires_candidates: tuple[dict, ...]
    profils: dict[str, tuple[str, ...]]
    frequences_phrases: dict[str, int]
    nombre_phrases_train: int
    nombre_phrases_distinctes: int
    empreinte_train: str
    seuil_similarite: float
    contextes_communs_minimaux: int
    support_forme_minimal: int

    def vers_dict(self) -> dict:
        return {
            "classes": list(self.classes),
            "paires_candidates": list(self.paires_candidates),
            "profils": {mot: list(ctx) for mot, ctx in sorted(self.profils.items())},
            "frequences_phrases": dict(sorted(self.frequences_phrases.items())),
            "nombre_phrases_train": self.nombre_phrases_train,
            "nombre_phrases_distinctes": self.nombre_phrases_distinctes,
            "empreinte_train": self.empreinte_train,
            "seuil_similarite": self.seuil_similarite,
            "contextes_communs_minimaux": self.contextes_communs_minimaux,
            "support_forme_minimal": self.support_forme_minimal,
            "statut": "HYPOTHESES_DISTRIBUTIONNELLES_A_VALIDER",
            "limite": (
                "Une proximité de contextes ne prouve ni une catégorie grammaticale, "
                "ni une signification commune, ni une règle générale du français."
            ),
        }


def _valider_parametres(
    seuil_similarite: float,
    contextes_communs_minimaux: int,
    support_forme_minimal: int,
    taille_classe_minimale: int,
) -> None:
    if isinstance(seuil_similarite, bool) or not isinstance(seuil_similarite, (int, float)):
        raise ErreurInductionClasses("seuil_similarite_invalide")
    if not 0.0 <= seuil_similarite <= 1.0:
        raise ErreurInductionClasses("seuil_similarite_hors_limites")
    for nom, valeur, minimum in (
        ("contextes_communs_minimaux", contextes_communs_minimaux, 1),
        ("support_forme_minimal", support_forme_minimal, 1),
        ("taille_classe_minimale", taille_classe_minimale, 2),
    ):
        if type(valeur) is not int or valeur < minimum:
            raise ErreurInductionClasses(f"{nom}_invalide")


def _jaccard(a: set[str], b: set[str]) -> float:
    union = a | b
    return len(a & b) / len(union) if union else 0.0


def _construire_profils(
    phrases: list[tuple[str, ...]],
) -> tuple[dict[str, set[str]], dict[str, int]]:
    profils: dict[str, set[str]] = {}
    frequences: dict[str, int] = {}
    for tokens in phrases:
        formes_dans_phrase = set(tokens)
        for forme in formes_dans_phrase:
            frequences[forme] = frequences.get(forme, 0) + 1
        for position, forme in enumerate(tokens):
            contexte = profils.setdefault(forme, set())
            gauche = tokens[position - 1] if position > 0 else "<DEBUT>"
            droite = tokens[position + 1] if position + 1 < len(tokens) else "<FIN>"
            contexte.add("GAUCHE:" + gauche)
            contexte.add("DROITE:" + droite)
    return profils, frequences


def _comparer_formes(
    forme_a: str,
    forme_b: str,
    profils: dict[str, set[str]],
    *,
    seuil_similarite: float,
    contextes_communs_minimaux: int,
) -> dict | None:
    a, b = profils[forme_a], profils[forme_b]
    communs = sorted(a & b)
    score = _jaccard(a, b)
    if len(communs) < contextes_communs_minimaux or score < seuil_similarite:
        return None
    return {
        "forme_a": forme_a,
        "forme_b": forme_b,
        "similarite_jaccard": score,
        "nombre_contextes_communs": len(communs),
        "contextes_communs": communs,
        "statut": "PAIRE_DISTRIBUTIONNELLE_CANDIDATE",
    }


def _regrouper_completement(
    formes: list[str],
    profils: dict[str, set[str]],
    *,
    seuil_similarite: float,
    contextes_communs_minimaux: int,
    taille_classe_minimale: int,
) -> list[dict]:
    """Regroupement hiérarchique complet : chaque paire interne doit convenir.

    Cette contrainte limite les fusions par simple chaîne A~B~C lorsque A et C
    ne partagent pas eux-mêmes suffisamment de contextes.
    """
    groupes: list[set[str]] = [{forme} for forme in formes]
    while True:
        fusions = []
        for i, groupe_a in enumerate(groupes):
            for j in range(i + 1, len(groupes)):
                groupe_b = groupes[j]
                comparaisons = []
                compatible = True
                for forme_a in sorted(groupe_a):
                    for forme_b in sorted(groupe_b):
                        paire = _comparer_formes(
                            forme_a,
                            forme_b,
                            profils,
                            seuil_similarite=seuil_similarite,
                            contextes_communs_minimaux=contextes_communs_minimaux,
                        )
                        if paire is None:
                            compatible = False
                            break
                        comparaisons.append(paire)
                    if not compatible:
                        break
                if compatible:
                    score_minimal = min(p["similarite_jaccard"] for p in comparaisons)
                    union = tuple(sorted(groupe_a | groupe_b))
                    # Tri déterministe : meilleure similarité minimale,
                    # puis noms lexicographiques des classes.
                    fusions.append((-score_minimal, union, i, j, comparaisons))
        if not fusions:
            break
        fusions.sort(key=lambda item: (item[0], item[1]))
        _, _, i, j, _ = fusions[0]
        fusion = groupes[i] | groupes[j]
        groupes = [
            groupe for index, groupe in enumerate(groupes)
            if index not in (i, j)
        ]
        groupes.append(fusion)
        groupes.sort(key=lambda groupe: tuple(sorted(groupe)))

    resultats = []
    for groupe in groupes:
        formes_groupe = tuple(sorted(groupe))
        if len(formes_groupe) < taille_classe_minimale:
            continue
        paires = []
        for i, forme_a in enumerate(formes_groupe):
            for forme_b in formes_groupe[i + 1:]:
                paire = _comparer_formes(
                    forme_a,
                    forme_b,
                    profils,
                    seuil_similarite=seuil_similarite,
                    contextes_communs_minimaux=contextes_communs_minimaux,
                )
                if paire is None:
                    raise ErreurInductionClasses("incoherence_regroupement_complet")
                paires.append(paire)
        resultats.append({
            "formes": list(formes_groupe),
            "nombre_formes": len(formes_groupe),
            "similarite_minimale_interne": min(
                paire["similarite_jaccard"] for paire in paires
            ),
            "paires_internes": paires,
            "statut": "CLASSE_DISTRIBUTIONNELLE_CANDIDATE_A_VALIDER",
        })
    resultats.sort(
        key=lambda classe: (
            -classe["similarite_minimale_interne"],
            tuple(classe["formes"]),
        )
    )
    return resultats


def induire_classes_distributionnelles(
    phrases_train: Iterable[str],
    *,
    seuil_similarite: float = 0.35,
    contextes_communs_minimaux: int = 2,
    support_forme_minimal: int = 2,
    taille_classe_minimale: int = 2,
) -> ResultatInductionClasses:
    """Propose des groupes de formes ayant des contextes gauche/droite proches.

    L'inducteur ne reçoit ni lexique, ni POS, ni annotations de paires, ni
    catégories cibles. Le support compte les phrases TRAIN distinctes qui
    contiennent une forme, pas le nombre de répétitions dans une phrase.
    """
    _valider_parametres(
        seuil_similarite,
        contextes_communs_minimaux,
        support_forme_minimal,
        taille_classe_minimale,
    )
    brutes = list(phrases_train)
    if len(brutes) < 2:
        raise ErreurInductionClasses("au_moins_deux_phrases_train_requises")

    uniques: dict[tuple[str, ...], None] = {}
    for phrase in brutes:
        if not isinstance(phrase, str) or not phrase.strip():
            raise ErreurInductionClasses("phrase_train_vide_ou_invalide")
        tokens = tokeniser_phrase(phrase)
        if tokens:
            uniques.setdefault(tokens, None)
    phrases = sorted(uniques)
    if len(phrases) < 2:
        raise ErreurInductionClasses("au_moins_deux_phrases_distinctes_requises")

    profils_bruts, frequences_brutes = _construire_profils(phrases)
    formes_eligibles = sorted(
        forme for forme, frequence in frequences_brutes.items()
        if frequence >= support_forme_minimal
        and len(profils_bruts[forme]) >= contextes_communs_minimaux
    )

    paires = []
    for index, forme_a in enumerate(formes_eligibles):
        for forme_b in formes_eligibles[index + 1:]:
            paire = _comparer_formes(
                forme_a,
                forme_b,
                profils_bruts,
                seuil_similarite=seuil_similarite,
                contextes_communs_minimaux=contextes_communs_minimaux,
            )
            if paire is not None:
                paires.append(paire)
    paires.sort(
        key=lambda paire: (
            -paire["similarite_jaccard"],
            -paire["nombre_contextes_communs"],
            paire["forme_a"],
            paire["forme_b"],
        )
    )

    classes = _regrouper_completement(
        formes_eligibles,
        profils_bruts,
        seuil_similarite=seuil_similarite,
        contextes_communs_minimaux=contextes_communs_minimaux,
        taille_classe_minimale=taille_classe_minimale,
    )

    empreinte_source = "\n".join(" ".join(tokens) for tokens in phrases)
    empreinte = hashlib.sha256(empreinte_source.encode("utf-8")).hexdigest()
    return ResultatInductionClasses(
        classes=tuple(classes),
        paires_candidates=tuple(paires),
        profils={
            forme: tuple(sorted(contexte))
            for forme, contexte in sorted(profils_bruts.items())
        },
        frequences_phrases=dict(sorted(frequences_brutes.items())),
        nombre_phrases_train=len(brutes),
        nombre_phrases_distinctes=len(phrases),
        empreinte_train=empreinte,
        seuil_similarite=float(seuil_similarite),
        contextes_communs_minimaux=contextes_communs_minimaux,
        support_forme_minimal=support_forme_minimal,
    )
