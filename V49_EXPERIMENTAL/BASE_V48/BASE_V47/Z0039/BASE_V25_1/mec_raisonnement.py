"""
mec_raisonnement.py — VERSION V25
=================================
Moteur de deduction symbolique, heritant des corrections de l'audit V24.

Corrections integrees (arbitrage officiel) :
  F1  Une negation explicite bloque l'heritage positif (R5 prioritaire sur R2).
  F2  R5 (negation) est examinee AVANT R1 (transitivite), dans toutes les
      fonctions de deduction.
  F3c R6 : symetrie de est_identique_à.
  F5  R7 : heritage des negations, uniquement sur justification explicite ;
      sinon l'etat est A_VERIFIER (jamais une conclusion certaine).

Regles :
  R1 TRANSITIVITE_EST_UN
  R2 HERITAGE_PROPRIETE_DESCENDANT
  R3 INSTANCIATION_REGLE_EXPLICITE
  R4 IDENTITE_PROPAGE_EST_UN
  R5 NEGATION_BLOQUE
  R6 IDENTITE_SYMETRIE
  R7 NEGATION_HERITABLE (uniquement sur regle explicite)
  R8 IDENTITE_TRANSITIVITE (decision documentee)

Statuts de preuve : ACQUIS | DEDUIT | INCONNU | CONTREDIT | A_VERIFIER.

Aucune dependance hors bibliotheque standard + mec_memoire.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Optional

from mec_memoire import Connaissance, Memoire, TypeConnaissance


# --------------------------------------------------------------------------
# Structures
# --------------------------------------------------------------------------

@dataclass
class Regle:
    """Regle generale explicite (est_un) — distincte d'un fait."""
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
            "id": self.id, "classe": self.classe, "relation": self.relation,
            "objet": self.objet, "origine": self.origine,
            "date_enregistrement": self.date_enregistrement,
            "type": self.type, "meta": self.meta,
        }


@dataclass
class RegleNegation:
    """
    Regle R7 : autorise l'heritage d'une negation depuis une classe.
    Sans cette regle explicite, une negation parente ne se propage PAS.
    """
    id: str
    classe: str
    propriete: str
    origine: str
    date_enregistrement: str
    type: str = "REGLE_NEGATION_HERITABLE"

    def en_dict(self) -> dict[str, Any]:
        return {
            "id": self.id, "classe": self.classe, "propriete": self.propriete,
            "origine": self.origine,
            "date_enregistrement": self.date_enregistrement, "type": self.type,
        }


@dataclass
class Preuve:
    """Resultat d'une verification. Traçabilite complete."""
    sujet: str
    relation: str
    objet: str
    statut: str
    regle: str
    premices: list[str] = field(default_factory=list)
    etapes: list[str] = field(default_factory=list)
    profondeur: int = 0
    date: str = ""
    detail: dict[str, Any] = field(default_factory=dict)

    def en_dict(self) -> dict[str, Any]:
        return {
            "conclusion": [self.sujet, self.relation, self.objet],
            "statut": self.statut, "regle": self.regle,
            "premices": self.premices, "etapes": self.etapes,
            "profondeur": self.profondeur, "date": self.date,
            "detail": self.detail,
        }


STATUTS_POSSIBLES = ("ACQUIS", "DEDUIT", "INCONNU", "CONTREDIT", "A_VERIFIER")


def _maintenant() -> str:
    return datetime.now(timezone.utc).isoformat()


# --------------------------------------------------------------------------
# Moteur
# --------------------------------------------------------------------------

