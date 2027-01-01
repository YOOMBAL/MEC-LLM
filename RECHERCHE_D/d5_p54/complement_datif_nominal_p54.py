# -*- coding: utf-8 -*-
"""D5-P54 — complément indirect nominal explicite introduit par « à ».

Périmètre : une proposition active à temps simple avec trois groupes :
    DET + agent + verbe lexicalisé + DET + patient + à + DET + destinataire.

Exemple : « Le technicien donne le document à la cliente. »

Les trois identités viennent du lexique exact, sans résolution anaphorique
ni sélection par récence. Le verbe doit être compatible dans le lexique COD
P22 et le lexique dative P45. Le nombre du sujet et la forme verbale sont
contrôlés. « au/aux », les pronoms, la négation, les temps composés et les
propositions multiples sont volontairement hors périmètre.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import re
from typing import Mapping, Sequence

from apprentissage_contrastif_d5_p15 import ObservationRelation
from parseur_francais_prudent_d5_p22 import (
    ArgumentP22,
    EntreeEntiteP22,
    EntreeVerbeP22,
    PropositionP22,
    _construire_lexique_entites,
    _est_determinateur,
    _resoudre_entite,
    normaliser_forme_verbale,
    tokeniser,
)
from pont_pronom_observation_p17_d5_p36 import RequeteObservationP36
from pronoms_indirects_lui_leur_p45 import EntreeVerbeDativeP45


class ErreurDativeExpliciteP54(ValueError):
    """Contrat de complément indirect nominal P54 invalide."""


@dataclass(frozen=True)
class ResultatDativeExpliciteP54:
    statut: str
    proposition: PropositionP22 | None
    texte_original: str
    raisons: tuple[str, ...]


@dataclass(frozen=True)
class ResultatObservationDativeP54:
    statut: str
    observation: ObservationRelation | None
    resultat_p54: ResultatDativeExpliciteP54
    empreinte_extrait: str | None
    raisons: tuple[str, ...]


def _phrases(texte: str) -> tuple[str, ...]:
    return tuple(
        x.strip()
        for x in re.split(r"(?<=[.!?])\s+", texte.strip())
        if x.strip()
    )


def _lectures_verbe(
    forme: str,
    lexique_verbes_cod: Sequence[EntreeVerbeP22],
    lexique_verbes_datifs: Sequence[EntreeVerbeDativeP45],
):
    cod = tuple(
        e for e in lexique_verbes_cod
        if isinstance(e, EntreeVerbeP22)
        and e.valence == "transitif_agent_patient"
        and e.temps_grammatical in ("present", "imparfait", "futur_simple")
        and any(
            normaliser_forme_verbale(f) == normaliser_forme_verbale(forme)
            for f in e.formes
        )
    )
    datif = tuple(
        e for e in lexique_verbes_datifs
        if isinstance(e, EntreeVerbeDativeP45)
        and e.temps_grammatical in ("present", "imparfait", "futur_simple")
        and any(
            normaliser_forme_verbale(f) == normaliser_forme_verbale(forme)
            for f in e.formes
        )
    )
    signatures_cod = {
        (e.lemme, e.predicat, e.temps_grammatical, e.accord_sujet_nombre)
        for e in cod
    }
    signatures_datif = {
        (e.lemme, e.predicat, e.temps_grammatical, e.accord_sujet_nombre)
        for e in datif
    }
    return cod, datif, signatures_cod, signatures_datif


def _detecter_structure(
    phrase: str,
    lexique_verbes_cod: Sequence[EntreeVerbeP22],
    lexique_verbes_datifs: Sequence[EntreeVerbeDativeP45],
):
    jetons = tokeniser(phrase)
    positions_a = tuple(
        i for i, jeton in enumerate(jetons)
        if jeton.surface.casefold() == "à"
    )
    if len(positions_a) != 1:
        return "INDETERMINE", None, ("un_unique_a_prepositionnel_requis",)
    position_a = positions_a[0]
    if position_a < 4 or position_a + 2 >= len(jetons):
        return "INDETERMINE", None, ("groupes_patient_ou_destinataire_absents",)

    marqueurs_hors_perimetre = {
        "ne", "n", "pas", "point", "jamais", "plus", "et", "ou", "qui",
    }
    auxiliaires_hors_perimetre = {"a", "ont", "est", "sont"}
    if any(
        j.normalise in marqueurs_hors_perimetre
        or j.surface.casefold() in auxiliaires_hors_perimetre
        for j in jetons
    ):
        return "INDETERMINE", None, ("negation_coordination_ou_temps_compose_hors_perimetre",)

    if not _est_determinateur(jetons[0].normalise):
        return "INDETERMINE", None, ("determinant_agent_requis",)
    if not _est_determinateur(jetons[position_a + 1].normalise):
        return "INDETERMINE", None, ("determinant_destinataire_requis",)

    positions_verbes = []
    lectures_par_position = {}
    for i in range(2, position_a):
        cod, datif, sig_cod, sig_datif = _lectures_verbe(
            jetons[i].surface, lexique_verbes_cod, lexique_verbes_datifs
        )
        if cod or datif:
            positions_verbes.append(i)
            lectures_par_position[i] = (cod, datif, sig_cod, sig_datif)
    if len(positions_verbes) != 1:
        return "INDETERMINE", None, ("une_unique_forme_verbale_lexicalisee_requise",)
    iv = positions_verbes[0]
    if iv <= 1 or iv + 1 >= position_a:
        return "INDETERMINE", None, ("position_du_verbe_ou_du_patient_invalide",)
    if not _est_determinateur(jetons[iv + 1].normalise):
        return "INDETERMINE", None, ("determinant_patient_requis",)

    cod, datif, sig_cod, sig_datif = lectures_par_position[iv]
    if not cod or not datif:
        return "INDETERMINE", None, ("verbe_absent_d_un_des_lexiques_COD_ou_COI",)
    if len(sig_cod) != 1 or len(sig_datif) != 1:
        return "AMBIGU", None, ("forme_verbale_associee_a_plusieurs_lectures",)
    signature_cod = next(iter(sig_cod))
    signature_datif = next(iter(sig_datif))
    if signature_cod[:3] != signature_datif[:3]:
        return "REFUS", None, ("lexiques_COD_et_COI_incompatibles_sur_lemme_predicat_temps",)
    if signature_cod[3] is not None and signature_cod[3] != signature_datif[3]:
        return "REFUS", None, ("accord_sujet_des_lexiques_COD_COI_incompatible",)

    return "OK", (jetons, iv, position_a, cod[0], datif[0]), ()


def est_construction_dative_explicite_p54(
    texte: str,
    lexique_verbes_cod: Sequence[EntreeVerbeP22],
    lexique_verbes_datifs: Sequence[EntreeVerbeDativeP45],
) -> bool:
    """Détecte le patron nominal P54 sans prétendre le résoudre."""
    if not isinstance(texte, str) or not texte.strip():
        return False
    try:
        phrases = _phrases(texte)
        if len(phrases) != 1:
            return False
        statut, _, _ = _detecter_structure(
            phrases[0], lexique_verbes_cod, lexique_verbes_datifs
        )
        return statut == "OK"
    except (TypeError, ValueError):
        return False


def resoudre_complement_datif_nominal_p54(
    texte: str,
    lexique_entites: Mapping[
        str, EntreeEntiteP22 | Sequence[EntreeEntiteP22]
    ],
    lexique_verbes_cod: Sequence[EntreeVerbeP22],
    lexique_verbes_datifs: Sequence[EntreeVerbeDativeP45],
) -> ResultatDativeExpliciteP54:
    """Résout une relation agent/patient/destinataire issue des trois GN."""
    if not isinstance(texte, str) or not texte.strip():
        return ResultatDativeExpliciteP54(
            "INDETERMINE", None, texte or "", ("phrase_vide",)
        )
    phrases = _phrases(texte)
    if len(phrases) != 1:
        return ResultatDativeExpliciteP54(
            "AMBIGU", None, texte, ("plusieurs_phrases_dans_un_seul_appel",)
        )
    phrase = phrases[0]
    offset_global = texte.find(phrase)
    statut, structure, raisons = _detecter_structure(
        phrase, lexique_verbes_cod, lexique_verbes_datifs
    )
    if statut != "OK":
        return ResultatDativeExpliciteP54(statut, None, texte, raisons)

    jetons, iv, position_a, verbe_cod, verbe_datif = structure
    lexique_noms = _construire_lexique_entites(lexique_entites)

    statut_agent, agent_resolu, raisons_agent = _resoudre_entite(
        jetons, 1, iv, lexique_noms
    )
    if statut_agent != "OK":
        return ResultatDativeExpliciteP54(
            statut_agent, None, texte,
            raisons_agent + ("agent_non_resolu_par_lexique_P54",),
        )
    statut_patient, patient_resolu, raisons_patient = _resoudre_entite(
        jetons, iv + 2, position_a, lexique_noms
    )
    if statut_patient != "OK":
        return ResultatDativeExpliciteP54(
            statut_patient, None, texte,
            raisons_patient + ("patient_non_resolu_par_lexique_P54",),
        )
    statut_dest, dest_resolu, raisons_dest = _resoudre_entite(
        jetons, position_a + 2, len(jetons), lexique_noms
    )
    if statut_dest != "OK":
        return ResultatDativeExpliciteP54(
            statut_dest, None, texte,
            raisons_dest + ("destinataire_non_resolu_par_lexique_P54",),
        )

    agent_entite, agent_surface_nu, _, _ = agent_resolu
    patient_entite, patient_surface_nu, _, _ = patient_resolu
    dest_entite, dest_surface_nu, _, _ = dest_resolu
    if agent_entite.nombre not in ("singulier", "pluriel"):
        return ResultatDativeExpliciteP54(
            "INDETERMINE", None, texte,
            ("nombre_du_sujet_inconnu_pour_accord_verbal_P54",),
        )
    if agent_entite.nombre != verbe_datif.accord_sujet_nombre:
        return ResultatDativeExpliciteP54(
            "REFUS", None, texte,
            ("accord_nombre_sujet_verbe_datif_incompatible",),
        )
    if (
        verbe_cod.accord_sujet_nombre is not None
        and verbe_cod.accord_sujet_nombre != agent_entite.nombre
    ):
        return ResultatDativeExpliciteP54(
            "REFUS", None, texte,
            ("accord_nombre_sujet_lexique_COD_incompatible",),
        )
    ids = (
        agent_entite.identifiant,
        patient_entite.identifiant,
        dest_entite.identifiant,
    )
    if len(set(ids)) != 3:
        return ResultatDativeExpliciteP54(
            "REFUS", None, texte,
            ("identites_agent_patient_destinataire_doit_etre_distinctes",),
        )

    spans = (
        (0, iv, "agent", agent_entite),
        (iv + 1, position_a, "patient", patient_entite),
        (position_a + 1, len(jetons), "destinataire", dest_entite),
    )
    arguments = []
    for debut_i, fin_i, role, entite in spans:
        surface = phrase[jetons[debut_i].debut:jetons[fin_i - 1].fin]
        arguments.append(ArgumentP22(
            role,
            entite.identifiant,
            entite.type_entite,
            surface,
            offset_global + jetons[debut_i].debut,
            offset_global + jetons[fin_i - 1].fin,
        ))

    proposition = PropositionP22(
        predicat=verbe_datif.predicat,
        lemme_verbal=verbe_datif.lemme,
        arguments=tuple(arguments),
        polarite="positive",
        texte_source=texte,
        debut_source=offset_global,
        fin_source=offset_global + len(phrase.rstrip(" .!?;:")),
        fragment_source=texte,
        justification=(
            "construction_dative_nominale_explicite_reconnue",
            "agent_patient_destinataire_resolus_dans_lexique_controle",
            "COD_et_COI_lexicalises_sur_meme_lemme_predicat_et_temps",
            "accord_nombre_sujet_verifie_sur_verbe_datif",
            "preposition_a_explicitement_presente",
            "aucune_anaphore_ni_selection_par_recence",
            "trois_roles_agent_patient_destinataire_distincts",
            "phrase_originale_et_offsets_exacts_conserves",
            "validation_humaine_requise",
        ),
        voix="active",
        temps_grammatical=verbe_datif.temps_grammatical,
    )
    return ResultatDativeExpliciteP54(
        "CANDIDAT_A_VALIDER",
        proposition,
        texte,
        (
            "complement_indirect_nominal_resolu_par_preposition_a",
            "agent_patient_destinataire_identifies_sans_anaphore",
            "roles_ternaires_conserves",
            "aucune_persistance_E1_ni_label_humain_cree",
        ),
    )


def convertir_dative_explicite_p54_en_observation_p17(
    resultat_p54: ResultatDativeExpliciteP54,
    requete: RequeteObservationP36,
) -> ResultatObservationDativeP54:
    """Crée P17 en conservant les trois GN, leurs offsets et l'extrait exact."""
    if not isinstance(resultat_p54, ResultatDativeExpliciteP54):
        raise ErreurDativeExpliciteP54("resultat_P54_requis")
    if not isinstance(requete, RequeteObservationP36):
        raise ErreurDativeExpliciteP54("requete_provenance_P36_requise")
    if resultat_p54.statut != "CANDIDAT_A_VALIDER" or resultat_p54.proposition is None:
        return ResultatObservationDativeP54(
            resultat_p54.statut, None, resultat_p54, None,
            resultat_p54.raisons + ("aucune_observation_P17_creee",),
        )

    proposition = resultat_p54.proposition
    roles = tuple(a.role for a in proposition.arguments)
    if roles != ("agent", "patient", "destinataire"):
        raise ErreurDativeExpliciteP54("roles_agent_patient_destinataire_requis")
    if proposition.texte_source != resultat_p54.texte_original:
        raise ErreurDativeExpliciteP54("phrase_originale_non_conservee")
    extrait = resultat_p54.texte_original
    empreinte = hashlib.sha256(extrait.encode("utf-8")).hexdigest()
    types = tuple((a.role, a.type_entite) for a in proposition.arguments)
    contexte = tuple(requete.contexte) + (
        "construction_dative_nominale:P54",
        "preposition_dative:a",
        "agent_id:" + proposition.arguments[0].identifiant,
        "agent_surface:" + proposition.arguments[0].surface,
        "agent_offsets:" + str(proposition.arguments[0].debut) + ":" + str(proposition.arguments[0].fin),
        "patient_id:" + proposition.arguments[1].identifiant,
        "patient_surface:" + proposition.arguments[1].surface,
        "patient_offsets:" + str(proposition.arguments[1].debut) + ":" + str(proposition.arguments[1].fin),
        "destinataire_id:" + proposition.arguments[2].identifiant,
        "destinataire_surface:" + proposition.arguments[2].surface,
        "destinataire_offsets:" + str(proposition.arguments[2].debut) + ":" + str(proposition.arguments[2].fin),
        "temps_grammatical:" + proposition.temps_grammatical,
        "voix_grammaticale:" + proposition.voix,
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
    return ResultatObservationDativeP54(
        "CANDIDAT_A_VALIDER",
        observation,
        resultat_p54,
        empreinte,
        (
            "observation_P17_ternaire_creee",
            "groupes_nominaux_agent_patient_destinataire_conserves",
            "phrase_originale_et_SHA256_conserves",
            "aucune_ecriture_E1_ni_label_humain_cree",
            "validation_humaine_requise",
        ),
    )
