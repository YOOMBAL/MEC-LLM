# -*- coding: utf-8 -*-
"""D5-P34 — banc transversal des temps et voix du français contrôlé.

Le banc compare actif/passif dans quatre temps :
présent, imparfait, passé composé et futur simple.
Il ajoute des contrôles négatifs, lexicaux, de rôle, de type et d'accord.

Qualification : BANC_INTERNE_CONCU_PAR_DEVELOPPEUR_NON_INDEPENDANT.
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
from signature_canonique_p26 import comparer_resultats_parse


QUALIFICATION = "BANC_INTERNE_CONCU_PAR_DEVELOPPEUR_NON_INDEPENDANT"


@dataclass(frozen=True)
class CasTempsP34:
    identifiant: str
    famille: str
    phrase_gauche: str
    voix_gauche: str
    phrase_droite: str
    voix_droite: str
    attendu: str
    description: str
    variante_droite: str | None = None


CAS = (
    CasTempsP34(
        "T01", "present_actif_passif",
        "Le capteur mesure la pression.", "actif",
        "La pression est mesurée par le capteur.", "passif",
        "MEME_SIGNATURE",
        "Présent actif/passif, mêmes rôles et polarité.",
    ),
    CasTempsP34(
        "T02", "imparfait_actif_passif",
        "Le capteur mesurait la pression.", "actif",
        "La pression était mesurée par le capteur.", "passif",
        "MEME_SIGNATURE",
        "Imparfait actif/passif, mêmes rôles et polarité.",
    ),
    CasTempsP34(
        "T03", "passe_compose_actif_passif",
        "Le capteur a mesuré la pression.", "actif",
        "La pression a été mesurée par le capteur.", "passif",
        "MEME_SIGNATURE",
        "Passé composé actif/passif, mêmes rôles et polarité.",
    ),
    CasTempsP34(
        "T04", "futur_actif_passif",
        "Le capteur mesurera la pression.", "actif",
        "La pression sera mesurée par le capteur.", "passif",
        "MEME_SIGNATURE",
        "Futur simple actif/passif, mêmes rôles et polarité.",
    ),
    CasTempsP34(
        "T05", "present_vs_imparfait",
        "Le capteur mesure la pression.", "actif",
        "Le capteur mesurait la pression.", "actif",
        "SIGNATURE_DIFFERENTE",
        "Le temps présent et l'imparfait doivent rester distincts.",
    ),
    CasTempsP34(
        "T06", "present_vs_passe_compose",
        "Le capteur mesure la pression.", "actif",
        "Le capteur a mesuré la pression.", "actif",
        "SIGNATURE_DIFFERENTE",
        "Le présent et le passé composé doivent rester distincts.",
    ),
    CasTempsP34(
        "T07", "present_vs_futur",
        "Le capteur mesure la pression.", "actif",
        "Le capteur mesurera la pression.", "actif",
        "SIGNATURE_DIFFERENTE",
        "Le présent et le futur doivent rester distincts.",
    ),
    CasTempsP34(
        "T08", "imparfait_vs_futur",
        "Le capteur mesurait la pression.", "actif",
        "Le capteur mesurera la pression.", "actif",
        "SIGNATURE_DIFFERENTE",
        "L'imparfait et le futur doivent rester distincts.",
    ),
    CasTempsP34(
        "T09", "negation_active_present",
        "Le capteur mesure la pression.", "actif",
        "Le capteur ne mesure pas la pression.", "actif",
        "SIGNATURE_DIFFERENTE",
        "La négation active change la polarité.",
    ),
    CasTempsP34(
        "T10", "negation_passive_imparfait",
        "La pression était mesurée par le capteur.", "passif",
        "La pression n'était pas mesurée par le capteur.", "passif",
        "SIGNATURE_DIFFERENTE",
        "La négation passive change la polarité.",
    ),
    CasTempsP34(
        "T11", "inversion_roles",
        "Le capteur mesure la pression.", "actif",
        "La pression mesure le capteur.", "actif",
        "SIGNATURE_DIFFERENTE",
        "L'inversion agent/patient change la signature.",
    ),
    CasTempsP34(
        "T12", "changement_predicat",
        "Le capteur mesure la pression.", "actif",
        "Le capteur détecte la pression.", "actif",
        "SIGNATURE_DIFFERENTE",
        "Un prédicat différent change la signature.",
    ),
    CasTempsP34(
        "T13", "changement_agent",
        "Le capteur mesure la pression.", "actif",
        "Le manomètre mesure la pression.", "actif",
        "SIGNATURE_DIFFERENTE",
        "Une autre identité d'agent change la signature.",
    ),
    CasTempsP34(
        "T14", "changement_patient",
        "Le capteur mesure la pression.", "actif",
        "Le capteur mesure la température.", "actif",
        "SIGNATURE_DIFFERENTE",
        "Une autre identité de patient change la signature.",
    ),
    CasTempsP34(
        "T15", "changement_type",
        "Le capteur mesure la pression.", "actif",
        "Le capteur mesure la pression.", "actif",
        "SIGNATURE_DIFFERENTE",
        "Même identifiant, type lexical différent entre les deux lexiques.",
        variante_droite="type_agent",
    ),
    CasTempsP34(
        "T16", "accord_passif_incompatible",
        "La pression est mesurée par le capteur.", "passif",
        "La pression est mesuré par le capteur.", "passif",
        "REFUS",
        "Participe masculin pour un patient féminin : refus.",
    ),
    CasTempsP34(
        "T17", "entite_inconnue",
        "Le moteur mesure la pression.", "actif",
        "Le capteur mesure la pression.", "actif",
        "ABSTENTION_INDETERMINE",
        "Entité absente du lexique : pas d'identité fabriquée.",
    ),
    CasTempsP34(
        "T18", "verbe_inconnu",
        "Le capteur évalue la pression.", "actif",
        "Le capteur mesure la pression.", "actif",
        "ABSTENTION_INDETERMINE",
        "Verbe absent du lexique : pas de synonymie inventée.",
    ),
    CasTempsP34(
        "T19", "passif_sans_agent",
        "La pression est mesurée.", "passif",
        "La pression est mesurée par le capteur.", "passif",
        "ABSTENTION_INDETERMINE",
        "L'agent du passif n'est pas inféré.",
    ),
    CasTempsP34(
        "T20", "entite_ambigue",
        "Le capteur mesure la pression.", "actif",
        "Le capteur mesure la pression.", "actif",
        "ABSTENTION_AMBIGU",
        "Deux identités pour le même groupe nominal : aucune signature.",
        variante_droite="entite_ambigue",
    ),
    CasTempsP34(
        "T21", "forme_futur_sujet_pluriel",
        "Le capteur mesurera la pression.", "actif",
        "Les capteurs mesurera la pression.", "actif",
        "REFUS",
        "Forme future annotée singulier avec sujet pluriel : refus.",
    ),
    CasTempsP34(
        "T22", "temps_passif_present_vs_futur",
        "La pression est mesurée par le capteur.", "passif",
        "La pression sera mesurée par le capteur.", "passif",
        "SIGNATURE_DIFFERENTE",
        "Même relation et même voix, mais temps grammatical différent.",
    ),
)


def _entites(variante: str | None = None):
    resultat = {
        "capteur": EntreeEntiteP22("CAPTEUR-01", "instrument", "masculin", "singulier"),
        "capteurs": EntreeEntiteP22("CAPTEURS-01", "instrument", "masculin", "pluriel"),
        "détecteur": EntreeEntiteP22("DETECTEUR-01", "instrument", "masculin", "singulier"),
        "manomètre": EntreeEntiteP22("MANOMETRE-01", "instrument", "masculin", "singulier"),
        "pression": EntreeEntiteP22("PRESSION-01", "grandeur", "feminin", "singulier"),
        "température": EntreeEntiteP22("TEMPERATURE-01", "grandeur", "feminin", "singulier"),
        "pressions": EntreeEntiteP22("PRESSIONS-01", "grandeur", "feminin", "pluriel"),
    }
    if variante == "type_agent":
        resultat["capteur"] = EntreeEntiteP22(
            "CAPTEUR-01", "appareil", "masculin", "singulier"
        )
    elif variante == "entite_ambigue":
        resultat["capteur"] = (
            EntreeEntiteP22("CAPTEUR-01", "instrument", "masculin", "singulier"),
            EntreeEntiteP22("CAPTEUR-02", "instrument", "masculin", "singulier"),
        )
    return resultat


def _verbes(voix: str):
    if voix == "actif":
        return (
            EntreeVerbeP22(("mesure",), "mesurer", "MESURER"),
            EntreeVerbeP22(("mesurait", "mesuraient"), "mesurer", "MESURER",
                           temps_grammatical="imparfait"),
            EntreeVerbeP22(("mesuré",), "mesurer", "MESURER",
                           "actif_passe_compose_agent_patient"),
            EntreeVerbeP22(("mesurera",), "mesurer", "MESURER",
                           temps_grammatical="futur_simple",
                           accord_sujet_nombre="singulier"),
            EntreeVerbeP22(("mesureront",), "mesurer", "MESURER",
                           temps_grammatical="futur_simple",
                           accord_sujet_nombre="pluriel"),
            EntreeVerbeP22(("détecte",), "détecter", "DETECTER"),
        )
    return (
        EntreeVerbeP22(("mesurée",), "mesurer", "MESURER",
                       "passif_patient_par_agent", "feminin", "singulier"),
        EntreeVerbeP22(("mesuré",), "mesurer", "MESURER",
                       "passif_patient_par_agent", "masculin", "singulier"),
        EntreeVerbeP22(("mesurées",), "mesurer", "MESURER",
                       "passif_patient_par_agent", "feminin", "pluriel"),
        EntreeVerbeP22(("détectée",), "détecter", "DETECTER",
                       "passif_patient_par_agent", "feminin", "singulier"),
    )


def _analyser(phrase: str, voix: str, variante_lexique: str | None = None):
    return analyser_phrase_francaise(
        phrase,
        _entites(variante_lexique),
        _verbes(voix),
        verifier_accord_passif=True,
    )


def _executer(cas: CasTempsP34) -> dict:
    gauche = _analyser(cas.phrase_gauche, cas.voix_gauche)
    droite = _analyser(cas.phrase_droite, cas.voix_droite, cas.variante_droite)
    statuts = (gauche.statut, droite.statut)
    if "REFUS" in statuts:
        obtenu, meme, differences = "REFUS", None, ()
    elif "AMBIGU" in statuts:
        obtenu, meme, differences = "ABSTENTION_AMBIGU", None, ()
    elif "INDETERMINE" in statuts:
        obtenu, meme, differences = "ABSTENTION_INDETERMINE", None, ()
    else:
        comparaison = comparer_resultats_parse(gauche, droite)
        meme = comparaison.meme_signature
        obtenu = "MEME_SIGNATURE" if meme else "SIGNATURE_DIFFERENTE"
        differences = comparaison.differences
    return {
        "identifiant": cas.identifiant,
        "famille": cas.famille,
        "attendu": cas.attendu,
        "obtenu": obtenu,
        "conforme": obtenu == cas.attendu,
        "statuts_parse": statuts,
        "meme_signature": meme,
        "differences": differences,
    }


def executer_banc() -> dict:
    resultats = [_executer(cas) for cas in CAS]
    total = len(resultats)
    conformes = sum(r["conforme"] for r in resultats)
    par_attendu = {}
    for attendu in sorted({x.attendu for x in CAS}):
        groupe = [r for r in resultats if r["attendu"] == attendu]
        par_attendu[attendu] = {
            "nombre": len(groupe),
            "conformes": sum(r["conforme"] for r in groupe),
            "echecs": [r["identifiant"] for r in groupe if not r["conforme"]],
        }
    return {
        "schema": "D5-P34-BANC-TEMPS-VOIX/1",
        "qualification": QUALIFICATION,
        "nombre_cas": total,
        "conformes": conformes,
        "echecs": total - conformes,
        "taux_conformite": round(conformes / total, 6),
        "par_attendu": par_attendu,
        "resultats": resultats,
        "conclusion": (
            "BANC_TEMPOREL_INTERNE_CONFORME"
            if conformes == total else "BANC_TEMPOREL_INTERNE_ECHEC"
        ),
        "limite": (
            "Banc interne non indépendant; il teste les formes, lexiques et "
            "invariants explicitement encodés, pas la compréhension libre du français."
        ),
    }


if __name__ == "__main__":
    rapport = executer_banc()
    print(json.dumps(rapport, ensure_ascii=False, indent=2, sort_keys=True))
    if rapport["echecs"]:
        raise SystemExit(1)
