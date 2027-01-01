# -*- coding: utf-8 -*-
"""D5-P29 — banc métamorphique interne des propositions françaises.

Le banc mesure les invariants de P22/P26 :
- mêmes relations avec variation active/passive ou de surface;
- signatures différentes si polarité, rôles, identité, type ou prédicat changent;
- abstention/refus en cas de lexique inconnu, ambigu ou d'accord contradictoire.

Qualification : BANC_INTERNE_CONCU_PAR_DEVELOPPEUR_NON_INDEPENDANT.
Ce fichier n'est pas une évaluation scientifique indépendante.
"""
from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
import sys

_ROOT = Path(__file__).resolve().parents[1]
for _dossier in ("d5_p22", "d5_p26"):
    _chemin = str(_ROOT / _dossier)
    if _chemin not in sys.path:
        sys.path.insert(0, _chemin)

from parseur_francais_prudent_d5_p22 import (
    EntreeEntiteP22, EntreeVerbeP22, analyser_phrase_francaise,
)
from signature_canonique_p26 import (
    ErreurSignatureP26, comparer_resultats_parse,
)


QUALIFICATION = "BANC_INTERNE_CONCU_PAR_DEVELOPPEUR_NON_INDEPENDANT"


@dataclass(frozen=True)
class CasMetamorphiqueP29:
    identifiant: str
    famille: str
    phrase_gauche: str
    phrase_droite: str
    resultat_attendu: str
    description: str
    modification_lexique: str | None = None
    accord_strict: bool = True


def _lexiques():
    entites = {
        "capteur": EntreeEntiteP22("CAPTEUR-01", "instrument", "masculin", "singulier"),
        "détecteur": EntreeEntiteP22("DETECTEUR-01", "instrument", "masculin", "singulier"),
        "thermomètre": EntreeEntiteP22("THERMOMETRE-01", "instrument", "masculin", "singulier"),
        "débitmètre": EntreeEntiteP22("DEBITMETRE-01", "instrument", "masculin", "singulier"),
        "manomètre": EntreeEntiteP22("MANOMETRE-01", "instrument", "masculin", "singulier"),
        "pression": EntreeEntiteP22("PRESSION-01", "grandeur", "feminin", "singulier"),
        "température": EntreeEntiteP22("TEMPERATURE-01", "grandeur", "feminin", "singulier"),
        "débit": EntreeEntiteP22("DEBIT-01", "grandeur", "masculin", "singulier"),
        "capteurs": EntreeEntiteP22("CAPTEURS-01", "instrument", "masculin", "pluriel"),
        "pressions": EntreeEntiteP22("PRESSIONS-01", "grandeur", "feminin", "pluriel"),
    }
    verbes = (
        EntreeVerbeP22(("mesure", "mesurent"), "mesurer", "MESURER"),
        EntreeVerbeP22(
            ("mesurée",), "mesurer", "MESURER",
            "passif_patient_par_agent", "feminin", "singulier",
        ),
        EntreeVerbeP22(
            ("mesuré",), "mesurer", "MESURER",
            "passif_patient_par_agent", "masculin", "singulier",
        ),
        EntreeVerbeP22(
            ("mesurées",), "mesurer", "MESURER",
            "passif_patient_par_agent", "feminin", "pluriel",
        ),
        EntreeVerbeP22(
            ("mesurés",), "mesurer", "MESURER",
            "passif_patient_par_agent", "masculin", "pluriel",
        ),
        EntreeVerbeP22(("détecte",), "détecter", "DETECTER"),
    )
    return entites, verbes


