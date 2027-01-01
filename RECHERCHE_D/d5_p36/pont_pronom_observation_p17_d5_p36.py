# -*- coding: utf-8 -*-
"""D5-P36 — conversion d'une résolution P35 vers ObservationRelation P17.

La conversion conserve la phrase originale avec son pronom et rattache la
preuve de l'antécédent résolu dans le contexte. Elle ne persiste aucun fait,
ne crée aucun label humain et ne valide pas la vérité de la relation.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib

from apprentissage_contrastif_d5_p15 import ObservationRelation
from resolution_pronom_objet_p35 import ResultatResolutionP35


class ErreurPontP36(ValueError):
    """Résultat P35 ou provenance incompatible avec le contrat P17."""


@dataclass(frozen=True)
class RequeteObservationP36:
    identifiant_observation: str
    domaine: str
    preuve_id: str
    localisateur: str
    contexte: tuple[str, ...] = ()

    def __post_init__(self):
        obligatoires = (
            self.identifiant_observation, self.domaine,
            self.preuve_id, self.localisateur,
        )
        if any(not isinstance(x, str) or not x.strip() for x in obligatoires):
            raise ErreurPontP36("identifiant_domaine_preuve_localisateur_obligatoires")
        if not isinstance(self.contexte, tuple):
            raise ErreurPontP36("contexte_doit_etre_un_tuple")


@dataclass(frozen=True)
class ResultatObservationP36:
    statut: str
    observation: ObservationRelation | None
    resultat_p35: ResultatResolutionP35
    empreinte_extrait: str | None
    raisons: tuple[str, ...]


def convertir_resolution_p35_en_observation_p17(
    resultat_p35: ResultatResolutionP35,
    requete: RequeteObservationP36,
) -> ResultatObservationP36:
    """Convertit seulement un candidat P35 validé structurellement.

    Le texte de la preuve reste la phrase originale (ex. « Le capteur la
    mesure »), et non l'expansion technique utilisée en interne par P35.
    L'identité du patient doit être exactement celle de l'antécédent choisi.
    """
    if not isinstance(resultat_p35, ResultatResolutionP35):
        raise ErreurPontP36("resultat_P35_requis")
    if not isinstance(requete, RequeteObservationP36):
        raise ErreurPontP36("requete_provenance_P36_requise")

    if (
        resultat_p35.statut != "CANDIDAT_A_VALIDER"
        or resultat_p35.proposition is None
    ):
        return ResultatObservationP36(
            resultat_p35.statut,
            None,
            resultat_p35,
            None,
            resultat_p35.raisons + ("aucune_observation_P17_creee",),
        )

    proposition = resultat_p35.proposition
    antecedent = resultat_p35.antecedent
    if antecedent is None:
        raise ErreurPontP36("antecedent_resolu_absent")
    if proposition.texte_source != resultat_p35.texte_original:
        raise ErreurPontP36("phrase_originale_non_conservee_par_P35")
    if proposition.fragment_source != resultat_p35.texte_original:
        raise ErreurPontP36("fragment_source_non_original")
    if len(proposition.arguments) != 2:
        raise ErreurPontP36("deux_arguments_P17_requis")
    roles = tuple(a.role for a in proposition.arguments)
    if roles not in (("agent", "patient"), ("agent", "destinataire")):
        raise ErreurPontP36("roles_agent_patient_ou_agent_destinataire_requis")
    role_cible = roles[1]
    if proposition.arguments[1].identifiant != antecedent.identifiant_entite:
        raise ErreurPontP36("argument_cible_P17_different_de_l_antecedent_resolu")
    if not antecedent.preuve_id.strip() or not antecedent.localisateur.strip():
        raise ErreurPontP36("provenance_antecedent_incomplete")

    extrait = resultat_p35.texte_original
    empreinte = hashlib.sha256(extrait.encode("utf-8")).hexdigest()
    types = tuple(
        (argument.role, argument.type_entite)
        for argument in proposition.arguments
    )
    contexte = tuple(requete.contexte) + (
        "resolution_pronominale:P45" if role_cible == "destinataire" else "resolution_pronominale:P35",
        ("pronom_indirect:" if role_cible == "destinataire" else "pronom_objet:")
        + str(resultat_p35.pronom),
        "antecedent_id:" + antecedent.identifiant_entite,
        "antecedent_type:" + antecedent.type_entite,
        "antecedent_surface:" + antecedent.surface,
        "antecedent_preuve_id:" + antecedent.preuve_id,
        "antecedent_localisateur:" + antecedent.localisateur,
        "antecedent_offsets:" + str(antecedent.debut) + ":" + str(antecedent.fin),
        "voix_grammaticale:" + getattr(proposition, "voix", "active"),
        "temps_grammatical:" + getattr(proposition, "temps_grammatical", "present"),
        "offsets_pronom_source:" + str(proposition.arguments[1].debut)
        + ":" + str(proposition.arguments[1].fin),
    )
    observation = ObservationRelation(
        identifiant=requete.identifiant_observation,
        domaine=requete.domaine,
        predicat=proposition.predicat,
        definition_fr=extrait,
        roles=roles,
        types_par_role=types,
        polarite=proposition.polarite,
        contexte=contexte,
        preuve_id=requete.preuve_id,
        extrait_preuve=extrait,
        localisateur=requete.localisateur,
        sha256_extrait=empreinte,
    )
    return ResultatObservationP36(
        "CANDIDAT_A_VALIDER",
        observation,
        resultat_p35,
        empreinte,
        (
            "observation_P17_construite_depuis_resolution_pronominale_P35",
            "phrase_originale_conservee_sans_expansion_technique",
            "identite_patient_liee_a_un_antecedent_unique",
            "preuve_et_localisateur_de_l_antecedent_conserves_dans_contexte",
            "SHA256_recalcule_sur_phrase_originale",
            "aucune_ecriture_E1_ni_label_humain_cree",
            "validation_humaine_requise",
        ),
    )
