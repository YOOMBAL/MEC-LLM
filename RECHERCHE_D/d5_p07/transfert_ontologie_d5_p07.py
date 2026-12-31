# -*- coding: utf-8 -*-
"""D5-P07 — transfert interdomaines avec compatibilite de sous-types.

L'ontologie est declaree explicitement. Les types concrets sont controles,
puis adaptes vers les types de role de la regle pour reutiliser P03.
Aucune correspondance n'est inferee et aucun candidat n'est valide.
"""
from __future__ import annotations

from dataclasses import replace
from pathlib import Path
import sys
from typing import Sequence

_ROOT = Path(__file__).resolve().parents[1]
for _dossier in ("d5_p02", "d5_p03", "d5_p06"):
    sys.path.insert(0, str(_ROOT / _dossier))

from abstraction_d5_p02 import Fait, Regle, Resultat, _types_variables, empreinte
from transfert_interdomaines_d5_p03 import (
    CasCible, CorrespondanceRole, proposer_transfert_interdomaines,
)
from ontologie_types_d5_p06 import ErreurOntologie, OntologieTypes


def proposer_transfert_avec_ontologie(
    regle: Regle,
    domaine_source: str,
    faits_source: Sequence[Fait],
    cas_cible: CasCible,
    correspondances: Sequence[CorrespondanceRole],
    ontologie: OntologieTypes,
) -> Resultat:
    """Valide la compatibilite taxonomique, puis délègue le transfert à P03.

    Les correspondances doivent être uniques, bijectives sur les entités
    requises, et leurs types déclarés doivent correspondre aux types concrets
    observés. Les types sont ensuite normalisés vers les rôles de la règle.
    """
    empreinte_regle = empreinte(regle)
    types_roles = _types_variables(regle)

    if not domaine_source or domaine_source == cas_cible.domaine:
        return Resultat("REFUS", regle=regle.identifiant,
                        raisons=["domaines_source_cible_invalides_ou_identiques"],
                        empreinte_regle=empreinte_regle)
    if any(f.domaine != domaine_source for f in faits_source):
        return Resultat("REFUS", regle=regle.identifiant,
                        raisons=["fait_hors_domaine_source"],
                        empreinte_regle=empreinte_regle)

    # Unification prudente des prémisses avec sous-types, sans réutiliser un fait.
    solutions = []
    type_indetermine = False
    def chercher(position, liaison, indices):
        if position == len(regle.premisses):
            solutions.append((dict(liaison), tuple(indices)))
            return
        atome = regle.premisses[position]
        nonlocal type_indetermine
        for i, fait in enumerate(faits_source):
            if i in indices or fait.domaine != domaine_source:
                continue
            if fait.atome.predicat != atome.predicat or len(fait.atome.arguments) != len(atome.arguments):
                continue
            if not fait.source.strip() or fait.statut not in {"hypothese", "validee"}:
                continue
            essai = dict(liaison)
            valide = True
            for variable, entite in zip(atome.arguments, fait.atome.arguments):
                concret = fait.types_arguments.get(entite)
                attendu = types_roles[variable]
                compat = ontologie.verifier_instance(concret or "", attendu)
                if compat == "INDETERMINE":
                    type_indetermine = True
                    valide = False
                    break
                if compat != "COMPATIBLE" or not entite:
                    valide = False
                    break
                if variable in essai and essai[variable] != entite:
                    valide = False
                    break
                essai[variable] = entite
            if valide:
                chercher(position + 1, essai, indices + [i])
    chercher(0, {}, [])
    if type_indetermine:
        return Resultat("INDETERMINE", regle=regle.identifiant,
                        raisons=["au_moins_un_type_source_inconnu_peut_modifier_l_unification"],
                        empreinte_regle=empreinte_regle)
    if not solutions:
        statut = "REFUS"
        raison = "type_inconnu_dans_ontologie" if type_indetermine else "premisses_non_etablies_ou_types_incompatibles"
        return Resultat(statut, regle=regle.identifiant,
                        raisons=[raison],
                        empreinte_regle=empreinte_regle)
    if len(solutions) > 1:
        return Resultat("AMBIGUE", regle=regle.identifiant,
                        raisons=["plusieurs_unifications_source_possibles"],
                        empreinte_regle=empreinte_regle)
    liaison_source, indices = solutions[0]
    faits_utilises = [faits_source[i] for i in indices]

    par_source = {}
    for c in correspondances:
        if c.entite_source in par_source:
            return Resultat("REFUS", regle=regle.identifiant,
                            raisons=["correspondance_source_dupliquee:" + c.entite_source],
                            empreinte_regle=empreinte_regle)
        par_source[c.entite_source] = c
    requis = set(liaison_source.values())
    manquants = sorted(requis - set(par_source))
    if manquants:
        return Resultat("INDETERMINE", regle=regle.identifiant,
                        raisons=["correspondance_absente:" + ",".join(manquants)],
                        sources=sorted({f.source for f in faits_utilises if f.source}),
                        empreinte_regle=empreinte_regle)

    normalises = []
    types_cibles_normalises = dict(cas_cible.types_entites)
    correspondances_normalisees = []
    cibles_vues = {}
    for variable, entite_source in liaison_source.items():
        c = par_source[entite_source]
        role = types_roles[variable]
        type_reel_source = next(
            (f.types_arguments.get(entite_source) for f in faits_utilises
             if entite_source in f.atome.arguments), None
        )
        type_reel_cible = cas_cible.types_entites.get(c.entite_cible)
        if not type_reel_source or not type_reel_cible:
            return Resultat("INDETERMINE", regle=regle.identifiant,
                            raisons=["type_concret_source_ou_cible_absent:" + variable],
                            empreinte_regle=empreinte_regle)
        if c.type_source != type_reel_source or c.type_cible != type_reel_cible:
            return Resultat("REFUS", regle=regle.identifiant,
                            raisons=["type_mapping_non_conforme_aux_entites:" + variable],
                            empreinte_regle=empreinte_regle)
        # Une collision de cible est d'abord classée AMBIGUE, même si
        # les rôles concernés ont ensuite des contraintes de type incompatibles.
        if c.entite_cible in cibles_vues and cibles_vues[c.entite_cible] != entite_source:
            return Resultat("AMBIGUE", regle=regle.identifiant,
                            raisons=["collision_roles_vers_meme_cible:" + c.entite_cible],
                            empreinte_regle=empreinte_regle)
        source_ok = ontologie.verifier_instance(type_reel_source, role)
        cible_ok = ontologie.verifier_instance(type_reel_cible, role)
        if "INDETERMINE" in (source_ok, cible_ok):
            return Resultat("INDETERMINE", regle=regle.identifiant,
                            raisons=["type_inconnu_dans_ontologie:" + variable],
                            empreinte_regle=empreinte_regle)
        if source_ok != "COMPATIBLE" or cible_ok != "COMPATIBLE":
            return Resultat("REFUS", regle=regle.identifiant,
                            raisons=["type_incompatible_avec_role:" + variable],
                            empreinte_regle=empreinte_regle)
        if not c.justification.strip() or not c.source_justification.strip():
            return Resultat("INDETERMINE", regle=regle.identifiant,
                            raisons=["justification_mapping_absente:" + variable],
                            empreinte_regle=empreinte_regle)
        cibles_vues[c.entite_cible] = entite_source
        types_cibles_normalises[c.entite_cible] = role
        correspondances_normalisees.append(replace(
            c, type_source=role, type_cible=role
        ))

    # Adapter les types des seuls faits-source utiles; les autres restent intacts.
    faits_normalises = list(faits_source)
    for i in indices:
        fait = faits_source[i]
        types_adaptes = dict(fait.types_arguments)
        for variable, entite in liaison_source.items():
            if entite in fait.atome.arguments:
                types_adaptes[entite] = types_roles[variable]
        faits_normalises[i] = replace(fait, types_arguments=types_adaptes)

    cible_normalisee = replace(cas_cible, types_entites=types_cibles_normalises)
    resultat = proposer_transfert_interdomaines(
        regle, domaine_source, faits_normalises, cible_normalisee,
        correspondances_normalisees,
    )
    if resultat.statut == "CANDIDAT_A_VERIFIER":
        resultat.raisons.extend([
            "compatibilite_de_sous_types_verifiee_par_ontologie_declaree",
            "normalisation_de_types_tracee_vers_roles_de_regle",
            "ontologie_declaree_non_apprise_et_non_validation_semantique",
        ])
    return resultat
