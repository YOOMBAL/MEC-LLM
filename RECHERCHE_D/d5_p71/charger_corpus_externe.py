# -*- coding: utf-8 -*-
"""D5-P71 — ingestion traçable et séparation de corpus français externes.

Aucune donnée n'est incluse ici. Le module ne télécharge rien et ne présume
pas qu'une licence autorise un usage donné : il exige une déclaration explicite
de provenance, de licence et de vérification des droits par le responsable.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import re
import sys
from typing import Iterable
from urllib.parse import urlparse

_D5_DIR = Path(__file__).resolve().parent.parent
_P69_DIR = _D5_DIR / "d5_p69"
if str(_P69_DIR) not in sys.path:
    sys.path.insert(0, str(_P69_DIR))

from stabilite_distributionnelle import evaluer_stabilite


class ErreurCorpusExterne(ValueError):
    """Manifeste externe invalide ou corpus impropre à la séparation."""


@dataclass(frozen=True)
class DocumentSource:
    document_id: str
    titre: str
    createur: str
    source_url: str
    licence: str
    attribution: str
    droits_verifies: bool
    texte: str


@dataclass(frozen=True)
class CorpusPartitionne:
    train: tuple[str, ...]
    test: tuple[str, ...]
    documents_train: tuple[str, ...]
    documents_test: tuple[str, ...]
    empreinte_manifeste: str
    graine: str

    def vers_dict(self) -> dict:
        return {
            "nombre_phrases_train": len(self.train),
            "nombre_phrases_test": len(self.test),
            "documents_train": list(self.documents_train),
            "documents_test": list(self.documents_test),
            "empreinte_manifeste": self.empreinte_manifeste,
            "graine": self.graine,
            "statut": "CORPUS_SOURCE_AUDITABLE_SEPARATION_PAR_DOCUMENT",
        }


def _phrase_normalisee(phrase: str) -> str:
    return " ".join(phrase.casefold().split())


def _decouper_phrases(texte: str) -> list[str]:
    # Découpage volontairement simple ; ce n'est pas une analyse syntaxique.
    return [p.strip() for p in re.split(r"(?<=[.!?])\s+", texte.strip()) if p.strip()]


def _valider_document(obj: dict, ligne: int) -> DocumentSource:
    if not isinstance(obj, dict):
        raise ErreurCorpusExterne(f"ligne_{ligne}:objet_json_requis")
    champs = ("document_id", "titre", "createur", "source_url", "licence", "attribution", "droits_verifies", "texte")
    for champ in champs:
        if champ not in obj:
            raise ErreurCorpusExterne(f"ligne_{ligne}:champ_manquant:{champ}")
    for champ in ("document_id", "titre", "createur", "source_url", "licence", "attribution", "texte"):
        if not isinstance(obj[champ], str) or not obj[champ].strip():
            raise ErreurCorpusExterne(f"ligne_{ligne}:champ_vide_ou_invalide:{champ}")
    if type(obj["droits_verifies"]) is not bool or not obj["droits_verifies"]:
        raise ErreurCorpusExterne(f"ligne_{ligne}:droits_non_confirmes")
    parsed = urlparse(obj["source_url"])
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ErreurCorpusExterne(f"ligne_{ligne}:url_source_invalide")
    if len(_decouper_phrases(obj["texte"])) < 2:
        raise ErreurCorpusExterne(f"ligne_{ligne}:au_moins_deux_phrases_requises")
    return DocumentSource(
        document_id=obj["document_id"].strip(),
        titre=obj["titre"].strip(),
        createur=obj["createur"].strip(),
        source_url=obj["source_url"].strip(),
        licence=obj["licence"].strip(),
        attribution=obj["attribution"].strip(),
        droits_verifies=True,
        texte=obj["texte"].strip(),
    )


def lire_manifeste_jsonl(chemin: str | Path) -> tuple[list[DocumentSource], str]:
    path = Path(chemin)
    if not path.is_file():
        raise ErreurCorpusExterne("fichier_manifeste_introuvable")
    brut = path.read_bytes()
    try:
        contenu = brut.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ErreurCorpusExterne("manifeste_utf8_requis") from exc
    documents = []
    for numero, ligne in enumerate(contenu.splitlines(), start=1):
        if not ligne.strip():
            continue
        try:
            obj = json.loads(ligne)
        except json.JSONDecodeError as exc:
            raise ErreurCorpusExterne(f"ligne_{numero}:json_invalide") from exc
        documents.append(_valider_document(obj, numero))
    if len(documents) < 4:
        raise ErreurCorpusExterne("au_moins_quatre_documents_sources_requis")
    ids = [d.document_id for d in documents]
    if len(set(ids)) != len(ids):
        raise ErreurCorpusExterne("document_id_duplique")
    empreinte = hashlib.sha256(brut).hexdigest()
    return documents, empreinte


def partitionner_documents(
    documents: Iterable[DocumentSource],
    empreinte_manifeste: str,
    *,
    graine: str = "MEC-LLM-D5-P71-v1",
    proportion_test: float = 0.25,
) -> CorpusPartitionne:
    docs = list(documents)
    if len(docs) < 4:
        raise ErreurCorpusExterne("au_moins_quatre_documents_requis")
    if not isinstance(graine, str) or not graine.strip():
        raise ErreurCorpusExterne("graine_invalide")
    if not isinstance(proportion_test, (int, float)) or not 0.0 < proportion_test < 1.0:
        raise ErreurCorpusExterne("proportion_test_invalide")
    ids = [d.document_id for d in docs]
    if len(set(ids)) != len(ids):
        raise ErreurCorpusExterne("document_id_duplique")

    ordre = sorted(docs, key=lambda d: hashlib.sha256((graine + "\0" + d.document_id).encode("utf-8")).hexdigest())
    n_test = max(2, min(len(docs) - 2, round(len(docs) * proportion_test)))
    docs_test = ordre[:n_test]
    docs_train = ordre[n_test:]

    phrases_train = [p for d in docs_train for p in _decouper_phrases(d.texte)]
    phrases_test = [p for d in docs_test for p in _decouper_phrases(d.texte)]
    normalisees_train = {_phrase_normalisee(p) for p in phrases_train}
    normalisees_test = {_phrase_normalisee(p) for p in phrases_test}
    if normalisees_train & normalisees_test:
        raise ErreurCorpusExterne("fuite_phrase_identique_entre_documents")

    try:
        evaluer_stabilite(phrases_train, phrases_test)
    except ValueError as exc:
        raise ErreurCorpusExterne(f"partitions_non_evaluables:{exc}") from exc

    return CorpusPartitionne(
        train=tuple(phrases_train),
        test=tuple(phrases_test),
        documents_train=tuple(sorted(d.document_id for d in docs_train)),
        documents_test=tuple(sorted(d.document_id for d in docs_test)),
        empreinte_manifeste=empreinte_manifeste,
        graine=graine,
    )


def charger_et_partitionner(
    chemin: str | Path,
    *,
    graine: str = "MEC-LLM-D5-P71-v1",
    proportion_test: float = 0.25,
) -> CorpusPartitionne:
    documents, empreinte = lire_manifeste_jsonl(chemin)
    return partitionner_documents(
        documents, empreinte, graine=graine, proportion_test=proportion_test
    )
