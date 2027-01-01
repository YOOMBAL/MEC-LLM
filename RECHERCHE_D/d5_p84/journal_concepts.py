# -*- coding: utf-8 -*-
"""D5-P84 — journal append-only des hypothèses conceptuelles et décisions humaines.

Le journal conserve une chaîne SHA-256. Les décisions de validation sont
explicitement attribuées à un évaluateur humain ; aucun score ne les automatise.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Iterable, Mapping

SCHEMA = "MEC-LLM-D5-P84-1"
GENESIS = "0" * 64
STATUTS = {"CANDIDAT", "A_VALIDER", "VALIDE_PAR_HUMAIN", "REJETE_PAR_HUMAIN", "SUSPENDU"}
TYPES = {"PROPOSITION", "DECISION_HUMAINE", "CONTRE_EXEMPLE", "REVISION"}


class ErreurJournalConceptuel(ValueError):
    pass


def _canonique(obj: object) -> bytes:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _hash(obj: object) -> str:
    return hashlib.sha256(_canonique(obj)).hexdigest()


def _valider_evenement(e: Mapping[str, Any]) -> None:
    if e.get("schema") != SCHEMA:
        raise ErreurJournalConceptuel("schema_evenement_inconnu")
    if e.get("type") not in TYPES:
        raise ErreurJournalConceptuel("type_evenement_invalide")
    for cle in ("event_id", "concept_id", "horodatage", "acteur"):
        if not isinstance(e.get(cle), str) or not e[cle].strip():
            raise ErreurJournalConceptuel(f"{cle}_absent")
    if e["type"] == "PROPOSITION":
        if not isinstance(e.get("formes"), list) or len(e["formes"]) < 2:
            raise ErreurJournalConceptuel("formes_proposition_invalides")
        if not isinstance(e.get("empreinte_evidence"), str) or not e["empreinte_evidence"]:
            raise ErreurJournalConceptuel("empreinte_evidence_absente")
    if e["type"] == "DECISION_HUMAINE":
        if e.get("statut") not in {"VALIDE_PAR_HUMAIN", "REJETE_PAR_HUMAIN", "SUSPENDU"}:
            raise ErreurJournalConceptuel("decision_humaine_invalide")
        if e.get("acteur") in {"mec-llm", "systeme", "auto"}:
            raise ErreurJournalConceptuel("decision_humaine_exigee")
        if not isinstance(e.get("justification"), str) or not e["justification"].strip():
            raise ErreurJournalConceptuel("justification_humaine_absente")
    if e["type"] == "CONTRE_EXEMPLE":
        if not isinstance(e.get("description"), str) or not e["description"].strip():
            raise ErreurJournalConceptuel("contre_exemple_absent")
    if e["type"] == "REVISION":
        if not isinstance(e.get("description"), str) or not e["description"].strip():
            raise ErreurJournalConceptuel("description_revision_absente")


def construire_evenement(
    *, event_id: str, concept_id: str, type_evenement: str,
    horodatage: str, acteur: str, donnees: Mapping[str, Any],
) -> dict:
    e = {
        "schema": SCHEMA, "event_id": event_id, "concept_id": concept_id,
        "type": type_evenement, "horodatage": horodatage, "acteur": acteur,
        **dict(donnees),
    }
    _valider_evenement(e)
    return e


def verifier_journal(lignes: Iterable[Mapping[str, Any]]) -> dict:
    precedent = GENESIS
    ids = set()
    concepts = set()
    nombre = 0
    for numero, ligne in enumerate(lignes, 1):
        if not isinstance(ligne, Mapping):
            raise ErreurJournalConceptuel(f"ligne_{numero}_invalide")
        enveloppe = dict(ligne)
        empreinte = enveloppe.pop("empreinte_evenement", None)
        chaine = enveloppe.pop("empreinte_precedente", None)
        evenement = enveloppe.pop("evenement", None)
        if enveloppe:
            raise ErreurJournalConceptuel(f"champs_enveloppe_inconnus_ligne_{numero}")
        if chaine != precedent:
            raise ErreurJournalConceptuel(f"chaine_rompue_ligne_{numero}")
        if not isinstance(evenement, Mapping):
            raise ErreurJournalConceptuel(f"evenement_absent_ligne_{numero}")
        e = dict(evenement)
        _valider_evenement(e)
        if e["event_id"] in ids:
            raise ErreurJournalConceptuel("event_id_duplique")
        ids.add(e["event_id"])
        attendu = _hash({"empreinte_precedente": precedent, "evenement": e})
        if empreinte != attendu:
            raise ErreurJournalConceptuel(f"empreinte_invalide_ligne_{numero}")
        precedent = empreinte
        concepts.add(e["concept_id"])
        nombre += 1
    return {"schema": SCHEMA, "nombre_evenements": nombre,
            "nombre_concepts": len(concepts), "empreinte_finale": precedent,
            "integrite": "VALIDE"}


def lire_journal(chemin: str | Path) -> list[dict]:
    p = Path(chemin)
    if not p.exists():
        return []
    lignes = []
    with p.open("r", encoding="utf-8") as f:
        for numero, brut in enumerate(f, 1):
            try:
                lignes.append(json.loads(brut))
            except json.JSONDecodeError as exc:
                raise ErreurJournalConceptuel(f"json_invalide_ligne_{numero}") from exc
    verifier_journal(lignes)
    return lignes


def ajouter_evenement(chemin: str | Path, evenement: Mapping[str, Any]) -> dict:
    _valider_evenement(evenement)
    p = Path(chemin)
    existants = lire_journal(p)
    precedent = existants[-1]["empreinte_evenement"] if existants else GENESIS
    if any(x["evenement"]["event_id"] == evenement["event_id"] for x in existants):
        raise ErreurJournalConceptuel("event_id_deja_present")
    enveloppe = {
        "empreinte_precedente": precedent,
        "evenement": dict(evenement),
    }
    ligne = {
        **enveloppe,
        "empreinte_evenement": _hash(enveloppe),
    }
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(ligne, ensure_ascii=False, sort_keys=True) + "\n")
    return ligne


def projeter_statuts(lignes: Iterable[Mapping[str, Any]]) -> dict[str, dict]:
    """Projection en lecture seule ; la dernière décision humaine prévaut."""
    verifier_journal(lignes)
    projection = {}
    for ligne in lignes:
        e = ligne["evenement"]
        c = projection.setdefault(e["concept_id"], {
            "concept_id": e["concept_id"], "statut": "CANDIDAT",
            "nombre_contre_exemples": 0, "nombre_revisions": 0,
            "derniere_decision_humaine": None,
        })
        if e["type"] == "DECISION_HUMAINE":
            c["statut"] = e["statut"]
            c["derniere_decision_humaine"] = {
                "acteur": e["acteur"], "horodatage": e["horodatage"],
                "justification": e["justification"],
            }
        elif e["type"] == "CONTRE_EXEMPLE":
            c["nombre_contre_exemples"] += 1
        elif e["type"] == "REVISION":
            c["nombre_revisions"] += 1
    return projection
