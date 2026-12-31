"""
mec_contradictions.py
=====================
Detection des contradictions dans la memoire MEC-LLM.

Ce module ne fait AUCUNE resolution automatique. Il produit un diagnostic
complet (les deux faits, le type, les identifiants, le statut, une proposition
de resolution) et attend une validation humaine explicite.

Ce module ne depend que de la bibliotheque standard Python.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Optional

from mec_memoire import (
    Connaissance,
    Memoire,
    StatutConnaissance,
    TypeConnaissance,
)


# --------------------------------------------------------------------------
# Vocabulaire
# --------------------------------------------------------------------------

class TypeContradiction(str, Enum):
    """Types d'incompatibilite detectables par le moteur."""
    PROPRIETE_OPPOSEE = "PROPRIETE_OPPOSEE"
    RELATION_OPPOSEE = "RELATION_OPPOSEE"
    IDENTITE_OPPOSEE = "IDENTITE_OPPOSEE"
    CLASSE_NON_APPARTENANCE = "CLASSE_NON_APPARTENANCE"


# Paires de relations incompatibles appliquees a un meme (sujet, objet)
PAIRES_OPPOSEES: tuple[tuple[str, str, TypeContradiction], ...] = (
    ("possede_propriete", "ne_possede_pas_propriete",
     TypeContradiction.PROPRIETE_OPPOSEE),
    ("est_identique_à", "est_différent_de",
     TypeContradiction.IDENTITE_OPPOSEE),
    ("est_un", "est_différent_de",
     TypeContradiction.CLASSE_NON_APPARTENANCE),
)


STATUTS_POUR_CONTRADICTION: tuple[str, ...] = (
    StatutConnaissance.VALIDE.value,
    StatutConnaissance.A_VERIFIER.value,
    StatutConnaissance.CONTRADICTOIRE.value,
)


# --------------------------------------------------------------------------
# Structure
# --------------------------------------------------------------------------

@dataclass
class Contradiction:
    """Diagnostic d'une incompatibilite. Aucune resolution automatique."""
    id: str
    type: str
    sujet: str
    objet: str
    fait_a: str          # identifiant du premier fait
    fait_b: str          # identifiant du second fait
    relation_a: str
    relation_b: str
    date_detection: str
    statut: str = "OUVERTE"
    proposition_resolution: list[dict[str, Any]] = field(default_factory=list)
    resolution_humaine: Optional[dict[str, Any]] = None

    def en_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "type": self.type,
            "sujet": self.sujet,
            "objet": self.objet,
            "fait_a": self.fait_a,
            "fait_b": self.fait_b,
            "relation_a": self.relation_a,
            "relation_b": self.relation_b,
            "date_detection": self.date_detection,
            "statut": self.statut,
            "proposition_resolution": self.proposition_resolution,
            "resolution_humaine": self.resolution_humaine,
        }


# --------------------------------------------------------------------------
# Detecteur
# --------------------------------------------------------------------------

def _maintenant() -> str:
    return datetime.now(timezone.utc).isoformat()


