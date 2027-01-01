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
    genre: str | None = None
    nombre: str | None = None

    def __post_init__(self):
        if not self.identifiant.strip():
            raise ErreurParseurP22("identifiant_entite_absent")
        if not self.type_entite.strip():
            raise ErreurParseurP22("type_entite_absent")
        if self.genre not in (None, "masculin", "feminin"):
            raise ErreurParseurP22("genre_entite_invalide")
        if self.nombre not in (None, "singulier", "pluriel"):
            raise ErreurParseurP22("nombre_entite_invalide")


@dataclass(frozen=True)
class EntreeVerbeP22:
    formes: tuple[str, ...]
    lemme: str
    predicat: str
    valence: str = "transitif_agent_patient"
    accord_genre: str | None = None
    accord_nombre: str | None = None
    temps_grammatical: str = "present"
    accord_sujet_nombre: str | None = None

    def __post_init__(self):
        if not self.formes or any(not x.strip() for x in self.formes):
            raise ErreurParseurP22("formes_verbales_absentes")
        if not self.lemme.strip() or not self.predicat.strip():
            raise ErreurParseurP22("lemme_ou_predicat_absent")
        if self.valence not in {
            "transitif_agent_patient",
            "passif_patient_par_agent",
            "actif_passe_compose_agent_patient",
        }:
            raise ErreurParseurP22("valence_non_prise_en_charge")
        if self.accord_genre not in (None, "masculin", "feminin"):
            raise ErreurParseurP22("accord_genre_verbal_invalide")
        if self.accord_nombre not in (None, "singulier", "pluriel"):
            raise ErreurParseurP22("accord_nombre_verbal_invalide")
        if self.temps_grammatical not in ("present", "imparfait", "futur_simple"):
            raise ErreurParseurP22("temps_grammatical_verbal_invalide")
        if self.accord_sujet_nombre not in (None, "singulier", "pluriel"):
            raise ErreurParseurP22("accord_sujet_nombre_invalide")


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
    voix: str = "active"
    temps_grammatical: str = "present"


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


def normaliser_forme_verbale(texte: str) -> str:
    """Normalisation des verbes sensible aux accents : mesure != mesuré."""
    return unicodedata.normalize("NFC", texte.casefold()).replace("’", "'")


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
            cle = normaliser_forme_verbale(forme)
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


