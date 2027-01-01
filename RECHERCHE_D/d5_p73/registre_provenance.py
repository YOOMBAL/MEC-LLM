# -*- coding: utf-8 -*-
"""D5-P73 — registre de provenance vérifiable des partitions P71.

Le registre conserve les métadonnées et les empreintes des documents, mais
n'embarque pas les textes sources. Il ne certifie pas juridiquement les licences.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import sys
from typing import Iterable
from urllib.parse import urlparse

_D5_DIR = Path(__file__).resolve().parent.parent
_P71_DIR = _D5_DIR / "d5_p71"
if str(_P71_DIR) not in sys.path:
    sys.path.insert(0, str(_P71_DIR))

from charger_corpus_externe import CorpusPartitionne, DocumentSource


SCHEMA_REGISTRE = "MEC-LLM-D5-P73-1"
_HEX_256 = re.compile(r"^[0-9a-f]{64}$")


class ErreurRegistreProvenance(ValueError):
    """Registre de provenance incohérent, incomplet ou altéré."""


def _json_canonique(objet: object) -> bytes:
    return json.dumps(
        objet, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")


def _sha256(contenu: bytes) -> str:
    return hashlib.sha256(contenu).hexdigest()


def _decouper(texte: str) -> list[str]:
    return [
        segment.strip()
        for segment in re.split(r"(?<=[.!?])\s+", texte.strip())
        if segment.strip()
    ]


def _normaliser_phrase(phrase: str) -> str:
    return " ".join(phrase.casefold().split())


def construire_registre(
    documents: Iterable[DocumentSource],
    partition: CorpusPartitionne,
) -> dict[str, object]:
    """Construit un registre déterministe, sans inclure le texte des sources."""
    docs = list(documents)
    if len(docs) < 4:
        raise ErreurRegistreProvenance("au_moins_quatre_documents_requis")

    empreinte_manifeste = partition.empreinte_manifeste
    if not isinstance(empreinte_manifeste, str) or not _HEX_256.fullmatch(
        empreinte_manifeste
    ):
        raise ErreurRegistreProvenance("empreinte_manifeste_invalide")
    if not isinstance(partition.graine, str) or not partition.graine.strip():
        raise ErreurRegistreProvenance("graine_invalide")

    ids = [doc.document_id for doc in docs]
    if any(not isinstance(value, str) or not value.strip() for value in ids):
        raise ErreurRegistreProvenance("document_id_invalide")
    if len(ids) != len(set(ids)):
        raise ErreurRegistreProvenance("document_id_duplique")

    train_ids = set(partition.documents_train)
    test_ids = set(partition.documents_test)
    tous_ids = set(ids)
    if not train_ids or not test_ids:
        raise ErreurRegistreProvenance("partition_vide")
    if train_ids & test_ids:
        raise ErreurRegistreProvenance("document_dans_deux_partitions")
    if train_ids | test_ids != tous_ids:
        raise ErreurRegistreProvenance("couverture_documents_incomplete")

    phrases_train = tuple(partition.train)
    phrases_test = tuple(partition.test)
    if any(not isinstance(p, str) or not p.strip() for p in phrases_train + phrases_test):
        raise ErreurRegistreProvenance("phrase_vide_ou_invalide")
    normalisees_train = {_normaliser_phrase(p) for p in phrases_train}
    normalisees_test = {_normaliser_phrase(p) for p in phrases_test}
    if normalisees_train & normalisees_test:
        raise ErreurRegistreProvenance("fuite_phrase_identique_entre_partitions")

    documents_registre: list[dict[str, object]] = []
    total_train = 0
    total_test = 0
    for doc in sorted(docs, key=lambda item: item.document_id):
        for champ in ("titre", "createur", "source_url", "licence", "attribution", "texte"):
            valeur = getattr(doc, champ, None)
            if not isinstance(valeur, str) or not valeur.strip():
                raise ErreurRegistreProvenance(f"metadonnees_invalides:{champ}")
        if doc.droits_verifies is not True:
            raise ErreurRegistreProvenance("droits_non_confirmes")
        parsed = urlparse(doc.source_url)
        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            raise ErreurRegistreProvenance("url_source_invalide")

        nombre_phrases = len(_decouper(doc.texte))
        if nombre_phrases < 2:
            raise ErreurRegistreProvenance("document_trop_court")
        etiquette = "TRAIN" if doc.document_id in train_ids else "TEST"
        if etiquette == "TRAIN":
            total_train += nombre_phrases
        else:
            total_test += nombre_phrases

        documents_registre.append(
            {
                "document_id": doc.document_id,
                "partition": etiquette,
                "titre": doc.titre.strip(),
                "createur": doc.createur.strip(),
                "source_url": doc.source_url.strip(),
                "licence": doc.licence.strip(),
                "attribution": doc.attribution.strip(),
                "droits_verifies": True,
                "empreinte_texte_sha256": _sha256(doc.texte.strip().encode("utf-8")),
                "nombre_phrases": nombre_phrases,
            }
        )

    if total_train != len(phrases_train) or total_test != len(phrases_test):
        raise ErreurRegistreProvenance("comptage_phrases_incoherent")

    resume = {
        "nombre_documents_total": len(docs),
        "nombre_documents_train": len(train_ids),
        "nombre_documents_test": len(test_ids),
        "nombre_phrases_train": total_train,
        "nombre_phrases_test": total_test,
    }
    corps: dict[str, object] = {
        "schema": SCHEMA_REGISTRE,
        "protocole_partition": "D5-P71",
        "empreinte_manifeste_sha256": empreinte_manifeste,
        "graine_partition": partition.graine,
        "resume": resume,
        "documents": documents_registre,
        "texte_source_inclus": False,
    }
    return {
        **corps,
        "empreinte_registre_sha256": _sha256(_json_canonique(corps)),
    }


def verifier_registre(registre: object) -> bool:
    """Vérifie l'intégrité cryptographique et la cohérence interne du registre."""
    if not isinstance(registre, dict):
        raise ErreurRegistreProvenance("objet_registre_requis")
    empreinte = registre.get("empreinte_registre_sha256")
    if not isinstance(empreinte, str) or not _HEX_256.fullmatch(empreinte):
        raise ErreurRegistreProvenance("empreinte_registre_invalide")

    corps = {cle: valeur for cle, valeur in registre.items() if cle != "empreinte_registre_sha256"}
    if _sha256(_json_canonique(corps)) != empreinte:
        raise ErreurRegistreProvenance("empreinte_registre_non_conforme")
    if registre.get("schema") != SCHEMA_REGISTRE:
        raise ErreurRegistreProvenance("schema_registre_inconnu")
    if registre.get("protocole_partition") != "D5-P71":
        raise ErreurRegistreProvenance("protocole_partition_inconnu")
    if registre.get("texte_source_inclus") is not False:
        raise ErreurRegistreProvenance("texte_source_interdit_dans_registre")
    if not _HEX_256.fullmatch(str(registre.get("empreinte_manifeste_sha256", ""))):
        raise ErreurRegistreProvenance("empreinte_manifeste_invalide")
    graine = registre.get("graine_partition")
    if not isinstance(graine, str) or not graine.strip():
        raise ErreurRegistreProvenance("graine_invalide")

    documents = registre.get("documents")
    if not isinstance(documents, list) or len(documents) < 4:
        raise ErreurRegistreProvenance("liste_documents_invalide")
    ids: set[str] = set()
    comptes = {"TRAIN": 0, "TEST": 0}
    phrases = {"TRAIN": 0, "TEST": 0}
    for doc in documents:
        if not isinstance(doc, dict):
            raise ErreurRegistreProvenance("document_registre_invalide")
        if "texte" in doc:
            raise ErreurRegistreProvenance("texte_source_interdit_dans_registre")
        identifiant = doc.get("document_id")
        if not isinstance(identifiant, str) or not identifiant.strip() or identifiant in ids:
            raise ErreurRegistreProvenance("document_id_invalide_ou_duplique")
        ids.add(identifiant)
        partition = doc.get("partition")
        if partition not in comptes:
            raise ErreurRegistreProvenance("partition_document_invalide")
        for champ in ("titre", "createur", "source_url", "licence", "attribution"):
            if not isinstance(doc.get(champ), str) or not doc[champ].strip():
                raise ErreurRegistreProvenance(f"metadonnees_invalides:{champ}")
        parsed = urlparse(doc["source_url"])
        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            raise ErreurRegistreProvenance("url_source_invalide")
        if doc.get("droits_verifies") is not True:
            raise ErreurRegistreProvenance("droits_non_confirmes")
        if not isinstance(doc.get("empreinte_texte_sha256"), str) or not _HEX_256.fullmatch(
            doc["empreinte_texte_sha256"]
        ):
            raise ErreurRegistreProvenance("empreinte_texte_invalide")
        nombre = doc.get("nombre_phrases")
        if type(nombre) is not int or nombre < 2:
            raise ErreurRegistreProvenance("nombre_phrases_invalide")
        comptes[partition] += 1
        phrases[partition] += nombre

    resume_attendu = {
        "nombre_documents_total": len(documents),
        "nombre_documents_train": comptes["TRAIN"],
        "nombre_documents_test": comptes["TEST"],
        "nombre_phrases_train": phrases["TRAIN"],
        "nombre_phrases_test": phrases["TEST"],
    }
    if not comptes["TRAIN"] or not comptes["TEST"]:
        raise ErreurRegistreProvenance("partition_vide")
    if registre.get("resume") != resume_attendu:
        raise ErreurRegistreProvenance("resume_incoherent")
    return True


def ecrire_registre(
    registre: dict[str, object],
    chemin: str | Path,
    *,
    autoriser_remplacement: bool = False,
) -> Path:
    """Écrit un registre vérifié ; refuse d'écraser un fichier par défaut."""
    verifier_registre(registre)
    cible = Path(chemin)
    cible.parent.mkdir(parents=True, exist_ok=True)
    mode = "w" if autoriser_remplacement else "x"
    with cible.open(mode, encoding="utf-8", newline="\n") as fichier:
        json.dump(registre, fichier, ensure_ascii=False, indent=2, sort_keys=True)
        fichier.write("\n")
    return cible


def lire_registre(chemin: str | Path) -> dict[str, object]:
    """Charge un registre UTF-8 et refuse tout document altéré ou non conforme."""
    try:
        with Path(chemin).open("r", encoding="utf-8") as fichier:
            registre = json.load(fichier)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ErreurRegistreProvenance("fichier_registre_illisible") from exc
    verifier_registre(registre)
    return registre