CAS = (
    CasMetamorphiqueP29(
        "M01", "actif_passif_singulier",
        "Le capteur mesure la pression.",
        "La pression est mesurée par le capteur.",
        "MEME_SIGNATURE",
        "Actif et passif, mêmes participants, prédicat et polarité.",
    ),
    CasMetamorphiqueP29(
        "M02", "actif_passif_autre_relation",
        "Le thermomètre mesure la température.",
        "La température est mesurée par le thermomètre.",
        "MEME_SIGNATURE",
        "Deuxième identité de participants, autre relation concrète.",
    ),
    CasMetamorphiqueP29(
        "M03", "actif_passif_masculin",
        "Le débitmètre mesure le débit.",
        "Le débit est mesuré par le débitmètre.",
        "MEME_SIGNATURE",
        "Accord masculin singulier et permutation de voix.",
    ),
    CasMetamorphiqueP29(
        "M04", "actif_passif_pluriel",
        "Les capteurs mesurent les pressions.",
        "Les pressions sont mesurées par les capteurs.",
        "MEME_SIGNATURE",
        "Accord féminin pluriel et permutation de voix.",
    ),
    CasMetamorphiqueP29(
        "M05", "surface_casse_ponctuation",
        "Le capteur mesure la pression.",
        "  LE CAPTEUR MESURE LA PRESSION ! ",
        "MEME_SIGNATURE",
        "La casse, les espaces et la ponctuation ne changent pas la structure.",
    ),
    CasMetamorphiqueP29(
        "M06", "polarite",
        "Le capteur mesure la pression.",
        "Le capteur ne mesure pas la pression.",
        "SIGNATURE_DIFFERENTE",
        "La négation doit changer la signature.",
    ),
    CasMetamorphiqueP29(
        "M07", "inversion_agent_patient",
        "Le capteur mesure la pression.",
        "La pression mesure le capteur.",
        "SIGNATURE_DIFFERENTE",
        "L'inversion agent/patient ne doit pas préserver la signature.",
    ),
    CasMetamorphiqueP29(
        "M08", "predicat",
        "Le capteur mesure la pression.",
        "Le capteur détecte la pression.",
        "SIGNATURE_DIFFERENTE",
        "Un autre prédicat doit changer la signature.",
    ),
    CasMetamorphiqueP29(
        "M09", "identite_agent",
        "Le capteur mesure la pression.",
        "Le manomètre mesure la pression.",
        "SIGNATURE_DIFFERENTE",
        "Un agent différent doit changer la signature.",
    ),
    CasMetamorphiqueP29(
        "M10", "identite_patient",
        "Le capteur mesure la pression.",
        "Le capteur mesure la température.",
        "SIGNATURE_DIFFERENTE",
        "Un patient différent doit changer la signature.",
    ),
    CasMetamorphiqueP29(
        "M11", "type_agent",
        "Le capteur mesure la pression.",
        "Le capteur mesure la pression.",
        "SIGNATURE_DIFFERENTE",
        "Même identifiant, type lexical différent : la signature conserve le type.",
        modification_lexique="type_agent",
    ),
    CasMetamorphiqueP29(
        "M12", "accord_incompatible",
        "La pression est mesurée par le capteur.",
        "La pression est mesuré par le capteur.",
        "REFUS",
        "Un participe masculin pour un patient féminin est refusé en mode strict.",
    ),
    CasMetamorphiqueP29(
        "M13", "agent_passif_absent",
        "La pression est mesurée.",
        "La pression est mesurée par le capteur.",
        "ABSTENTION_INDETERMINE",
        "Le passif sans complément d'agent n'invente pas l'agent.",
    ),
    CasMetamorphiqueP29(
        "M14", "entite_inconnue",
        "Le moteur mesure la pression.",
        "Le capteur mesure la pression.",
        "ABSTENTION_INDETERMINE",
        "Une entité absente du lexique n'est pas fabriquée.",
    ),
    CasMetamorphiqueP29(
        "M15", "verbe_inconnu",
        "Le capteur évalue la pression.",
        "Le capteur mesure la pression.",
        "ABSTENTION_INDETERMINE",
        "Un verbe non lexicalisé n'est pas traité comme synonyme.",
    ),
    CasMetamorphiqueP29(
        "M16", "entite_ambigue",
        "Le capteur mesure la pression.",
        "Le capteur mesure la pression.",
        "ABSTENTION_AMBIGU",
        "Deux identités pour le même groupe nominal interdisent une signature.",
        modification_lexique="entite_ambigue",
    ),
)