def _analyser_actif_passe_compose(
    phrase: str,
    offset: int,
    jetons: tuple[JetonP22, ...],
    iv: int,
    verbe: EntreeVerbeP22,
    lex_entites,
) -> ResultatParseP22:
    """Analyse DET agent a/ont (pas) participe DET patient."""
    normalises = tuple(t.normalise for t in jetons)
    negatif = False
    if iv >= 1 and normalises[iv - 1] in {"a", "ont"}:
        position_aux = iv - 1
        fin_agent = position_aux
    elif (
        iv >= 3
        and normalises[iv - 1] in NEGATION_APRES
        and normalises[iv - 2] in {"a", "ont"}
        and normalises[iv - 3] in NEGATION_AVANT
    ):
        negatif = True
        position_aux = iv - 2
        fin_agent = iv - 3
    else:
        return ResultatParseP22(
            "INDETERMINE",
            raisons=("auxiliaire_avoir_actif_non_reconnu",),
        )

    if fin_agent <= 1:
        return ResultatParseP22(
            "INDETERMINE", raisons=("agent_actif_passe_compose_absent",)
        )
    position_det_patient = iv + 1
    if (
        position_det_patient >= len(jetons)
        or not _est_determinateur(normalises[position_det_patient])
    ):
        return ResultatParseP22(
            "INDETERMINE", raisons=("determinant_patient_non_reconnu",)
        )
    debut_patient = position_det_patient + 1
    if debut_patient >= len(jetons):
        return ResultatParseP22(
            "INDETERMINE", raisons=("patient_actif_passe_compose_absent",)
        )

    statut_agent, agent, raisons_agent = _resoudre_entite(
        jetons, 1, fin_agent, lex_entites
    )
    if statut_agent != "OK":
        return ResultatParseP22(statut_agent, raisons=raisons_agent)
    statut_patient, patient, raisons_patient = _resoudre_entite(
        jetons, debut_patient, len(jetons), lex_entites
    )
    if statut_patient != "OK":
        return ResultatParseP22(statut_patient, raisons=raisons_patient)

    entite_agent, surface_agent, debut_agent, fin_agent_reel = agent
    entite_patient, surface_patient, debut_patient_reel, fin_patient_reel = patient
    if entite_agent.identifiant == entite_patient.identifiant:
        return ResultatParseP22(
            "REFUS", raisons=("meme_identite_sur_les_deux_roles",)
        )

    nombre_auxiliaire = (
        "singulier" if normalises[position_aux] == "a" else "pluriel"
    )
    if (
        entite_agent.nombre is not None
        and entite_agent.nombre != nombre_auxiliaire
    ):
        return ResultatParseP22(
            "REFUS",
            raisons=("accord_nombre_agent_auxiliaire_avoir_incompatible",),
        )

    arguments = (
        ArgumentP22(
            "agent", entite_agent.identifiant, entite_agent.type_entite,
            surface_agent, offset + debut_agent, offset + fin_agent_reel,
        ),
        ArgumentP22(
            "patient", entite_patient.identifiant, entite_patient.type_entite,
            surface_patient, offset + debut_patient_reel, offset + fin_patient_reel,
        ),
    )
    proposition = PropositionP22(
        predicat=verbe.predicat,
        lemme_verbal=verbe.lemme,
        arguments=arguments,
        polarite="negative" if negatif else "positive",
        texte_source=phrase,
        debut_source=offset,
        fin_source=offset + len(phrase.rstrip(" .!?;:")),
        fragment_source=phrase,
        justification=(
            "construction_active_avoir_participe_reconnue",
            "agent_identifie_avant_auxiliaire",
            "patient_identifie_apres_participe",
            "roles_normalises_dans_ordre_agent_patient",
            "participe_passe_fourni_explicitement_par_lexique",
            "accord_nombre_agent_auxiliaire_verifie"
            if entite_agent.nombre is not None else
            "accord_nombre_agent_auxiliaire_non_verifie",
            "polarite_explicite",
            "sortie_candidate_non_factuelle",
        ),
        voix="active",
        temps_grammatical="passe_compose",
    )
    return ResultatParseP22(
        "CANDIDAT_A_VALIDER",
        proposition,
        (
            "microgrammaire_active_passe_compose",
            "identites_et_types_fournis_par_lexique_explicite",
            "accord_participe_avec_objet_non_applique_car_objet_postpose",
            "validation_humaine_requise",
        ),
    )


