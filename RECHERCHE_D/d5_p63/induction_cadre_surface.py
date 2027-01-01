# -*- coding: utf-8 -*-
"""D5-P63 — induction exploratoire de cadres de surface depuis des phrases brutes.

Aucun lexique, POS, arbre syntaxique, label ou parseur P22 n'est fourni.
Le système recherche des positions récurrentes partageant des formes lexicales
dans un corpus TRAIN, puis construit un cadre de surface prudent.
Ce résultat décrit des régularités de surface, pas une grammaire complète.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
import hashlib
import re
import unicodedata
from typing import Iterable


class ErreurInductionSurface(ValueError):
    """Corpus incompatible avec le protocole d'induction de surface."""


_MOT = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)?", re.UNICODE)


def normaliser(texte: str) -> str:
    return unicodedata.normalize("NFC", texte.casefold()).replace("’", "'")


def tokeniser_phrase(texte: str) -> tuple[str, ...]:
    if not isinstance(texte, str) or not texte.strip():
        raise ErreurInductionSurface("phrase_vide")
    return tuple(normaliser(m.group(0)) for m in _MOT.finditer(texte))


@dataclass(frozen=True)
class CadreSurface:
    longueur: int
    groupes_ancrage: tuple[tuple[int, ...], ...]
    vocabulaires_ancrage: tuple[tuple[str, ...], ...]
    vocabulaire_par_position: tuple[tuple[str, ...], ...]
    empreinte_train: str
    nombre_phrases_train: int

    def vers_dict(self):
        return {
            "longueur": self.longueur,
            "groupes_ancrage": [list(g) for g in self.groupes_ancrage],
            "vocabulaires_ancrage": [list(v) for v in self.vocabulaires_ancrage],
            "vocabulaire_par_position": [list(v) for v in self.vocabulaire_par_position],
            "empreinte_train": self.empreinte_train,
            "nombre_phrases_train": self.nombre_phrases_train,
        }


def induire_cadre_surface(phrases_train: Iterable[str], *,
                          support_minimal: int = 2,
                          positions_minimales: int = 2) -> CadreSurface:
    """Déduit les groupes d'ancrage uniquement des répétitions observées."""
    phrases = list(phrases_train)
    if len(phrases) < 2:
        raise ErreurInductionSurface("au_moins_deux_phrases_train_requises")
    if type(support_minimal) is not int or support_minimal < 2:
        raise ErreurInductionSurface("support_minimal_doit_etre_superieur_ou_egal_a_2")
    if type(positions_minimales) is not int or positions_minimales < 2:
        raise ErreurInductionSurface("positions_minimales_doit_etre_superieur_ou_egal_a_2")
    tokens = [tokeniser_phrase(p) for p in phrases]
    longueurs = {len(t) for t in tokens}
    if len(longueurs) != 1:
        raise ErreurInductionSurface("longueurs_de_phrases_heterogenes_non_prises_en_charge")
    longueur = longueurs.pop()
    if longueur < 2:
        raise ErreurInductionSurface("phrases_trop_courtes")

    par_position = [set() for _ in range(longueur)]
    compte = [defaultdict(int) for _ in range(longueur)]
    for phrase in tokens:
        for i, mot in enumerate(phrase):
            par_position[i].add(mot)
            compte[i][mot] += 1

    # Une forme est un ancrage candidat si elle apparaît à plusieurs
    # positions et possède un support minimal dans le corpus.
    positions_par_mot = defaultdict(list)
    for i, vocab in enumerate(par_position):
        for mot in vocab:
            if compte[i][mot] >= support_minimal:
                positions_par_mot[mot].append(i)

    graphe = {i: set() for i in range(longueur)}
    for positions in positions_par_mot.values():
        for i in positions:
            graphe[i].update(j for j in positions if j != i)

    groupes = []
    visites = set()
    for i in range(longueur):
        if i in visites or not graphe[i]:
            continue
        groupe = set()
        pile = [i]
        while pile:
            courant = pile.pop()
            if courant in groupe:
                continue
            groupe.add(courant)
            pile.extend(graphe[courant] - groupe)
        visites.update(groupe)
        if len(groupe) >= positions_minimales:
            groupes.append(tuple(sorted(groupe)))

    # Conserver uniquement les mots observés à chacune des positions
    # du groupe : aucune généralisation lexicale n'est inventée.
    vocabulaires = []
    for groupe in groupes:
        communs = set.intersection(*(par_position[i] for i in groupe))
        communs = {
            mot for mot in communs
            if all(compte[i][mot] >= support_minimal for i in groupe)
        }
        if communs:
            vocabulaires.append(tuple(sorted(communs)))

    groupes_valides = tuple(g for g, v in zip(groupes, vocabulaires) if v)
    vocabulaires_valides = tuple(v for v in vocabulaires if v)
    brut = "\n".join(normaliser(p).strip() for p in phrases)
    empreinte = hashlib.sha256(brut.encode("utf-8")).hexdigest()
    return CadreSurface(
        longueur=longueur,
        groupes_ancrage=groupes_valides,
        vocabulaires_ancrage=vocabulaires_valides,
        vocabulaire_par_position=tuple(tuple(sorted(v)) for v in par_position),
        empreinte_train=empreinte,
        nombre_phrases_train=len(phrases),
    )


def verifier_phrase(cadre: CadreSurface, phrase: str) -> dict:
    """Vérifie uniquement les positions ancrées ; les autres restent ouvertes."""
    tokens = tokeniser_phrase(phrase)
    if len(tokens) != cadre.longueur:
        return {
            "statut": "NON_CONFORME",
            "raisons": ["longueur_differente_du_cadre"],
            "tokens": list(tokens),
        }
    raisons = []
    positions_verifiees = set()
    for groupe, vocabulaire in zip(cadre.groupes_ancrage, cadre.vocabulaires_ancrage):
        ensemble = set(vocabulaire)
        for position in groupe:
            positions_verifiees.add(position)
            if tokens[position] not in ensemble:
                raisons.append(
                    f"ancrage_absent_position_{position}:{tokens[position]}"
                )
    if raisons:
        statut = "NON_CONFORME"
    elif positions_verifiees:
        statut = "COMPATIBLE_CADRE_SURFACE"
    else:
        statut = "INDETERMINE_CADRE_SANS_ANCRAGE"
    return {
        "statut": statut,
        "raisons": raisons,
        "positions_ancrees_verifiees": sorted(positions_verifiees),
        "positions_ouvertes": [
            i for i in range(cadre.longueur) if i not in positions_verifiees
        ],
        "tokens": list(tokens),
        "avertissement": "Compatibilite de surface uniquement ; aucune fonction grammaticale ou signification n'est inferee.",
    }
