"""
M01 — mec_corpus_naturels_v56.py
Acquisition et structuration de corpus français multi-domaines (10 domaines).
"""
from __future__ import annotations

DOMAINES_V56 = (
    "Langue française",
    "Mathématiques",
    "Physique",
    "Chimie",
    "Informatique",
    "Électricité",
    "Biologie",
    "Géographie",
    "Histoire",
    "Économie",
)


def enregistrer_document(doc_id: str, domaine: str, texte: str, auteur: str = "", date: str = "") -> dict:
    brut = texte or ""
    statut = "INCOMPLET_VIDE" if not brut.strip() else "ACQUIS"
    return {
        "doc_id": doc_id,
        "domaine": domaine,
        "texte": brut,
        "auteur": auteur,
        "date": date,
        "longueur": len(brut),
        "statut": statut,
    }


def generer_corpus_200() -> list[dict]:
    """Génère un corpus d'évaluation structuré de 200 documents (20 par domaine)."""
    docs = []
    for d in DOMAINES_V56:
        for i in range(1, 21):
            docs.append(enregistrer_document(
                f"{d[:3].upper()}_{i:02d}",
                d,
                f"Document {i} du domaine {d}. Un concept_{i} est défini comme une notion de {d}.",
                auteur="Corpus_V56",
                date="2026-12-28",
            ))
    return docs
