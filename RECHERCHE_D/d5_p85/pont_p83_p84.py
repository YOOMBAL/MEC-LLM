# -*- coding: utf-8 -*-
"""D5-P85 — pont contrôlé entre concepts P83 et journal P84."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Mapping, Any
import sys

_D5_DIR = Path(__file__).resolve().parent.parent
_P84_DIR = str(_D5_DIR / "d5_p84")
if _P84_DIR not in sys.path:
    sys.path.insert(0, _P84_DIR)

from journal_concepts import construire_evenement, ajouter_evenement, lire_journal

SCHEMA_P85 = "MEC-LLM-D5-P85-1"


class ErreurPontConceptuel(ValueError):
    pass


def _empreinte(obj: object) -> str:
    brut = json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(brut).hexdigest()


def enregistrer_rapport_p83(
    rapport: Mapping[str, Any],
    chemin_journal: str | Path,
    *,
    horodatage: str,
    acteur: str = "mec-llm",
) -> dict:
    """Enregistre chaque candidat P83 une seule fois ; n'importe aucune validation."""
    if not isinstance(rapport, Mapping) or rapport.get("schema") != "MEC-LLM-D5-P83-1":
        raise ErreurPontConceptuel("rapport_p83_invalide")
    concepts = rapport.get("concepts")
    if not isinstance(concepts, list):
        raise ErreurPontConceptuel("concepts_p83_absents")
    journal = lire_journal(chemin_journal)
    ids_existants = {x["evenement"]["event_id"] for x in journal}
    ids_concepts = {
        x["evenement"]["concept_id"] for x in journal
        if x["evenement"]["type"] == "PROPOSITION"
    }
    ajoutes, deja_presents = [], []
    for c in concepts:
        if not isinstance(c, Mapping):
            raise ErreurPontConceptuel("concept_p83_invalide")
        concept_id = c.get("identifiant")
        formes = c.get("formes")
        preuve = c.get("empreinte_evidence")
        if (not isinstance(concept_id, str) or not concept_id
                or not isinstance(formes, list) or len(formes) < 2
                or not isinstance(preuve, str) or not preuve):
            raise ErreurPontConceptuel("champs_concept_p83_invalides")
        event_id = "P85-" + _empreinte({"concept": concept_id, "preuve": preuve})[:24]
        if event_id in ids_existants or concept_id in ids_concepts:
            deja_presents.append(concept_id)
            continue
        e = construire_evenement(
            event_id=event_id, concept_id=concept_id, type_evenement="PROPOSITION",
            horodatage=horodatage, acteur=acteur,
            donnees={"formes": formes, "empreinte_evidence": preuve,
                     "source_schema": rapport["schema"],
                     "empreinte_train": rapport.get("empreinte_train", "")},
        )
        ajouter_evenement(chemin_journal, e)
        ids_existants.add(event_id)
        ids_concepts.add(concept_id)
        ajoutes.append(concept_id)
    return {
        "schema": SCHEMA_P85,
        "concepts_ajoutes": ajoutes,
        "concepts_deja_presents": deja_presents,
        "nombre_ajoutes": len(ajoutes),
        "nombre_deja_presents": len(deja_presents),
        "statut": "TRANSFERT_EFFECTUE_SANS_VALIDATION_AUTOMATIQUE",
    }
