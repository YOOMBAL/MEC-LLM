# -*- coding: utf-8 -*-
"""D5-P76 — transfert de classes P74 gelées vers un TEST tenu à part.

Contrairement à P75, P76 ne réinduit aucune classe sur TEST. Les classes sont
apprises une seule fois sur TRAIN, puis leurs paires internes sont évaluées
dans les contextes TEST. Un contrôle permuté est évalué sans modifier TRAIN.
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


class ErreurTransfertClasses(ValueError):
    """Partitions ou paramètres invalides pour le transfert P76."""


@dataclass(frozen=True)
class ResultatTransfertClasses:
    classes_train_gelées: tuple[dict, ...]
    paires_train: tuple[dict, ...]
    paires_non_couvertes_test: tuple[tuple[str, str], ...]
    nombre_paires_evaluables: int
    nombre_paires_transferees: int
    taux_transfert: float | None
    jaccard_test_moyen: float | None
    nombre_paires_transferees_controle: int
    taux_transfert_controle: float | None
    jaccard_controle_moyen: float | None
    ecart_taux_transfert: float | None
    empreinte_train: str
    empreinte_test: str
    empreinte_test_permute: str
    graine_permutation: str
    seuil_similarite: float
    contextes_communs_minimaux: int

    def vers_dict(self) -> dict:
        return {
            "classes_train_gelées": list(self.classes_train_gelées),
            "paires_train": list(self.paires_train),
            "paires_non_couvertes_test": [
                list(paire) for paire in self.paires_non_couvertes_test
            ],
            "nombre_paires_evaluables": self.nombre_paires_evaluables,
            "nombre_paires_transferees": self.nombre_paires_transferees,
            "taux_transfert": self.taux_transfert,
            "jaccard_test_moyen": self.jaccard_test_moyen,
            "nombre_paires_transferees_controle": self.nombre_paires_transferees_controle,
            "taux_transfert_controle": self.taux_transfert_controle,
            "jaccard_controle_moyen": self.jaccard_controle_moyen,
            "ecart_taux_transfert": self.ecart_taux_transfert,
            "empreinte_train": self.empreinte_train,
            "empreinte_test": self.empreinte_test,
            "empreinte_test_permute": self.empreinte_test_permute,
            "graine_permutation": self.graine_permutation,
            "seuil_similarite": self.seuil_similarite,
            "contextes_communs_minimaux": self.contextes_communs_minimaux,
            "statut": "TRANSFERT_DE_CLASSES_GELEES_MESURE_SANS_ANNOTATION",
            "limite": (
                "Un transfert de contextes ne valide pas une catégorie grammaticale, "
                "une fonction syntaxique ou une signification."
            ),
        }


def _preparer(phrases: Iterable[str], nom: str) -> tuple[list[str], set[tuple[str, ...]]]:
    uniques: dict[tuple[str, ...], str] = {}
    for phrase in phrases:
        if not isinstance(phrase, str) or not phrase.strip():
            raise ErreurTransfertClasses(f"phrase_{nom}_vide_ou_invalide")
        tokens = tokeniser_phrase(phrase)
        if not tokens:
            raise ErreurTransfertClasses(f"phrase_{nom}_sans_token")
        uniques.setdefault(tokens, " ".join(tokens))
    if len(uniques) < 2:
        raise ErreurTransfertClasses(f"au_moins_deux_phrases_distinctes_{nom}_requises")
    return list(uniques.values()), set(uniques)


def _profils(phrases: list[str]) -> tuple[dict[str, set[str]], dict[str, int], str]:
    contextes: dict[str, set[str]] = {}
    frequences: dict[str, int] = {}
    normalisees = []
    for phrase in phrases:
        tokens = tokeniser_phrase(phrase)
        normalisees.append(" ".join(tokens))
        for forme in set(tokens):
            frequences[forme] = frequences.get(forme, 0) + 1
        for i, forme in enumerate(tokens):
            profil = contextes.setdefault(forme, set())
            gauche = tokens[i - 1] if i else "<DEBUT>"
            droite = tokens[i + 1] if i + 1 < len(tokens) else "<FIN>"
            profil.add("GAUCHE:" + gauche)
            profil.add("DROITE:" + droite)
    empreinte = hashlib.sha256(
        "\n".join(sorted(normalisees)).encode("utf-8")
    ).hexdigest()
    return contextes, frequences, empreinte


def _paires_gelées(classes: tuple[dict, ...]) -> list[dict]:
    resultat = []
    for classe in classes:
        for paire in classe.get("paires_internes", []):
            resultat.append({
                "forme_a": paire["forme_a"],
                "forme_b": paire["forme_b"],
                "similarite_train": paire["similarite_jaccard"],
                "contextes_communs_train": paire["contextes_communs"],
            })
    resultat.sort(key=lambda p: (p["forme_a"], p["forme_b"]))
    return resultat


def _permuter_ordre(phrases: list[str], graine: str) -> list[str]:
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


def _evaluer_paires(
    paires: list[dict],
    profils: dict[str, set[str]],
    frequences: dict[str, int],
    *,
    seuil_similarite: float,
    contextes_communs_minimaux: int,
) -> tuple[list[dict], list[tuple[str, str]], int, float | None]:
    details = []
    non_couvertes = []
    scores = []
    transferees = 0
    evaluables = 0
    for paire in paires:
        a, b = paire["forme_a"], paire["forme_b"]
        cle = (a, b)
        if a not in profils or b not in profils:
            non_couvertes.append(cle)
            details.append({
                **paire,
                "statut_test": "FORME_ABSENTE_TEST",
                "similarite_test": None,
                "contextes_communs_test": [],
            })
            continue
        communs = sorted(profils[a] & profils[b])
        union = profils[a] | profils[b]
        score = len(communs) / len(union) if union else 0.0
        support_ok = frequences.get(a, 0) >= 1 and frequences.get(b, 0) >= 1
        transfert = (
            support_ok
            and len(communs) >= contextes_communs_minimaux
            and score >= seuil_similarite
        )
        evaluables += 1
        scores.append(score)
        if transfert:
            transferees += 1
        details.append({
            **paire,
            "similarite_test": score,
            "contextes_communs_test": communs,
            "support_phrases_test_a": frequences.get(a, 0),
            "support_phrases_test_b": frequences.get(b, 0),
            "statut_test": "TRANSFERT_CONTEXTUEL_REPRODUIT" if transfert
                else "TRANSFERT_CONTEXTUEL_NON_REPRODUIT",
        })
    moyenne = sum(scores) / len(scores) if scores else None
    return details, non_couvertes, transferees, moyenne


def evaluer_transfert_classes(
    phrases_train: Iterable[str],
    phrases_test: Iterable[str],
    *,
    graine_permutation: str = "MEC-LLM-D5-P76-v1",
    seuil_similarite: float = 0.35,
    contextes_communs_minimaux: int = 2,
    support_forme_minimal: int = 2,
    taille_classe_minimale: int = 2,
) -> ResultatTransfertClasses:
    """Induit uniquement sur TRAIN, puis évalue les paires gelées sur TEST."""
    if not isinstance(graine_permutation, str) or not graine_permutation.strip():
        raise ErreurTransfertClasses("graine_permutation_invalide")

    train, normalisees_train = _preparer(phrases_train, "train")
    test, normalisees_test = _preparer(phrases_test, "test")
    if normalisees_train & normalisees_test:
        raise ErreurTransfertClasses("fuite_phrase_identique_train_test")

    modele_train = induire_classes_distributionnelles(
        train,
        seuil_similarite=seuil_similarite,
        contextes_communs_minimaux=contextes_communs_minimaux,
        support_forme_minimal=support_forme_minimal,
        taille_classe_minimale=taille_classe_minimale,
    )
    paires = _paires_gelées(modele_train.classes)

    profils_test, frequences_test, empreinte_test = _profils(test)
    details, non_couvertes, transferees, moyenne = _evaluer_paires(
        paires,
        profils_test,
        frequences_test,
        seuil_similarite=seuil_similarite,
        contextes_communs_minimaux=contextes_communs_minimaux,
    )
    evaluables = sum(1 for detail in details if detail["similarite_test"] is not None)
    taux = transferees / evaluables if evaluables else None

    test_permute = _permuter_ordre(test, graine_permutation)
    profils_permute, frequences_permute, empreinte_permute = _profils(test_permute)
    _, _, transferees_controle, moyenne_controle = _evaluer_paires(
        paires,
        profils_permute,
        frequences_permute,
        seuil_similarite=seuil_similarite,
        contextes_communs_minimaux=contextes_communs_minimaux,
    )
    taux_controle = (
        transferees_controle / evaluables if evaluables else None
    )
    ecart = taux - taux_controle if taux is not None and taux_controle is not None else None

    return ResultatTransfertClasses(
        classes_train_gelées=tuple(modele_train.classes),
        paires_train=tuple(details),
        paires_non_couvertes_test=tuple(non_couvertes),
        nombre_paires_evaluables=evaluables,
        nombre_paires_transferees=transferees,
        taux_transfert=taux,
        jaccard_test_moyen=moyenne,
        nombre_paires_transferees_controle=transferees_controle,
        taux_transfert_controle=taux_controle,
        jaccard_controle_moyen=moyenne_controle,
        ecart_taux_transfert=ecart,
        empreinte_train=modele_train.empreinte_train,
        empreinte_test=empreinte_test,
        empreinte_test_permute=empreinte_permute,
        graine_permutation=graine_permutation,
        seuil_similarite=float(seuil_similarite),
        contextes_communs_minimaux=contextes_communs_minimaux,
    )
