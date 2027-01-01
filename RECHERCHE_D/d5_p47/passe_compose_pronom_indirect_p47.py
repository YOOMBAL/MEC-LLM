# -*- coding: utf-8 -*-
"""D5-P47 — pronoms indirects « lui/leur » au passé composé actif.

Reconnaît « DET sujet lui/leur a/ont participe ». La résolution du destinataire
est déléguée à P45 sur une forme simple explicitement lexicalisée ; P47 vérifie
l'auxiliaire avec le nombre du sujet et conserve le rôle « destinataire ».

Aucun accord du participe avec le destinataire n'est appliqué : un COI ne
commande pas l'accord du participe dans cette construction. Le participe doit
néanmoins être explicitement déclaré dans le lexique P47.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
import re
from typing import Mapping, Sequence

from parseur_francais_prudent_d5_p22 import (
    EntreeEntiteP22,
    _construire_lexique_entites,
    _resoudre_entite,
    normaliser_forme_verbale,
    tokeniser,
)
from resolution_pronom_objet_p35 import ContexteAnaphoriqueP35, ResultatResolutionP35
from pronoms_indirects_lui_leur_p45 import (
    EntreeVerbeDativeP45,
    resoudre_pronom_indirect_lui_leur_p45,
)


class ErreurResolutionP47(ValueError):
    """Contrat lexical ou grammatical du passé composé dative invalide."""


@dataclass(frozen=True)
class EntreeParticipeDativeP47:
    forme: str
    lemme: str
    predicat: str
    forme_support_p45: str
    nombre_sujet: str

    def __post_init__(self):
        for nom, valeur in (
            ("forme", self.forme),
            ("lemme", self.lemme),
            ("predicat", self.predicat),
            ("forme_support_p45", self.forme_support_p45),
        ):
            if not isinstance(valeur, str) or not valeur.strip():
                raise ErreurResolutionP47(nom + "_obligatoire")
        if self.nombre_sujet not in ("singulier", "pluriel"):
            raise ErreurResolutionP47("nombre_sujet_participe_datif_obligatoire")


def _retour(statut, texte, raisons, *, resultat_p22=None, pronom=None,
            antecedent=None, compatibles=()):
    return ResultatResolutionP35(
        statut, None, resultat_p22, pronom, antecedent,
        tuple(compatibles), texte, raisons,
    )


def _traits_agent(
    identifiant: str,
    type_entite: str,
    lexique_entites: Mapping[str, EntreeEntiteP22 | Sequence[EntreeEntiteP22]],
):
    valeurs = []
    for candidats in lexique_entites.values():
        if isinstance(candidats, EntreeEntiteP22):
            candidats = (candidats,)
        for entree in candidats:
            if entree.identifiant == identifiant and entree.type_entite == type_entite:
                valeurs.append((entree.genre, entree.nombre))
    uniques = set(valeurs)
    if len(uniques) != 1:
        return None
    return next(iter(uniques))


def resoudre_pronom_indirect_passe_compose_p47(
    texte: str,
    contexte: ContexteAnaphoriqueP35,
    lexique_entites: Mapping[str, EntreeEntiteP22 | Sequence[EntreeEntiteP22]],
    lexique_verbes_datifs: Sequence[EntreeVerbeDativeP45],
    lexique_participes_datifs: Sequence[EntreeParticipeDativeP47],
) -> ResultatResolutionP35:
    """Résout un clitique dative au passé composé, positif ou négatif.

    Formes reconnues :
    - « Le technicien lui a parlé. »
    - « Les techniciens leur ont répondu. »
    - « Le technicien ne lui a jamais parlé. »

    Le sujet détermine « a/ont ». Le genre et le nombre du destinataire ne
    modifient pas la forme participiale ; les entrées P47 portent seulement
    forme, lemme, prédicat et forme support P45.
    """
    if not isinstance(texte, str) or not texte.strip():
        return _retour("INDETERMINE", texte or "", ("phrase_vide",))
    if not isinstance(contexte, ContexteAnaphoriqueP35):
        raise ErreurResolutionP47("contexte_anaphorique_P35_requis")

    phrases = [x.strip() for x in re.split(r"(?<=[.!?])\s+", texte.strip()) if x.strip()]
    if len(phrases) != 1:
        return _retour("AMBIGU", texte, ("plusieurs_phrases_dans_un_seul_appel",))
    phrase = phrases[0]
    offset_global = texte.find(phrase)
    jetons = tokeniser(phrase)
    if len(jetons) < 5:
        return _retour("INDETERMINE", texte, ("structure_dative_composee_insuffisante",))

    negatif = (
        len(jetons) >= 7
        and jetons[-5].normalise in {"ne", "n"}
        and jetons[-4].normalise in {"lui", "leur"}
        and jetons[-3].normalise in {"a", "ont"}
        and jetons[-2].normalise in {"pas", "point", "jamais", "plus"}
    )
    if negatif:
        ne_token, clitique, auxiliaire, marqueur, participe = jetons[-5:]
        if not phrase[ne_token.fin:clitique.debut].isspace():
            return _retour("INDETERMINE", texte, ("espace_ne_clitique_invalide",), pronom=clitique.surface)
        if not phrase[clitique.fin:auxiliaire.debut].isspace():
            return _retour("INDETERMINE", texte, ("espace_clitique_auxiliaire_invalide",), pronom=clitique.surface)
        if not phrase[auxiliaire.fin:marqueur.debut].isspace():
            return _retour("INDETERMINE", texte, ("espace_auxiliaire_negation_invalide",), pronom=clitique.surface)
        if not phrase[marqueur.fin:participe.debut].isspace():
            return _retour("INDETERMINE", texte, ("espace_negation_participe_invalide",), pronom=clitique.surface)
        if any(t.normalise in {"ne", "n", "pas", "point", "jamais", "plus"} for t in jetons[:-5]):
            return _retour("INDETERMINE", texte, ("negation_multiple_ou_mal_placee",), pronom=clitique.surface)
    else:
        clitique, auxiliaire, participe = jetons[-3:]
        ne_token = marqueur = None
        if clitique.normalise not in {"lui", "leur"}:
            return _retour("INDETERMINE", texte, ("pronom_indirect_lui_ou_leur_attendu",))
        if not phrase[clitique.fin:auxiliaire.debut].isspace():
            return _retour("INDETERMINE", texte, ("espace_clitique_auxiliaire_invalide",), pronom=clitique.surface)
        if not phrase[auxiliaire.fin:participe.debut].isspace():
            return _retour("INDETERMINE", texte, ("espace_auxiliaire_participe_invalide",), pronom=clitique.surface)
        if any(t.normalise in {"ne", "n", "pas", "point", "jamais", "plus"} for t in jetons[:-3]):
            return _retour("INDETERMINE", texte, ("negation_non_prise_en_charge_ou_mal_placee",), pronom=clitique.surface)

    if auxiliaire.normalise not in {"a", "ont"}:
        return _retour("INDETERMINE", texte, ("auxiliaire_avoir_a_ou_ont_attendu",), pronom=clitique.surface)

    # Résoudre d'abord le groupe sujet dans le lexique pour choisir la forme
    # support P45 correspondant à son nombre. Le participe lui-même reste
    # invariable vis-à-vis du destinataire COI.
    index_clitique = len(jetons) - (4 if negatif else 3)
    fin_groupe_sujet = index_clitique - 1 if negatif else index_clitique
    lexique_noms = _construire_lexique_entites(lexique_entites)
    statut_agent, agent_resolu, raisons_agent = _resoudre_entite(
        jetons, 1, fin_groupe_sujet, lexique_noms
    )
    if statut_agent != "OK":
        return _retour(
            statut_agent, texte, raisons_agent + ("sujet_non_resolu_par_lexique_P47",),
            pronom=clitique.surface,
        )
    entite_agent_syntaxique = agent_resolu[0]
    if entite_agent_syntaxique.nombre not in ("singulier", "pluriel"):
        return _retour(
            "INDETERMINE", texte, ("nombre_du_sujet_inconnu_pour_forme_support_P45",),
            pronom=clitique.surface,
        )

    participes = tuple(
        e for e in lexique_participes_datifs
        if isinstance(e, EntreeParticipeDativeP47)
        and normaliser_forme_verbale(e.forme)
        == normaliser_forme_verbale(participe.surface)
        and e.nombre_sujet == entite_agent_syntaxique.nombre
    )
    if not participes:
        return _retour("INDETERMINE", texte, ("participe_datif_absent_du_lexique_P47_pour_ce_nombre_sujet",), pronom=clitique.surface)
    if len(participes) != 1:
        return _retour("AMBIGU", texte, ("participe_datif_associe_a_plusieurs_entrees_P47",), pronom=clitique.surface)
    entree = participes[0]

    supports = tuple(
        e for e in lexique_verbes_datifs
        if isinstance(e, EntreeVerbeDativeP45)
        and e.lemme == entree.lemme
        and e.predicat == entree.predicat
        and e.temps_grammatical == "present"
        and any(
            normaliser_forme_verbale(f) == normaliser_forme_verbale(entree.forme_support_p45)
            for f in e.formes
        )
    )
    if not supports:
        return _retour("INDETERMINE", texte, ("forme_support_P45_absente_ou_incompatible",), pronom=clitique.surface)
    if len(supports) != 1:
        return _retour("AMBIGU", texte, ("forme_support_P45_non_unique",), pronom=clitique.surface)

    # Normalisation technique : retire auxiliaire/participe et marqueurs
    # négatifs, mais conserve le clitique pour déléguer l'antécédent à P45.
    if negatif:
        synthetique = (
            phrase[:ne_token.debut]
            + phrase[clitique.debut:clitique.fin]
            + " "
            + entree.forme_support_p45
            + phrase[participe.fin:]
        )
    else:
        synthetique = (
            phrase[:clitique.debut]
            + phrase[clitique.debut:clitique.fin]
            + " "
            + entree.forme_support_p45
            + phrase[participe.fin:]
        )
    resolution = resoudre_pronom_indirect_lui_leur_p45(
        synthetique, contexte, lexique_entites, lexique_verbes_datifs
    )
    if resolution.statut != "CANDIDAT_A_VALIDER" or resolution.proposition is None:
        return replace(
            resolution,
            texte_original=texte,
            pronom=clitique.surface,
            raisons=resolution.raisons + ("resolution_dative_P45_non_validee",),
        )

    proposition = resolution.proposition
    agents = tuple(a for a in proposition.arguments if a.role == "agent")
    destinataires = tuple(a for a in proposition.arguments if a.role == "destinataire")
    if len(agents) != 1 or len(destinataires) != 1:
        return _retour(
            "INDETERMINE", texte, ("roles_agent_destinataire_non_uniques_apres_P45",),
            resultat_p22=resolution.resultat_p22, pronom=clitique.surface,
            antecedent=resolution.antecedent, compatibles=resolution.mentions_compatibles,
        )

    # Le sujet est identifié par P45 ; vérifier seulement a/ont, pas le COI.
    agent_original = agents[0]
    traits = _traits_agent(agent_original.identifiant, agent_original.type_entite, lexique_entites)
    if traits is None or traits[1] not in ("singulier", "pluriel"):
        return _retour(
            "INDETERMINE", texte, ("nombre_du_sujet_inconnu_ou_incoherent_pour_auxiliaire",),
            resultat_p22=resolution.resultat_p22, pronom=clitique.surface,
            antecedent=resolution.antecedent, compatibles=resolution.mentions_compatibles,
        )
    nombre_aux = "singulier" if auxiliaire.normalise == "a" else "pluriel"
    if traits[1] != nombre_aux:
        return _retour(
            "REFUS", texte, ("accord_nombre_sujet_auxiliaire_avoir_incompatible",),
            resultat_p22=resolution.resultat_p22, pronom=clitique.surface,
            antecedent=resolution.antecedent, compatibles=resolution.mentions_compatibles,
        )

    # Recalcul de l'agent et du destinataire sur la phrase d'origine.
    debut_agent = jetons[1].debut
    fin_agent = ne_token.debut if negatif else clitique.debut
    surface_agent = phrase[debut_agent:fin_agent].rstrip()
    fin_agent = debut_agent + len(surface_agent)
    agent = replace(
        agent_original, surface=surface_agent,
        debut=offset_global + debut_agent, fin=offset_global + fin_agent,
    )
    destinataire = replace(
        destinataires[0], surface=clitique.surface,
        debut=offset_global + clitique.debut, fin=offset_global + clitique.fin,
    )
    proposition = replace(
        proposition,
        arguments=(agent, destinataire),
        polarite="negative" if negatif else "positive",
        texte_source=texte,
        debut_source=offset_global,
        fin_source=offset_global + len(phrase.rstrip(" .!?;:")),
        fragment_source=texte,
        voix="active",
        temps_grammatical="passe_compose",
        justification=proposition.justification + (
            "construction_dative_active_avoir_participe_reconnue",
            "temps_grammatical:passe_compose",
            "role_destinataire_conserve_sans_accord_du_participe_sur_COI",
            "accord_nombre_sujet_auxiliaire_avoir_verifie",
            "participe_declare_explicitement_dans_lexique_P47",
            "polarite_negative_reconnue" if negatif else "polarite_positive",
            "phrase_source_et_offsets_originaux_conserves",
            "validation_humaine_requise",
        ),
    )
    return ResultatResolutionP35(
        "CANDIDAT_A_VALIDER", proposition, resolution.resultat_p22,
        clitique.surface, resolution.antecedent,
        resolution.mentions_compatibles, texte,
        (
            "pronom_indirect_passe_compose_resolu_par_antecedent_unique",
            "role_destinataire_conserve",
            "accord_sujet_auxiliaire_verifie",
            "aucun_accord_participe_invente_pour_COI",
            "polarite_negative_conservee" if negatif else "polarite_positive_conservee",
            "aucune_persistance_E1_ni_label_humain_cree",
        ),
    )
