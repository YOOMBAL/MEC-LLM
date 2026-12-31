"""
mec_orchestrateur_connaissances_v42.py — MEC-LLM V42 : Orchestrateur
=====================================================================
Relie acquisition, identification, base à 7 niveaux, relations, audit et transfert.
"""
from __future__ import annotations

from typing import Any

from mec_acquisition_connaissances_v42 import acquerir_connaissance
from mec_audit_connaissances_v42 import auditer_base
from mec_base_connaissances_v42 import BaseConnaissancesV42
from mec_decouverte_relations_v42 import proposer_relation


class OrchestrateurConnaissancesV42:
    def __init__(self) -> None:
        self.base = BaseConnaissancesV42()

    def integrer_document(
        self,
        cid: str,
        concept: str,
        formulation: str,
        source: str,
        definition: str | None = None,
        relation: tuple[str, str] | None = None,
        preuve: str | None = None,
    ) -> dict[str, Any]:
        k = acquerir_connaissance(cid, formulation, "fait", source, concepts=[concept])
        self.base.ajouter("identites", concept, k)
        if definition:
            self.base.ajouter("definitions", concept, {"texte": definition, "source": source})
        rel_info = None
        if relation:
            rel_info = proposer_relation(concept, relation[0], relation[1], source, preuve=preuve)
            self.base.ajouter("relations", f"{concept}:{relation[0]}:{relation[1]}", rel_info)
        audit = auditer_base(self.base)
        return {"connaissance": k, "relation": rel_info, "audit": audit}
