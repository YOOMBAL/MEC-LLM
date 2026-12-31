"""
mec_transfert_v29.py — MEC-LLM V29 : Transfert de schéma inter-domaines
=========================================================================
Transfère un principe abstrait (ex. 'prerequis_bloque_operation') d'un domaine
source vers un domaine cible inédit SANS réutiliser les faits particuliers
du domaine source. Refuse les transferts négatifs lorsque la structure
abstraite ne correspond pas.
"""
from __future__ import annotations

from typing import Any


def transferer_schema(
    schema_nom: str,
    domaine_source: str,
    domaine_cible: str,
    cas_cible: dict[str, Any],
) -> dict[str, Any]:
    """
    Applique un schéma abstrait si et seulement si le domaine cible fournit
    la structure requise (pas de transfert aveugle / négatif).
    """
    if schema_nom == "prerequis_bloque_operation":
        # Structure abstraite requise : 'prerequis_present' (bool) et 'operation' (str)
        if "prerequis_present" not in cas_cible or "operation" not in cas_cible:
            return {
                "schema": schema_nom,
                "source": domaine_source,
                "cible": domaine_cible,
                "statut": "TRANSFERT_REFUSE",
                "resultat": None,
                "raison": "structure abstraite incompatible (transfert negatif evite)",
                "faits_source_reutilises": False,
            }
        autorise = bool(cas_cible["prerequis_present"])
        return {
            "schema": schema_nom,
            "source": domaine_source,
            "cible": domaine_cible,
            "statut": "TRANSFERE",
            "resultat": "AUTORISE" if autorise else "BLOQUE",
            "operation": cas_cible["operation"],
            "raison": "prerequis satisfait" if autorise else "prerequis manquant -> bloque",
            "faits_source_reutilises": False,
        }

    return {
        "schema": schema_nom,
        "source": domaine_source,
        "cible": domaine_cible,
        "statut": "TRANSFERT_REFUSE",
        "resultat": None,
        "raison": f"schema inconnu: {schema_nom}",
        "faits_source_reutilises": False,
    }
