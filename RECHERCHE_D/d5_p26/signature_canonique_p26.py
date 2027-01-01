# -*- coding: utf-8 -*-
"""D5-P26 — signature canonique et invariants structurels des propositions P22.

L'empreinte ignore la voix, la surface, la ponctuation et les offsets.
Elle conserve le prédicat, la polarité et l'identité/type de chaque rôle.
Une empreinte identique signifie uniquement une même structure canonique sous
le lexique déclaré; elle ne prouve pas une équivalence vraie dans le monde.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json

from parseur_francais_prudent_d5_p22 import ResultatParseP22, PropositionP22


SCHEMA_P26 = "MEC-LLM/D5-P26/SIGNATURE_RELATION/2"
ROLES_CANONIQUES = ("agent", "patient")


class ErreurSignatureP26(ValueError):
    """Proposition incompatible avec la signature canonique P26."""


@dataclass(frozen=True)
class ArgumentCanoniqueP26:
    role: str
    identifiant: str
    type_entite: str


@dataclass(frozen=True)
class SignatureCanoniqueP26:
    schema: str
    predicat: str
    polarite: str
    temps_grammatical: str
    arguments: tuple[ArgumentCanoniqueP26, ...]
    representation: str
    empreinte_sha256: str


@dataclass(frozen=True)
class ComparaisonP26:
    statut: str
    meme_signature: bool
    gauche: SignatureCanoniqueP26
    droite: SignatureCanoniqueP26
    differences: tuple[str, ...]
    interpretation: str


def signer_proposition(proposition: PropositionP22) -> SignatureCanoniqueP26:
    """Produit une empreinte déterministe de la structure agent/patient."""
    if not isinstance(proposition, PropositionP22):
        raise ErreurSignatureP26("proposition_P22_requise")
    if not isinstance(proposition.predicat, str) or not proposition.predicat.strip():
        raise ErreurSignatureP26("predicat_absent")
    if proposition.polarite not in ("positive", "negative"):
        raise ErreurSignatureP26("polarite_invalide")
    temps = getattr(proposition, "temps_grammatical", "present")
    if not isinstance(temps, str) or not temps.strip():
        raise ErreurSignatureP26("temps_grammatical_invalide")
    if not isinstance(proposition.arguments, tuple) or len(proposition.arguments) != 2:
        raise ErreurSignatureP26("deux_arguments_exactement_requis")

    par_role = {}
    for argument in proposition.arguments:
        role = getattr(argument, "role", None)
        identifiant = getattr(argument, "identifiant", None)
        type_entite = getattr(argument, "type_entite", None)
        if role not in ROLES_CANONIQUES:
            raise ErreurSignatureP26("role_non_pris_en_charge")
        if role in par_role:
            raise ErreurSignatureP26("role_duplique")
        if not isinstance(identifiant, str) or not identifiant.strip():
            raise ErreurSignatureP26("identifiant_argument_absent")
        if not isinstance(type_entite, str) or not type_entite.strip():
            raise ErreurSignatureP26("type_argument_absent")
        par_role[role] = ArgumentCanoniqueP26(role, identifiant, type_entite)

    if set(par_role) != set(ROLES_CANONIQUES):
        raise ErreurSignatureP26("roles_agent_patient_incomplets")
    if par_role["agent"].identifiant == par_role["patient"].identifiant:
        raise ErreurSignatureP26("identite_unique_dans_deux_roles")

    arguments = tuple(par_role[role] for role in ROLES_CANONIQUES)
    objet = {
        "schema": SCHEMA_P26,
        "predicat": proposition.predicat,
        "polarite": proposition.polarite,
        "temps_grammatical": temps,
        "arguments": [
            {
                "role": arg.role,
                "identifiant": arg.identifiant,
                "type_entite": arg.type_entite,
            }
            for arg in arguments
        ],
    }
    representation = json.dumps(
        objet, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )
    empreinte = hashlib.sha256(representation.encode("utf-8")).hexdigest()
    return SignatureCanoniqueP26(
        SCHEMA_P26, proposition.predicat, proposition.polarite,
        temps, arguments, representation, empreinte,
    )


def signer_resultat_parse(resultat: ResultatParseP22) -> SignatureCanoniqueP26:
    """Refuse les sorties ambiguës/incomplètes avant le calcul de signature."""
    if not isinstance(resultat, ResultatParseP22):
        raise ErreurSignatureP26("resultat_P22_requis")
    if resultat.statut != "CANDIDAT_A_VALIDER" or resultat.proposition is None:
        raise ErreurSignatureP26(
            "seul_un_candidat_P22_explicite_peut_etre_signe"
        )
    return signer_proposition(resultat.proposition)


def comparer_signatures(
    gauche: SignatureCanoniqueP26,
    droite: SignatureCanoniqueP26,
) -> ComparaisonP26:
    """Compare les dimensions conservées; ne prononce pas une équivalence vraie."""
    if not isinstance(gauche, SignatureCanoniqueP26) or not isinstance(
        droite, SignatureCanoniqueP26
    ):
        raise ErreurSignatureP26("deux_signatures_P26_requises")

    differences = []
    if gauche.predicat != droite.predicat:
        differences.append("predicat")
    if gauche.polarite != droite.polarite:
        differences.append("polarite")
    if gauche.temps_grammatical != droite.temps_grammatical:
        differences.append("temps_grammatical")
    gauche_roles = {x.role: x for x in gauche.arguments}
    droite_roles = {x.role: x for x in droite.arguments}
    for role in ROLES_CANONIQUES:
        a, b = gauche_roles[role], droite_roles[role]
        if a.identifiant != b.identifiant:
            differences.append("identite_" + role)
        if a.type_entite != b.type_entite:
            differences.append("type_" + role)

    meme = not differences and gauche.empreinte_sha256 == droite.empreinte_sha256
    return ComparaisonP26(
        statut="MEME_SIGNATURE_STRUCTURELLE" if meme else "SIGNATURE_STRUCTURELLE_DIFFERENTE",
        meme_signature=meme,
        gauche=gauche,
        droite=droite,
        differences=tuple(differences),
        interpretation=(
            "meme_structure_canonique_sous_lexiques_declares_pas_preuve_de_verite"
            if meme else
            "au_moins_une_dimension_semantique_structurelle_conservee_differe"
        ),
    )


def comparer_resultats_parse(
    gauche: ResultatParseP22,
    droite: ResultatParseP22,
) -> ComparaisonP26:
    """Signe deux candidats P22 puis compare leurs invariants."""
    return comparer_signatures(
        signer_resultat_parse(gauche),
        signer_resultat_parse(droite),
    )
