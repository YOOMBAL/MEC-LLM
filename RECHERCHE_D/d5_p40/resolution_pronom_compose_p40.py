# -*- coding: utf-8 -*-
"""D5-P40 — résolution prudente des clitiques objets au passé composé.

Reconnaît uniquement le schéma actif contrôlé :
DET + groupe sujet + le/la/les/l' + a/ont + participe passé lexicalisé.

Le participe passé doit être déclaré explicitement avec son lemme, son
prédicat, sa forme de support P35 et ses traits d'accord. L'accord du COD
antéposé et le nombre de l'agent/auxiliaire sont vérifiés. Aucun verbe ou
participe n'est conjugué/inventé automatiquement.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
import re
from typing import Mapping, Sequence

from parseur_francais_prudent_d5_p22 import (
    EntreeEntiteP22,
    EntreeVerbeP22,
    normaliser_forme_verbale,
    tokeniser,
)
from resolution_pronom_objet_p35 import (
    ContexteAnaphoriqueP35,
    MentionAntecedentP35,
    ResultatResolutionP35,
    resoudre_pronom_objet_p35,
)
from resolution_pronom_elide_l_p38 import resoudre_pronom_objet_p38


class ErreurResolutionP40(ValueError):
    """Contrat lexical ou structurel de P40 invalide."""


@dataclass(frozen=True)
class EntreeParticipePasseP40:
    forme: str
    lemme: str
    predicat: str
    forme_support_p35: str
    accord_genre: str
    accord_nombre: str

    def __post_init__(self):
        for nom, valeur in (
            ("forme", self.forme),
            ("lemme", self.lemme),
            ("predicat", self.predicat),
            ("forme_support_p35", self.forme_support_p35),
        ):
            if not isinstance(valeur, str) or not valeur.strip():
                raise ErreurResolutionP40(nom + "_obligatoire")
        if self.accord_genre not in ("masculin", "feminin"):
            raise ErreurResolutionP40("accord_genre_participe_obligatoire")
        if self.accord_nombre not in ("singulier", "pluriel"):
            raise ErreurResolutionP40("accord_nombre_participe_obligatoire")


def _resultat(
    statut: str,
    texte: str,
    raisons: tuple[str, ...],
    *,
    resultat_p22=None,
    pronom=None,
    antecedent=None,
    compatibles=(),
) -> ResultatResolutionP35:
    return ResultatResolutionP35(
        statut, None, resultat_p22, pronom, antecedent,
        tuple(compatibles), texte, raisons,
    )


def _entrees_entites(lexique_entites):
    for valeurs in lexique_entites.values():
        if isinstance(valeurs, EntreeEntiteP22):
            yield valeurs
        else:
            yield from tuple(valeurs)


def _trouver_agent(
    identifiant: str,
    type_entite: str,
    lexique_entites: Mapping[
        str, EntreeEntiteP22 | Sequence[EntreeEntiteP22]
    ],
):
    trouvees = tuple(
        e for e in _entrees_entites(lexique_entites)
        if e.identifiant == identifiant and e.type_entite == type_entite
    )
    traits = {(e.genre, e.nombre) for e in trouvees}
    if len(traits) != 1:
        return None
    genre, nombre = next(iter(traits))
    return genre, nombre


def resoudre_pronom_objet_passe_compose_p40(
    texte: str,
    contexte: ContexteAnaphoriqueP35,
    lexique_entites: Mapping[
        str, EntreeEntiteP22 | Sequence[EntreeEntiteP22]
    ],
    lexique_verbes: Sequence[EntreeVerbeP22],
    lexique_participes: Sequence[EntreeParticipePasseP40],
) -> ResultatResolutionP35:
    """Résout un clitique COD antéposé au passé composé actif.

    Exemples explicitement lexicalisés :
    - « Le capteur la mesure » -> « Le capteur l'a mesurée » ;
    - « Le technicien les contrôle » -> « Le technicien les a contrôlées ».

    Sont exclus : négation, passif, auxiliaire être, temps autres que le passé
    composé, verbes/participes non lexicalisés, proposition multiple et
    clitiques indirects. Toute incertitude grammaticale provoque l'abstention.
    Le résultat suit le contrat P35 afin que P36 puisse le convertir.
    """
    if not isinstance(texte, str) or not texte.strip():
        return _resultat("INDETERMINE", texte or "", ("phrase_vide",))
    if not isinstance(contexte, ContexteAnaphoriqueP35):
        raise ErreurResolutionP40("contexte_anaphorique_P35_requis")

    phrases = [
        x.strip()
        for x in re.split(r"(?<=[.!?])\s+", texte.strip())
        if x.strip()
    ]
    if len(phrases) != 1:
        return _resultat(
            "AMBIGU", texte,
            ("plusieurs_phrases_dans_un_seul_appel",),
        )
    phrase = phrases[0]
    offset_global = texte.find(phrase)
    jetons = tokeniser(phrase)
    if len(jetons) < 5:
        return _resultat(
            "INDETERMINE", texte,
            ("structure_insuffisante_pour_clitique_passe_compose",),
        )

    if any(t.normalise in {"ne", "n", "pas", "point"} for t in jetons):
        return _resultat(
            "INDETERMINE", texte,
            ("negation_non_prise_en_charge_par_P40",),
        )
    if jetons[0].normalise not in {"le", "la", "les", "un", "une", "des"}:
        return _resultat(
            "INDETERMINE", texte,
            ("determinant_sujet_non_reconnu",),
        )

    clitique = jetons[-3]
    auxiliaire = jetons[-2]
    participe = jetons[-1]
    if auxiliaire.normalise not in {"a", "ont"}:
        return _resultat(
            "INDETERMINE", texte,
            ("auxiliaire_avoir_a_ou_ont_attendu",),
        )

    pronoms = {"le", "la", "les", "l"}
    if clitique.normalise not in pronoms:
        return _resultat(
            "INDETERMINE", texte,
            ("pronom_objet_direct_le_la_les_ou_l_elide_attendu",),
        )
    if not phrase[auxiliaire.fin:participe.debut].isspace():
        return _resultat(
            "INDETERMINE", texte,
            ("auxiliaire_et_participe_doivent_etre_contigus_hors_espace",),
            pronom=clitique.surface,
        )

    segment_clitique = phrase[clitique.debut:auxiliaire.debut]
    est_elide = clitique.normalise == "l"
    if est_elide:
        if segment_clitique.casefold() not in {"l'", "l’"}:
            return _resultat(
                "INDETERMINE", texte,
                ("apostrophe_elision_absente_ou_espace_interdit",),
                pronom=clitique.surface,
            )
    elif (
        segment_clitique.strip().casefold() != clitique.surface.casefold()
        or not segment_clitique[len(clitique.surface):].isspace()
    ):
        return _resultat(
            "INDETERMINE", texte,
            ("separation_clitique_auxiliaire_invalide",),
            pronom=clitique.surface,
        )

    participes = tuple(
        e for e in lexique_participes
        if isinstance(e, EntreeParticipePasseP40)
        and normaliser_forme_verbale(e.forme)
        == normaliser_forme_verbale(participe.surface)
    )
    if not participes:
        return _resultat(
            "INDETERMINE", texte,
            ("participe_passe_absent_du_lexique_P40",),
            pronom=clitique.surface,
        )
    if len(participes) != 1:
        return _resultat(
            "AMBIGU", texte,
            ("participe_passe_associe_a_plusieurs_entrees_P40",),
            pronom=clitique.surface,
        )
    entree_participe = participes[0]

    supports = tuple(
        e for e in lexique_verbes
        if isinstance(e, EntreeVerbeP22)
        and e.valence == "transitif_agent_patient"
        and e.temps_grammatical == "present"
        and e.lemme == entree_participe.lemme
        and e.predicat == entree_participe.predicat
        and any(
            normaliser_forme_verbale(forme)
            == normaliser_forme_verbale(entree_participe.forme_support_p35)
            for forme in e.formes
        )
    )
    if not supports:
        return _resultat(
            "INDETERMINE", texte,
            ("forme_support_P35_absente_ou_incompatible_avec_le_participe",),
            pronom=clitique.surface,
        )
    if len(supports) != 1:
        return _resultat(
            "AMBIGU", texte,
            ("forme_support_P35_non_unique",),
            pronom=clitique.surface,
        )

    # Remplacement technique de « a/ont + participe » par une forme présente
    # explicitement déclarée, afin de réutiliser P35/P38 sans conjugaison.
    synthetique = (
        phrase[:clitique.debut]
        + segment_clitique
        + entree_participe.forme_support_p35
        + phrase[participe.fin:]
    )
    if est_elide:
        resolution = resoudre_pronom_objet_p38(
            synthetique, contexte, lexique_entites, lexique_verbes
        )
    else:
        resolution = resoudre_pronom_objet_p35(
            synthetique, contexte, lexique_entites, lexique_verbes
        )

    if resolution.statut != "CANDIDAT_A_VALIDER" or resolution.proposition is None:
        return replace(
            resolution,
            texte_original=texte,
            raisons=resolution.raisons + (
                "resolution_anaphorique_du_clitique_non_obtenue",
            ),
        )

    proposition = resolution.proposition
    antecedent = resolution.antecedent
    if antecedent is None:
        return _resultat(
            "INDETERMINE", texte,
            ("antecedent_absent_apres_resolution_P35_P38",),
            resultat_p22=resolution.resultat_p22,
            pronom=clitique.surface,
        )

    if antecedent.genre not in ("masculin", "feminin") or antecedent.nombre not in (
        "singulier", "pluriel"
    ):
        return _resultat(
            "INDETERMINE", texte,
            ("traits_grammaticaux_antecedent_insuffisants_pour_accord_COD",),
            resultat_p22=resolution.resultat_p22,
            pronom=clitique.surface,
            antecedent=antecedent,
            compatibles=resolution.mentions_compatibles,
        )
    if (
        antecedent.genre != entree_participe.accord_genre
        or antecedent.nombre != entree_participe.accord_nombre
    ):
        return _resultat(
            "REFUS", texte,
            ("accord_participe_passe_incompatible_avec_COD_antepose",),
            resultat_p22=resolution.resultat_p22,
            pronom=clitique.surface,
            antecedent=antecedent,
            compatibles=resolution.mentions_compatibles,
        )

    agent_arguments = tuple(a for a in proposition.arguments if a.role == "agent")
    patient_arguments = tuple(a for a in proposition.arguments if a.role == "patient")
    if len(agent_arguments) != 1 or len(patient_arguments) != 1:
        return _resultat(
            "INDETERMINE", texte,
            ("roles_agent_patient_non_uniques_apres_P35_P38",),
            resultat_p22=resolution.resultat_p22,
            pronom=clitique.surface,
            antecedent=antecedent,
            compatibles=resolution.mentions_compatibles,
        )
    agent_original = agent_arguments[0]
    patient_original = patient_arguments[0]
    traits_agent = _trouver_agent(
        agent_original.identifiant,
        agent_original.type_entite,
        lexique_entites,
    )
    if traits_agent is None or traits_agent[1] not in ("singulier", "pluriel"):
        return _resultat(
            "INDETERMINE", texte,
            ("nombre_du_sujet_inconnu_ou_incoherent_pour_auxiliaire_avoir",),
            resultat_p22=resolution.resultat_p22,
            pronom=clitique.surface,
            antecedent=antecedent,
            compatibles=resolution.mentions_compatibles,
        )

    nombre_auxiliaire = "singulier" if auxiliaire.normalise == "a" else "pluriel"
    if traits_agent[1] != nombre_auxiliaire:
        return _resultat(
            "REFUS", texte,
            ("accord_nombre_sujet_auxiliaire_avoir_incompatible",),
            resultat_p22=resolution.resultat_p22,
            pronom=clitique.surface,
            antecedent=antecedent,
            compatibles=resolution.mentions_compatibles,
        )

    debut_agent = jetons[1].debut
    fin_agent = jetons[-4].fin
    agent = replace(
        agent_original,
        surface=phrase[debut_agent:fin_agent],
        debut=offset_global + debut_agent,
        fin=offset_global + fin_agent,
    )
    fin_clitique = auxiliaire.debut if est_elide else clitique.fin
    patient = replace(
        patient_original,
        surface=phrase[clitique.debut:fin_clitique],
        debut=offset_global + clitique.debut,
        fin=offset_global + fin_clitique,
    )
    proposition = replace(
        proposition,
        arguments=(agent, patient),
        polarite="positive",
        texte_source=texte,
        debut_source=offset_global,
        fin_source=offset_global + len(phrase.rstrip(" .!?;:")),
        fragment_source=texte,
        voix="active",
        temps_grammatical="passe_compose",
        justification=proposition.justification + (
            "construction_active_clitique_auxiliaire_avoir_participe",
            "temps_grammatical:passe_compose",
            "COD_antepose_au_participe",
            "accord_genre_nombre_participe_verifie_sur_antecedent_sourcé",
            "accord_nombre_agent_auxiliaire_avoir_verifie",
            "participe_et_forme_support_declares_explicitement_dans_les_lexiques",
            "aucune_conjugaison_ni_synonymie_inventee",
            "phrase_source_et_offsets_originaux_conserves",
            "validation_humaine_requise",
        ),
    )
    return ResultatResolutionP35(
        "CANDIDAT_A_VALIDER",
        proposition,
        resolution.resultat_p22,
        clitique.surface,
        antecedent,
        resolution.mentions_compatibles,
        texte,
        (
            "clitique_objet_direct_resolu_par_antecedent_unique",
            "accord_COD_antepose_verifie",
            "accord_sujet_auxiliaire_avoir_verifie",
            "temps_compose_conserve_dans_la_proposition",
            "aucune_persistance_E1_ni_label_humain_cree",
        ),
    )


def resoudre_pronom_objet_p40(
    texte: str,
    contexte: ContexteAnaphoriqueP35,
    lexique_entites: Mapping[
        str, EntreeEntiteP22 | Sequence[EntreeEntiteP22]
    ],
    lexique_verbes: Sequence[EntreeVerbeP22],
    lexique_participes: Sequence[EntreeParticipePasseP40] = (),
    lexique_verbes_datifs_p45: Sequence = (),
    lexique_participes_datifs_p47: Sequence = (),
) -> ResultatResolutionP35:
    """Route les pronoms indirects P45-P47 et les clitiques directs P35-P43."""
    if isinstance(texte, str) and texte.strip():
        try:
            jetons = tokeniser(texte.strip())
        except ValueError:
            jetons = ()
        if (
            len(jetons) >= 7
            and jetons[-5].normalise in {"ne", "n"}
            and jetons[-4].normalise in {"le", "la", "les", "l"}
            and jetons[-3].normalise in {"a", "ont"}
            and jetons[-2].normalise in {"pas", "point", "jamais", "plus"}
        ):
            from negation_pronom_compose_p42 import (
                resoudre_pronom_objet_passe_compose_negatif_p42,
            )
            return resoudre_pronom_objet_passe_compose_negatif_p42(
                texte, contexte, lexique_entites, lexique_verbes,
                lexique_participes,
            )
        if (
            len(jetons) >= 6
            and jetons[-4].normalise in {"ne", "n"}
            and jetons[-3].normalise in {"le", "la", "les", "l"}
            and jetons[-1].normalise in {"pas", "point", "jamais", "plus"}
        ):
            from negation_pronom_temps_simple_p43 import (
                resoudre_pronom_objet_negatif_temps_simple_p43,
            )
            return resoudre_pronom_objet_negatif_temps_simple_p43(
                texte, contexte, lexique_entites, lexique_verbes,
            )
        if (
            len(jetons) >= 7
            and jetons[-5].normalise in {"ne", "n"}
            and jetons[-4].normalise in {"lui", "leur"}
            and jetons[-3].normalise in {"a", "ont"}
            and jetons[-2].normalise in {"pas", "point", "jamais", "plus"}
        ):
            from passe_compose_pronom_indirect_p47 import (
                resoudre_pronom_indirect_passe_compose_p47,
            )
            return resoudre_pronom_indirect_passe_compose_p47(
                texte, contexte, lexique_entites, lexique_verbes_datifs_p45,
                lexique_participes_datifs_p47,
            )
        if (
            len(jetons) >= 5
            and jetons[-3].normalise in {"lui", "leur"}
            and jetons[-2].normalise in {"a", "ont"}
        ):
            from passe_compose_pronom_indirect_p47 import (
                resoudre_pronom_indirect_passe_compose_p47,
            )
            return resoudre_pronom_indirect_passe_compose_p47(
                texte, contexte, lexique_entites, lexique_verbes_datifs_p45,
                lexique_participes_datifs_p47,
            )
        if (
            len(jetons) >= 6
            and jetons[-4].normalise in {"ne", "n"}
            and jetons[-3].normalise in {"lui", "leur"}
            and jetons[-1].normalise in {"pas", "point", "jamais", "plus"}
        ):
            from negation_pronom_indirect_p46 import (
                resoudre_pronom_indirect_negatif_p46,
            )
            return resoudre_pronom_indirect_negatif_p46(
                texte, contexte, lexique_entites, lexique_verbes_datifs_p45,
            )
        if len(jetons) >= 4 and jetons[-2].normalise in {"lui", "leur"}:
            from pronoms_indirects_lui_leur_p45 import (
                resoudre_pronom_indirect_lui_leur_p45,
            )
            return resoudre_pronom_indirect_lui_leur_p45(
                texte, contexte, lexique_entites, lexique_verbes_datifs_p45,
            )
        if (
            len(jetons) >= 5
            and jetons[-3].normalise in {"le", "la", "les", "l"}
            and jetons[-2].normalise in {"a", "ont"}
        ):
            return resoudre_pronom_objet_passe_compose_p40(
                texte, contexte, lexique_entites, lexique_verbes,
                lexique_participes,
            )
    return resoudre_pronom_objet_p38(
        texte, contexte, lexique_entites, lexique_verbes
    )
