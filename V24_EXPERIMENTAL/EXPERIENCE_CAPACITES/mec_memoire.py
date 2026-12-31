"""
mec_memoire.py
==============
Gestion de la memoire des connaissances du moteur symbolique MEC-LLM
(experience V24 - espace experimental independant).

Ce module NE depend que de la bibliotheque standard Python.

Principes garantis par ce module
--------------------------------
1. Chaque connaissance possede un identifiant unique (FAIT_XXXX).
2. Distinction stricte entre :
   - ACQUIS   : observe ou fourni directement par la source.
   - DEDUIT   : produit par le moteur de raisonnement (jamais enregistre
                comme observation).
   - HYPOTHESE: conjecture non validee.
   Statuts : VALIDE / A_VERIFIER / CONTRADICTOIRE / REJETE.
3. Aucune suppression silencieuse : un fait rejete reste conserve avec
   le statut REJETE (conservation des resultats negatifs).
4. Aucun doublon non autorise : l'enregistrement d'un triplet
   (sujet, relation, objet) deja present est refuse avec une exception
   DoublonRefuse.
5. Persistance JSON et SQLite + empreinte SHA-256 pour verifier
   l'integrite et comparer des etats de memoire.
"""

from __future__ import annotations

import hashlib
import json
import os
import sqlite3
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Iterable, Optional


# --------------------------------------------------------------------------
# Vocabulaire controle
# --------------------------------------------------------------------------

class TypeConnaissance(str, Enum):
    """Nature epistemologique de la connaissance."""
    ACQUIS = "ACQUIS"        # observe / fourni par la source
    DEDUIT = "DEDUIT"        # produit par une regle de deduction
    HYPOTHESE = "HYPOTHESE"  # conjecture a verifier


class StatutConnaissance(str, Enum):
    """Etat de validation de la connaissance."""
    VALIDE = "VALIDE"
    A_VERIFIER = "A_VERIFIER"
    CONTRADICTOIRE = "CONTRADICTOIRE"
    REJETE = "REJETE"


RELATIONS_SUPPORTEES: tuple[str, ...] = (
    "est_un",
    "possede_propriete",
    "ne_possede_pas_propriete",
    "est_identique_à",
    "est_différent_de",
)

# Relations exprimees avec des caracteres ASCII (aliases acceptes a l'entree)
ALIAS_RELATIONS: dict[str, str] = {
    "est_un": "est_un",
    "est_identique_a": "est_identique_à",
    "est_différent_de": "est_différent_de",
    "est_different_de": "est_différent_de",
    "possede_propriete": "possede_propriete",
    "ne_possede_pas_propriete": "ne_possede_pas_propriete",
}


# --------------------------------------------------------------------------
# Exceptions
# --------------------------------------------------------------------------

class MECError(Exception):
    """Racine des erreurs du moteur MEC."""


class ConnaissanceInvalide(MECError):
    """Donnee mal formee ou relation non supportee."""


class DoublonRefuse(MECError):
    """Tentative d'enregistrement d'un triplet deja present."""


class IdentifiantInconnu(MECError):
    """Identifiant de fait inexistant en memoire."""


class PersistanceErreur(MECError):
    """Echec de lecture/ecriture de la memoire persistante."""


# --------------------------------------------------------------------------
# Structure de connaissance
# --------------------------------------------------------------------------

@dataclass
class Connaissance:
    """
    Une connaissance atomique : sujet --relation--> objet.

    Champs obligatoires : id, sujet, relation, objet, origine,
    date_enregistrement, statut, type.
    Champs de tracabilite : justification, regle, premices, confiance.
    """
    id: str
    sujet: str
    relation: str
    objet: str
    origine: str
    date_enregistrement: str
    statut: str
    type: str
    confiance: float = 1.0
    justification: str = ""
    regle: str = ""
    premices: list[str] = field(default_factory=list)
    meta: dict[str, Any] = field(default_factory=dict)

    def cle(self) -> tuple[str, str, str]:
        """Clef logique du triplet (sujet, relation, objet)."""
        return (self.sujet, self.relation, self.objet)

    def en_dict(self) -> dict[str, Any]:
        return asdict(self)

    @staticmethod
    def normaliser_relation(relation: str) -> str:
        """Valide et normalise une relation. Leve ConnaissanceInvalide."""
        if not isinstance(relation, str):
            raise ConnaissanceInvalide(
                f"relation de type {type(relation).__name__} invalide: {relation!r}"
            )
        candidat = relation.strip()
        candidat = ALIAS_RELATIONS.get(candidat, candidat)
        if candidat not in RELATIONS_SUPPORTEES:
            raise ConnaissanceInvalide(
                f"relation non supportee: {relation!r}. "
                f"Relations permises: {RELATIONS_SUPPORTEES}"
            )
        return candidat


