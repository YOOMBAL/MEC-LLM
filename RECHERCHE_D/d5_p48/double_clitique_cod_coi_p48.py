# -*- coding: utf-8 -*-
"""D5-P48 — construction à double clitique : agent + patient + destinataire.

Périmètre volontairement étroit :
    « Le technicien le lui donne. »
    « Le formateur la leur transmet. »

Le patient COD et le destinataire COI sont résolus dans deux contextes
antécédents séparés, explicitement fournis et sourcés. P35 résout le COD ;
P45 résout le COI. Les deux analyses doivent identifier le même agent, le
même lemme, le même prédicat et le même temps. La sortie garde trois rôles
distincts dans cet ordre : agent, patient, destinataire.

Temps simples actifs uniquement. Pas de négation, d'élision, de temps composé,
de proposition multiple, de clitique indirect autre que lui/leur, ni de
référence implicite. Aucun antécédent n'est choisi par récence.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
import hashlib
import re
from typing import Mapping, Sequence

from apprentissage_contrastif_d5_p15 import ObservationRelation
from parseur_francais_prudent_d5_p22 import (
    ArgumentP22,
    EntreeEntiteP22,
    EntreeVerbeP22,
    PropositionP22,
    normaliser_forme_verbale,
    tokeniser,
)
from pont_pronom_observation_p17_d5_p36 import RequeteObservationP36
from resolution_pronom_objet_p35 import (
    ContexteAnaphoriqueP35,
    ResultatResolutionP35,
    resoudre_pronom_objet_p35,
)
from pronoms_indirects_lui_leur_p45 import (
    EntreeVerbeDativeP45,
    resoudre_pronom_indirect_lui_leur_p45,
)


class ErreurDoublePronomP48(ValueError):
    """Contrat de double clitique P48 invalide."""


@dataclass(frozen=True)
class ResultatDoublePronomP48:
    statut: str
    proposition: PropositionP22 | None
    resolution_cod: ResultatResolutionP35 | None
    resolution_coi: ResultatResolutionP35 | None
    antecedent_patient: object | None
    antecedent_destinataire: object | None
    pronom_cod: str | None
    pronom_coi: str | None
    texte_original: str
    raisons: tuple[str, ...]


@dataclass(frozen=True)
class ResultatObservationP48:
    statut: str
    observation: ObservationRelation | None
    resultat_p48: ResultatDoublePronomP48
    empreinte_extrait: str | None
    raisons: tuple[str, ...]


def est_double_clitique_p48(texte: str) -> bool:
    """Détecte uniquement le suffixe COD(le/la/les) + COI(lui/leur) + verbe."""
    if not isinstance(texte, str) or not texte.strip():
        return False
    try:
        phrases = [
            x.strip() for x in re.split(r"(?<=[.!?])\s+", texte.strip()) if x.strip()
        ]
        if len(phrases) != 1:
            return False
        jetons = tokeniser(phrases[0])
    except (TypeError, ValueError):
        return False
    return (
        len(jetons) >= 5
        and jetons[-3].normalise in {"le", "la", "les"}
        and jetons[-2].normalise in {"lui", "leur"}
    )


def _retour(
    statut: str,
    texte: str,
    raisons: tuple[str, ...],
    *,
    cod: ResultatResolutionP35 | None = None,
    coi: ResultatResolutionP35 | None = None,
    pronom_cod: str | None = None,
    pronom_coi: str | None = None,
) -> ResultatDoublePronomP48:
    return ResultatDoublePronomP48(
        statut,
        None,
        cod,
        coi,
        cod.antecedent if cod else None,
        coi.antecedent if coi else None,
        pronom_cod,
        pronom_coi,
        texte,
        tuple(raisons),
    )


def _entree_verbe_unique(
    forme: str,
    lexique_verbes: Sequence[EntreeVerbeP22],
) -> tuple[str, EntreeVerbeP22 | None, tuple[str, ...]]:
    candidats = tuple(
        e for e in lexique_verbes
        if isinstance(e, EntreeVerbeP22)
        and e.valence == "transitif_agent_patient"
        and e.temps_grammatical in ("present", "imparfait", "futur_simple")
        and any(
            normaliser_forme_verbale(f) == normaliser_forme_verbale(forme)
            for f in e.formes
        )
    )
    signatures = {
        (e.lemme, e.predicat, e.temps_grammatical, e.accord_sujet_nombre)
        for e in candidats
    }
    if not candidats:
        return "INDETERMINE", None, ("forme_verbale_COD_absente_du_lexique_P22",)
    if len(signatures) != 1:
        return "AMBIGU", None, ("forme_verbale_COD_associee_a_plusieurs_lectures",)
    return "OK", candidats[0], ()


def _entree_dative_unique(
    forme: str,
    lexique_verbes_datifs: Sequence[EntreeVerbeDativeP45],
) -> tuple[str, EntreeVerbeDativeP45 | None, tuple[str, ...]]:
    candidats = tuple(
        e for e in lexique_verbes_datifs
        if isinstance(e, EntreeVerbeDativeP45)
        and any(
            normaliser_forme_verbale(f) == normaliser_forme_verbale(forme)
            for f in e.formes
        )
    )
    signatures = {
        (e.lemme, e.predicat, e.temps_grammatical, e.accord_sujet_nombre)
        for e in candidats
    }
    if not candidats:
        return "INDETERMINE", None, ("forme_verbale_COI_absente_du_lexique_P45",)
    if len(signatures) != 1:
        return "AMBIGU", None, ("forme_verbale_COI_associee_a_plusieurs_lectures",)
    return "OK", candidats[0], ()


def resoudre_double_clitique_agent_patient_destinataire_p48(
    texte: str,
    contexte_patient: ContexteAnaphoriqueP35,
    contexte_destinataire: ContexteAnaphoriqueP35,
    lexique_entites: Mapping[
        str, EntreeEntiteP22 | Sequence[EntreeEntiteP22]
    ],
    lexique_verbes: Sequence[EntreeVerbeP22],
    lexique_verbes_datifs: Sequence[EntreeVerbeDativeP45],
) -> ResultatDoublePronomP48:
    """Résout deux antécédents séparément puis construit trois rôles canoniques.

    Le contexte patient ne sert qu'à le/la/les. Le contexte destinataire ne
    sert qu'à lui/leur. Cette séparation est obligatoire : elle évite de choisir
    arbitrairement entre plusieurs noms de même nombre dans un contexte global.
    """
    if not isinstance(texte, str) or not texte.strip():
        return _retour("INDETERMINE", texte or "", ("phrase_vide",))
    if not isinstance(contexte_patient, ContexteAnaphoriqueP35):
        raise ErreurDoublePronomP48("contexte_patient_P35_requis")
    if not isinstance(contexte_destinataire, ContexteAnaphoriqueP35):
        raise ErreurDoublePronomP48("contexte_destinataire_P35_requis")

    phrases = [
        x.strip() for x in re.split(r"(?<=[.!?])\s+", texte.strip()) if x.strip()
    ]
    if len(phrases) != 1:
        return _retour(
            "AMBIGU", texte, ("plusieurs_phrases_dans_un_seul_appel",)
        )
    phrase = phrases[0]
    offset_global = texte.find(phrase)
    jetons = tokeniser(phrase)
    if len(jetons) < 5:
        return _retour(
            "INDETERMINE", texte, ("structure_double_clitique_insuffisante",)
        )

    cod, coi, verbe_token = jetons[-3:]
    if cod.normalise not in {"le", "la", "les"}:
        return _retour(
            "INDETERMINE", texte, ("clitique_COD_le_la_les_requis",),
            pronom_cod=cod.surface, pronom_coi=coi.surface,
        )
    if coi.normalise not in {"lui", "leur"}:
        return _retour(
            "INDETERMINE", texte, ("clitique_COI_lui_leur_requis",),
            pronom_cod=cod.surface, pronom_coi=coi.surface,
        )
    if not phrase[cod.fin:coi.debut].isspace():
        return _retour(
            "INDETERMINE", texte, ("espace_entre_COD_et_COI_invalide",),
            pronom_cod=cod.surface, pronom_coi=coi.surface,
        )
    if not phrase[coi.fin:verbe_token.debut].isspace():
        return _retour(
            "INDETERMINE", texte, ("espace_entre_COI_et_verbe_invalide",),
            pronom_cod=cod.surface, pronom_coi=coi.surface,
        )
    marqueurs_hors_perimetre = {"ne", "n", "pas", "point", "jamais", "plus", "a", "ont", "est", "sont"}
    if any(t.normalise in marqueurs_hors_perimetre for t in jetons[:-3]):
        return _retour(
            "INDETERMINE", texte,
            ("negation_ou_temps_compose_ou_auxiliaire_hors_perimetre_P48",),
            pronom_cod=cod.surface, pronom_coi=coi.surface,
        )

    statut_cod_lex, entree_cod, raisons = _entree_verbe_unique(
        verbe_token.surface, lexique_verbes
    )
    if statut_cod_lex != "OK":
        return _retour(
            statut_cod_lex, texte, raisons,
            pronom_cod=cod.surface, pronom_coi=coi.surface,
        )
    statut_coi_lex, entree_coi, raisons = _entree_dative_unique(
        verbe_token.surface, lexique_verbes_datifs
    )
    if statut_coi_lex != "OK":
        return _retour(
            statut_coi_lex, texte, raisons,
            pronom_cod=cod.surface, pronom_coi=coi.surface,
        )
    signature_cod = (
        entree_cod.lemme, entree_cod.predicat, entree_cod.temps_grammatical
    )
    signature_coi = (
        entree_coi.lemme, entree_coi.predicat, entree_coi.temps_grammatical
    )
    if signature_cod != signature_coi:
        return _retour(
            "REFUS", texte,
            ("lexiques_COD_et_COI_incompatibles_sur_lemme_predicat_temps",),
            pronom_cod=cod.surface, pronom_coi=coi.surface,
        )

    prefixe = phrase[:cod.debut]
    suffixe = phrase[verbe_token.fin:]
    synthetique_cod = prefixe + cod.surface + " " + verbe_token.surface + suffixe
    synthetique_coi = prefixe + coi.surface + " " + verbe_token.surface + suffixe

    resolution_cod = resoudre_pronom_objet_p35(
        synthetique_cod,
        contexte_patient,
        lexique_entites,
        lexique_verbes,
    )
    if resolution_cod.statut != "CANDIDAT_A_VALIDER" or resolution_cod.proposition is None:
        return _retour(
            resolution_cod.statut, texte,
            resolution_cod.raisons + ("resolution_COD_P35_non_validee",),
            cod=resolution_cod, pronom_cod=cod.surface, pronom_coi=coi.surface,
        )
    resolution_coi = resoudre_pronom_indirect_lui_leur_p45(
        synthetique_coi,
        contexte_destinataire,
        lexique_entites,
        lexique_verbes_datifs,
    )
    if resolution_coi.statut != "CANDIDAT_A_VALIDER" or resolution_coi.proposition is None:
        return _retour(
            resolution_coi.statut, texte,
            resolution_coi.raisons + ("resolution_COI_P45_non_validee",),
            cod=resolution_cod, coi=resolution_coi,
            pronom_cod=cod.surface, pronom_coi=coi.surface,
        )

    prop_cod = resolution_cod.proposition
    prop_coi = resolution_coi.proposition
    if (
        prop_cod.predicat != prop_coi.predicat
        or prop_cod.lemme_verbal != prop_coi.lemme_verbal
        or prop_cod.temps_grammatical != prop_coi.temps_grammatical
        or prop_cod.polarite != prop_coi.polarite
    ):
        return _retour(
            "REFUS", texte,
            ("analyses_COD_COI_non_coherentes",),
            cod=resolution_cod, coi=resolution_coi,
            pronom_cod=cod.surface, pronom_coi=coi.surface,
        )
    agent_cod, patient_original = prop_cod.arguments
    agent_coi, destinataire_original = prop_coi.arguments
    if agent_cod.identifiant != agent_coi.identifiant:
        return _retour(
            "REFUS", texte,
            ("identite_agent_differente_entre_analyses_COD_et_COI",),
            cod=resolution_cod, coi=resolution_coi,
            pronom_cod=cod.surface, pronom_coi=coi.surface,
        )

    patient_id = resolution_cod.antecedent.identifiant_entite
    destinataire_id = resolution_coi.antecedent.identifiant_entite
    agent_id = agent_cod.identifiant
    if len({agent_id, patient_id, destinataire_id}) != 3:
        return _retour(
            "REFUS", texte,
            ("identites_agent_patient_destinataire_doit_etre_distinctes",),
            cod=resolution_cod, coi=resolution_coi,
            pronom_cod=cod.surface, pronom_coi=coi.surface,
        )

    agent = replace(
        agent_cod,
        debut=offset_global + agent_cod.debut,
        fin=offset_global + agent_cod.fin,
    )
    patient = replace(
        patient_original,
        surface=cod.surface,
        debut=offset_global + cod.debut,
        fin=offset_global + cod.fin,
    )
    destinataire = replace(
        destinataire_original,
        surface=coi.surface,
        debut=offset_global + coi.debut,
        fin=offset_global + coi.fin,
    )
    proposition = replace(
        prop_cod,
        arguments=(agent, patient, destinataire),
        polarite="positive",
        texte_source=texte,
        debut_source=offset_global,
        fin_source=offset_global + len(phrase.rstrip(" .!?;:")),
        fragment_source=texte,
        justification=prop_cod.justification + (
            "construction_double_clitique_COD_COI_reconnue",
            "patient_resolu_par_P35_dans_contexte_dedie",
            "destinataire_resolu_par_P45_dans_contexte_dedie",
            "agent_identique_dans_les_deux_analyses",
            "trois_roles_agent_patient_destinataire_distincts",
            "lemme_predicat_temps_coherents_entre_les_deux_lexiques",
            "aucun_choix_par_recence_ou_genre_du_pronom_lui",
            "phrase_originale_et_offsets_recalculés_conserves",
            "validation_humaine_requise",
        ),
    )
    return ResultatDoublePronomP48(
        "CANDIDAT_A_VALIDER",
        proposition,
        resolution_cod,
        resolution_coi,
        resolution_cod.antecedent,
        resolution_coi.antecedent,
        cod.surface,
        coi.surface,
        texte,
        (
            "double_pronom_COD_COI_resolu_par_deux_antecedents_sourcés",
            "roles_agent_patient_destinataire_conserves",
            "aucune_persistance_E1_ni_label_humain_cree",
        ),
    )


def convertir_double_clitique_p48_en_observation_p17(
    resultat_p48: ResultatDoublePronomP48,
    requete: RequeteObservationP36,
) -> ResultatObservationP48:
    """Convertit une proposition ternaire en ObservationRelation P17."""
    if not isinstance(resultat_p48, ResultatDoublePronomP48):
        raise ErreurDoublePronomP48("resultat_P48_requis")
    if not isinstance(requete, RequeteObservationP36):
        raise ErreurDoublePronomP48("requete_provenance_P36_requise")
    if (
        resultat_p48.statut != "CANDIDAT_A_VALIDER"
        or resultat_p48.proposition is None
    ):
        return ResultatObservationP48(
            resultat_p48.statut, None, resultat_p48, None,
            resultat_p48.raisons + ("aucune_observation_P17_creee",),
        )

    proposition = resultat_p48.proposition
    patient = resultat_p48.antecedent_patient
    destinataire = resultat_p48.antecedent_destinataire
    if patient is None or destinataire is None:
        raise ErreurDoublePronomP48("deux_antecedents_resolus_requis")
    if proposition.texte_source != resultat_p48.texte_original:
        raise ErreurDoublePronomP48("phrase_originale_non_conservee")
    if proposition.fragment_source != resultat_p48.texte_original:
        raise ErreurDoublePronomP48("fragment_original_non_conserve")
    roles = tuple(a.role for a in proposition.arguments)
    if roles != ("agent", "patient", "destinataire"):
        raise ErreurDoublePronomP48("trois_roles_canoniques_requis")
    if proposition.arguments[1].identifiant != patient.identifiant_entite:
        raise ErreurDoublePronomP48("identite_patient_differente_de_P35")
    if proposition.arguments[2].identifiant != destinataire.identifiant_entite:
        raise ErreurDoublePronomP48("identite_destinataire_differente_de_P45")

    extrait = resultat_p48.texte_original
    empreinte = hashlib.sha256(extrait.encode("utf-8")).hexdigest()
    types = tuple((a.role, a.type_entite) for a in proposition.arguments)
    contexte = tuple(requete.contexte) + (
        "resolution_double_pronominale:P48",
        "pronom_COD:" + str(resultat_p48.pronom_cod),
        "pronom_COI:" + str(resultat_p48.pronom_coi),
        "antecedent_patient_id:" + patient.identifiant_entite,
        "antecedent_patient_type:" + patient.type_entite,
        "antecedent_patient_surface:" + patient.surface,
        "antecedent_patient_preuve_id:" + patient.preuve_id,
        "antecedent_patient_localisateur:" + patient.localisateur,
        "antecedent_patient_offsets:" + str(patient.debut) + ":" + str(patient.fin),
        "antecedent_destinataire_id:" + destinataire.identifiant_entite,
        "antecedent_destinataire_type:" + destinataire.type_entite,
        "antecedent_destinataire_surface:" + destinataire.surface,
        "antecedent_destinataire_preuve_id:" + destinataire.preuve_id,
        "antecedent_destinataire_localisateur:" + destinataire.localisateur,
        "antecedent_destinataire_offsets:" + str(destinataire.debut) + ":" + str(destinataire.fin),
        "voix_grammaticale:" + proposition.voix,
        "temps_grammatical:" + proposition.temps_grammatical,
        "offsets_pronoms_source:"
        + str(proposition.arguments[1].debut) + ":" + str(proposition.arguments[1].fin)
        + ";" + str(proposition.arguments[2].debut) + ":" + str(proposition.arguments[2].fin),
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
    return ResultatObservationP48(
        "CANDIDAT_A_VALIDER",
        observation,
        resultat_p48,
        empreinte,
        (
            "observation_P17_ternaire_creee",
            "roles_agent_patient_destinataire_conserves_sans_reduction_binaire",
            "preuves_des_deux_antecedents_conservees_dans_contexte",
            "phrase_originale_et_SHA256_conserves",
            "aucune_ecriture_E1_ni_label_humain_cree",
            "validation_humaine_requise",
        ),
    )