def _analyser_passif(
    phrase: str,
    offset: int,
    jetons: tuple[JetonP22, ...],
    iv: int,
    verbe: EntreeVerbeP22,
    lex_entites,
    verifier_accord: bool = False,
) -> ResultatParseP22:
    """Analyse DET patient (n')etre (pas) participe par DET agent."""
    normalises = tuple(t.normalise for t in jetons)
    negatif = False
    temps_grammatical = "present"
    # Passif simple : être au présent ou au futur + participe.
    if iv >= 1 and normalises[iv - 1] in {"est", "sont", "sera", "seront"}:
        position_aux = iv - 1
        position_par = iv + 1
        fin_patient = position_aux
        if normalises[position_aux] in {"sera", "seront"}:
            temps_grammatical = "futur_simple"
    elif (
        iv >= 3
        and normalises[iv - 1] in NEGATION_APRES
        and normalises[iv - 2] in {"est", "sont", "sera", "seront"}
        and normalises[iv - 3] in NEGATION_AVANT
    ):
        negatif = True
        position_aux = iv - 2
        position_par = iv + 1
        fin_patient = iv - 3
        if normalises[position_aux] in {"sera", "seront"}:
            temps_grammatical = "futur_simple"
    # Passif à l'imparfait : était/étaient + participe.
    elif iv >= 1 and normalises[iv - 1] in {"etait", "etaient"}:
        position_aux = iv - 1
        position_par = iv + 1
        fin_patient = position_aux
        temps_grammatical = "imparfait"
    elif (
        iv >= 3
        and normalises[iv - 1] in NEGATION_APRES
        and normalises[iv - 2] in {"etait", "etaient"}
        and normalises[iv - 3] in NEGATION_AVANT
    ):
        negatif = True
        position_aux = iv - 2
        position_par = iv + 1
        fin_patient = iv - 3
        temps_grammatical = "imparfait"
    # Passif au passé composé : avoir (a/ont) + été + participe.
    elif iv >= 2 and normalises[iv - 1] == "ete" and normalises[iv - 2] in {"a", "ont"}:
        position_aux = iv - 2
        position_par = iv + 1
        fin_patient = position_aux
        temps_grammatical = "passe_compose"
    # Passif négatif au passé composé : ne + a/ont + pas + été + participe.
    elif (
        iv >= 5
        and normalises[iv - 1] == "ete"
        and normalises[iv - 2] in NEGATION_APRES
        and normalises[iv - 3] in {"a", "ont"}
        and normalises[iv - 4] in NEGATION_AVANT
    ):
        negatif = True
        position_aux = iv - 3
        position_par = iv + 1
        fin_patient = iv - 4
        temps_grammatical = "passe_compose"
    else:
        return ResultatParseP22(
            "INDETERMINE",
            raisons=("auxiliaire_etre_passif_non_reconnu",),
        )
    if position_aux < 2:
        return ResultatParseP22("INDETERMINE", raisons=("groupe_patient_passif_absent",))
    if position_par >= len(jetons) or normalises[position_par] != "par":
        return ResultatParseP22(
            "INDETERMINE",
            raisons=("agent_passif_non_exprime_ou_preposition_par_absente",),
        )
    debut_agent = position_par + 1
    if debut_agent >= len(jetons) or not _est_determinateur(normalises[debut_agent]):
        return ResultatParseP22(
            "INDETERMINE", raisons=("determinant_agent_passif_non_reconnu",)
        )
    debut_agent += 1
    if debut_agent >= len(jetons):
        return ResultatParseP22("INDETERMINE", raisons=("agent_passif_absent",))

    statut_patient, patient, raisons_patient = _resoudre_entite(
        jetons, 1, fin_patient, lex_entites
    )
    if statut_patient != "OK":
        return ResultatParseP22(statut_patient, raisons=raisons_patient)
    statut_agent, agent, raisons_agent = _resoudre_entite(
        jetons, debut_agent, len(jetons), lex_entites
    )
    if statut_agent != "OK":
        return ResultatParseP22(statut_agent, raisons=raisons_agent)

    entite_patient, surface_patient, debut_patient, fin_patient_reel = patient
    entite_agent, surface_agent, debut_agent_reel, fin_agent_reel = agent
    if entite_patient.identifiant == entite_agent.identifiant:
        return ResultatParseP22("REFUS", raisons=("meme_identite_sur_les_deux_roles",))

    nombre_auxiliaire = (
        "singulier" if normalises[position_aux] in {"est", "a", "etait", "sera"} else "pluriel"
    )
    accord_raisons = []
    if entite_patient.nombre is not None and entite_patient.nombre != nombre_auxiliaire:
        return ResultatParseP22(
            "REFUS",
            raisons=("accord_nombre_patient_auxiliaire_incompatible",),
        )
    if (
        entite_patient.genre is not None
        and verbe.accord_genre is not None
        and entite_patient.genre != verbe.accord_genre
    ):
        return ResultatParseP22(
            "REFUS",
            raisons=("accord_genre_patient_participe_incompatible",),
        )
    if (
        entite_patient.nombre is not None
        and verbe.accord_nombre is not None
        and entite_patient.nombre != verbe.accord_nombre
    ):
        return ResultatParseP22(
            "REFUS",
            raisons=("accord_nombre_patient_participe_incompatible",),
        )

    accord_complet = (
        entite_patient.genre is not None
        and entite_patient.nombre is not None
        and verbe.accord_genre is not None
        and verbe.accord_nombre is not None
        and entite_patient.nombre == nombre_auxiliaire
        and entite_patient.genre == verbe.accord_genre
        and entite_patient.nombre == verbe.accord_nombre
    )
    if verifier_accord and not accord_complet:
        return ResultatParseP22(
            "INDETERMINE",
            raisons=("informations_accord_grammatical_incompletes",),
        )
    accord_raisons.append(
        "accord_grammatical_patient_participe_auxiliaire_verifie"
        if accord_complet else "accord_grammatical_non_verifie"
    )

    arguments = (
        ArgumentP22(
            "agent", entite_agent.identifiant, entite_agent.type_entite,
            surface_agent, offset + debut_agent_reel, offset + fin_agent_reel,
        ),
        ArgumentP22(
            "patient", entite_patient.identifiant, entite_patient.type_entite,
            surface_patient, offset + debut_patient, offset + fin_patient_reel,
        ),
    )
    proposition = PropositionP22(
        predicat=verbe.predicat,
        lemme_verbal=verbe.lemme,
        arguments=arguments,
        polarite="negative" if negatif else "positive",
        texte_source=phrase,
        debut_source=offset,
        fin_source=offset + len(phrase.rstrip(" .!?;:")),
        fragment_source=phrase,
        justification=(
            "construction_passive_etre_participe_par_reconnue",
            "temps_grammatical:" + temps_grammatical,
            "patient_identifie_avant_auxiliaire",
            "agent_identifie_apres_preposition_par",
            "roles_normalises_dans_ordre_agent_patient",
            "forme_participiale_fournie_explicitement_par_lexique",
            *accord_raisons,
            "polarite_explicite",
            "sortie_candidate_non_factuelle",
        ),
        voix="passive",
        temps_grammatical=temps_grammatical,
    )
    return ResultatParseP22(
        "CANDIDAT_A_VALIDER",
        proposition,
        (
            "microgrammaire_passive_avec_agent_exprime",
            *accord_raisons,
            "identites_et_types_fournis_par_lexique_explicite",
            "aucune_inference_de_role_ou_synonymie",
            "validation_humaine_requise",
        ),
    )


