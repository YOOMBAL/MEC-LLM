# -*- coding: utf-8 -*-
"""D5-P83 — construction de concepts candidats à partir de classes observées.

Un concept P83 est un objet de regroupement provisoire, pas une signification
découverte ni une catégorie grammaticale. Les formes et preuves restent visibles.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from typing import Any, Mapping


SCHEMA_P83 = "MEC-LLM-D5-P83-1"


class ErreurConstructionConcepts(ValueError):
    """Entrée d'induction invalide ou insuffisante."""


@dataclass(frozen=True)
class ConceptCandidat:
    identifiant: str
    formes: tuple[str, ...]
    similarite_minimale_interne: float
    paires_evidence: tuple[dict, ...]
    empreinte_evidence: str
    statut: str = "CONCEPT_CANDIDAT_NON_INTERPRETE"

    def vers_dict(self) -> dict:
        return {
            "identifiant": self.identifiant,
            "formes": list(self.formes),
            "similarite_minimale_interne": self.similarite_minimale_interne,
            "paires_evidence": list(self.paires_evidence),
            "empreinte_evidence": self.empreinte_evidence,
            "statut": self.statut,
            "interpretation": None,
        }


@dataclass(frozen=True)
class RapportConcepts:
    schema: str
    empreinte_train: str
    nombre_classes_entree: int
    concepts: tuple[ConceptCandidat, ...]
    formes_non_regroupees: tuple[str, ...]
    statut: str

    def vers_dict(self) -> dict:
        return {
            "schema": self.schema,
            "empreinte_train": self.empreinte_train,
            "nombre_classes_entree": self.nombre_classes_entree,
            "nombre_concepts_candidats": len(self.concepts),
            "concepts": [c.vers_dict() for c in self.concepts],
            "formes_non_regroupees": list(self.formes_non_regroupees),
            "statut": self.statut,
            "limites": [
                "Un regroupement distributionnel ne prouve pas une signification commune.",
                "Aucune catégorie grammaticale ou définition n'est attribuée automatiquement.",
                "Les concepts restent des hypothèses tant qu'une validation indépendante n'existe pas.",
            ],
        }


def construire_concepts_candidats(resultat_induction: Any) -> RapportConcepts:
    """Transforme les classes P74 en objets candidats sans leur inventer de sens."""
    if hasattr(resultat_induction, "vers_dict"):
        source = resultat_induction.vers_dict()
    elif isinstance(resultat_induction, Mapping):
        source = dict(resultat_induction)
    else:
        raise ErreurConstructionConcepts("resultat_induction_invalide")

    empreinte_train = source.get("empreinte_train")
    classes = source.get("classes")
    profils = source.get("profils")
    if not isinstance(empreinte_train, str) or not empreinte_train.strip():
        raise ErreurConstructionConcepts("empreinte_train_absente")
    if not isinstance(classes, (list, tuple)) or not isinstance(profils, Mapping):
        raise ErreurConstructionConcepts("classes_ou_profils_invalides")

    concepts = []
    formes_couvertes = set()
    identifiants = set()
    for classe in classes:
        if not isinstance(classe, Mapping):
            raise ErreurConstructionConcepts("classe_invalide")
        formes = classe.get("formes")
        paires = classe.get("paires_internes")
        score = classe.get("similarite_minimale_interne")
        if (not isinstance(formes, (list, tuple)) or len(formes) < 2
                or any(not isinstance(f, str) or not f.strip() for f in formes)):
            raise ErreurConstructionConcepts("formes_classe_invalides")
        formes = tuple(sorted(set(f.strip() for f in formes)))
        if len(formes) < 2 or any(f not in profils for f in formes):
            raise ErreurConstructionConcepts("formes_absentes_des_profils")
        if any(f in formes_couvertes for f in formes):
            raise ErreurConstructionConcepts("forme_presente_dans_plusieurs_classes")
        if isinstance(score, bool) or not isinstance(score, (int, float)) or not 0 <= score <= 1:
            raise ErreurConstructionConcepts("similarite_minimale_invalide")
        if not isinstance(paires, (list, tuple)):
            raise ErreurConstructionConcepts("preuves_de_paires_absentes")
        attendues = {frozenset((a, b)) for i, a in enumerate(formes) for b in formes[i + 1:]}
        recues = set()
        preuves = []
        for paire in paires:
            if not isinstance(paire, Mapping):
                raise ErreurConstructionConcepts("preuve_paire_invalide")
            a, b = paire.get("forme_a"), paire.get("forme_b")
            if a not in formes or b not in formes or a == b:
                raise ErreurConstructionConcepts("preuve_hors_classe")
            cle = frozenset((a, b))
            if cle in recues:
                raise ErreurConstructionConcepts("preuve_dupliquee")
            recues.add(cle)
            communs = paire.get("contextes_communs")
            sim = paire.get("similarite_jaccard")
            if not isinstance(communs, (list, tuple)) or isinstance(sim, bool) or not isinstance(sim, (int, float)) or not 0 <= sim <= 1:
                raise ErreurConstructionConcepts("preuve_incomplete")
            preuves.append({
                "forme_a": a, "forme_b": b,
                "similarite_jaccard": float(sim),
                "contextes_communs": sorted(set(str(x) for x in communs)),
            })
        if recues != attendues:
            raise ErreurConstructionConcepts("preuves_internes_incompletes")
        preuves.sort(key=lambda p: (p["forme_a"], p["forme_b"]))
        charge = json.dumps(
            {"train": empreinte_train, "formes": formes, "preuves": preuves},
            ensure_ascii=False, sort_keys=True, separators=(",", ":"),
        )
        empreinte = hashlib.sha256(charge.encode("utf-8")).hexdigest()
        identifiant = "CAND-" + empreinte[:16]
        if identifiant in identifiants:
            raise ErreurConstructionConcepts("identifiant_concept_collision")
        identifiants.add(identifiant)
        formes_couvertes.update(formes)
        concepts.append(ConceptCandidat(
            identifiant, formes, float(score), tuple(preuves), empreinte
        ))

    concepts.sort(key=lambda c: c.identifiant)
    formes_non_regroupees = tuple(sorted(set(profils) - formes_couvertes))
    return RapportConcepts(
        SCHEMA_P83, empreinte_train, len(classes), tuple(concepts),
        formes_non_regroupees,
        "CANDIDATS_CONSTRUITS_A_VALIDER" if concepts else "AUCUN_CONCEPT_CANDIDAT",
    )
