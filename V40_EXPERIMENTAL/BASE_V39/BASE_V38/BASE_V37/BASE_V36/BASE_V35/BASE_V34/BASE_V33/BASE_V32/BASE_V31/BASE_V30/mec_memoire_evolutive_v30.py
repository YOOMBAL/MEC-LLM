"""
mec_memoire_evolutive_v30.py — MEC-LLM V30 : Mémoire évolutive tracée
======================================================================
Catégories autorisées :
  OBSERVATION, HYPOTHESE, REGLE_CANDIDATE, REGLE_VERIFIEE_DANS_UN_PERIMETRE,
  CONTRE_EXEMPLE, CONNAISSANCE_CONTREDITE, CONNAISSANCE_INSUFFISANTE.

Aucune suppression silencieuse de connaissance contradictoire.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

CATEGORIES = {
    "OBSERVATION",
    "HYPOTHESE",
    "REGLE_CANDIDATE",
    "REGLE_VERIFIEE_DANS_UN_PERIMETRE",
    "CONTRE_EXEMPLE",
    "CONNAISSANCE_CONTREDITE",
    "CONNAISSANCE_INSUFFISANTE",
}


def _maintenant() -> str:
    return datetime.now(timezone.utc).isoformat()


class MemoireEvolutiveV30:
    def __init__(self) -> None:
        self.entrees: dict[str, dict[str, Any]] = {}
        self._compteur = 0

    def ajouter(
        self,
        contenu: Any,
        statut: str,
        origine: str,
        preuves: list[str] | None = None,
        contre_exemples: list[str] | None = None,
        perimetre: str | None = None,
    ) -> dict[str, Any]:
        if statut not in CATEGORIES:
            raise ValueError(f"statut invalide: {statut}")
        self._compteur += 1
        eid = f"K30_{self._compteur:04d}"
        date = _maintenant()
        entree = {
            "id": eid,
            "contenu": contenu,
            "origine": origine,
            "date_acquisition": date,
            "preuves": list(preuves or []),
            "contre_exemples": list(contre_exemples or []),
            "statut": statut,
            "perimetre": perimetre,
            "historique": [{"date": date, "statut": statut, "action": "CREATION"}],
            "regles_utilisatrices": [],
        }
        self.entrees[eid] = entree
        return entree

    def changer_statut(self, eid: str, nouveau_statut: str, raison: str) -> dict[str, Any]:
        if nouveau_statut not in CATEGORIES:
            raise ValueError(f"statut invalide: {nouveau_statut}")
        e = self.entrees[eid]
        e["statut"] = nouveau_statut
        e["historique"].append({"date": _maintenant(), "statut": nouveau_statut, "raison": raison})
        return e

    def lister_par_statut(self, statut: str) -> list[dict[str, Any]]:
        return [e for e in self.entrees.values() if e["statut"] == statut]
