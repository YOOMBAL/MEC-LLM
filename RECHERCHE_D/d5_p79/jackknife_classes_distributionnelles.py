# -*- coding: utf-8 -*-
"""D5-P79 — sensibilité des classes P74 par retrait unitaire de phrase.

Le modèle complet est comparé à des modèles réinduits après retrait, un par un,
de chaque phrase TRAIN distincte. Il s'agit d'un diagnostic de sensibilité
interne au TRAIN, pas d'une validation indépendante ou d'un test externe.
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


class ErreurJackknifeClasses(ValueError):
    """Entrée invalide pour le diagnostic de retrait unitaire P79."""


@dataclass(frozen=True)
class ResultatJackknifeClasses:
    empreinte_train_complet: str
    nombre_phrases_train_brutes: int
    nombre_phrases_train_distinctes: int
    nombre_paires_completes: int
    paires_completes: tuple[tuple[str, str], ...]
    resultats_retraits: tuple[dict, ...]
    retention_par_paire: tuple[dict, ...]
    taux_retention_global: float | None
    jaccard_moyen_retraits: float | None
    pire_jaccard_retrait: float | None
    seuil_retention_minimal: float

    def vers_dict(self) -> dict:
        return {
            "schema": "MEC-LLM-D5-P79-1",
            "empreinte_train_complet": self.empreinte_train_complet,
            "nombre_phrases_train_brutes": self.nombre_phrases_train_brutes,
            "nombre_phrases_train_distinctes": self.nombre_phrases_train_distinctes,
            "nombre_paires_completes": self.nombre_paires_completes,
            "paires_completes": [list(p) for p in self.paires_completes],
            "resultats_retraits": list(self.resultats_retraits),
            "retention_par_paire": list(self.retention_par_paire),
            "taux_retention_global": self.taux_retention_global,
            "jaccard_moyen_retraits": self.jaccard_moyen_retraits,
            "pire_jaccard_retrait": self.pire_jaccard_retrait,
            "seuil_retention_minimal": self.seuil_retention_minimal,
            "statut": "DIAGNOSTIC_DE_SENSIBILITE_INTERNE_PAR_RETRAIT_UNITAIRE",
            "limite": (
                "Les partitions de retrait partagent presque toutes leurs phrases "
                "avec le TRAIN complet. Ce diagnostic mesure une sensibilité interne, "
                "pas une généralisation indépendante ni une vérité grammaticale."
            ),
        }


def _preparer(phrases: Iterable[str]) -> tuple[list[str], int]:
    brutes = list(phrases)
    if len(brutes) < 3:
        raise ErreurJackknifeClasses(
            "au_moins_trois_phrases_train_requises"
        )
    uniques: dict[tuple[str, ...], str] = {}
    for phrase in brutes:
        if not isinstance(phrase, str) or not phrase.strip():
            raise ErreurJackknifeClasses("phrase_train_vide_ou_invalide")
        tokens = tuple(tokeniser_phrase(phrase))
        if tokens:
            uniques.setdefault(tokens, " ".join(tokens))
    if len(uniques) < 3:
        raise ErreurJackknifeClasses(
            "au_moins_trois_phrases_distinctes_requises"
        )
    return [uniques[tokens] for tokens in sorted(uniques)], len(brutes)


def _paires(classes: tuple[dict, ...]) -> tuple[tuple[str, str], ...]:
    resultat = set()
    for classe in classes:
        formes = classe.get("formes", [])
        for index, forme_a in enumerate(formes):
            for forme_b in formes[index + 1:]:
                resultat.add(tuple(sorted((forme_a, forme_b))))
    return tuple(sorted(resultat))


def _jaccard(
    paires_a: set[tuple[str, str]],
    paires_b: set[tuple[str, str]],
) -> float | None:
    union = paires_a | paires_b
    if not union:
        return None
    return len(paires_a & paires_b) / len(union)


def evaluer_sensibilite_retrait_unitaire(
    phrases_train: Iterable[str],
    *,
    seuil_retention_minimal: float = 0.8,
    seuil_similarite: float = 0.35,
    contextes_communs_minimaux: int = 2,
    support_forme_minimal: int = 2,
    taille_classe_minimale: int = 2,
) -> ResultatJackknifeClasses:
    """Retire chaque phrase distincte puis réinduit P74 sur les phrases restantes."""
    if (
        isinstance(seuil_retention_minimal, bool)
        or not isinstance(seuil_retention_minimal, (int, float))
        or not 0.0 <= seuil_retention_minimal <= 1.0
    ):
        raise ErreurJackknifeClasses("seuil_retention_invalide")

    phrases, nombre_brut = _preparer(phrases_train)
    try:
        modele_complet = induire_classes_distributionnelles(
            phrases,
            seuil_similarite=seuil_similarite,
            contextes_communs_minimaux=contextes_communs_minimaux,
            support_forme_minimal=support_forme_minimal,
            taille_classe_minimale=taille_classe_minimale,
        )
    except ValueError as exc:
        raise ErreurJackknifeClasses(f"induction_complete_invalide:{exc}") from exc

    paires_completes = _paires(modele_complet.classes)
    ensemble_complet = set(paires_completes)
    resultats_retraits = []
    paires_par_retrait: list[set[tuple[str, str]]] = []
    jaccards = []

    for index, phrase_retiree in enumerate(phrases):
        lot_reduit = phrases[:index] + phrases[index + 1:]
        try:
            modele_reduit = induire_classes_distributionnelles(
                lot_reduit,
                seuil_similarite=seuil_similarite,
                contextes_communs_minimaux=contextes_communs_minimaux,
                support_forme_minimal=support_forme_minimal,
                taille_classe_minimale=taille_classe_minimale,
            )
        except ValueError as exc:
            raise ErreurJackknifeClasses(
                f"induction_retrait_invalide:{index}:{exc}"
            ) from exc

        paires_reduites = set(_paires(modele_reduit.classes))
        paires_par_retrait.append(paires_reduites)
        communes = sorted(ensemble_complet & paires_reduites)
        perdues = sorted(ensemble_complet - paires_reduites)
        nouvelles = sorted(paires_reduites - ensemble_complet)
        jaccard = _jaccard(ensemble_complet, paires_reduites)
        if jaccard is not None:
            jaccards.append(jaccard)

        empreinte_phrase_retiree = hashlib.sha256(
            phrase_retiree.encode("utf-8")
        ).hexdigest()
        resultats_retraits.append({
            "index_retrait_deterministe": index,
            "empreinte_phrase_retiree_sha256": empreinte_phrase_retiree,
            "nombre_paires_reduites": len(paires_reduites),
            "paires_conservees": [list(p) for p in communes],
            "paires_perdues": [list(p) for p in perdues],
            "paires_nouvelles_apres_retrait": [list(p) for p in nouvelles],
            "jaccard_vs_modele_complet": jaccard,
            "statut": (
                "TOUTES_LES_PAIRES_CONSERVEES"
                if not perdues and not nouvelles
                else "MODELE_SENSIBLE_AU_RETRAIT"
            ),
        })

    retention_par_paire = []
    for paire in paires_completes:
        conservee = sum(paire in lot for lot in paires_par_retrait)
        taux = conservee / len(paires_par_retrait)
        retention_par_paire.append({
            "forme_a": paire[0],
            "forme_b": paire[1],
            "nombre_retraits_avec_paire": conservee,
            "nombre_retraits_total": len(paires_par_retrait),
            "taux_retention": taux,
            "statut": (
                "ROBUSTE_AU_RETRAIT_UNITAIRE"
                if taux >= seuil_retention_minimal
                else "SENSIBLE_AU_RETRAIT_UNITAIRE"
            ),
        })

    total_paires_possibles = len(paires_completes) * len(paires_par_retrait)
    total_paires_conservees = sum(
        len(ensemble_complet & lot) for lot in paires_par_retrait
    )
    taux_global = (
        total_paires_conservees / total_paires_possibles
        if total_paires_possibles
        else None
    )

    return ResultatJackknifeClasses(
        empreinte_train_complet=modele_complet.empreinte_train,
        nombre_phrases_train_brutes=nombre_brut,
        nombre_phrases_train_distinctes=len(phrases),
        nombre_paires_completes=len(paires_completes),
        paires_completes=paires_completes,
        resultats_retraits=tuple(resultats_retraits),
        retention_par_paire=tuple(retention_par_paire),
        taux_retention_global=taux_global,
        jaccard_moyen_retraits=(
            sum(jaccards) / len(jaccards) if jaccards else None
        ),
        pire_jaccard_retrait=min(jaccards) if jaccards else None,
        seuil_retention_minimal=float(seuil_retention_minimal),
    )
