"""
mec_coref_longue_v28.py — MEC-LLM V28, Axe C : Coréférence longue distance
==========================================================================
Suit les entités nommées ou définies à travers plusieurs paragraphes.
Conserve les candidats et retourne explicitement AMBIGU lorsque plusieurs
antécédents restent compatibles. Ne force jamais une résolution.
"""
from __future__ import annotations

import re
from typing import Any, Optional

GENRE_LEXIQUE = {
    "mécanicien": "M", "mecanicien": "M", "client": "M", "chercheur": "M",
    "directeur": "M", "médecin": "M", "medecin": "M", "chat": "M", "chien": "M",
    "laboratoire": "M", "atelier": "M", "véhicule": "M", "vehicule": "M",
    "voiture": "F", "directrice": "F", "chercheuse": "F", "station": "F",
    "batterie": "F", "entreprise": "F", "machine": "F", "équipe": "F", "equipe": "F",
}


class CorefLongueV28:
    """Résolveur de coréférence inter-paragraphes conservant la provenance."""

    def __init__(self) -> None:
        self.mentions: list[dict[str, Any]] = []

    def enregistrer(self, entite: str, phrase_id: str, genre: Optional[str] = None) -> None:
        e = entite.strip().lower()
        g = genre or GENRE_LEXIQUE.get(e)
        self.mentions.append({"entite": e, "phrase_id": phrase_id, "genre": g})

    def resoudre(self, pronom: str, phrase_id: str) -> dict[str, Any]:
        p = pronom.strip().lower()
        if p in ("il", "lui", "celui-ci", "son", "ce dernier"):
            g = "M"
        elif p in ("elle", "celle-ci", "sa", "cette dernière", "cette derniere"):
            g = "F"
        else:
            return {"pronom": pronom, "phrase_id": phrase_id, "statut": "INCONNU",
                    "referent": None, "candidats": []}

        if p in ("celui-ci", "celle-ci", "ce dernier", "cette dernière", "cette derniere"):
            for m in reversed(self.mentions):
                if m["genre"] == g:
                    return {
                        "pronom": pronom, "phrase_id": phrase_id,
                        "statut": "RESOLU", "referent": m["entite"],
                        "source_phrase_id": m["phrase_id"],
                        "regle": "ANAPHORE_PROCHE_LONGUE_DISTANCE",
                    }

        candidats = list(dict.fromkeys(m["entite"] for m in self.mentions if m["genre"] == g))
        if len(candidats) == 1:
            source = next(m["phrase_id"] for m in reversed(self.mentions) if m["entite"] == candidats[0])
            return {
                "pronom": pronom, "phrase_id": phrase_id,
                "statut": "RESOLU", "referent": candidats[0],
                "source_phrase_id": source,
                "regle": "COREFERENCE_UNIQUE_PARAGRAPHES",
            }
        if len(candidats) > 1:
            return {
                "pronom": pronom, "phrase_id": phrase_id,
                "statut": "AMBIGU", "referent": None,
                "candidats": candidats,
                "regle": "MULTIPLES_ANTECEDENTS_INTER_PARAGRAPHES",
            }
        return {
            "pronom": pronom, "phrase_id": phrase_id,
            "statut": "INCONNU", "referent": None,
            "candidats": [],
        }
