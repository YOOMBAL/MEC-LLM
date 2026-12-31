"""
mec_representation_conceptuelle_v40.py — MEC-LLM V40 : Concepts et relations typées
====================================================================================
Représente les concepts et des relations typées distinctes (est_un, possede,
cause, depend_de, incompatible_avec, etc.).
"""
from __future__ import annotations

from typing import Any

RELATIONS_VALIDES = frozenset({
    "est_un", "est_partie_de", "possede", "appartient_a", "agit_sur",
    "produit", "cause", "depend_de", "different_de", "incompatible_avec",
    "situe_dans", "avant", "apres", "peut",
})


class ReseauConceptuelV40:
    def __init__(self) -> None:
        self.concepts: dict[str, dict[str, Any]] = {}
        self.relations: list[dict[str, Any]] = []

    def definir_concept(self, nom: str, definition: str = "", proprietes: list[str] | None = None) -> None:
        self.concepts[nom.lower()] = {
            "nom": nom, "definition": definition, "proprietes": list(proprietes or []),
        }

    def ajouter_relation(self, source: str, rel: str, cible: str, statut: str = "VALIDE") -> None:
        if rel not in RELATIONS_VALIDES:
            raise ValueError(f"Relation non reconnue : {rel}")
        self.relations.append({"source": source.lower(), "rel": rel, "cible": cible.lower(), "statut": statut})

    def est_un(self, enfant: str, parent: str) -> bool:
        e, p = enfant.lower(), parent.lower()
        return any(r["source"] == e and r["rel"] == "est_un" and r["cible"] == p for r in self.relations)
