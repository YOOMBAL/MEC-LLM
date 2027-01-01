# -*- coding: utf-8 -*-
"""D5-P24 — parcours expérimental de deux phrases françaises vers E6.

Chaîne : P22 parse le français -> P23 prépare deux observations P17 sourcées
-> P24 construit une situation C12 avec fragments exacts -> P19 valide
l'ancrage -> P18 sollicite E6. Aucun label ni fait n'est créé automatiquement.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import sys

_ROOT = Path(__file__).resolve().parents[1]
for _dossier in (
    "d5_p15", "d5_p16", "d5_p17", "d5_p18",
    "d5_p19", "d5_p22", "d5_p23", "d5_p24",
):
    _chemin = str(_ROOT / _dossier)
    if _chemin not in sys.path:
        sys.path.insert(0, _chemin)
_C12 = Path(__file__).resolve().parents[2] / "C12_EXPERIMENTAL"
if str(_C12) not in sys.path:
    sys.path.insert(0, str(_C12))
_ESPACE = Path(__file__).resolve().parents[2] / "ESPACE_EXP_E"
if str(_ESPACE) not in sys.path:
    sys.path.insert(0, str(_ESPACE))

from integration_cognitive_c12 import ComprehensionSituation
from parseur_francais_prudent_d5_p22 import (
    EntreeEntiteP22, EntreeVerbeP22,
)
from pont_p22_observation_p17_d5_p23 import (
    RequeteObservationP23,
    ResultatObservationP23,
    convertir_phrase_en_observation_p17,
)
from ancrage_c12_relations_d5_p19 import (
    ResultatAncrageP19,
    orchestrer_avec_ancrage_C12,
)


class ErreurParcoursP24(ValueError):
    """Contrat du parcours français P22/P23/C12/P19/E6 violé."""


@dataclass(frozen=True)
class RequeteParcoursP24:
    situation_id: str
    phrase_source: str
    phrase_cible: str
    domaine_source: str
    domaine_cible: str
    observation_source_id: str
    observation_cible_id: str
    preuve_source_id: str
    preuve_cible_id: str
    localisateur_source: str
    localisateur_cible: str
    justification_ancrage: str
    contexte_source: tuple[str, ...] = ()
    contexte_cible: tuple[str, ...] = ()

    def __post_init__(self):
        obligatoires = (
            self.situation_id, self.phrase_source, self.phrase_cible,
            self.domaine_source, self.domaine_cible,
            self.observation_source_id, self.observation_cible_id,
            self.preuve_source_id, self.preuve_cible_id,
            self.localisateur_source, self.localisateur_cible,
            self.justification_ancrage,
        )
        if any(not isinstance(x, str) or not x.strip() for x in obligatoires):
            raise ErreurParcoursP24("tous les champs de provenance et de situation sont obligatoires")
        if self.domaine_source == self.domaine_cible:
            raise ErreurParcoursP24("un transfert inter-domaines exige deux domaines distincts")
        if self.observation_source_id == self.observation_cible_id:
            raise ErreurParcoursP24("les observations source et cible doivent avoir des identifiants distincts")


@dataclass(frozen=True)
class ResultatParcoursP24:
    statut: str
    observation_source: ResultatObservationP23
    observation_cible: ResultatObservationP23
    situation_c12: ComprehensionSituation | None
    ancrage_p19: ResultatAncrageP19 | None
    raisons: tuple[str, ...]


def _fragment_fait(observation_resultat: ResultatObservationP23) -> str:
    resultat_p22 = observation_resultat.resultat_p22
    proposition = getattr(resultat_p22, "proposition", None)
    if proposition is None:
        raise ErreurParcoursP24("proposition P22 absente malgré statut candidat")
    arguments = tuple(proposition.arguments)
    if len(arguments) != 2:
        raise ErreurParcoursP24("P24 ne prend en charge que deux arguments")
    return (
        f"FAIT: {proposition.predicat}("
        f"{arguments[0].identifiant},{arguments[1].identifiant})"
    )


def lancer_parcours_francais_vers_e6(
    e1,
    e6,
    e7,
    moteur_c12,
    requete: RequeteParcoursP24,
    lexique_entites: dict[str, EntreeEntiteP22],
    lexique_verbes: tuple[EntreeVerbeP22, ...],
    *,
    seuil: float = 0.62,
    marge_minimale: float = 0.12,
    verifier_accord_passif: bool = False,
) -> ResultatParcoursP24:
    """Transforme deux phrases SVO contrôlées en proposition E6 non appliquée.

    Les domaines, preuves, localisateurs, contextes et justification de l'ancrage
    sont fournis explicitement. P22 n'invente pas d'entités; P23 ne persiste pas
    les observations; P19 vérifie l'ancrage des fragments dérivés de P22.
    """
    from adaptateur_memoire_e1_e7_d5_p17 import _exiger_e1_e7
    _exiger_e1_e7(e1, e7)
    if getattr(e6, "_memoire", None) is not e1:
        raise ErreurParcoursP24("E6 doit utiliser la même mémoire native E1")
    if getattr(moteur_c12, "_memoire", None) is not e1:
        raise ErreurParcoursP24("C12 doit utiliser la même mémoire native E1")
    if getattr(moteur_c12, "_e6", None) is not e6:
        raise ErreurParcoursP24("C12 doit utiliser le registre E6 fourni")
    if getattr(moteur_c12, "_e7", None) is not e7:
        raise ErreurParcoursP24("C12 doit utiliser la mémoire longue E7 fournie")
    if not isinstance(requete, RequeteParcoursP24):
        raise ErreurParcoursP24("RequeteParcoursP24 obligatoire")

    source = convertir_phrase_en_observation_p17(
        requete.phrase_source,
        RequeteObservationP23(
            requete.observation_source_id, requete.domaine_source,
            requete.preuve_source_id, requete.localisateur_source,
            requete.contexte_source,
        ),
        lexique_entites, lexique_verbes,
        verifier_accord_passif=verifier_accord_passif,
    )
    cible = convertir_phrase_en_observation_p17(
        requete.phrase_cible,
        RequeteObservationP23(
            requete.observation_cible_id, requete.domaine_cible,
            requete.preuve_cible_id, requete.localisateur_cible,
            requete.contexte_cible,
        ),
        lexique_entites, lexique_verbes,
        verifier_accord_passif=verifier_accord_passif,
    )

    if source.statut != "CANDIDAT_A_VALIDER" or source.observation is None:
        return ResultatParcoursP24(
            source.statut, source, cible, None, None,
            ("phrase_source_non_resolue_par_P22", "aucune_proposition_E6_creee"),
        )
    if cible.statut != "CANDIDAT_A_VALIDER" or cible.observation is None:
        return ResultatParcoursP24(
            cible.statut, source, cible, None, None,
            ("phrase_cible_non_resolue_par_P22", "aucune_proposition_E6_creee"),
        )

    fragment_source = _fragment_fait(source)
    fragment_cible = _fragment_fait(cible)
    texte_situation = "\n".join((
        f"OBJET: transfert inter-domaines {requete.domaine_source} vers {requete.domaine_cible}",
        fragment_source,
        fragment_cible,
        "QUESTION: ces deux relations peuvent-elles être rapprochées ?",
    ))
    situation = ComprehensionSituation(requete.situation_id, texte_situation)
    ancrage = {
        "fragment_source": fragment_source,
        "fragment_cible": fragment_cible,
        "justification": requete.justification_ancrage,
    }
    resultat_p19 = orchestrer_avec_ancrage_C12(
        e1, e6, e7, moteur_c12, situation,
        source.observation, cible.observation, ancrage,
        seuil=seuil, marge_minimale=marge_minimale, cycle="D5-P24",
    )
    if resultat_p19.statut_ancrage != "OK":
        return ResultatParcoursP24(
            resultat_p19.statut_ancrage, source, cible, situation, resultat_p19,
            resultat_p19.raisons,
        )
    return ResultatParcoursP24(
        "PROPOSITION_E6_CREEE",
        source, cible, situation, resultat_p19,
        (
            "deux_phrases_francaises_analysees_par_P22",
            "observations_P17_preparees_par_P23_sans_persistance",
            "fragments_C12_construits_a_partir_des_arguments_P22",
            "ancrage_structurel_P19_verifie",
            "arbitrage_humain_E6_requis",
            "aucun_label_humain_ni_fait_valide_automatiquement",
        ),
    )
