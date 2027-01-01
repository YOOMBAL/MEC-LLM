# -*- coding: utf-8 -*-
"""D5-P45 — résolution conservatrice des pronoms indirects « lui / leur ».

Le clitique indique le nombre du destinataire, pas son genre :
- lui -> destinataire singulier ;
- leur -> destinataire pluriel.

L'identité doit venir d'une mention précédente explicite, localisée et sourcée.
Le verbe et l'accord du sujet doivent être déclarés dans un lexique d'emploi
dative. La sortie conserve le rôle « destinataire » (pas « patient »).
"""
from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Mapping, Sequence

from parseur_francais_prudent_d5_p22 import (
    ArgumentP22,
    EntreeEntiteP22,
    PropositionP22,
    ResultatParseP22,
    _construire_lexique_entites,
    _est_determinateur,
    _resoudre_entite,
    normaliser_forme_verbale,
    tokeniser,
)
from resolution_pronom_objet_p35 import (
    ContexteAnaphoriqueP35,
    MentionAntecedentP35,
    ResultatResolutionP35,
    _lexique_contient_antecedent,
    _verifier_mentions,
)


class ErreurResolutionP45(ValueError):
    """Contrat du résolveur dative P45 invalide."""


@dataclass(frozen=True)
class EntreeVerbeDativeP45:
    formes: tuple[str, ...]
    lemme: str
    predicat: str
    temps_grammatical: str
    accord_sujet_nombre: str

    def __post_init__(self):
        if not isinstance(self.formes, tuple) or not self.formes:
            raise ErreurResolutionP45("formes_verbales_datives_obligatoires")
        if any(not isinstance(x, str) or not x.strip() for x in self.formes):
            raise ErreurResolutionP45("forme_verbale_dative_vide")
        for nom, valeur in (("lemme", self.lemme), ("predicat", self.predicat)):
            if not isinstance(valeur, str) or not valeur.strip():
                raise ErreurResolutionP45(nom + "_obligatoire")
        if self.temps_grammatical not in ("present", "imparfait", "futur_simple"):
            raise ErreurResolutionP45("temps_grammatical_datif_non_prise_en_charge")
        if self.accord_sujet_nombre not in ("singulier", "pluriel"):
            raise ErreurResolutionP45("accord_sujet_nombre_datif_obligatoire")


def _retour(
    statut: str,
    texte: str,
    raisons: tuple[str, ...],
    *,
    resultat_p22: ResultatParseP22 | None = None,
    pronom: str | None = None,
    antecedent: MentionAntecedentP35 | None = None,
    compatibles: tuple[MentionAntecedentP35, ...] = (),
) -> ResultatResolutionP35:
    return ResultatResolutionP35(
        statut, None, resultat_p22, pronom, antecedent,
        compatibles, texte, raisons,
    )