def analyser_phrase_francaise(
    texte: str,
    lexique_entites: Mapping[
        str, EntreeEntiteP22 | Sequence[EntreeEntiteP22]
    ],
    lexique_verbes: Sequence[EntreeVerbeP22],
    *,
    verifier_accord_passif: bool = False,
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
    if len(jetons) < 4:
        return ResultatParseP22(
            "INDETERMINE", raisons=("structure_trop_courte_pour_SVO_ou_passif",)
        )

    if not _est_determinateur(jetons[0].normalise):
        return ResultatParseP22(
            "INDETERMINE", raisons=("determinant_initial_non_reconnu",)
        )

    lex_entites = _construire_lexique_entites(lexique_entites)
    lex_verbes = _construire_lexique_verbes(lexique_verbes)
    indices_verbe = [
        i for i, jeton in enumerate(jetons)
        if normaliser_forme_verbale(jeton.surface) in lex_verbes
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
    if iv < 2:
        return ResultatParseP22(
            "INDETERMINE", raisons=("position_du_verbe_incompatible_avec_sujet",)
        )
    verbes = lex_verbes[normaliser_forme_verbale(jetons[iv].surface)]
    signatures = {
        (
            v.lemme, v.predicat, v.valence, v.accord_genre,
            v.accord_nombre, v.temps_grammatical, v.accord_sujet_nombre,
        )
        for v in verbes
    }
    if len(signatures) != 1:
        return ResultatParseP22(
            "AMBIGU", raisons=("forme_verbale_polysemique",),
            lectures=tuple(sorted(x[1] for x in signatures)),
        )
    verbe = verbes[0]
    if verbe.valence == "passif_patient_par_agent":
        return _analyser_passif(
            phrase, offset, jetons, iv, verbe, lex_entites,
            verifier_accord=verifier_accord_passif,
        )
    if verbe.valence == "actif_passe_compose_agent_patient":
        return _analyser_actif_passe_compose(
            phrase, offset, jetons, iv, verbe, lex_entites
        )
    if iv >= len(jetons) - 2:
        return ResultatParseP22(
            "INDETERMINE", raisons=("position_du_verbe_incompatible_SVO",)
        )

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
    if (
        verbe.accord_sujet_nombre is not None
        and entite_s.nombre is not None
        and verbe.accord_sujet_nombre != entite_s.nombre
    ):
        return ResultatParseP22(
            "REFUS",
            raisons=("accord_nombre_sujet_forme_verbale_incompatible",),
        )
    accord_sujet_raison = (
        "accord_nombre_sujet_forme_verbale_verifie"
        if verbe.accord_sujet_nombre is not None
        and entite_s.nombre == verbe.accord_sujet_nombre
        else "accord_nombre_sujet_forme_verbale_non_verifie"
    )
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
        temps_grammatical=verbe.temps_grammatical,
        justification=(
            "temps_grammatical:" + verbe.temps_grammatical,
            "groupe_sujet_identifie_par_lexique",
            "groupe_objet_identifie_par_lexique",
            "forme_verbale_reconnue_sans_synonymie",
            "roles_agent_patient_associes_par_la_grammaire_SVO",
            "polarite_explicite",
            accord_sujet_raison,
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