# --------------------------------------------------------------------------
# Memoire
# --------------------------------------------------------------------------

def _maintenant() -> str:
    """Horodatage UTC ISO 8601."""
    return datetime.now(timezone.utc).isoformat()


class Memoire:
    """
    Memoire des connaissances : stockage, indexation, recherche,
    persistance et verification d'integrite.

    La memoire ne fait AUCUNE deduction elle-meme. Elle se contente
    d'enregistrer, de retrouver et de proteger les connaissances.
    """

    def __init__(self) -> None:
        self._faits: dict[str, Connaissance] = {}
        self._compteur: int = 0
        self._historique: list[dict[str, Any]] = []

    # ------------------------- enregistrement -------------------------

    def enregistrer(
        self,
        sujet: str,
        relation: str,
        objet: str,
        origine: str,
        type: str = TypeConnaissance.ACQUIS.value,
        statut: str = StatutConnaissance.VALIDE.value,
        confiance: float = 1.0,
        justification: str = "",
        regle: str = "",
        premices: Optional[Iterable[str]] = None,
        meta: Optional[dict[str, Any]] = None,
    ) -> Connaissance:
        """
        Enregistre une connaissance nouvelle.

        Refuse (DoublonRefuse) si le triplet existe deja, y compris s'il a
        ete rejete : la memoire ne cree jamais de doublon non autorise.
        """
        # --- validation des champs (donnee mal formee) ---
        if not isinstance(sujet, str) or not sujet.strip():
            raise ConnaissanceInvalide(f"sujet invalide: {sujet!r}")
        if not isinstance(objet, str) or not objet.strip():
            raise ConnaissanceInvalide(f"objet invalide: {objet!r}")
        if not isinstance(origine, str) or not origine.strip():
            raise ConnaissanceInvalide(f"origine invalide: {origine!r}")
        relation = Connaissance.normaliser_relation(relation)

        try:
            type_c = TypeConnaissance(type)
        except ValueError as exc:
            raise ConnaissanceInvalide(f"type inconnu: {type!r}") from exc
        try:
            statut_c = StatutConnaissance(statut)
        except ValueError as exc:
            raise ConnaissanceInvalide(f"statut inconnu: {statut!r}") from exc

        if not 0.0 <= float(confiance) <= 1.0:
            raise ConnaissanceInvalide(f"confiance hors [0,1]: {confiance!r}")

        # --- controle de doublon ---
        for existant in self._faits.values():
            if existant.cle() == (sujet, relation, objet):
                raise DoublonRefuse(
                    f"doublon refuse: {sujet} --{relation}--> {objet} "
                    f"deja present sous l'id {existant.id} "
                    f"(statut={existant.statut})"
                )

        self._compteur += 1
        identifiant = f"FAIT_{self._compteur:04d}"
        connaissance = Connaissance(
            id=identifiant,
            sujet=sujet,
            relation=relation,
            objet=objet,
            origine=origine,
            date_enregistrement=_maintenant(),
            statut=statut_c.value,
            type=type_c.value,
            confiance=float(confiance),
            justification=justification,
            regle=regle,
            premices=list(premices) if premices else [],
            meta=dict(meta) if meta else {},
        )
        self._faits[identifiant] = connaissance
        self._historique.append({
            "action": "ENREGISTREMENT",
            "id": identifiant,
            "date": connaissance.date_enregistrement,
            "type": connaissance.type,
            "statut": connaissance.statut,
        })
        return connaissance

    def enregistrer_connnaissance(self, connaissance: Connaissance) -> Connaissance:
        """
        Enregistre un objet Connaissance complet (recharge ou deduction).
        L'identifiant est respecte s'il est libre, sinon une nouvelle
        identite est attribuee. Les triplets en doublon sont refuses.
        """
        if not isinstance(connaissance, Connaissance):
            raise ConnaissanceInvalide(
                f"objet de type {type(connaissance).__name__} non enregistreable"
            )
        Connaissance.normaliser_relation(connaissance.relation)

        for existant in self._faits.values():
            if existant.cle() == connaissance.cle():
                raise DoublonRefuse(
                    f"doublon refuse lors de l'enregistrement de "
                    f"{connaissance.id}: {connaissance.cle()}"
                )

        if connaissance.id in self._faits:
            # Un identifiant en doublon n'est JAMAIS reassigne silencieusement :
            # la demande est refusee et l'appelant decide de la conduite a tenir.
            raise DoublonRefuse(
                f"identifiant en doublon refuse: {connaissance.id} "
                f"deja attribue"
            )

        # respect de la numerotation interne apres une recharge
        try:
            numero = int(connaissance.id.split("_")[-1])
            self._compteur = max(self._compteur, numero)
        except (ValueError, IndexError):
            self._compteur += 1
            connaissance.id = f"FAIT_{self._compteur:04d}"

        self._faits[connaissance.id] = connaissance
        self._historique.append({
            "action": "ENREGISTREMENT_OBJET",
            "id": connaissance.id,
            "date": connaissance.date_enregistrement,
            "type": connaissance.type,
            "statut": connaissance.statut,
        })
        return connaissance

    # ------------------------- lecture ---------------------------------

    def recuperer(self, identifiant: str) -> Connaissance:
        if identifiant not in self._faits:
            raise IdentifiantInconnu(f"identifiant inconnu: {identifiant!r}")
        return self._faits[identifiant]

    def existe(self, identifiant: str) -> bool:
        return identifiant in self._faits

    def rechercher(
        self,
        sujet: Optional[str] = None,
        relation: Optional[str] = None,
        objet: Optional[str] = None,
        type: Optional[str] = None,
        statut: Optional[str] = None,
    ) -> list[Connaissance]:
        """Recherche par criteres (AND). Sans critere : toutes les connaissances."""
        resultats: list[Connaissance] = []
        for fait in self._faits.values():
            if sujet is not None and fait.sujet != sujet:
                continue
            if relation is not None and fait.relation != relation:
                continue
            if objet is not None and fait.objet != objet:
                continue
            if type is not None and fait.type != type:
                continue
            if statut is not None and fait.statut != statut:
                continue
            resultats.append(fait)
        return resultats

    def tous(self) -> list[Connaissance]:
        return list(self._faits.values())

    def compte(self) -> int:
        return len(self._faits)

    def compte_par_statut(self) -> dict[str, int]:
        resultat: dict[str, int] = {}
        for fait in self._faits.values():
            resultat[fait.statut] = resultat.get(fait.statut, 0) + 1
        return resultat

    def compte_par_type(self) -> dict[str, int]:
        resultat: dict[str, int] = {}
        for fait in self._faits.values():
            resultat[fait.type] = resultat.get(fait.type, 0) + 1
        return resultat

    def historique(self) -> list[dict[str, Any]]:
        return list(self._historique)

    # ------------------------- modification ---------------------------

    def changer_statut(self, identifiant: str, nouveau_statut: str) -> Connaissance:
        """Change le statut d'un fait (ex. apres resolution humaine)."""
        fait = self.recuperer(identifiant)
        try:
            statut_c = StatutConnaissance(nouveau_statut)
        except ValueError as exc:
            raise ConnaissanceInvalide(f"statut inconnu: {nouveau_statut!r}") from exc
        ancien = fait.statut
        fait.statut = statut_c.value
        self._historique.append({
            "action": "CHANGEMENT_STATUT",
            "id": identifiant,
            "date": _maintenant(),
            "ancien": ancien,
            "nouveau": statut_c.value,
        })
        return fait

    # ------------------------- integrite ------------------------------

    def verifier_integrite(self) -> dict[str, Any]:
        """
        Verifie l'unicite des identifiants et l'uniformite des triplets.
        Aucune ecriture : simple diagnostic.
        """
        ids = [f.id for f in self._faits.values()]
        cles = [f.cle() for f in self._faits.values()]
        return {
            "nombre_faits": len(self._faits),
            "identifiants_uniques": len(set(ids)) == len(ids),
            "triplets_uniques": len(set(cles)) == len(cles),
            "relations_invalides": [
                f.id for f in self._faits.values()
                if f.relation not in RELATIONS_SUPPORTEES
            ],
            "intacte": (
                len(set(ids)) == len(ids)
                and len(set(cles)) == len(cles)
                and all(f.relation in RELATIONS_SUPPORTEES for f in self._faits.values())
            ),
        }

    def snapshot(self) -> list[dict[str, Any]]:
        """Copie triee des connaissances (pour comparaison d'etats)."""
        return sorted(
            (f.en_dict() for f in self._faits.values()),
            key=lambda d: d["id"],
        )

    def empreinte(self) -> str:
        """SHA-256 du contenu de la memoire (metrique d'integrite)."""
        brut = json.dumps(self.snapshot(), sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(brut.encode("utf-8")).hexdigest()

    def exporter_dictionnaire(self) -> dict[str, Any]:
        return {
            "format": "mec_memoire",
            "version": 1,
            "compteur": self._compteur,
            "date_export": _maintenant(),
            "faits": self.snapshot(),
        }

    # ------------------------- persistance ----------------------------

    def sauvegarder_json(self, chemin: str) -> None:
        try:
            with open(chemin, "w", encoding="utf-8") as descripteur:
                json.dump(self.exporter_dictionnaire(), descripteur,
                          ensure_ascii=False, indent=2, sort_keys=True)
        except OSError as exc:
            raise PersistanceErreur(f"ecriture impossible: {chemin}") from exc

    @classmethod
    def charger_json(cls, chemin: str) -> "Memoire":
        """Recharge une memoire depuis le disque. Aucune perte si le fichier
        est illisible : une PersistanceErreur est levee, la memoire appelante
        reste inchangee."""
        if not os.path.exists(chemin):
            raise PersistanceErreur(f"fichier absent: {chemin}")
        try:
            with open(chemin, "r", encoding="utf-8") as descripteur:
                donnees = json.load(descripteur)
        except (OSError, json.JSONDecodeError) as exc:
            raise PersistanceErreur(f"lecture impossible: {chemin}") from exc

        if donnees.get("format") != "mec_memoire":
            raise PersistanceErreur(f"format non reconnu: {chemin}")

        memoire = cls()
        for brut in donnees.get("faits", []):
            try:
                connaissance = Connaissance(**brut)
            except TypeError as exc:
                raise PersistanceErreur(f"fait mal forme dans {chemin}") from exc
            memoire.enregistrer_connnaissance(connaissance)
        memoire._compteur = int(donnees.get("compteur", memoire._compteur))
        return memoire

    def sauvegarder_sqlite(self, chemin: str) -> None:
        """Persistance secondaire SQLite (verification croisee)."""
        try:
            connexion = sqlite3.connect(chemin)
            curseur = connexion.cursor()
            curseur.execute(
                """CREATE TABLE IF NOT EXISTS faits (
                       id TEXT PRIMARY KEY,
                       sujet TEXT NOT NULL,
                       relation TEXT NOT NULL,
                       objet TEXT NOT NULL,
                       origine TEXT NOT NULL,
                       date_enregistrement TEXT NOT NULL,
                       statut TEXT NOT NULL,
                       type TEXT NOT NULL,
                       confiance REAL NOT NULL,
                       justification TEXT,
                       regle TEXT,
                       premices TEXT,
                       meta TEXT
                   )"""
            )
            curseur.execute("DELETE FROM faits")
            for fait in self._faits.values():
                curseur.execute(
                    """INSERT INTO faits VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (
                        fait.id, fait.sujet, fait.relation, fait.objet,
                        fait.origine, fait.date_enregistrement, fait.statut,
                        fait.type, fait.confiance, fait.justification,
                        fait.regle, json.dumps(fait.premices, ensure_ascii=False),
                        json.dumps(fait.meta, ensure_ascii=False),
                    ),
                )
            connexion.commit()
            connexion.close()
        except sqlite3.Error as exc:
            raise PersistanceErreur(f"ecriture SQLite impossible: {chemin}") from exc

    @classmethod
    def charger_sqlite(cls, chemin: str) -> "Memoire":
        if not os.path.exists(chemin):
            raise PersistanceErreur(f"base absente: {chemin}")
        try:
            connexion = sqlite3.connect(chemin)
            curseur = connexion.cursor()
            curseur.execute("SELECT * FROM faits ORDER BY id")
            lignes = curseur.fetchall()
            connexion.close()
        except sqlite3.Error as exc:
            raise PersistanceErreur(f"lecture SQLite impossible: {chemin}") from exc

        memoire = cls()
        for ligne in lignes:
            (identifiant, sujet, relation, objet, origine, date, statut, type_,
             confiance, justification, regle, premices, meta) = ligne
            connaissance = Connaissance(
                id=identifiant, sujet=sujet, relation=relation, objet=objet,
                origine=origine, date_enregistrement=date, statut=statut,
                type=type_, confiance=float(confiance),
                justification=justification or "", regle=regle or "",
                premices=json.loads(premices or "[]"),
                meta=json.loads(meta or "{}"),
            )
            memoire._faits[identifiant] = connaissance
            memoire._compteur = max(memoire._compteur, int(identifiant.split("_")[-1]))
        return memoire
