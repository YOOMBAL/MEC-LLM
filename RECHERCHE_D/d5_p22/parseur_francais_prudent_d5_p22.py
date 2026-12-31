# -*- coding: utf-8 -*-
"""D5-P22 — micro-parseur français prudent pour propositions actives simples.

Le parseur n'invente pas de lexique : les noms et verbes doivent être fournis
dans des lexiques explicites. Il extrait les rôles agent/patient uniquement
pour une structure transitive active reconnue. Toute sortie est candidate.
"""
from __future__ import annotations

from dataclasses import dataclass
import re
import unicodedata
from typing import Mapping, Sequence


class ErreurParseurP22(ValueError):
    """Contrat du micro-parseur violé."""


STATUTS = {"CANDIDAT_A_VALIDER", "AMBIGU", "INDETERMINE", "REFUS"}
DETERMINANTS = {"le", "la", "les", "un", "une", "des", "du", "l"}
NEGATION_AVANT = {"ne", "n"}
NEGATION_APRES = {"pas", "point"}
_TOKEN = re.compile(r"[^\W\d_]+", re.UNICODE)


@dataclass(frozen=True)
class EntreeEntiteP22:
    identifiant: str
    type_entite: str

    def __post_init__(self):
        if not self.identifiant.strip():
            raise ErreurParseurP22("identifiant_entite_absent")
        if not self.type_entite.strip():
            raise ErreurParseurP22("type_entite_absent")


@dataclass(frozen=True)
class EntreeVerbeP22:
    formes: tuple[str, ...]
    lemme: str
    predicat: str
    valence: str = "transitif_agent_patient"

    def __post_init__(self):
        if not self.formes or any(not x.strip() for x in self.formes):
            raise ErreurParseurP22("formes_verbales_absentes")
        if not self.lemme.strip() or not self.predicat.strip():
            raise ErreurParseurP22("lemme_ou_predicat_absent")
        if self.valence != "transitif_agent_patient":
            raise ErreurParseurP22("valence_non_prise_en_charge")


@dataclass(frozen=True)
class JetonP22:
    surface: str
    normalise: str
    debut: int
    fin: int


@dataclass(frozen=True)
class ArgumentP22:
    role: str
    identifiant: str
    type_entite: str
    surface: str
    debut: int
    fin: int


@dataclass(frozen=True)
class PropositionP22:
    predicat: str
    lemme_verbal: str
    arguments: tuple[ArgumentP22, ...]
    polarite: str
    texte_source: str
    debut_source: int
    fin_source: int
    fragment_source: str
    justification: tuple[str, ...]


@dataclass(frozen=True)
class ResultatParseP22:
    statut: str
    proposition: PropositionP22 | None = None
    raisons: tuple[str, ...] = ()
    lectures: tuple[str, ...] = ()


def normaliser_mot(texte: str) -> str:
    """Normalisation lexicale de surface, sans lemmatisation ni synonymie."""
    decomposed = unicodedata.normalize("NFKD", texte.casefold())
    return "".join(
        c for c in decomposed if not unicodedata.combining(c)
    ).replace("’", "'")


def tokeniser(texte: str) -> tuple[JetonP22, ...]:
    if not isinstance(texte, str) or not texte.strip():
        raise ErreurParseurP22("texte_vide")
    return tuple(
        JetonP22(
            surface=m.group(0),
            normalise=normaliser_mot(m.group(0)),
            debut=m.start(),
            fin=m.end(),
        )
        for m in _TOKEN.finditer(texte)
    )