def resoudre_pronom_indirect_lui_leur_p45(
    texte: str,
    contexte: ContexteAnaphoriqueP35,
    lexique_entites: Mapping[
        str, EntreeEntiteP22 | Sequence[EntreeEntiteP22]
    ],
    lexique_verbes_datifs: Sequence[EntreeVerbeDativeP45],
) -> ResultatResolutionP35:
    """Analyse « DET + sujet + lui/leur + verbe dative lexicalisé ».

    « lui » exige une identité de nombre singulier, « leur » une identité
    plurielle. Le genre n'est pas utilisé pour trancher. Une mention au nombre
    inconnu peut être compatible : sa présence provoque donc une abstention.
    Plusieurs identités compatibles donnent AMBIGU.
    """
    if not isinstance(texte, str) or not texte.strip():
        return _retour("INDETERMINE", texte or "", ("phrase_vide",))
    if not isinstance(contexte, ContexteAnaphoriqueP35):
        raise ErreurResolutionP45("contexte_anaphorique_P35_requis")
    _verifier_mentions(contexte)

    phrases = [
        x.strip()
        for x in re.split(r"(?<=[.!?])\s+", texte.strip())
        if x.strip()
    ]
    if len(phrases) != 1:
        return _retour(
            "AMBIGU", texte,
            ("plusieurs_phrases_dans_un_seul_appel",),
        )
    phrase = phrases[0]
    offset = texte.find(phrase)
    jetons = tokeniser(phrase)
    if len(jetons) < 4:
        return _retour(
            "INDETERMINE", texte,
            ("structure_insuffisante_pour_pronom_indirect",),
        )
    if not _est_determinateur(jetons[0].normalise):
        return _retour(
            "INDETERMINE", texte,
            ("determinant_sujet_non_reconnu",),
        )

    clitique, verbe_token = jetons[-2:]
    if clitique.normalise not in {"lui", "leur"}:
        return _retour(
            "INDETERMINE", texte,
            ("pronom_indirect_lui_ou_leur_attendu",),
        )
    nombre_attendu = "singulier" if clitique.normalise == "lui" else "pluriel"

    if not isinstance(lexique_verbes_datifs, Sequence):
        raise ErreurResolutionP45("lexique_verbes_datifs_doit_etre_une_sequence")
    formes = tuple(
        entree for entree in lexique_verbes_datifs
        if isinstance(entree, EntreeVerbeDativeP45)
        and any(
            normaliser_forme_verbale(forme)
            == normaliser_forme_verbale(verbe_token.surface)
            for forme in entree.formes
        )
    )
    if not formes:
        return _retour(
            "INDETERMINE", texte,
            ("forme_verbale_absente_du_lexique_datif_P45",),
            pronom=clitique.surface,
        )
    signatures = {
        (
            e.lemme, e.predicat, e.temps_grammatical,
            e.accord_sujet_nombre,
        )
        for e in formes
    }
    if len(signatures) != 1:
        return _retour(
            "AMBIGU", texte,
            ("forme_verbale_associee_a_plusieurs_lectures_datives",),
            pronom=clitique.surface,
        )
    verbe = formes[0]

    lexique_noms = _construire_lexique_entites(lexique_entites)
    statut_agent, agent_resolu, raisons_agent = _resoudre_entite(
        jetons, 1, len(jetons) - 2, lexique_noms
    )
    if statut_agent != "OK":
        return _retour(
            statut_agent, texte,
            raisons_agent + ("agent_non_resolu_par_lexique_controle",),
            pronom=clitique.surface,
        )
    entite_agent, surface_agent, debut_agent, fin_agent = agent_resolu
    if entite_agent.nombre not in ("singulier", "pluriel"):
        return _retour(
            "INDETERMINE", texte,
            ("nombre_du_sujet_inconnu_pour_accord_verbal_datif",),
            pronom=clitique.surface,
        )
    if entite_agent.nombre != verbe.accord_sujet_nombre:
        return _retour(
            "REFUS", texte,
            ("accord_nombre_sujet_forme_verbale_dative_incompatible",),
            pronom=clitique.surface,
        )

    mentions_inconnues = tuple(
        m for m in contexte.mentions if m.nombre is None
    )
    if mentions_inconnues:
        return _retour(
            "INDETERMINE", texte,
            ("nombre_inconnu_sur_un_antecedent_potentiellement_compatible",),
            pronom=clitique.surface,
        )

    par_identite = {}
    for mention in contexte.mentions:
        if mention.nombre == nombre_attendu:
            par_identite.setdefault(mention.identifiant_entite, mention)
    compatibles = tuple(par_identite.values())
    if not compatibles:
        return _retour(
            "INDETERMINE", texte,
            ("aucun_antecedent_sourcé_du_nombre_requis_pour_lui_leur",),
            pronom=clitique.surface,
        )
    if len(compatibles) > 1:
        return _retour(
            "AMBIGU", texte,
            ("plusieurs_antecedents_compatibles_pour_lui_leur",),
            pronom=clitique.surface,
            compatibles=compatibles,
        )

    antecedent = compatibles[0]
    if not _lexique_contient_antecedent(
        antecedent.surface, antecedent, lexique_entites
    ):
        return _retour(
            "INDETERMINE", texte,
            ("identite_antecedent_absente_ou_differente_du_lexique_controle",),
            pronom=clitique.surface,
            antecedent=antecedent,
        )
    if entite_agent.identifiant == antecedent.identifiant_entite:
        return _retour(
            "REFUS", texte,
            ("meme_identite_sur_roles_agent_et_destinataire",),
            pronom=clitique.surface,
            antecedent=antecedent,
            compatibles=compatibles,
        )

    arguments = (
        ArgumentP22(
            "agent", entite_agent.identifiant, entite_agent.type_entite,
            surface_agent, offset + debut_agent, offset + fin_agent,
        ),
        ArgumentP22(
            "destinataire", antecedent.identifiant_entite,
            antecedent.type_entite, clitique.surface,
            offset + clitique.debut, offset + clitique.fin,
        ),
    )
    proposition = PropositionP22(
        predicat=verbe.predicat,
        lemme_verbal=verbe.lemme,
        arguments=arguments,
        polarite="positive",
        texte_source=texte,
        debut_source=offset,
        fin_source=offset + len(phrase.rstrip(" .!?;:")),
        fragment_source=texte,
        justification=(
            "construction_dative_agent_destinataire_reconnue",
            "pron_indirect_lui_leur_resolu_par_nombre",
            "genre_non_utilise_pour_disambiguiser_lui_leur",
            "antecedent_unique_sourcé_et_localisé",
            "accord_nombre_sujet_forme_verbale_dative_verifie",
            "roles_agent_destinataire_distincts_du_patient_COD",
            "sortie_candidate_non_factuelle",
            "validation_humaine_requise",
        ),
        voix="active",
        temps_grammatical=verbe.temps_grammatical,
    )
    resultat_p22 = ResultatParseP22(
        "CANDIDAT_A_VALIDER",
        proposition,
        (
            "microgrammaire_dative_lui_leur_seulement",
            "sujet_et_verbe_fournis_par_lexiques_explicites",
            "destinataire_identifié_par_antecedent_sourcé_unique",
            "aucune_synonymie_ni_role_patient_inferes",
            "validation_humaine_requise",
        ),
    )
    return ResultatResolutionP35(
        "CANDIDAT_A_VALIDER",
        proposition,
        resultat_p22,
        clitique.surface,
        antecedent,
        compatibles,
        texte,
        (
            "pronom_indirect_lui_leur_resolu_par_identite_unique",
            "lui_singulier_leur_pluriel_genre_neutre",
            "role_destinataire_conserve_sans_relabelisation_patient",
            "aucune_persistance_E1_ni_label_humain_cree",
        ),
    )
