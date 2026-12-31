# -*- coding: utf-8 -*-
"""Banc DEV structurel D5-P02 — 120 cas deterministes, jamais VAL.

Ce banc est un outil de developpement co-construit avec le prototype.
Il ne constitue pas une evaluation independante ni un test de francais libre.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import asdict, dataclass
import hashlib
import json
from pathlib import Path
import sys

from abstraction_d5_p02 import (
    Atome, Fait, Regle, Variable, proposer_transfert, serialiser,
)


@dataclass(frozen=True)
class CasDEV:
    identifiant: str
    famille: str
    regle: Regle
    faits: tuple[Fait, ...]
    domaine_cible: str
    conditions: tuple[str, ...]
    exceptions: tuple[str, ...]
    attendu: str


def fabriquer_regle() -> Regle:
    return Regle(
        identifiant="D5-DEV-R-001",
        variables=(Variable("installation", "installation"),
                   Variable("fluide", "fluide")),
        premisses=(Atome("CONTIENT", ("installation", "fluide")),),
        conclusion=Atome("PEUT_CIRCULER", ("fluide", "installation")),
        domaines_valides=("irrigation",),
        provenance=("source-regle-dev-001",),
        preconditions=("vanne_ouverte",),
        exceptions=("fuite",),
        contre_exemples=(Atome("OBSTRUE", ("installation", "fluide")),),
        confiance_declarative=0.5,
    )


def fait(predicat: str, installation: str, fluide: str,
         type_installation: str = "installation",
         type_fluide: str = "fluide",
         statut: str = "validee",
         domaine: str = "irrigation",
         source: str = "source-fait-dev") -> Fait:
    return Fait(
        Atome(predicat, (installation, fluide)),
        {installation: type_installation, fluide: type_fluide},
        source, domaine, statut,
    )


def construire_banc() -> list[CasDEV]:
    cas: list[CasDEV] = []
    regle = fabriquer_regle()

    def ajouter(famille: str, index: int, faits: tuple[Fait, ...],
                cible: str = "irrigation", conditions: tuple[str, ...] = ("vanne_ouverte",),
                exceptions: tuple[str, ...] = (), attendu: str = "CANDIDAT_A_VERIFIER"):
        cas.append(CasDEV(
            f"D5DEV-{famille.upper()}-{index:03d}", famille, regle, faits,
            cible, conditions, exceptions, attendu,
        ))

    # 20 correspondances positives exactes : sorties toujours candidates.
    for i in range(1, 21):
        ajouter("positif_exact", i, (
            fait("CONTIENT", f"cuve-{i}", f"eau-{i}", source=f"doc-{i}"),
        ))

    # 20 refus par domaine de fait ou domaine cible non autorise.
    for i in range(1, 11):
        ajouter("domaine_fait", i, (
            fait("CONTIENT", f"cuve-df-{i}", f"eau-df-{i}",
                 domaine="agriculture", source=f"doc-df-{i}"),
        ), attendu="REFUS")
    for i in range(1, 11):
        ajouter("domaine_cible", i, (
            fait("CONTIENT", f"cuve-dc-{i}", f"eau-dc-{i}",
                 domaine="agriculture", source=f"doc-dc-{i}"),
        ), cible="agriculture", attendu="REFUS")

    # 20 incompatibilites de type.
    for i in range(1, 11):
        ajouter("type_installation", i, (
            fait("CONTIENT", f"objet-ti-{i}", f"eau-ti-{i}",
                 type_installation="animal", source=f"doc-ti-{i}"),
        ), attendu="REFUS")
    for i in range(1, 11):
        ajouter("type_fluide", i, (
            fait("CONTIENT", f"cuve-tf-{i}", f"solide-tf-{i}",
                 type_fluide="solide", source=f"doc-tf-{i}"),
        ), attendu="REFUS")

    # 15 preconditions absentes.
    for i in range(1, 16):
        ajouter("precondition_absente", i, (
            fait("CONTIENT", f"cuve-pa-{i}", f"eau-pa-{i}",
                 source=f"doc-pa-{i}"),
        ), conditions=(), attendu="REFUS")

    # 15 exceptions actives.
    for i in range(1, 16):
        ajouter("exception_active", i, (
            fait("CONTIENT", f"cuve-ex-{i}", f"eau-ex-{i}",
                 source=f"doc-ex-{i}"),
        ), exceptions=("fuite",), attendu="REFUS")

    # 10 contre-exemples exacts.
    for i in range(1, 11):
        x, y = f"cuve-ce-{i}", f"eau-ce-{i}"
        ajouter("contre_exemple", i, (
            fait("CONTIENT", x, y, source=f"doc-ce-{i}"),
            fait("OBSTRUE", x, y, source=f"doc-ce-ob-{i}"),
        ), attendu="REFUS")

    # 10 statuts de faits non admissibles.
    for i in range(1, 11):
        ajouter("statut_invalide", i, (
            fait("CONTIENT", f"cuve-st-{i}", f"eau-st-{i}",
                 statut="refusee" if i % 2 else "inconnu",
                 source=f"doc-st-{i}"),
        ), attendu="REFUS")

    # 10 predicats proches par intention, mais non identiques.
    for i in range(1, 11):
        ajouter("predicat_different", i, (
            fait("ABRITE", f"cuve-pd-{i}", f"eau-pd-{i}",
                 source=f"doc-pd-{i}"),
        ), attendu="REFUS")

    if len(cas) != 120:
        raise AssertionError(f"banc_incomplet:{len(cas)}")
    return cas


def executer() -> dict[str, object]:
    banc = construire_banc()
    resultats = []
    erreurs = []
    comptes = Counter()
    for cas in banc:
        resultat = proposer_transfert(
            cas.regle, cas.faits, cas.domaine_cible,
            cas.conditions, cas.exceptions,
        )
        comptes[cas.famille] += 1
        if resultat.statut != cas.attendu:
            erreurs.append({
                "cas": cas.identifiant,
                "famille": cas.famille,
                "attendu": cas.attendu,
                "obtenu": resultat.statut,
                "raisons": resultat.raisons,
            })
        resultats.append({
            "cas": cas.identifiant,
            "famille": cas.famille,
            "attendu": cas.attendu,
            "resultat": serialiser(resultat),
        })

    manifeste = [
        {
            "cas": c.identifiant,
            "famille": c.famille,
            "attendu": c.attendu,
            "domaine": c.domaine_cible,
            "conditions": list(c.conditions),
            "exceptions": list(c.exceptions),
            "faits": [
                {
                    "predicat": f.atome.predicat,
                    "arguments": list(f.atome.arguments),
                    "types": dict(f.types_arguments),
                    "source": f.source,
                    "domaine": f.domaine,
                    "statut": f.statut,
                } for f in c.faits
            ],
        } for c in banc
    ]
    manifest_bytes = json.dumps(manifeste, ensure_ascii=False, sort_keys=True,
                                separators=(",", ":")).encode("utf-8")
    result_bytes = json.dumps(resultats, ensure_ascii=False, sort_keys=True,
                              separators=(",", ":")).encode("utf-8")
    return {
        "nom": "D5-P02-DEV-120",
        "qualification": "BANC_DEV_NON_INDEPENDANT",
        "nombre_cas": len(banc),
        "repartition": dict(sorted(comptes.items())),
        "nombre_erreurs": len(erreurs),
        "erreurs": erreurs,
        "sha256_manifeste": hashlib.sha256(manifest_bytes).hexdigest(),
        "sha256_resultats": hashlib.sha256(result_bytes).hexdigest(),
        "resultats": resultats,
    }


if __name__ == "__main__":
    rapport = executer()
    print(json.dumps(rapport, ensure_ascii=False, indent=2))
    if rapport["nombre_erreurs"]:
        sys.exit(1)
