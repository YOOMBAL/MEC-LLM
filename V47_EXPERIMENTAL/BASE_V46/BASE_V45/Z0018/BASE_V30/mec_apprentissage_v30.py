"""
mec_apprentissage_v30.py — MEC-LLM V30 : Apprentissage expérimental
====================================================================
Cycle complet :
  observation -> découverte -> prédiction sur données inédites -> évaluation ->
  conservation/rejet documenté dans MemoireEvolutiveV30.
"""
from __future__ import annotations

from typing import Any

from mec_decouverte_regles_v30 import decouvrir_regle_classe
from mec_memoire_evolutive_v30 import MemoireEvolutiveV30


class ApprentissageV30:
    def __init__(self, seuil_support: int = 3) -> None:
        self.memoire = MemoireEvolutiveV30()
        self.seuil_support = seuil_support

    def apprendre_regle(
        self,
        observations: list[dict[str, Any]],
        classe_cible: str,
        propriete: str,
        origine: str = "apprentissage",
    ) -> tuple[dict[str, Any], dict[str, Any]]:
        for o in observations:
            self.memoire.ajouter(o, "OBSERVATION", origine)
        regle = decouvrir_regle_classe(observations, classe_cible, propriete, self.seuil_support)
        entree = self.memoire.ajouter(
            contenu={"classe": classe_cible, "propriete": propriete, "precision": regle["precision"]},
            statut=regle["statut"],
            origine=origine,
            preuves=regle["positifs"],
            contre_exemples=regle["contre_exemples"],
            perimetre=classe_cible,
        )
        return regle, entree

    def predire_et_evaluer(
        self,
        regle: dict[str, Any],
        cas_test: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """Predit avant de comparer a la verite de chaque cas de test."""
        if regle["statut"] not in ("HYPOTHESE", "REGLE_CANDIDATE", "REGLE_VERIFIEE_DANS_UN_PERIMETRE"):
            return {
                "abstention": True,
                "raison": f"regle non applicable (statut={regle['statut']})",
                "tp": 0, "fp": 0, "fn": 0, "tn": 0,
            }

        tp = fp = fn = tn = 0
        erreurs: list[str] = []
        for cas in cas_test:
            if cas["classe"] != regle["classe"] or cas["propriete"] != regle["propriete"]:
                continue
            pred = True  # la regle predit valeur=True pour cette classe
            reel = bool(cas["valeur"])
            if pred and reel:
                tp += 1
            elif pred and not reel:
                fp += 1
                erreurs.append(cas["sujet"])
            elif not pred and reel:
                fn += 1
            else:
                tn += 1
        return {
            "abstention": False,
            "tp": tp, "fp": fp, "fn": fn, "tn": tn,
            "erreurs": erreurs,
            "precision_test": round(tp / (tp + fp), 4) if (tp + fp) else 0.0,
        }