def _construire_lexique_entites(
    lexique: Mapping[str, EntreeEntiteP22 | Sequence[EntreeEntiteP22]],
) -> dict[tuple[str, ...], tuple[EntreeEntiteP22, ...]]:
    resultat = {}
    for surface, valeurs in lexique.items():
        cle = tuple(normaliser_mot(x) for x in surface.split())
        if not cle:
            raise ErreurParseurP22("entrée_entité_lexicale_vide")
        if isinstance(valeurs, EntreeEntiteP22):
            valeurs = (valeurs,)
        else:
            valeurs = tuple(valeurs)
        if not valeurs or any(not isinstance(x, EntreeEntiteP22) for x in valeurs):
            raise ErreurParseurP22("entrée_lexique_entité_invalide")
        ids = [x.identifiant for x in valeurs]
        if len(ids) != len(set(ids)):
            raise ErreurParseurP22("identifiant_entité_dupliqué_dans_une_entrée")
        resultat[cle] = valeurs
    return resultat


def _construire_lexique_verbes(
    lexique: Sequence[EntreeVerbeP22],
) -> dict[str, tuple[EntreeVerbeP22, ...]]:
    resultat: dict[str, list[EntreeVerbeP22]] = {}
    for entree in lexique:
        if not isinstance(entree, EntreeVerbeP22):
            raise ErreurParseurP22("entrée_verbale_invalide")
        for forme in entree.formes:
            cle = normaliser_mot(forme)
            resultat.setdefault(cle, []).append(entree)
    return {k: tuple(v) for k, v in resultat.items()}


def _est_determinateur(token: str) -> bool:
    return token in DETERMINANTS


def _resoudre_entite(
    tokens: tuple[JetonP22, ...],
    debut: int,
    fin: int,
    lexique: dict[tuple[str, ...], tuple[EntreeEntiteP22, ...]],
):
    if debut >= fin:
        return "INDETERMINE", None, ("groupe_nominal_vide",)
    groupe = tokens[debut:fin]
    cle = tuple(t.normalise for t in groupe)
    candidats = lexique.get(cle, ())
    surface = " ".join(t.surface for t in groupe)
    if not candidats:
        return "INDETERMINE", None, ("entite_absente_du_lexique:" + surface,)
    if len(candidats) > 1:
        return "AMBIGU", None, (
            "plusieurs_identites_pour:" + surface,
        )
    return "OK", (candidats[0], surface, groupe[0].debut, groupe[-1].fin), ()


