"""
mec_raisonnement.py
===================
Moteur de deduction symbolique et d'heritage des proprietes.

Ce module ne depend que de la bibliotheque standard Python et de
mec_memoire (MECError, Connaissance, Memoire).

Regles implementees (toutes explicites et tracables)
-----------------------------------------------------
R1 TRANSITIVITE_EST_UN
    A est_un B, B est_un C  =>  A est_un C
R2 HERITAGE_PROPRIETE_DESCENDANT
    C est_un P, P possede X  =>  C possede X
    (sens unique : la propriete descend de l'ancetre vers le descendant.
     Aucune propagation vers le haut ni entre branches.)
R3 INSTANCIATION_REGLE_EXPLICITE
    Regle: "Tout K est_un C"  +  instance est_un K  =>  instance est_un C
R4 IDENTITE_PROPAGE_EST_UN
    A est_identique_à B, B est_un C  =>  A est_un C
R5 NEGATION_BLOQUE
    Si le fait oppose existe (ne_possede_pas_propriete / est_différent_de),
    aucune deduction positive n'est produite.

Garanties
---------
- Une deduction n'est JAMAIS une observation : toute conclusion produite
  porte le type DEDUIT et les identifiants de ses premices.
- Les faits DEDUIT ne servent jamais de premisse a une nouvelle deduction
  (anti-circularite). Seuls les faits ACQUIS (et les regles explicites)
  sont des sources.
- Cycles : tout parcours est borne par max_profondeur et un ensemble de
  noeuds visites. Une relation circulaire est journalisee, pas bouclee.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Iterable, Optional

from mec_memoire import (
    Connaissance,
    Memoire,
    TypeConnaissance,
)


# --------------------------------------------------------------------------
# Structures
# --------------------------------------------------------------------------

@dataclass
class Regle:
    """Regle generale explicite, distincte d'un fait particulier."""
    id: str
    classe: str
    relation: str
    objet: str
    origine: str
    date_enregistrement: str
    type: str = "REGLE_GENERALE"
    meta: dict[str, Any] = field(default_factory=dict)

    def en_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "classe": self.classe,
            "relation": self.relation,
            "objet": self.objet,
            "origine": self.origine,
            "date_enregistrement": self.date_enregistrement,
            "type": self.type,
            "meta": self.meta,
        }


@dataclass
class Preuve:
    """Resultat d'une verification. Traçabilite complete."""
    sujet: str
    relation: str
    objet: str
    statut: str                      # ACQUIS | DEDUIT | INCONNU | CONTREDIT
    regle: str
    premices: list[str] = field(default_factory=list)
    etapes: list[str] = field(default_factory=list)
    profondeur: int = 0
    date: str = ""
    detail: dict[str, Any] = field(default_factory=dict)

    def en_dict(self) -> dict[str, Any]:
        return {
            "conclusion": [self.sujet, self.relation, self.objet],
            "statut": self.statut,
            "regle": self.regle,
            "premices": self.premices,
            "etapes": self.etapes,
            "profondeur": self.profondeur,
            "date": self.date,
            "detail": self.detail,
        }


def _maintenant() -> str:
    return datetime.now(timezone.utc).isoformat()


# --------------------------------------------------------------------------
# Moteur
# --------------------------------------------------------------------------