class DetecteurContradictions:
    """
    Analyse la memoire et retourne la liste des contradictions.

    Regles de detection :
      - seuls les faits non REJETE participent ;
      - deux faits de relations opposees sur le meme (sujet, objet) sont
        incompatibles ;
      - les faits DEDUIT ne sont pas ignores mais ne sont pas consideres
        comme des observations (traçabilite conservee).
    """

    def __init__(self) -> None:
        self._compteur: int = 0
        self._journal: list[dict[str, Any]] = []

    def _nouvel_id(self) -> str:
        self._compteur += 1
        return f"CONTRADICTION_{self._compteur:03d}"

    def _proposition(self, fait_a: Connaissance,
                     fait_b: Connaissance, type_: TypeContradiction) -> list[dict[str, Any]]:
        """Options soumises a l'humain. Rien n'est applique automatiquement."""
        return [
            {
                "option": "conserver_A_rejeter_B",
                "description": (
                    f"Conserver {fait_a.id} ({fait_a.relation}) et "
                    f"rejeter {fait_b.id} ({fait_b.relation})"
                ),
                "risque": "peut supprimer une information correcte",
            },
            {
                "option": "conserver_B_rejeter_A",
                "description": (
                    f"Conserver {fait_b.id} ({fait_b.relation}) et "
                    f"rejeter {fait_a.id} ({fait_a.relation})"
                ),
                "risque": "peut supprimer une information correcte",
            },
            {
                "option": "marquer_a_verifier",
                "description": (
                    "Conserver les deux faits et passer leur statut a "
                    "A_VERIFIER en attendant une source externe"
                ),
                "risque": "la contradiction reste ouverte",
            },
            {
                "option": "aucune_action",
                "description": "Ne rien changer (la contradiction reste signalée)",
                "risque": "la memoire reste incoherente",
            },
        ]

    def detecter(self, memoire: Memoire) -> list[Contradiction]:
        """Parcourt la memoire et retourne toutes les contradictions."""
        candidats = [
            f for f in memoire.tous()
            if f.statut in STATUTS_POUR_CONTRADICTION
        ]
        par_cle: dict[tuple[str, str], list[Connaissance]] = {}
        for fait in candidats:
            par_cle.setdefault((fait.sujet, fait.objet), []).append(fait)

        contradictions: list[Contradiction] = []
        for (sujet, objet), faits in sorted(par_cle.items()):
            for i, fait_a in enumerate(faits):
                for fait_b in faits[i + 1:]:
                    for rel_a, rel_b, type_ in PAIRES_OPPOSEES:
                        couples = {
                            (fait_a.relation, fait_b.relation),
                            (fait_b.relation, fait_a.relation),
                        }
                        if (rel_a, rel_b) in couples:
                            contradiction = Contradiction(
                                id=self._nouvel_id(),
                                type=type_.value,
                                sujet=sujet,
                                objet=objet,
                                fait_a=fait_a.id,
                                fait_b=fait_b.id,
                                relation_a=fait_a.relation,
                                relation_b=fait_b.relation,
                                date_detection=_maintenant(),
                                proposition_resolution=self._proposition(
                                    fait_a, fait_b, type_
                                ),
                            )
                            contradictions.append(contradiction)
                            self._journal.append({
                                "action": "DETECTION",
                                "contradiction": contradiction.id,
                                "date": contradiction.date_detection,
                            })
                            break
        return contradictions

    def resoudre(self, memoire: Memoire, contradiction: Contradiction,
                 option: str) -> dict[str, Any]:
        """
        Applique UNIQUEMENT une resolution humainement choisie.
        Le choix est enregistre ; aucune decision n'est prise par le moteur.
        """
        if option not in {
            "conserver_A_rejeter_B", "conserver_B_rejeter_A",
            "marquer_a_verifier", "aucune_action",
        }:
            raise ValueError(f"option de resolution inconnue: {option!r}")

        resultat: dict[str, Any] = {
            "contradiction": contradiction.id,
            "option": option,
            "date": _maintenant(),
            "modifications": [],
        }

        try:
            if option == "conserver_A_rejeter_B":
                memoire.changer_statut(contradiction.fait_a,
                                       StatutConnaissance.VALIDE.value)
                memoire.changer_statut(contradiction.fait_b,
                                       StatutConnaissance.REJETE.value)
                resultat["modifications"] = [
                    {"id": contradiction.fait_a, "statut": "VALIDE"},
                    {"id": contradiction.fait_b, "statut": "REJETE"},
                ]
            elif option == "conserver_B_rejeter_A":
                memoire.changer_statut(contradiction.fait_b,
                                       StatutConnaissance.VALIDE.value)
                memoire.changer_statut(contradiction.fait_a,
                                       StatutConnaissance.REJETE.value)
                resultat["modifications"] = [
                    {"id": contradiction.fait_b, "statut": "VALIDE"},
                    {"id": contradiction.fait_a, "statut": "REJETE"},
                ]
            elif option == "marquer_a_verifier":
                memoire.changer_statut(contradiction.fait_a,
                                       StatutConnaissance.A_VERIFIER.value)
                memoire.changer_statut(contradiction.fait_b,
                                       StatutConnaissance.A_VERIFIER.value)
                resultat["modifications"] = [
                    {"id": contradiction.fait_a, "statut": "A_VERIFIER"},
                    {"id": contradiction.fait_b, "statut": "A_VERIFIER"},
                ]
            else:  # aucune_action
                resultat["modifications"] = []
        except Exception as exc:  # la memoire ne doit jamais etre corrompue
            resultat["erreur"] = repr(exc)
            return resultat

        contradiction.statut = "RESOLUE_HUMAINE"
        contradiction.resolution_humaine = resultat
        self._journal.append({"action": "RESOLUTION_HUMAINE", **resultat})
        return resultat

    def journal(self) -> list[dict[str, Any]]:
        return list(self._journal)
