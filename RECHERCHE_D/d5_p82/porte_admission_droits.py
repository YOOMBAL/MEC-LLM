# -*- coding: utf-8 -*-
"""D5-P82 — porte d'admission documentaire avant toute campagne réelle.

Cette porte applique une politique explicite fournie par le responsable.
Elle ne classe pas juridiquement les licences et ne remplace pas leur lecture.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable
from urllib.parse import urlparse


SCHEMA_ADMISSION = "MEC-LLM-D5-P82-1"
USAGES_AUTORISES = {"commercial", "non_commercial", "recherche_interne"}


class ErreurAdmissionDroits(ValueError):
    """Politique ou document insuffisamment qualifié."""


@dataclass(frozen=True)
class DecisionDocument:
    document_id: str
    admis: bool
    motifs: tuple[str, ...]
    licence_declaree: str


@dataclass(frozen=True)
class RapportAdmission:
    schema: str
    usage_declare: str
    politique_explicite: bool
    nombre_documents: int
    nombre_admis: int
    nombre_refuses: int
    decisions: tuple[DecisionDocument, ...]
    statut_global: str

    def vers_dict(self) -> dict:
        return {
            "schema": self.schema,
            "usage_declare": self.usage_declare,
            "politique_explicite": self.politique_explicite,
            "nombre_documents": self.nombre_documents,
            "nombre_admis": self.nombre_admis,
            "nombre_refuses": self.nombre_refuses,
            "decisions": [
                {"document_id": d.document_id, "admis": d.admis,
                 "motifs": list(d.motifs), "licence_declaree": d.licence_declaree}
                for d in self.decisions
            ],
            "statut_global": self.statut_global,
            "avertissement": (
                "Décision technique selon une liste blanche fournie par le responsable ; "
                "ce rapport ne constitue pas un avis juridique ni une validation de licence."
            ),
        }


def qualifier_admission(
    documents: Iterable[object],
    *,
    usage_declare: str,
    licences_autorisees: Iterable[str],
) -> RapportAdmission:
    """Applique une liste blanche exacte ; aucun droit n'est déduit du nom d'une licence."""
    if usage_declare not in USAGES_AUTORISES:
        raise ErreurAdmissionDroits("usage_declare_invalide")
    if isinstance(licences_autorisees, (str, bytes)):
        raise ErreurAdmissionDroits("liste_licences_requise_pas_une_chaine")
    licences = tuple(licences_autorisees)
    if not licences or any(not isinstance(x, str) or not x.strip() for x in licences):
        raise ErreurAdmissionDroits("liste_blanche_licences_vide_ou_invalide")
    licences = tuple(sorted(set(x.strip() for x in licences)))

    docs = list(documents)
    if not docs:
        raise ErreurAdmissionDroits("aucun_document")
    decisions = []
    ids = set()
    for doc in docs:
        def valeur(nom: str, defaut=None):
            return doc.get(nom, defaut) if isinstance(doc, dict) else getattr(doc, nom, defaut)

        identifiant = valeur("document_id")
        licence = valeur("licence")
        motifs = []
        if not isinstance(identifiant, str) or not identifiant.strip():
            raise ErreurAdmissionDroits("document_id_absent")
        identifiant = identifiant.strip()
        if identifiant in ids:
            raise ErreurAdmissionDroits("document_id_duplique")
        ids.add(identifiant)
        if not isinstance(licence, str) or not licence.strip():
            motifs.append("LICENCE_ABSENTE")
            licence_affichee = ""
        else:
            licence_affichee = licence.strip()
            if licence_affichee not in licences:
                motifs.append("LICENCE_HORS_LISTE_BLANCHE")
        if valeur("droits_verifies") is not True:
            motifs.append("ATTESTATION_DROITS_ABSENTE")
        attribution = valeur("attribution")
        if not isinstance(attribution, str) or not attribution.strip():
            motifs.append("ATTRIBUTION_ABSENTE")
        url = valeur("source_url")
        parsed = urlparse(url) if isinstance(url, str) else None
        if not parsed or parsed.scheme not in ("http", "https") or not parsed.netloc:
            motifs.append("URL_SOURCE_INVALIDE")
        decisions.append(DecisionDocument(
            identifiant, not motifs, tuple(motifs), licence_affichee
        ))

    admis = sum(d.admis for d in decisions)
    refuses = len(decisions) - admis
    statut = "TOUS_ADMIS_PAR_POLITIQUE" if refuses == 0 else "ADMISSION_BLOQUEE_DOCUMENTS_REFUSES"
    return RapportAdmission(
        SCHEMA_ADMISSION, usage_declare, True, len(decisions), admis, refuses,
        tuple(decisions), statut,
    )