class MoteurRaisonnement:
    """Moteur de deduction symbolique sur une Memoire."""

    def __init__(self, memoire: Memoire, max_profondeur: int = 50) -> None:
        self.memoire = memoire
        self.max_profondeur = max_profondeur
        self.regles: dict[str, Regle] = {}
        self._compteur_regles = 0
        self._journal: list[dict[str, Any]] = []

    # ------------------------- sources -------------------------------

    def _faits_sources(self) -> list[Connaissance]:
        """Premisses autorisables : uniquement des faits ACQUIS."""
        return [
            f for f in self.memoire.rechercher(
                type=TypeConnaissance.ACQUIS.value
            )
            if f.statut != "REJETE"
        ]

    def _un_parent(self, noeud: str) -> list[Connaissance]:
        return [
            f for f in self._faits_sources()
            if f.relation == "est_un" and f.sujet == noeud
        ]

    def _faits(self, relation: Optional[str] = None, sujet: Optional[str] = None,
               objet: Optional[str] = None) -> list[Connaissance]:
        return [
            f for f in self._faits_sources()
            if (relation is None or f.relation == relation)
            and (sujet is None or f.sujet == sujet)
            and (objet is None or f.objet == objet)
        ]

    # ------------------------- regles -------------------------------

    def enregistrer_regle(self, classe: str, relation: str, objet: str,
                          origine: str, meta: Optional[dict[str, Any]] = None) -> Regle:
        """Enregistre une regle generale explicite (distincte d'un fait)."""
        self._compteur_regles += 1
        regle = Regle(
            id=f"REGLE_{self._compteur_regles:03d}",
            classe=classe,
            relation=relation,
            objet=objet,
            origine=origine,
            date_enregistrement=_maintenant(),
            meta=dict(meta) if meta else {},
        )
        self.regles[regle.id] = regle
        self._journal.append({
            "action": "REGLE_ENREGISTREE",
            "id": regle.id,
            "date": regle.date_enregistrement,
        })
        return regle

    # ------------------------- parcours ------------------------------

    def ancetres(self, sujet: str) -> dict[str, list[list[str]]]:
        """
        Retourne {concept: [chemins]} pour tous les ancetres atteignables
        par est_un. Les cycles sont detectes et journalises (pas de boucle).
        """
        resultats: dict[str, list[list[str]]] = {}

        def visiter(noeud: str, chemin: list[str], profondeur: int) -> None:
            if profondeur > self.max_profondeur:
                self._journal.append({
                    "action": "LIMITE_PROFONDEUR",
                    "sujet": sujet,
                    "profondeur": profondeur,
                    "date": _maintenant(),
                })
                return
            for fait in self._un_parent(noeud):
                parent = fait.objet
                if parent in chemin:
                    self._journal.append({
                        "action": "CYCLE_DETECTE",
                        "sujet": sujet,
                        "chemin": chemin + [parent],
                        "date": _maintenant(),
                    })
                    continue
                nouveau_chemin = chemin + [parent]
                resultats.setdefault(parent, []).append(nouveau_chemin)
                visiter(parent, nouveau_chemin, profondeur + 1)

        visiter(sujet, [sujet], 0)
        return resultats

    def _ids_du_chemin(self, chemin: list[str]) -> list[str]:
        """Identifiants des faits acquis correspondant aux maillons."""
        ids: list[str] = []
        for depart, arrivee in zip(chemin, chemin[1:]):
            for fait in self._un_parent(depart):
                if fait.objet == arrivee:
                    ids.append(fait.id)
                    break
        return ids

    # ------------------------- preuves ------------------------------

    def preuve_est_un(self, sujet: str, cible: str) -> Preuve:
        """Verification de 'sujet est_un cible' avec tracabilite."""
        # 1. fait brut (acquis ou deja deduit)
        existants = [
            f for f in self.memoire.tous()
            if f.sujet == sujet and f.relation == "est_un" and f.objet == cible
            and f.statut != "REJETE"
        ]
        if existants:
            fait = existants[0]
            return Preuve(
                sujet=sujet, relation="est_un", objet=cible,
                statut=fait.type, regle="OBSERVATION_DIRECTE",
                premices=[fait.id], profondeur=0, date=_maintenant(),
                etapes=[f"{sujet} --est_un--> {cible} observe [{fait.id}]"],
                detail={"fait": fait.en_dict()},
            )

        # 2. transitivite
        chemins = self.ancetres(sujet).get(cible, [])
        if chemins:
            chemin = min(chemins, key=len)
            ids = self._ids_du_chemin(chemin)
            etapes = [
                f"{depart} est_un {arrivee} [{i}]"
                for (depart, arrivee), i in zip(zip(chemin, chemin[1:]), ids)
            ]
            etapes.append(f"=> {sujet} est_un {cible} (transitivite)")
            return Preuve(
                sujet=sujet, relation="est_un", objet=cible,
                statut="DEDUIT", regle="R1_TRANSITIVITE_EST_UN",
                premices=ids, profondeur=len(chemin) - 1,
                date=_maintenant(), etapes=etapes,
                detail={"chemin": chemin, "ids_premices": ids},
            )

        # 3. identite
        for ident in self._faits(relation="est_identique_à", sujet=sujet):
            sous = self.preuve_est_un(ident.objet, cible)
            if sous.statut in ("ACQUIS", "DEDUIT"):
                etapes = [f"{sujet} est_identique_à {ident.objet} [{ident.id}]"]
                etapes += sous.etapes
                etapes.append(f"=> {sujet} est_un {cible} (identite)")
                return Preuve(
                    sujet=sujet, relation="est_un", objet=cible,
                    statut="DEDUIT", regle="R4_IDENTITE_PROPAGE_EST_UN",
                    premices=[ident.id] + sous.premices,
                    profondeur=sous.profondeur + 1, date=_maintenant(),
                    etapes=etapes,
                    detail={"identite": ident.en_dict(),
                            "sous_preuve": sous.en_dict()},
                )

        # 4. regles explicites
        for regle in self.regles.values():
            if regle.relation != "est_un" or regle.objet != cible:
                continue
            sous = self.preuve_est_un(sujet, regle.classe)
            if sous.statut in ("ACQUIS", "DEDUIT"):
                etapes = [
                    f"REGLE {regle.id}: tout {regle.classe} est_un {regle.objet}"
                ]
                etapes += sous.etapes
                etapes.append(
                    f"=> {sujet} est_un {cible} (instanciation de {regle.id})"
                )
                return Preuve(
                    sujet=sujet, relation="est_un", objet=cible,
                    statut="DEDUIT", regle="R3_INSTANCIATION_REGLE_EXPLICITE",
                    premices=[regle.id] + sous.premices,
                    profondeur=sous.profondeur + 1, date=_maintenant(),
                    etapes=etapes,
                    detail={"regle": regle.en_dict(),
                            "sous_preuve": sous.en_dict()},
                )

        # 5. negative : est_différent_de explicite
        opposes = [
            f for f in self.memoire.tous()
            if f.sujet == sujet and f.objet == cible
            and f.relation in ("est_différent_de",)
            and f.statut != "REJETE"
        ]
        if opposes:
            return Preuve(
                sujet=sujet, relation="est_un", objet=cible,
                statut="CONTREDIT", regle="R5_NEGATION_BLOQUE",
                premices=[opposes[0].id], date=_maintenant(),
                detail={"fait_oppose": opposes[0].en_dict()},
            )

        return Preuve(
            sujet=sujet, relation="est_un", objet=cible,
            statut="INCONNU", regle="AUCUNE",
            premices=[], date=_maintenant(),
            detail={"raison": "aucun fait ni regle ne permet de conclure"},
        )

    def heriter_proprietes(self, sujet: str) -> list[Preuve]:
        """
        Proprietes heritees des ancetres (sens descendant uniquement).
        Aucune propagation vers le haut : une propriete de 'poisson' n'est
        JAMAIS attribuee a 'canari'.
        """
        preuves: list[Preuve] = []
        for ancetre, chemins in sorted(self.ancetres(sujet).items()):
            for fait_prop in self._faits(relation="possede_propriete",
                                         sujet=ancetre):
                chemin = min(chemins, key=len)
                ids = self._ids_du_chemin(chemin)
                etapes = [
                    f"{depart} est_un {arrivee} [{i}]"
                    for (depart, arrivee), i in zip(zip(chemin, chemin[1:]), ids)
                ]
                etapes.append(
                    f"{ancetre} possede_propriete {fait_prop.objet} [{fait_prop.id}]"
                )
                etapes.append(f"=> {sujet} possede_propriete {fait_prop.objet}")
                preuves.append(Preuve(
                    sujet=sujet, relation="possede_propriete",
                    objet=fait_prop.objet,
                    statut="DEDUIT", regle="R2_HERITAGE_PROPRIETE_DESCENDANT",
                    premices=ids + [fait_prop.id],
                    profondeur=len(chemin), date=_maintenant(), etapes=etapes,
                    detail={"chemin": chemin, "ancetre": ancetre,
                            "ids_premices": ids + [fait_prop.id]},
                ))
        return preuves

    def verifier(self, sujet: str, relation: str, objet: str) -> Preuve:
        """Point d'entree unique de verification."""
        relation = Connaissance.normaliser_relation(relation)

        existants = [
            f for f in self.memoire.tous()
            if f.sujet == sujet and f.relation == relation and f.objet == objet
            and f.statut != "REJETE"
        ]
        if existants:
            fait = existants[0]
            return Preuve(
                sujet=sujet, relation=relation, objet=objet,
                statut=fait.type, regle="OBSERVATION_DIRECTE",
                premices=[fait.id], date=_maintenant(),
                etapes=[f"{sujet} --{relation}--> {objet} observe [{fait.id}]"],
                detail={"fait": fait.en_dict()},
            )

        if relation == "est_un":
            return self.preuve_est_un(sujet, objet)

        if relation == "possede_propriete":
            for preuve in self.heriter_proprietes(sujet):
                if preuve.objet == objet:
                    return preuve
            return Preuve(
                sujet=sujet, relation=relation, objet=objet,
                statut="INCONNU", regle="AUCUNE", date=_maintenant(),
                detail={"raison": "aucun ancetre ne possede cette propriete"},
            )

        if relation == "ne_possede_pas_propriete":
            positif = self.verifier(sujet, "possede_propriete", objet)
            if positif.statut in ("ACQUIS", "DEDUIT"):
                return Preuve(
                    sujet=sujet, relation=relation, objet=objet,
                    statut="CONTREDIT", regle="R5_NEGATION_BLOQUE",
                    premices=positif.premices, date=_maintenant(),
                    detail={"preuve_positive": positif.en_dict()},
                )
            return Preuve(
                sujet=sujet, relation=relation, objet=objet,
                statut="INCONNU", regle="AUCUNE", date=_maintenant(),
                detail={"raison": "aucune preuve positive a nier"},
            )

        if relation == "est_identique_à":
            return Preuve(
                sujet=sujet, relation=relation, objet=objet,
                statut="INCONNU", regle="AUCUNE", date=_maintenant(),
                detail={"raison": "l'identite n'est deductible que d'un fait explicite"},
            )

        # est_différent_de
        return Preuve(
            sujet=sujet, relation=relation, objet=objet,
            statut="INCONNU", regle="AUCUNE", date=_maintenant(),
            detail={"raison": "la difference n'est jamais deduite"},
        )

    def appliquer_regle(self, regle_id: str, sujet: str) -> Preuve:
        """Applique une regle generale a un nouvel exemple."""
        if regle_id not in self.regles:
            return Preuve(
                sujet=sujet, relation="inconnue", objet="",
                statut="INCONNU", regle="AUCUNE", date=_maintenant(),
                detail={"raison": f"regle inconnue: {regle_id}"},
            )
        regle = self.regles[regle_id]
        if regle.relation != "est_un":
            return Preuve(
                sujet=sujet, relation=regle.relation, objet=regle.objet,
                statut="INCONNU", regle="AUCUNE", date=_maintenant(),
                detail={"raison": "regle non instanciable par le moteur"},
            )
        preuve_classe = self.preuve_est_un(sujet, regle.classe)
        if preuve_classe.statut in ("ACQUIS", "DEDUIT"):
            etapes = [
                f"REGLE {regle.id}: tout {regle.classe} est_un {regle.objet}"
            ]
            etapes += preuve_classe.etapes
            etapes.append(
                f"=> {sujet} est_un {regle.objet} "
                f"(instanciation de {regle.id})"
            )
            return Preuve(
                sujet=sujet, relation="est_un", objet=regle.objet,
                statut="DEDUIT", regle="R3_INSTANCIATION_REGLE_EXPLICITE",
                premices=[regle.id] + preuve_classe.premices,
                profondeur=preuve_classe.profondeur + 1, date=_maintenant(),
                etapes=etapes,
                detail={"regle": regle.en_dict(),
                        "preuve_classe": preuve_classe.en_dict()},
            )
        return Preuve(
            sujet=sujet, relation="est_un", objet=regle.objet,
            statut="INCONNU", regle="AUCUNE", date=_maintenant(),
            detail={"raison": f"{sujet} n'est pas {regle.classe}"},
        )

    # ------------------------- persistance des regles ----------------

    def sauvegarder_regles(self, chemin: str) -> None:
        try:
            with open(chemin, "w", encoding="utf-8") as descripteur:
                json.dump(
                    {"format": "mec_regles", "version": 1,
                     "regles": [r.en_dict() for r in self.regles.values()]},
                    descripteur, ensure_ascii=False, indent=2, sort_keys=True,
                )
        except OSError as exc:
            raise RuntimeError(f"ecriture regles impossible: {chemin}") from exc

    def charger_regles(self, chemin: str) -> int:
        if not os.path.exists(chemin):
            raise RuntimeError(f"fichier de regles absent: {chemin}")
        try:
            with open(chemin, "r", encoding="utf-8") as descripteur:
                donnees = json.load(descripteur)
        except (OSError, json.JSONDecodeError) as exc:
            raise RuntimeError(f"lecture regles impossible: {chemin}") from exc
        if donnees.get("format") != "mec_regles":
            raise RuntimeError(f"format de regles non reconnu: {chemin}")
        for brut in donnees.get("regles", []):
            regle = Regle(**brut)
            self.regles[regle.id] = regle
            try:
                numero = int(regle.id.split("_")[-1])
                self._compteur_regles = max(self._compteur_regles, numero)
            except (ValueError, IndexError):
                pass
        return len(self.regles)

    # ------------------------- divers -------------------------------

    def journal(self) -> list[dict[str, Any]]:
        return list(self._journal)

    def statistiques(self) -> dict[str, Any]:
        return {
            "regles": len(self.regles),
            "evenements_journal": len(self._journal),
            "max_profondeur": self.max_profondeur,
        }
