# -*- coding: utf-8 -*-
"""D5-P64 — banc de robustesse et contrôles négatifs pour P63.

Les jeux d'essai sont explicitement séparés du TRAIN. Les contrôles mesurent
la stabilité et les limites du cadre de surface, sans attribuer de fonction
grammaticale ou de vérité sémantique aux phrases.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import sys
from typing import Iterable, Sequence

# P64 dépend explicitement du module P63 voisin, quel que soit le répertoire
# depuis lequel unittest ou le module est lancé.
_D5_DIR = Path(__file__).resolve().parent.parent
_P63_DIR = _D5_DIR / "d5_p63"
if str(_P63_DIR) not in sys.path:
    sys.path.insert(0, str(_P63_DIR))

from induction_cadre_surface import induire_cadre_surface, verifier_phrase


@dataclass(frozen=True)
class RapportRobustesse:
    empreinte_cadre: str
    nombre_train: int
    nombre_controles: int
    compatibilites: int
    non_conformites: int
    indetermines: int
    stabilite_ordre: bool
    stabilite_ajout_doublon: bool
    controles_negatifs_detectes: int
    faux_positifs_controles: int
    details: tuple[dict, ...]

    def vers_dict(self) -> dict:
        return {
            "empreinte_cadre": self.empreinte_cadre,
            "nombre_train": self.nombre_train,
            "nombre_controles": self.nombre_controles,
            "compatibilites": self.compatibilites,
            "non_conformites": self.non_conformites,
            "indetermines": self.indetermines,
            "stabilite_ordre": self.stabilite_ordre,
            "stabilite_ajout_doublon": self.stabilite_ajout_doublon,
            "controles_negatifs_detectes": self.controles_negatifs_detectes,
            "faux_positifs_controles": self.faux_positifs_controles,
            "details": list(self.details),
            "interpretation": (
                "Banc de robustesse de surface uniquement ; les contrôles "
                "n'établissent ni grammaticalité ni sens."
            ),
        }


def _empreinte_cadre(cadre) -> str:
    contenu = json.dumps(cadre.vers_dict(), ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(contenu.encode("utf-8")).hexdigest()


def evaluer_robustesse(
    phrases_train: Iterable[str],
    controles: Sequence[dict],
) -> RapportRobustesse:
    """Évalue le cadre P63 sur des contrôles explicitement étiquetés par protocole.

    Chaque contrôle est {'id': str, 'phrase': str, 'attendu': 'compatible'
    ou 'non_conforme'}. L'attendu qualifie seulement le contrôle de surface
    conçu par l'expérimentateur ; ce n'est pas une annotation grammaticale.
    """
    train = list(phrases_train)
    if len(train) < 2:
        raise ValueError("train_insuffisant")
    if not controles:
        raise ValueError("controles_absents")
    ids = []
    for item in controles:
        if not isinstance(item, dict):
            raise ValueError("controle_invalide")
        identifiant = item.get("id")
        phrase = item.get("phrase")
        attendu = item.get("attendu")
        if not isinstance(identifiant, str) or not identifiant.strip():
            raise ValueError("id_controle_invalide")
        if identifiant in ids:
            raise ValueError("id_controle_duplique")
        ids.append(identifiant)
        if not isinstance(phrase, str) or not phrase.strip():
            raise ValueError("phrase_controle_invalide")
        if attendu not in {"compatible", "non_conforme"}:
            raise ValueError("attendu_controle_invalide")

    cadre = induire_cadre_surface(train)
    cadre_inverse = induire_cadre_surface(list(reversed(train)))
    cadre_doublon = induire_cadre_surface(train + [train[0]])
    # L'empreinte TRAIN conserve volontairement l'ordre source ; la stabilité
    # structurelle compare donc les seules propriétés induites du cadre.
    stable_ordre = (
        cadre.longueur == cadre_inverse.longueur
        and cadre.groupes_ancrage == cadre_inverse.groupes_ancrage
        and cadre.vocabulaires_ancrage == cadre_inverse.vocabulaires_ancrage
        and cadre.vocabulaire_par_position == cadre_inverse.vocabulaire_par_position
    )
    stable_doublon = (
        cadre.groupes_ancrage == cadre_doublon.groupes_ancrage
        and cadre.vocabulaires_ancrage == cadre_doublon.vocabulaires_ancrage
    )

    details = []
    compte = {"compatible": 0, "non_conforme": 0, "indetermine": 0}
    detectes = 0
    faux_positifs = 0
    for item in controles:
        resultat = verifier_phrase(cadre, item["phrase"])
        statut = resultat["statut"]
        if statut == "COMPATIBLE_CADRE_SURFACE":
            classe = "compatible"
        elif statut == "NON_CONFORME":
            classe = "non_conforme"
        else:
            classe = "indetermine"
        compte[classe] += 1
        if item["attendu"] == "non_conforme":
            if classe == "non_conforme":
                detectes += 1
            elif classe == "compatible":
                faux_positifs += 1
        details.append({
            "id": item["id"],
            "attendu_controle": item["attendu"],
            "classe_observee": classe,
            "statut_brut": statut,
            "raisons": resultat.get("raisons", []),
        })

    return RapportRobustesse(
        empreinte_cadre=_empreinte_cadre(cadre),
        nombre_train=len(train),
        nombre_controles=len(controles),
        compatibilites=compte["compatible"],
        non_conformites=compte["non_conforme"],
        indetermines=compte["indetermine"],
        stabilite_ordre=stable_ordre,
        stabilite_ajout_doublon=stable_doublon,
        controles_negatifs_detectes=detectes,
        faux_positifs_controles=faux_positifs,
        details=tuple(details),
    )
