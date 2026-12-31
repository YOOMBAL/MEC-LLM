"""
M04 — mec_hierarchie_connaissances_v56.py
Organisation hiérarchique multi-domaines avec relations transversales.
"""
from __future__ import annotations


class HierarchieConnaissancesV56:
    def __init__(self) -> None:
        self.noeuds: dict[str, set[str]] = {}
        self.relations: list[tuple[str, str, str]] = []

    def classer(self, concept_id: str, domaine: str) -> None:
        self.noeuds.setdefault(domaine, set()).add(concept_id)

    def relier(self, src_id: str, relation: str, dst_id: str) -> None:
        self.relations.append((src_id, relation, dst_id))

    def domaines_du_concept(self, concept_id: str) -> list[str]:
        return sorted(d for d, cs in self.noeuds.items() if concept_id in cs)