class MoteurRaisonnement:
    """Moteur de deduction symbolique V25."""

    def __init__(self, memoire: Memoire, max_profondeur: int = 50) -> None:
        self.memoire = memoire
        self.max_profondeur = max_profondeur
        self.regles: dict[str, Regle] = {}
        self.regles_negation: dict[str, RegleNegation] = {}
        self._compteur_regles = 0
        self._compteur_regles_negation = 0
        self._journal: list[dict[str, Any]] = []

    # ------------------------- sources -------------------------------

    def _faits_sources(self) -> list[Connaissance]:
        return [
            f for f in self.memoire.rechercher(type=TypeConnaissance.ACQUIS.value)
            if f.statut != "REJETE"
        ]

    def _un_parent(self, noeud: str) -> list[Connaissance]:
        return [f for f in self._faits_sources()
                if f.relation == "est_un" and f.sujet == noeud]

    def _faits(self, relation: Optional[str] = None, sujet: Optional[str] = None,
               objet: Optional[str] = None) -> list[Connaissance]:
        return [
            f for f in self._faits_sources()
            if (relation is None or f.relation == relation)
            and (sujet is None or f.sujet == sujet)
            and (objet is None or f.objet == objet)
        ]

    # ------------------------- detecteurs d opposition (F1/F2) -------

    def _opposition_est_un(self, sujet: str, cible: str) -> Optional[Connaissance]:
        """Fait 'sujet est_différent_de cible' non rejete."""
        for f in self.memoire.tous():
            if (f.sujet == sujet and f.objet == cible
                    and f.relation == "est_différent_de"
                    and f.statut != "REJETE"):
                return f
        return None

    def _negation_explicite(self, sujet: str, propriete: str) -> Optional[Connaissance]:
        """Fait 'sujet ne_possede_pas_propriete propriete' non rejete."""
        for f in self.memoire.tous():
            if (f.sujet == sujet and f.objet == propriete
                    and f.relation == "ne_possede_pas_propriete"
                    and f.statut != "REJETE"):
                return f
        return None

    def _equivalents_identite(
        self, sujet: str
    ) -> dict[str, list[str]]:
        """
        V25.1 — Fermeture symetrique et transitive des identites VALIDEES.
        Retourne {noeud_equivalent: [ids_faits_identite_du_chemin]}.
        Les relations HYPOTHESE ou REJETE sont strictement exclues.
        """
        from collections import deque
        adj: dict[str, list[tuple[str, str]]] = {}
        for f in self._faits_sources():
            if f.relation == "est_identique_à":
                adj.setdefault(f.sujet, []).append((f.objet, f.id))
                adj.setdefault(f.objet, []).append((f.sujet, f.id))

        chemins: dict[str, list[str]] = {sujet: []}
        file: deque[str] = deque([sujet])
        while file:
            courant = file.popleft()
            for voisin, fid in adj.get(courant, []):
                if voisin not in chemins:
                    chemins[voisin] = chemins[courant] + [fid]
                    file.append(voisin)
        return chemins

    def _contradiction_identite(self, a: str, b: str) -> Optional[Connaissance]:
        """Fait 'a est_différent_de b' ou 'b est_différent_de a' non rejete."""
        for f in self.memoire.tous():
            if f.relation == "est_différent_de" and f.statut != "REJETE":
                if (f.sujet == a and f.objet == b) or (f.sujet == b and f.objet == a):
                    return f
        return None

    def _negation_applicable(
        self, sujet: str, propriete: str
    ) -> tuple[Optional[Connaissance], list[str]]:
        """
        V25.1 — F1 via identite : cherche une negation explicite sur sujet
        ou sur tout noeud equivalent par identites validees (dans les deux sens).
        Retourne (fait_negation, ids_identites_utilises).
        """
        # D'abord la negation directe sur le sujet lui-meme
        directe = self._negation_explicite(sujet, propriete)
        if directe is not None:
            return directe, []
        # Ensuite via la classe d'equivalence des identites validees
        equivalents = self._equivalents_identite(sujet)
        for eq, ids_id in equivalents.items():
            if eq == sujet:
                continue
            neg = self._negation_explicite(eq, propriete)
            if neg is not None:
                return neg, ids_id
        return None, []

    def _positif_explicite(self, sujet: str, propriete: str) -> Optional[Connaissance]:
        for f in self.memoire.tous():
            if (f.sujet == sujet and f.objet == propriete
                    and f.relation == "possede_propriete"
                    and f.statut != "REJETE"):
                return f
        return None

    # ------------------------- regles -------------------------------

    def enregistrer_regle(self, classe: str, relation: str, objet: str,
                          origine: str, meta: Optional[dict[str, Any]] = None) -> Regle:
        self._compteur_regles += 1
        regle = Regle(
            id=f"REGLE_{self._compteur_regles:03d}", classe=classe,
            relation=relation, objet=objet, origine=origine,
            date_enregistrement=_maintenant(), meta=dict(meta) if meta else {},
        )
        self.regles[regle.id] = regle
        self._journaliser("REGLE_ENREGISTREE", regle.en_dict())
        return regle

    def enregistrer_regle_negation(self, classe: str, propriete: str,
                                   origine: str) -> RegleNegation:
        """F5 : autorise explicitement l'heritage d'une negation depuis une classe."""
        self._compteur_regles_negation += 1
        regle = RegleNegation(
            id=f"REGLE_NEG_{self._compteur_regles_negation:03d}",
            classe=classe, propriete=propriete, origine=origine,
            date_enregistrement=_maintenant(),
        )
        self.regles_negation[regle.id] = regle
        self._journaliser("REGLE_NEGATION_ENREGISTREE", regle.en_dict())
        return regle

    def _journaliser(self, action: str, details: dict[str, Any]) -> None:
        entree = {"date": _maintenant(), "action": action}
        entree.update(details)
        self._journal.append(entree)

    # ------------------------- parcours ------------------------------

    def ancetres(self, sujet: str) -> dict[str, list[list[str]]]:
        resultats: dict[str, list[list[str]]] = {}

        def visiter(noeud: str, chemin: list[str], profondeur: int) -> None:
            if profondeur > self.max_profondeur:
                self._journaliser("LIMITE_PROFONDEUR", {"sujet": sujet,
                                                        "profondeur": profondeur})
                return
            for fait in self._un_parent(noeud):
                parent = fait.objet
                if parent in chemin:
                    self._journaliser("CYCLE_DETECTE",
                                      {"sujet": sujet,
                                       "chemin": chemin + [parent]})
                    continue
                nouveau = chemin + [parent]
                resultats.setdefault(parent, []).append(nouveau)
                visiter(parent, nouveau, profondeur + 1)

        visiter(sujet, [sujet], 0)
        return resultats

    def _ids_du_chemin(self, chemin: list[str]) -> list[str]:
        ids: list[str] = []
        for depart, arrivee in zip(chemin, chemin[1:]):
            for fait in self._un_parent(depart):
                if fait.objet == arrivee:
                    ids.append(fait.id)
                    break
        return ids

    # ------------------------- preuves ------------------------------

    def preuve_est_un(self, sujet: str, cible: str) -> Preuve:
        """Verification de 'sujet est_un cible' — F2 : R5 avant R1."""

        # 1. fait direct
        existants = [
            f for f in self.memoire.tous()
            if f.sujet == sujet and f.relation == "est_un" and f.objet == cible
            and f.statut != "REJETE"
        ]
        oppose = self._opposition_est_un(sujet, cible)

        if existants:
            fait = existants[0]
            if oppose:
                # F2 : une negation ne peut pas etre contournee, meme par un fait direct
                return Preuve(
                    sujet=sujet, relation="est_un", objet=cible,
                    statut="CONTREDIT", regle="R5_NEGATION_BLOQUE",
                    premices=[fait.id, oppose.id], date=_maintenant(),
                    etapes=[
                        f"{sujet} est_un {cible} [{fait.id}]",
                        f"{sujet} est_différent_de {cible} [{oppose.id}]",
                        "=> CONFLIT: le fait direct et la difference coexistent",
                    ],
                    detail={"fait": fait.en_dict(), "opposition": oppose.en_dict()},
                )
            return Preuve(
                sujet=sujet, relation="est_un", objet=cible,
                statut=fait.type, regle="OBSERVATION_DIRECTE",
                premices=[fait.id], date=_maintenant(),
                etapes=[f"{sujet} --est_un--> {cible} observe [{fait.id}]"],
                detail={"fait": fait.en_dict()},
            )

        # 2. F2 — R5 AVANT R1 : la negation bloque toute deduction transitive
        if oppose:
            return Preuve(
                sujet=sujet, relation="est_un", objet=cible,
                statut="CONTREDIT", regle="R5_NEGATION_BLOQUE",
                premices=[oppose.id], date=_maintenant(),
                etapes=[
                    f"{sujet} est_différent_de {cible} [{oppose.id}]",
                    f"=> {sujet} est_un {cible} Bloque par R5 (R5 examinee avant R1)",
                ],
                detail={"opposition": oppose.en_dict()},
            )

        # 3. R1 transitivite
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

        # 4. R4 identite (+ F3c symetrie)
        identites = self._faits(relation="est_identique_à", sujet=sujet)
        identites += [f for f in self._faits_sources()
                      if f.relation == "est_identique_à" and f.objet == sujet]
        for ident in identites:
            sous = self.preuve_est_un(ident.objet, cible)
            if sous.statut in ("ACQUIS", "DEDUIT"):
                sens = "direct" if ident.sujet == sujet else "symetrique"
                regle = ("R4_IDENTITE_PROPAGE_EST_UN" if sens == "direct"
                         else "R6_IDENTITE_SYMETRIE+R4")
                etapes = [
                    f"{sujet} est_identique_à {ident.objet} [{ident.id}] ({sens})"
                ]
                etapes += sous.etapes
                etapes.append(f"=> {sujet} est_un {cible} (identite, {sens})")
                return Preuve(
                    sujet=sujet, relation="est_un", objet=cible,
                    statut="DEDUIT", regle=regle,
                    premices=[ident.id] + sous.premices,
                    profondeur=sous.profondeur + 1, date=_maintenant(),
                    etapes=etapes,
                    detail={"identite": ident.en_dict(), "sens": sens,
                            "sous_preuve": sous.en_dict()},
                )

        # 5. R3 regles explicites
        for regle in self.regles.values():
            if regle.relation != "est_un" or regle.objet != cible:
                continue
            sous = self.preuve_est_un(sujet, regle.classe)
            if sous.statut in ("ACQUIS", "DEDUIT"):
                etapes = [f"REGLE {regle.id}: tout {regle.classe} est_un {regle.objet}"]
                etapes += sous.etapes
                etapes.append(f"=> {sujet} est_un {cible} (instanciation de {regle.id})")
                return Preuve(
                    sujet=sujet, relation="est_un", objet=cible,
                    statut="DEDUIT", regle="R3_INSTANCIATION_REGLE_EXPLICITE",
                    premices=[regle.id] + sous.premices,
                    profondeur=sous.profondeur + 1, date=_maintenant(),
                    etapes=etapes,
                    detail={"regle": regle.en_dict(), "sous_preuve": sous.en_dict()},
                )

        return Preuve(
            sujet=sujet, relation="est_un", objet=cible,
            statut="INCONNU", regle="AUCUNE", date=_maintenant(),
            detail={"raison": "aucun fait ni regle ne permet de conclure"},
        )

    def heriter_proprietes(self, sujet: str) -> list[Preuve]:
        """
        F1 : une negation explicite bloque l'heritage positif.
        Les preuves bloquees (CONTREDIT) sont conservees : jamais de
        resolution automatique silencieuse.
        """
        preuves: list[Preuve] = []
        for ancetre, chemins in sorted(self.ancetres(sujet).items()):
            for fait_prop in self._faits(relation="possede_propriete",
                                         sujet=ancetre):
                chemin = min(chemins, key=len)
                ids = self._ids_du_chemin(chemin)

                # F1 etendu (V25.1) : une negation sur N'IMPORTE QUEL nœud du chemin
                # (sujet, intermediaires, ou ancetre) OU sur un de ses equivalents
                # d'identite valides bloque l'heritage positif.
                negation = None
                ids_identite: list[str] = []
                for noeud in chemin:
                    negation, ids_identite = self._negation_applicable(noeud, fait_prop.objet)
                    if negation is not None:
                        break

                if negation:
                    etapes = [
                        f"{ancetre} possede_propriete {fait_prop.objet} [{fait_prop.id}]"
                    ]
                    if ids_identite:
                        etapes.append(
                            f"identites validees utilisees : {ids_identite} "
                            f"(equivalence avec {negation.sujet})"
                        )
                    etapes.append(
                        f"{negation.sujet} ne_possede_pas_propriete {fait_prop.objet} "
                        f"[{negation.id}]"
                    )
                    etapes.append(
                        f"=> BLOQUE (F1) : la negation explicite de {negation.sujet} "
                        f"prime sur l'heritage"
                    )
                    preuves.append(Preuve(
                        sujet=sujet, relation="possede_propriete",
                        objet=fait_prop.objet,
                        statut="CONTREDIT", regle="R5_NEGATION_BLOQUE",
                        premices=ids + ids_identite + [fait_prop.id, negation.id],
                        profondeur=len(chemin), date=_maintenant(), etapes=etapes,
                        detail={"chemin": chemin, "ancetre": ancetre,
                                "negation": negation.en_dict(),
                                "niveau_negation": negation.sujet,
                                "ids_identite": ids_identite,
                                "heritage_bloque": True},
                    ))
                    continue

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

    def negations_heritables(self, sujet: str) -> list[Preuve]:
        """F5 : heritage d'une negation uniquement si une regle R7 explicite l'autorise."""
        preuves: list[Preuve] = []
        for regle in self.regles_negation.values():
            # l'ancetre doit nier la propriete
            ancetres = self.ancetres(sujet)
            for classe, chemins in sorted(ancetres.items()):
                if classe != regle.classe:
                    continue
                neg = self._negation_explicite(classe, regle.propriete)
                if neg is None:
                    continue
                chemin = min(chemins, key=len)
                ids = self._ids_du_chemin(chemin)
                preuves.append(Preuve(
                    sujet=sujet, relation="ne_possede_pas_propriete",
                    objet=regle.propriete,
                    statut="DEDUIT", regle="R7_NEGATION_HERITABLE",
                    premices=ids + [neg.id, regle.id],
                    profondeur=len(chemin), date=_maintenant(),
                    etapes=[
                        f"{sujet} est_un {classe} [{ids[0] if ids else '?'}]",
                        f"{classe} ne_possede_pas_propriete {regle.propriete} [{neg.id}]",
                        f"REGLE {regle.id}: negation heritable depuis {classe}",
                        f"=> {sujet} ne_possede_pas_propriete {regle.propriete}",
                    ],
                    detail={"classe": classe, "negation": neg.en_dict(),
                            "regle": regle.en_dict()},
                ))
        return preuves

    def appliquer_regle(self, regle_id: str, sujet: str) -> Preuve:
        """R3 — instanciation d'une regle, avec F2 (R5 avant R3)."""
        if regle_id not in self.regles:
            return Preuve(
                sujet=sujet, relation="inconnue", objet="",
                statut="INCONNU", regle="AUCUNE", date=_maintenant(),
                detail={"raison": f"regle inconnue: {regle_id}"},
            )
        regle = self.regles[regle_id]

        # --- regle de propriete validee (induction V25) ---
        # "tout <classe> possede_propriete <objet>" : applicable a un sujet
        # qui est_un <classe>, SOUS RESERVE de F1 (negation explicite).
        if regle.relation == "possede_propriete":
            # F1 : une negation explicite bloque l'application de la regle
            negation = self._negation_explicite(sujet, regle.objet)
            if negation is not None:
                return Preuve(
                    sujet=sujet, relation="possede_propriete",
                    objet=regle.objet,
                    statut="CONTREDIT", regle="R5_NEGATION_BLOQUE",
                    premices=[regle.id, negation.id], date=_maintenant(),
                    etapes=[
                        f"REGLE {regle.id}: tout {regle.classe} "
                        f"possede_propriete {regle.objet}",
                        f"{sujet} ne_possede_pas_propriete {regle.objet} "
                        f"[{negation.id}]",
                        "=> application bloquee par F1 (negation explicite)",
                    ],
                    detail={"regle": regle.en_dict(),
                            "negation": negation.en_dict()},
                )
            preuve_classe = self.preuve_est_un(sujet, regle.classe)
            if preuve_classe.statut in ("ACQUIS", "DEDUIT"):
                etapes = [f"REGLE {regle.id}: tout {regle.classe} "
                          f"possede_propriete {regle.objet}"]
                etapes += preuve_classe.etapes
                etapes.append(f"=> {sujet} possede_propriete {regle.objet} "
                              f"(regle validee {regle.id})")
                return Preuve(
                    sujet=sujet, relation="possede_propriete",
                    objet=regle.objet,
                    statut="DEDUIT",
                    regle="R3_INSTANCIATION_REGLE_EXPLICITE",
                    premices=[regle.id] + preuve_classe.premices,
                    profondeur=preuve_classe.profondeur + 1,
                    date=_maintenant(), etapes=etapes,
                    detail={"regle": regle.en_dict(),
                            "preuve_classe": preuve_classe.en_dict()},
                )
            return Preuve(
                sujet=sujet, relation="possede_propriete",
                objet=regle.objet,
                statut="INCONNU", regle="AUCUNE", date=_maintenant(),
                detail={"raison": f"{sujet} n'est pas {regle.classe}"},
            )

        if regle.relation != "est_un":
            return Preuve(
                sujet=sujet, relation=regle.relation, objet=regle.objet,
                statut="INCONNU", regle="AUCUNE", date=_maintenant(),
                detail={"raison": "regle non instanciable par le moteur"},
            )
        # F2 : R5 examinee AVANT R3
        oppose = self._opposition_est_un(sujet, regle.objet)
        if oppose:
            return Preuve(
                sujet=sujet, relation="est_un", objet=regle.objet,
                statut="CONTREDIT", regle="R5_NEGATION_BLOQUE",
                premices=[oppose.id], date=_maintenant(),
                etapes=[
                    f"{sujet} est_différent_de {regle.objet} [{oppose.id}]",
                    "=> R3 bloquee par R5",
                ],
                detail={"opposition": oppose.en_dict()},
            )
        preuve_classe = self.preuve_est_un(sujet, regle.classe)
        if preuve_classe.statut in ("ACQUIS", "DEDUIT"):
            etapes = [f"REGLE {regle.id}: tout {regle.classe} est_un {regle.objet}"]
            etapes += preuve_classe.etapes
            etapes.append(f"=> {sujet} est_un {regle.objet} "
                          f"(instanciation de {regle.id})")
            return Preuve(
                sujet=sujet, relation="est_un", objet=regle.objet,
                statut="DEDUIT", regle="R3_INSTANCIATION_REGLE_EXPLICITE",
                premices=[regle.id] + preuve_classe.premices,
                profondeur=preuve_classe.profondeur + 1,
                date=_maintenant(), etapes=etapes,
                detail={"regle": regle.en_dict(),
                        "preuve_classe": preuve_classe.en_dict()},
            )
        return Preuve(
            sujet=sujet, relation="est_un", objet=regle.objet,
            statut="INCONNU", regle="AUCUNE", date=_maintenant(),
            detail={"raison": f"{sujet} n'est pas {regle.classe}"},
        )

    def _ancetre_nie(self, sujet: str, propriete: str) -> Optional[Connaissance]:
        """Une negation parente existe-t-elle (sans regle R7) ?"""
        for classe in self.ancetres(sujet):
            neg = self._negation_explicite(classe, propriete)
            if neg is not None:
                return neg
        return None

    # ------------------------- verification generale ---------------

    def verifier(self, sujet: str, relation: str, objet: str) -> Preuve:
        relation = Connaissance.normaliser_relation(relation)

        # --- cas generaux avec fait direct ---
        existants = [
            f for f in self.memoire.tous()
            if f.sujet == sujet and f.relation == relation and f.objet == objet
            and f.statut != "REJETE"
        ]

        if relation == "est_un":
            return self.preuve_est_un(sujet, objet)

        if relation == "possede_propriete":
            # fait direct (et negation applicable via identite validee — V25.1)
            positif = self._positif_explicite(sujet, objet)
            negatif, ids_id_neg = self._negation_applicable(sujet, objet)
            if positif is not None:
                if negatif is not None:
                    etapes = [f"{sujet} possede_propriete {objet} [{positif.id}]"]
                    if ids_id_neg:
                        etapes.append(
                            f"identites validees utilisees : {ids_id_neg} "
                            f"(equivalence avec {negatif.sujet})"
                        )
                    etapes.append(
                        f"{negatif.sujet} ne_possede_pas_propriete {objet} [{negatif.id}]"
                    )
                    etapes.append("=> CONFLIT explicite")
                    return Preuve(
                        sujet=sujet, relation=relation, objet=objet,
                        statut="CONTREDIT", regle="R5_NEGATION_BLOQUE",
                        premices=[positif.id] + ids_id_neg + [negatif.id],
                        date=_maintenant(),
                        etapes=etapes,
                        detail={"positif": positif.en_dict(),
                                "negatif": negatif.en_dict(),
                                "ids_identite": ids_id_neg},
                    )
                return Preuve(
                    sujet=sujet, relation=relation, objet=objet,
                    statut=positif.type, regle="OBSERVATION_DIRECTE",
                    premices=[positif.id], date=_maintenant(),
                    etapes=[f"{sujet} possede_propriete {objet} [{positif.id}]"],
                    detail={"fait": positif.en_dict()},
                )
            # heritage (F1 : peut etre bloque, y compris via identite)
            for preuve in self.heriter_proprietes(sujet):
                if preuve.objet == objet:
                    return preuve
            if negatif is not None:
                etapes = []
                if ids_id_neg:
                    etapes.append(
                        f"identites validees utilisees : {ids_id_neg} "
                        f"(equivalence avec {negatif.sujet})"
                    )
                etapes.append(
                    f"{negatif.sujet} ne_possede_pas_propriete {objet} [{negatif.id}]"
                )
                etapes.append("=> Bloque : heritage positif impossible (F1)")
                return Preuve(
                    sujet=sujet, relation=relation, objet=objet,
                    statut="CONTREDIT", regle="R5_NEGATION_BLOQUE",
                    premices=ids_id_neg + [negatif.id], date=_maintenant(),
                    etapes=etapes,
                    detail={"negatif": negatif.en_dict(),
                            "ids_identite": ids_id_neg},
                )
            return Preuve(
                sujet=sujet, relation=relation, objet=objet,
                statut="INCONNU", regle="AUCUNE", date=_maintenant(),
                detail={"raison": "aucun ancetre ne possede cette propriete"},
            )

        if relation == "ne_possede_pas_propriete":
            if existants:
                return Preuve(
                    sujet=sujet, relation=relation, objet=objet,
                    statut=existants[0].type, regle="OBSERVATION_DIRECTE",
                    premices=[existants[0].id], date=_maintenant(),
                    etapes=[f"{sujet} ne_possede_pas_propriete {objet} "
                            f"[{existants[0].id}]"],
                    detail={"fait": existants[0].en_dict()},
                )
            # F5 : heritage autorise par une regle R7
            for preuve in self.negations_heritables(sujet):
                if preuve.objet == objet:
                    return preuve
            # F5 : negation parente sans regle -> A_VERIFIER
            ancien = self._ancetre_nie(sujet, objet)
            if ancien is not None:
                return Preuve(
                    sujet=sujet, relation=relation, objet=objet,
                    statut="A_VERIFIER", regle="AUCUNE",
                    premices=[ancien.id], date=_maintenant(),
                    etapes=[
                        f"{ancien.sujet} ne_possede_pas_propriete {objet} "
                        f"[{ancien.id}]",
                        "aucune regle R7 n autorise l heritage de cette negation",
                        "=> A_VERIFIER (conclusion certaine interdite)",
                    ],
                    detail={"negation_ancetre": ancien.en_dict(),
                            "raison": "heritage de negation non justifie"},
                )
            return Preuve(
                sujet=sujet, relation=relation, objet=objet,
                statut="INCONNU", regle="AUCUNE", date=_maintenant(),
                detail={"raison": "aucune negation connue a heriter"},
            )

        if relation == "est_identique_à":
            # V25.1 : verifier d'abord une contradiction explicite d'identite
            contradiction = self._contradiction_identite(sujet, objet)
            if existants:
                if contradiction is not None:
                    return Preuve(
                        sujet=sujet, relation=relation, objet=objet,
                        statut="CONTREDIT", regle="R5_NEGATION_BLOQUE",
                        premices=[existants[0].id, contradiction.id],
                        date=_maintenant(),
                        etapes=[
                            f"{sujet} est_identique_à {objet} [{existants[0].id}]",
                            f"{contradiction.sujet} est_différent_de {contradiction.objet} "
                            f"[{contradiction.id}]",
                            "=> CONFLIT d'identite explicite",
                        ],
                        detail={"identite": existants[0].en_dict(),
                                "contradiction": contradiction.en_dict()},
                    )
                return Preuve(
                    sujet=sujet, relation=relation, objet=objet,
                    statut=existants[0].type, regle="OBSERVATION_DIRECTE",
                    premices=[existants[0].id], date=_maintenant(),
                    etapes=[f"{sujet} est_identique_à {objet} [{existants[0].id}]"],
                    detail={"fait": existants[0].en_dict()},
                )
            # F3c — R6 symetrie directe
            inverses = [
                f for f in self._faits_sources()
                if f.relation == "est_identique_à" and f.sujet == objet
                and f.objet == sujet
            ]
            if inverses:
                if contradiction is not None:
                    return Preuve(
                        sujet=sujet, relation=relation, objet=objet,
                        statut="CONTREDIT", regle="R5_NEGATION_BLOQUE",
                        premices=[inverses[0].id, contradiction.id],
                        date=_maintenant(),
                        etapes=[
                            f"{objet} est_identique_à {sujet} [{inverses[0].id}]",
                            f"{contradiction.sujet} est_différent_de {contradiction.objet} "
                            f"[{contradiction.id}]",
                            "=> CONFLIT d'identite explicite",
                        ],
                        detail={"inverse": inverses[0].en_dict(),
                                "contradiction": contradiction.en_dict()},
                    )
                return Preuve(
                    sujet=sujet, relation=relation, objet=objet,
                    statut="DEDUIT", regle="R6_IDENTITE_SYMETRIE",
                    premices=[inverses[0].id], date=_maintenant(),
                    etapes=[
                        f"{objet} est_identique_à {sujet} [{inverses[0].id}]",
                        f"=> {sujet} est_identique_à {objet} (symetrie)",
                    ],
                    detail={"inverse": inverses[0].en_dict()},
                )
            # V25.1 — R8 fermeture symetrique et transitive (BFS anti-cycles)
            # Uniquement sur les relations d'identite VALIDEES (_faits_sources).
            equivalents = self._equivalents_identite(sujet)
            if objet in equivalents and equivalents[objet]:
                ids_chaine = equivalents[objet]
                if contradiction is not None:
                    return Preuve(
                        sujet=sujet, relation=relation, objet=objet,
                        statut="CONTREDIT", regle="R5_NEGATION_BLOQUE",
                        premices=ids_chaine + [contradiction.id],
                        date=_maintenant(),
                        etapes=[
                            f"chaine d'identite validee : {ids_chaine}",
                            f"{contradiction.sujet} est_différent_de {contradiction.objet} "
                            f"[{contradiction.id}]",
                            "=> CONFLIT d'identite explicite",
                        ],
                        detail={"ids_chaine": ids_chaine,
                                "contradiction": contradiction.en_dict()},
                    )
                return Preuve(
                    sujet=sujet, relation=relation, objet=objet,
                    statut="DEDUIT", regle="R8_IDENTITE_TRANSITIVITE",
                    premices=ids_chaine,
                    profondeur=len(ids_chaine),
                    date=_maintenant(),
                    etapes=[
                        f"chaine d'identite validee (symetrie + transitivite) : {ids_chaine}",
                        f"=> {sujet} est_identique_à {objet}",
                    ],
                    detail={"ids_chaine": ids_chaine},
                )
            return Preuve(
                sujet=sujet, relation=relation, objet=objet,
                statut="INCONNU", regle="AUCUNE", date=_maintenant(),
                detail={"raison": "aucune identite connue"},
            )

        # est_différent_de : jamais deduit
        return Preuve(
            sujet=sujet, relation=relation, objet=objet,
            statut="INCONNU", regle="AUCUNE", date=_maintenant(),
            detail={"raison": "la difference n'est jamais deduite"},
        )

    # ------------------------- etat d une propriete (F5) -----------

    def etat_propriete(self, sujet: str, propriete: str) -> dict[str, Any]:
        """
        F5 : distingue les cinq etats d une propriete pour un sujet.
        """
        positif = self._positif_explicite(sujet, propriete)
        negatif = self._negation_explicite(sujet, propriete)
        herite = None
        for preuve in self.heriter_proprietes(sujet):
            if preuve.objet == propriete:
                herite = preuve
                break
        neg_heritee = None
        for preuve in self.negations_heritables(sujet):
            if preuve.objet == propriete:
                neg_heritee = preuve
                break
        ancien_nie = self._ancetre_nie(sujet, propriete)

        if positif is not None and negatif is not None:
            etat = "CONTRADICTION_EXPLICITE"
        elif herite is not None and herite.statut == "CONTREDIT":
            etat = "CONTRADICTION_HERITAGE"
        elif positif is not None:
            etat = "POSITIVE_ACQUISE"
        elif negatif is not None:
            etat = "NEGATIVE_ACQUISE"
        elif herite is not None and herite.statut == "DEDUIT":
            etat = "POSITIVE_DEDUITE"
        elif neg_heritee is not None:
            etat = "NEGATIVE_DEDUITE"
        elif ancien_nie is not None:
            etat = "A_VERIFIER"
        else:
            etat = "INCONNUE"
        return {
            "sujet": sujet, "propriete": propriete, "etat": etat,
            "positif_acquis": positif.id if positif else None,
            "negatif_acquis": negatif.id if negatif else None,
            "heritage": herite.en_dict() if herite else None,
            "negation_heritee": neg_heritee.en_dict() if neg_heritee else None,
            "negation_ancetre": ancien_nie.en_dict() if ancien_nie else None,
        }

    # ------------------------- persistance des regles ----------------

    def sauvegarder_regles(self, chemin: str) -> None:
        try:
            with open(chemin, "w", encoding="utf-8") as descripteur:
                json.dump(
                    {"format": "mec_regles_v25", "version": 25,
                     "regles": [r.en_dict() for r in self.regles.values()],
                     "regles_negation": [r.en_dict()
                                         for r in self.regles_negation.values()]},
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
        if donnees.get("format") not in ("mec_regles", "mec_regles_v25"):
            raise RuntimeError(f"format de regles non reconnu: {chemin}")
        for brut in donnees.get("regles", []):
            regle = Regle(**brut)
            self.regles[regle.id] = regle
            try:
                self._compteur_regles = max(self._compteur_regles,
                                            int(regle.id.split("_")[-1]))
            except (ValueError, IndexError):
                pass
        for brut in donnees.get("regles_negation", []):
            regle = RegleNegation(**brut)
            self.regles_negation[regle.id] = regle
            try:
                self._compteur_regles_negation = max(
                    self._compteur_regles_negation,
                    int(regle.id.split("_")[-1]))
            except (ValueError, IndexError):
                pass
        return len(self.regles) + len(self.regles_negation)

    # ------------------------- divers -------------------------------

    def journal(self) -> list[dict[str, Any]]:
        return list(self._journal)

    def statistiques(self) -> dict[str, Any]:
        return {
            "regles": len(self.regles),
            "regles_negation": len(self.regles_negation),
            "evenements_journal": len(self._journal),
            "max_profondeur": self.max_profondeur,
        }
