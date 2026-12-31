# -*- coding: utf-8 -*-
"""D5-P06 — ontologie de types : héritage, compatibilité et ambiguïté.

Le module raisonne sur une taxonomie explicitement fournie. Il ne découvre
pas automatiquement la sémantique des catégories ni la vérité des relations.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping


class ErreurOntologie(ValueError):
    pass


@dataclass(frozen=True)
class OntologieTypes:
    parents: Mapping[str, tuple[str, ...]]

    def __post_init__(self) -> None:
        if not self.parents:
            raise ErreurOntologie("ontologie_vide")
        for enfant, parents in self.parents.items():
            if not isinstance(enfant, str) or not enfant.strip():
                raise ErreurOntologie("type_vide")
            if len(parents) != len(set(parents)):
                raise ErreurOntologie("parent_duplique:" + enfant)
            for parent in parents:
                if not parent or parent not in self.parents:
                    raise ErreurOntologie("parent_inconnu:" + str(parent))
                if parent == enfant:
                    raise ErreurOntologie("auto_heritage:" + enfant)
        couleurs: dict[str, int] = {nom: 0 for nom in self.parents}

        def visiter(noeud: str) -> None:
            if couleurs[noeud] == 1:
                raise ErreurOntologie("cycle_heritage:" + noeud)
            if couleurs[noeud] == 2:
                return
            couleurs[noeud] = 1
            for parent in self.parents[noeud]:
                visiter(parent)
            couleurs[noeud] = 2

        for nom in sorted(self.parents):
            visiter(nom)

    def contient(self, type_: str) -> bool:
        return type_ in self.parents

    def ancetres(self, type_: str) -> tuple[str, ...]:
        if type_ not in self.parents:
            raise ErreurOntologie("type_inconnu:" + type_)
        trouves: set[str] = set()
        pile = list(self.parents[type_])
        while pile:
            parent = pile.pop()
            if parent in trouves:
                continue
            trouves.add(parent)
            pile.extend(self.parents[parent])
        return tuple(sorted(trouves))

    def est_sous_type(self, type_concret: str, type_attendu: str) -> bool:
        if type_concret not in self.parents:
            raise ErreurOntologie("type_inconnu:" + type_concret)
        if type_attendu not in self.parents:
            raise ErreurOntologie("type_inconnu:" + type_attendu)
        return type_concret == type_attendu or type_attendu in self.ancetres(type_concret)

    def verifier_instance(self, type_instance: str, type_role: str) -> str:
        """Retourne COMPATIBLE, INCOMPATIBLE ou INDETERMINE."""
        if type_instance not in self.parents or type_role not in self.parents:
            return "INDETERMINE"
        return "COMPATIBLE" if self.est_sous_type(type_instance, type_role) else "INCOMPATIBLE"

    def plus_proche_ancetre_commun(self, type_a: str, type_b: str) -> tuple[str, tuple[str, ...]]:
        """Renvoie UNIQUE, AMBIGU ou AUCUN sans choisir arbitrairement."""
        if type_a not in self.parents or type_b not in self.parents:
            return "INDETERMINE", ()
        communs = set(self.ancetres(type_a)) & set(self.ancetres(type_b))
        if type_a == type_b:
            communs.add(type_a)
        if not communs:
            return "AUCUN", ()
        # Un ancêtre commun est minimal s'il n'existe pas un autre ancêtre
        # commun strictement plus spécifique que lui.
        minimaux = []
        for candidat in communs:
            domine_par_plus_specifique = any(
                autre != candidat and self.est_sous_type(autre, candidat)
                for autre in communs
            )
            if not domine_par_plus_specifique:
                minimaux.append(candidat)
        minimaux = sorted(minimaux)
        if len(minimaux) == 1:
            return "UNIQUE", tuple(minimaux)
        return "AMBIGU", tuple(minimaux)


def verifier_mapping_de_type(
    ontologie: OntologieTypes,
    type_source: str,
    type_cible: str,
    type_role: str,
) -> dict[str, object]:
    """Vérifie que source et cible sont assignables au même rôle déclaré."""
    source = ontologie.verifier_instance(type_source, type_role)
    cible = ontologie.verifier_instance(type_cible, type_role)
    if "INDETERMINE" in (source, cible):
        statut = "INDETERMINE"
    elif source == cible == "COMPATIBLE":
        statut = "COMPATIBLE"
    else:
        statut = "REFUS"
    return {
        "statut": statut,
        "type_role": type_role,
        "type_source": type_source,
        "type_cible": type_cible,
        "controle_source": source,
        "controle_cible": cible,
        "raison": "compatibilite_taxonomique_declaree_non_validation_semantique",
    }
