# -*- coding: utf-8 -*-
"""D5-P78 — audit de l'hétérogénéité des contextes des formes candidates.

P78 n'apprend pas de nouvelles classes et ne modifie pas celles de P74.
Il mesure la diversité des contextes observés pour chaque forme et signale
les formes à réexaminer. Une diversité élevée n'est pas une preuve de
polysémie ou d'homonymie : ce n'est qu'un indicateur distributionnel.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
import math
from typing import Iterable

from pathlib import Path
import sys

_D5_DIR = Path(__file__).resolve().parent.parent
_P74_DIR = _D5_DIR / "d5_p74"
_P63_DIR = _D5_DIR / "d5_p63"
for _path in (_P74_DIR, _P63_DIR):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

from induction_cadre_surface import tokeniser_phrase
from induction_classes_distributionnelles import induire_classes_distributionnelles


class ErreurAuditHeterogeneite(ValueError):
    """Entrée invalide pour l'audit contextuel P78."""


@dataclass(frozen=True)
class ResultatAuditHeterogeneite:
    empreinte_train: str
    nombre_phrases_train: int
    nombre_phrases_distinctes: int
    classes_originales: tuple[dict, ...]
    formes_auditees: tuple[dict, ...]
    classes_auditees: tuple[dict, ...]
    nombre_formes_heterogenes: int
    seuil_entropie: float
    support_phrases_minimal: int
    occurrences_minimales: int
    contextes_minimaux: int

    def vers_dict(self) -> dict:
        return {
            "schema": "MEC-LLM-D5-P78-1",
            "empreinte_train": self.empreinte_train,
            "nombre_phrases_train": self.nombre_phrases_train,
            "nombre_phrases_distinctes": self.nombre_phrases_distinctes,
            "classes_originales": list(self.classes_originales),
            "formes_auditees": list(self.formes_auditees),
            "classes_auditees": list(self.classes_auditees),
            "nombre_formes_heterogenes": self.nombre_formes_heterogenes,
            "seuil_entropie": self.seuil_entropie,
            "support_phrases_minimal": self.support_phrases_minimal,
            "occurrences_minimales": self.occurrences_minimales,
            "contextes_minimaux": self.contextes_minimaux,
            "statut": "AUDIT_DESCRIPTIF_DE_DIVERSITE_CONTEXTUELLE",
            "limite": (
                "Une diversité contextuelle élevée ne prouve ni polysémie, "
                "ni homonymie, ni changement de sens. L'audit ne valide "
                "ni ne rejette automatiquement une classe."
            ),
        }


def _valider_parametres(
    seuil_entropie: float,
    support_phrases_minimal: int,
    occurrences_minimales: int,
    contextes_minimaux: int,
) -> None:
    if (
        isinstance(seuil_entropie, bool)
        or not isinstance(seuil_entropie, (int, float))
        or not 0.0 <= seuil_entropie <= 1.0
    ):
        raise ErreurAuditHeterogeneite("seuil_entropie_invalide")
    for nom, valeur in (
        ("support_phrases_minimal", support_phrases_minimal),
        ("occurrences_minimales", occurrences_minimales),
        ("contextes_minimaux", contextes_minimaux),
    ):
        if type(valeur) is not int or valeur < 1:
            raise ErreurAuditHeterogeneite(f"{nom}_invalide")


def _preparer(
    phrases: Iterable[str],
) -> tuple[list[tuple[str, ...]], int]:
    brutes = list(phrases)
    if len(brutes) < 2:
        raise ErreurAuditHeterogeneite("au_moins_deux_phrases_train_requises")
    uniques: dict[tuple[str, ...], None] = {}
    for phrase in brutes:
        if not isinstance(phrase, str) or not phrase.strip():
            raise ErreurAuditHeterogeneite("phrase_train_vide_ou_invalide")
        tokens = tuple(tokeniser_phrase(phrase))
        if tokens:
            uniques.setdefault(tokens, None)
    phrases_uniques = sorted(uniques)
    if len(phrases_uniques) < 2:
        raise ErreurAuditHeterogeneite(
            "au_moins_deux_phrases_distinctes_requises"
        )
    return phrases_uniques, len(brutes)


def _entropie_normalisee(compte: Counter[str]) -> float:
    total = sum(compte.values())
    nombre = len(compte)
    if total <= 0 or nombre <= 1:
        return 0.0
    entropie = -sum(
        (frequence / total) * math.log(frequence / total)
        for frequence in compte.values()
        if frequence
    )
    return entropie / math.log(nombre)


