"""
mec_memoire_cumulative_v36.py — MEC-LLM V36 : Mémoire cumulative
=================================================================
Stocke les connaissances avec provenance, date logique, statut, historique
de révision et dépendances. Empêche les doublons injustifiés.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any


def _maintenant() -> str:
    return datetime.now(timezone.utc).isoformat()


class MemoireCumulativeV36:
    def __init__(self) -> None:
        self.connaissances: dict[str, dict[str, Any]] = {}
        self._cles: dict[tuple[str, str, Any], str] = {}
        self._compteur = 0
        self.journal: list[dict[str, Any]] = []

    def ajouter(
        self,
        sujet: str,
        relation: str,
        objet: Any,
        statut: str,
        provenance: str,
        dependances: list[str] | None = None,
        perimetre: str = "general",
    ) -> dict[str, Any]:
        cle = (sujet, relation, objet)
        if cle in self._cles:
            existant = self.connaissances[self._cles[cle]]
            existant["repetitions"] += 1
            existant["historique"].append({"date": _maintenant(), "action": "REPETITION_IGNOREE", "provenance": provenance})
            return existant

        self._compteur += 1
        kid = f"K36_{self._compteur:04d}"
        entree = {
            "id": kid,
            "sujet": sujet,
            "relation": relation,
            "objet": objet,
            "statut": statut,
            "provenance": provenance,
            "perimetre": perimetre,
            "dependances": list(dependances or []),
            "repetitions": 1,
            "obsolete": False,
            "archivee": False,
            "date": _maintenant(),
            "historique": [{"date": _maintenant(), "action": "AJOUT", "statut": statut, "provenance": provenance}],
        }
        self.connaissances[kid] = entree
        self._cles[cle] = kid
        self.journal.append({"action": "AJOUT", "id": kid, "provenance": provenance})
        return entree

    def retrouver(self, sujet: str, relation: str | None = None) -> list[dict[str, Any]]:
        return [
            k for k in self.connaissances.values()
            if k["sujet"] == sujet and (relation is None or k["relation"] == relation) and not k["archivee"]
        ]
