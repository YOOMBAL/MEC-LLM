"""
mec_contexte_v27.py — MEC-LLM V27 : Coréférence et contexte multi-phrases
==========================================================================
Résout les pronoms et anaphores simples ('il', 'elle', 'celui-ci', 'celle-ci',
'son', 'sa') sur un historique de phrases, en marquant explicitement AMBIGU
lorsque plusieurs antécédents compatibles existent.
"""
from __future__ import annotations

import re
from typing import Any, Optional

GENRE_LEXIQUE: dict[str, str] = {
    "mécanicien": "M", "mecanicien": "M", "chat": "M", "chien": "M",
    "tigre": "M", "professeur": "M", "médecin": "M", "medecin": "M",
    "avocat": "M", "voisin": "M", "client": "M", "garagiste": "M",
    "voiture": "F", "baleine": "F", "table": "F", "pomme": "F",
    "maîtresse": "F", "maitresse": "F", "femme": "F", "voisine": "F",
    "maison": "F", "clé": "F", "cle": "F", "batterie": "F",
}


class ContexteDiscoursV27:
    """Suivi des entités mentionnées pour la résolution d'anaphores."""

    def __init__(self) -> None:
        self.entites: list[dict[str, Any]] = []  # ordre d'apparition
        self.journal: list[dict[str, Any]] = []

    def enregistrer_entite(self, nom: str, genre: Optional[str] = None, role: str = "sujet") -> None:
        n = nom.strip().lower()
        g = genre or GENRE_LEXIQUE.get(n)
        self.entites.append({"nom": n, "genre": g, "role": role})

    def resoudre_pronom(self, pronom: str) -> dict[str, Any]:
        p = pronom.strip().lower()
        if p in ("il", "lui", "celui-ci"):
            genre_cible = "M"
        elif p in ("elle", "celle-ci"):
            genre_cible = "F"
        else:
            return {"pronom": pronom, "statut": "INCONNU", "referent": None,
                    "raison": "pronom non pris en charge"}

        if p in ("celui-ci", "celle-ci"):
            # Anaphore proche : le dernier référent compatible en genre
            for ent in reversed(self.entites):
                if ent["genre"] == genre_cible:
                    res = {"pronom": pronom, "statut": "RESOLU", "referent": ent["nom"],
                           "regle": "ANAPHORE_PROCHE"}
                    self.journal.append(res)
                    return res

        # Pronoms personnels il / elle : ambigu si > 1 entité distincte du même genre
        candidats = list(dict.fromkeys(
            e["nom"] for e in self.entites if e["genre"] == genre_cible
        ))
        if len(candidats) == 1:
            res = {"pronom": pronom, "statut": "RESOLU", "referent": candidats[0],
                   "regle": "COREPHERENCE_UNIQUE_GENRE"}
        elif len(candidats) > 1:
            res = {"pronom": pronom, "statut": "AMBIGU", "referent": None,
                   "candidats": candidats, "regle": "MULTIPLES_ANTECEDENTS_COMPATIBLES"}
        else:
            res = {"pronom": pronom, "statut": "INCONNU", "referent": None,
                   "raison": "aucun antecedent compatible"}
        self.journal.append(res)
        return res

    def resoudre_phrase(self, phrase: str) -> dict[str, Any]:
        """Substitue un pronom initial s'il est résolu de manière non ambiguë."""
        p = phrase.strip()
        m = re.match(r"^(il|elle|celui-ci|celle-ci)\b(.*)$", p, flags=re.IGNORECASE)
        if not m:
            return {"phrase_originale": p, "phrase_resolue": p, "statut": "INCHANGE", "resolution": None}
        res = self.resoudre_pronom(m.group(1))
        if res["statut"] == "RESOLU":
            return {
                "phrase_originale": p,
                "phrase_resolue": f"{res['referent']}{m.group(2)}",
                "statut": "RESOLU",
                "resolution": res,
            }
        return {
            "phrase_originale": p,
            "phrase_resolue": p,
            "statut": res["statut"],
            "resolution": res,
        }