def auditer_heterogeneite_contextuelle(
    phrases_train: Iterable[str],
    *,
    seuil_entropie: float = 0.75,
    support_phrases_minimal: int = 3,
    occurrences_minimales: int = 4,
    contextes_minimaux: int = 4,
    seuil_similarite: float = 0.35,
    contextes_communs_minimaux: int = 2,
    support_forme_minimal: int = 2,
    taille_classe_minimale: int = 2,
) -> ResultatAuditHeterogeneite:
    """Audite les profils des formes, sans changer la sortie de P74."""
    _valider_parametres(
        seuil_entropie,
        support_phrases_minimal,
        occurrences_minimales,
        contextes_minimaux,
    )
    phrases, nombre_brut = _preparer(phrases_train)
    phrases_brutes_normalisees = [" ".join(tokens) for tokens in phrases]
    modele = induire_classes_distributionnelles(
        phrases_brutes_normalisees,
        seuil_similarite=seuil_similarite,
        contextes_communs_minimaux=contextes_communs_minimaux,
        support_forme_minimal=support_forme_minimal,
        taille_classe_minimale=taille_classe_minimale,
    )

    contextes: dict[str, Counter[str]] = {}
    support: dict[str, set[int]] = {}
    occurrences: Counter[str] = Counter()
    for numero_phrase, tokens in enumerate(phrases):
        for position, forme in enumerate(tokens):
            gauche = tokens[position - 1] if position > 0 else "<DEBUT>"
            droite = tokens[position + 1] if position + 1 < len(tokens) else "<FIN>"
            compteur = contextes.setdefault(forme, Counter())
            compteur["GAUCHE:" + gauche] += 1
            compteur["DROITE:" + droite] += 1
            support.setdefault(forme, set()).add(numero_phrase)
            occurrences[forme] += 1

    formes_auditees = []
    index_audit: dict[str, dict] = {}
    nombre_heterogenes = 0
    for forme in sorted(contextes):
        compteur = contextes[forme]
        entropy = _entropie_normalisee(compteur)
        nombre_contextes = len(compteur)
        support_phrases = len(support[forme])
        nombre_occurrences = occurrences[forme]
        if (
            support_phrases < support_phrases_minimal
            or nombre_occurrences < occurrences_minimales
            or nombre_contextes < contextes_minimaux
        ):
            statut = "SUPPORT_INSUFFISANT_POUR_CONCLURE"
        elif entropy >= seuil_entropie:
            statut = "DIVERSITE_CONTEXTUELLE_ELEVEE_A_REVOIR"
            nombre_heterogenes += 1
        else:
            statut = "DIVERSITE_CONTEXTUELLE_NON_ELEVEE_AU_SEUIL"

        top_contextes = sorted(
            (
                {"contexte": contexte, "observations": nombre}
                for contexte, nombre in compteur.items()
            ),
            key=lambda item: (-item["observations"], item["contexte"]),
        )
        entree = {
            "forme": forme,
            "support_phrases_distinctes": support_phrases,
            "nombre_occurrences": nombre_occurrences,
            "nombre_contextes_distincts": nombre_contextes,
            "entropie_contextuelle_normalisee": entropy,
            "contextes_ordonnes": top_contextes,
            "statut_audit": statut,
        }
        formes_auditees.append(entree)
        index_audit[forme] = entree

    classes_auditees = []
    for classe in modele.classes:
        formes = list(classe["formes"])
        audits = [
            {
                "forme": forme,
                "statut_audit": index_audit[forme]["statut_audit"],
                "entropie_contextuelle_normalisee": (
                    index_audit[forme]["entropie_contextuelle_normalisee"]
                ),
            }
            for forme in formes
        ]
        alerte = any(
            item["statut_audit"] == "DIVERSITE_CONTEXTUELLE_ELEVEE_A_REVOIR"
            for item in audits
        )
        classes_auditees.append({
            "formes": formes,
            "nombre_formes": len(formes),
            "similarite_minimale_interne": classe["similarite_minimale_interne"],
            "statut_classe_original": classe["statut"],
            "statut_audit": (
                "CLASSE_AVEC_FORME_A_REEXAMINER"
                if alerte
                else "AUCUNE_ALERTE_SELON_CES_SEUILS"
            ),
            "audit_formes": audits,
            "classe_modifiee": False,
        })

    return ResultatAuditHeterogeneite(
        empreinte_train=modele.empreinte_train,
        nombre_phrases_train=nombre_brut,
        nombre_phrases_distinctes=len(phrases),
        classes_originales=tuple(modele.classes),
        formes_auditees=tuple(formes_auditees),
        classes_auditees=tuple(classes_auditees),
        nombre_formes_heterogenes=nombre_heterogenes,
        seuil_entropie=float(seuil_entropie),
        support_phrases_minimal=support_phrases_minimal,
        occurrences_minimales=occurrences_minimales,
        contextes_minimaux=contextes_minimaux,
    )
