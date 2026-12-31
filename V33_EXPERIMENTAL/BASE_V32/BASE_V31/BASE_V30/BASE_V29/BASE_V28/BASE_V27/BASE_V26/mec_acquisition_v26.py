"""
mec_acquisition_v26.py — MEC-LLM V26, Expérience A (Acquisition)
================================================================
Acquiert des connaissances nouvelles en français en distinguant :
  - le mot (forme linguistique) ;
  - ses définitions / sens (polysémie non fusionnée) ;
  - son usage / catégorie grammaticale ;
  - le concept auquel il renvoie.

Chaque connaissance possède :
  id, contenu, provenance, statut, date_acquisition, justification, historique.
Ne transforme JAMAIS une hypothèse en fait acquis automatiquement.
"""
from __future__ import annotations

import os
import sys
from datetime import datetime, timezone
from typing import Any, Optional

DOSSIER = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(DOSSIER, "BASE_V25_1")
if BASE not in sys.path:
    sys.path.insert(0, BASE)

from mec_moteur_experimental import MoteurExperimental  # noqa: E402


def _maintenant() -> str:
    return datetime.now(timezone.utc).isoformat()


class AcquisitionV26:
    """Gestionnaire d'acquisition de connaissances nouvelles en français."""

    def __init__(self, moteur: Optional[MoteurExperimental] = None) -> None:
        self.moteur = moteur or MoteurExperimental()
        self.registre: dict[str, dict[str, Any]] = {}
        self.relations: list[dict[str, Any]] = []
        self.sens_par_mot: dict[str, list[str]] = {}  # polysémie explicite
        self.stats = {
            "enregistrees": 0,
            "doublons": 0,
            "ambiguites": 0,
            "contradictions": 0,
            "refusees": 0,
            "hypotheses": 0,
            "incompletes": 0,
        }
        self._compteur = 0
        self._cles_vues: dict[tuple[str, str, str], str] = {}

    def _nouvel_id(self) -> str:
        self._compteur += 1
        return f"ACQ_{self._compteur:04d}"

    def acquerir_mot(
        self,
        mot: str,
        concept: str,
        categorie: str,
        definition: str,
        provenance: str,
        statut: str = "ACQUIS",
        justification: str = "declaration explicite",
    ) -> dict[str, Any]:
        """Enregistre un sens d'un mot sans fusionner les significations distinctes."""
        if not mot or not concept or not definition:
            self.stats["incompletes"] += 1
            return {"statut": "INCOMPLETE", "raison": "mot, concept ou definition manquant"}

        if statut not in ("ACQUIS", "HYPOTHESE"):
            self.stats["refusees"] += 1
            return {"statut": "REFUSE", "raison": f"statut non autorise: {statut}"}

        # Détection de polysémie : même forme linguistique, concept différent
        sens_existants = self.sens_par_mot.get(mot, [])
        est_ambigue = False
        if sens_existants and concept not in sens_existants:
            est_ambigue = True
            self.stats["ambiguites"] += 1

        cle = (mot, "designe_concept", concept)
        if cle in self._cles_vues:
            self.stats["doublons"] += 1
            existant = self.registre[self._cles_vues[cle]]
            existant["historique"].append(
                {"date": _maintenant(), "action": "DOUBLON_IGNORE", "provenance": provenance}
            )
            return existant

        aid = self._nouvel_id()
        date = _maintenant()
        entree = {
            "id": aid,
            "type": "mot_sens",
            "mot": mot,
            "concept": concept,
            "categorie": categorie,
            "definition": definition,
            "contenu": f"{mot} ({categorie}) -> {concept}: {definition}",
            "provenance": provenance,
            "statut": statut,
            "ambigue": est_ambigue,
            "date_acquisition": date,
            "justification": justification,
            "historique": [
                {"date": date, "action": "ACQUISITION", "statut": statut, "provenance": provenance}
            ],
        }
        self.registre[aid] = entree
        self._cles_vues[cle] = aid
        self.sens_par_mot.setdefault(mot, [])
        if concept not in self.sens_par_mot[mot]:
            self.sens_par_mot[mot].append(concept)

        self.relations.append({
            "id_acquisition": aid,
            "sujet": mot,
            "relation": "designe_concept",
            "objet": concept,
            "statut": statut,
            "provenance": provenance,
        })
        if statut == "HYPOTHESE":
            self.stats["hypotheses"] += 1
        self.stats["enregistrees"] += 1
        return entree

    def acquerir_fait(
        self,
        sujet: str,
        relation: str,
        objet: str,
        provenance: str,
        statut: str = "ACQUIS",
        justification: str = "observation explicite",
    ) -> dict[str, Any]:
        """Enregistre un triplet dans la mémoire V25.1 avec traçabilité V26."""
        if not sujet or not relation or not objet:
            self.stats["incompletes"] += 1
            return {"statut": "INCOMPLETE", "raison": "triplet incomplet"}

        if statut not in ("ACQUIS", "HYPOTHESE"):
            self.stats["refusees"] += 1
            return {"statut": "REFUSE", "raison": f"statut non autorise: {statut}"}

        cle = (sujet, relation, objet)
        if cle in self._cles_vues:
            self.stats["doublons"] += 1
            existant = self.registre[self._cles_vues[cle]]
            existant["historique"].append(
                {"date": _maintenant(), "action": "DOUBLON_IGNORE", "provenance": provenance}
            )
            return existant

        # Détection de contradiction directe avant ajout
        oppose = None
        if relation == "possede_propriete":
            oppose = "ne_possede_pas_propriete"
        elif relation == "ne_possede_pas_propriete":
            oppose = "possede_propriete"
        elif relation == "est_identique_à":
            oppose = "est_différent_de"
        elif relation == "est_différent_de":
            oppose = "est_identique_à"

        contradiction = False
        if oppose and (sujet, oppose, objet) in self._cles_vues:
            contradiction = True
            self.stats["contradictions"] += 1

        if statut == "ACQUIS":
            fait = self.moteur.apprendre(sujet, relation, objet, provenance)
        else:
            fait = self.moteur.memoire.enregistrer(
                sujet=sujet, relation=relation, objet=objet,
                origine=provenance, type="HYPOTHESE",
            )
            self.stats["hypotheses"] += 1

        aid = self._nouvel_id()
        date = _maintenant()
        entree = {
            "id": aid,
            "id_memoire": fait.id,
            "type": "fait",
            "sujet": sujet,
            "relation": relation,
            "objet": objet,
            "contenu": f"{sujet} {relation} {objet}",
            "provenance": provenance,
            "statut": statut,
            "contradiction_detectee": contradiction,
            "date_acquisition": date,
            "justification": justification,
            "historique": [
                {"date": date, "action": "ACQUISITION", "statut": statut,
                 "provenance": provenance, "id_memoire": fait.id}
            ],
        }
        self.registre[aid] = entree
        self._cles_vues[cle] = aid
        self.relations.append({
            "id_acquisition": aid,
            "id_memoire": fait.id,
            "sujet": sujet,
            "relation": relation,
            "objet": objet,
            "statut": statut,
            "provenance": provenance,
        })
        self.stats["enregistrees"] += 1
        return entree

    def exporter(self) -> tuple[dict[str, Any], list[dict[str, Any]]]:
        return (
            {"stats": self.stats, "sens_par_mot": self.sens_par_mot, "connaissances": self.registre},
            self.relations,
        )