def analyser_phrase_francaise(
    texte: str,
    lexique_entites: Mapping[
        str, EntreeEntiteP22 | Sequence[EntreeEntiteP22]
    ],
    lexique_verbes: Sequence[EntreeVerbeP22],
) -> ResultatParseP22:
    """Analyse une phrase SVO active contrôlée, sans inférence de synonymes.

    Grammaire reconnue : DET + groupe nominal connu + [ne] VERBE [pas]
    + DET + groupe nominal connu + ponctuation terminale facultative.
    Une seule proposition transitive par appel.
    """
    if not isinstance(texte, str) or not texte.strip():
        return ResultatParseP22("INDETERMINE", raisons=("texte_vide",))

    # Rejeter plusieurs phrases plutôt que d'en choisir une arbitrairement.
    phrases = [x.strip() for x in re.split(r"(?<=[.!?])\s+", texte.strip()) if x.strip()]
    if len(phrases) != 1:
        return ResultatParseP22(
            "AMBIGU", raisons=("plusieurs_phrases_dans_un_seul_appel",)
        )
    phrase = phrases[0]
    offset = texte.find(phrase)
    fin_utile = len(phrase.rstrip(" .!?;:"))
    if fin_utile <= 0:
        return ResultatParseP22("INDETERMINE", raisons=("phrase_sans_contenu",))
    jetons = tokeniser(phrase)
    if len(jetons) < 5:
        return ResultatParseP22(
            "INDETERMINE", raisons=("structure_trop_courte_pour_SVO",)
        )

    if not _est_determinateur(jetons[0].normalise):
        return ResultatParseP22(
            "INDETERMINE", raisons=("determinant_initial_non_reconnu",)
        )

    lex_entites = _construire_lexique_entites(lexique_entites)
    lex_verbes = _construire_lexique_verbes(lexique_verbes)
    indices_verbe = [
        i for i, jeton in enumerate(jetons)
        if jeton.normalise in lex_verbes
    ]
    if not indices_verbe:
        return ResultatParseP22(
            "INDETERMINE", raisons=("verbe_absent_du_lexique",)
        )
    if len(indices_verbe) > 1:
        return ResultatParseP22(
            "AMBIGU", raisons=("plusieurs_verbes_lexicalement_reconnus",)
        )

    iv = indices_verbe[0]
    if iv < 2 or iv >= len(jetons) - 2:
        return ResultatParseP22(
            "INDETERMINE", raisons=("position_du_verbe_incompatible_SVO",)
        )
    verbes = lex_verbes[jetons[iv].normalise]
    signatures = {(v.lemme, v.predicat, v.valence) for v in verbes}
    if len(signatures) != 1:
        return ResultatParseP22(
            "AMBIGU", raisons=("forme_verbale_polysemique",),
            lectures=tuple(sorted(x[1] for x in signatures)),
        )
    verbe = verbes[0]

    avant = iv - 1 if jetons[iv - 1].normalise in NEGATION_AVANT else iv
    sujet_debut = 1
    sujet_fin = avant
    if sujet_debut >= sujet_fin:
        return ResultatParseP22(
            "INDETERMINE", raisons=("sujet_absent",)
        )

    apres = iv + 1
    negatif = False
    if jetons[iv - 1].normalise in NEGATION_AVANT:
        negatif = True
    if apres < len(jetons) and jetons[apres].normalise in NEGATION_APRES:
        negatif = True
        apres += 1

    if apres >= len(jetons) or not _est_determinateur(jetons[apres].normalise):
        return ResultatParseP22(
            "INDETERMINE", raisons=("determinant_objet_non_reconnu",)
        )
    objet_debut = apres + 1
    objet_fin = len(jetons)
    if objet_debut >= objet_fin:
        return ResultatParseP22("INDETERMINE", raisons=("objet_absent",))

    statut_s, sujet, raisons_s = _resoudre_entite(
        jetons, sujet_debut, sujet_fin, lex_entites
    )
    if statut_s != "OK":
        return ResultatParseP22(statut_s, raisons=raisons_s)
    statut_o, objet, raisons_o = _resoudre_entite(
        jetons, objet_debut, objet_fin, lex_entites
    )
    if statut_o != "OK":
        return ResultatParseP22(statut_o, raisons=raisons_o)

    entite_s, surface_s, debut_s, fin_s = sujet
    entite_o, surface_o, debut_o, fin_o = objet
    if entite_s.identifiant == entite_o.identifiant:
        return ResultatParseP22(
            "REFUS", raisons=("même_identité_sur_les_deux_rôles",)
        )

    # Les offsets sont relatifs au texte d'entrée complet.
    arguments = (
        ArgumentP22(
            "agent", entite_s.identifiant, entite_s.type_entite,
            surface_s, offset + debut_s, offset + fin_s,
        ),
        ArgumentP22(
            "patient", entite_o.identifiant, entite_o.type_entite,
            surface_o, offset + debut_o, offset + fin_o,
        ),
    )
    proposition = PropositionP22(
        predicat=verbe.predicat,
        lemme_verbal=verbe.lemme,
        arguments=arguments,
        polarite="negative" if negatif else "positive",
        texte_source=phrase,
        debut_source=offset,
        fin_source=offset + fin_utile,
        fragment_source=phrase,
        justification=(
            "groupe_sujet_identifie_par_lexique",
            "groupe_objet_identifie_par_lexique",
            "forme_verbale_reconnue_sans_synonymie",
            "roles_agent_patient_associes_par_la_grammaire_SVO",
            "polarite_explicite",
            "sortie_candidate_non_factuelle",
        ),
    )
    return ResultatParseP22(
        "CANDIDAT_A_VALIDER",
        proposition,
        (
            "microgrammaire_SVO_seulement",
            "identites_et_types_fournis_par_lexique_explicite",
            "aucune_synonymie_ou_causalite_inferree",
            "validation_humaine_requise_avant_C12_ou_E1",
        ),
    )