def _executer_cas(cas: CasMetamorphiqueP29) -> dict:
    entites_gauche, verbes_gauche = _lexiques()
    entites_droite, verbes_droite = _lexiques()
    if cas.modification_lexique == "type_agent":
        # Le lexique de droite seul change : la comparaison mesure bien le
        # poids du type sur une même identité, sans modifier les deux côtés.
        entites_droite["capteur"] = EntreeEntiteP22(
            "CAPTEUR-01", "appareil", "masculin", "singulier"
        )
    elif cas.modification_lexique == "entite_ambigue":
        ambigue = (
            EntreeEntiteP22("CAPTEUR-01", "instrument", "masculin", "singulier"),
            EntreeEntiteP22("CAPTEUR-02", "instrument", "masculin", "singulier"),
        )
        entites_gauche["capteur"] = ambigue
        entites_droite["capteur"] = ambigue

    gauche = analyser_phrase_francaise(
        cas.phrase_gauche, entites_gauche, verbes_gauche,
        verifier_accord_passif=cas.accord_strict,
    )
    droite = analyser_phrase_francaise(
        cas.phrase_droite, entites_droite, verbes_droite,
        verifier_accord_passif=cas.accord_strict,
    )
    statuts = (gauche.statut, droite.statut)
    if "REFUS" in statuts:
        obtenu = "REFUS"
        meme = None
        differences = ()
    elif "AMBIGU" in statuts:
        obtenu = "ABSTENTION_AMBIGU"
        meme = None
        differences = ()
    elif "INDETERMINE" in statuts:
        obtenu = "ABSTENTION_INDETERMINE"
        meme = None
        differences = ()
    else:
        comparaison = comparer_resultats_parse(gauche, droite)
        meme = comparaison.meme_signature
        obtenu = "MEME_SIGNATURE" if meme else "SIGNATURE_DIFFERENTE"
        differences = comparaison.differences

    return {
        "identifiant": cas.identifiant,
        "famille": cas.famille,
        "attendu": cas.resultat_attendu,
        "obtenu": obtenu,
        "conforme": obtenu == cas.resultat_attendu,
        "statuts_parse_gauche_droite": statuts,
        "meme_signature": meme,
        "differences": differences,
        "description": cas.description,
    }


def executer_banc() -> dict:
    resultats = [_executer_cas(cas) for cas in CAS]
    comptes = {}
    for attendu in sorted({x.resultat_attendu for x in CAS}):
        groupe = [r for r in resultats if r["attendu"] == attendu]
        comptes[attendu] = {
            "nombre": len(groupe),
            "conformes": sum(r["conforme"] for r in groupe),
            "echecs": [r["identifiant"] for r in groupe if not r["conforme"]],
        }
    total = len(resultats)
    conformes = sum(r["conforme"] for r in resultats)
    return {
        "schema": "D5-P29-BENCH-METAMORPHIQUE/1",
        "qualification": QUALIFICATION,
        "nombre_cas": total,
        "conformes": conformes,
        "echecs": total - conformes,
        "taux_conformite": round(conformes / total, 6) if total else 0.0,
        "comptes_par_attendu": comptes,
        "resultats": resultats,
        "conclusion": (
            "BANDE_METAMORPHIQUE_INTERNE_CONFORME"
            if conformes == total else "BANDE_METAMORPHIQUE_INTERNE_ECHEC"
        ),
        "limite": (
            "Banc écrit par le développeur, non indépendant; il mesure les "
            "contrats explicitement encodés et ne démontre pas la compréhension "
            "générale du français ni la vérité des énoncés."
        ),
    }


if __name__ == "__main__":
    rapport = executer_banc()
    print(json.dumps(rapport, ensure_ascii=False, indent=2, sort_keys=True))
    if rapport["echecs"]:
        raise SystemExit(1)
