# -*- coding: utf-8 -*-
"""D5-P15 — mémoire contrastive incrémentale avec corrections traçables.

Le module apprend des décisions humaines explicites sur des paires de relations.
Il ne crée jamais une vérité sémantique : toute sortie reste une proposition.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
import hashlib
import json
import re
import unicodedata
from typing import Sequence


DECISIONS = {"EQUIVALENT", "DISTINCT"}
POLARITES = {"positive", "negative"}


class ErreurMemoire(ValueError):
    """Mémoire incohérente, preuve invalide ou correction non traçable."""


@dataclass(frozen=True)
class ObservationRelation:
    identifiant: str
    domaine: str
    predicat: str
    definition_fr: str
    roles: tuple[str, ...]
    types_par_role: tuple[tuple[str, str], ...]
    polarite: str
    contexte: tuple[str, ...]
    preuve_id: str
    extrait_preuve: str
    localisateur: str
    sha256_extrait: str

    def __post_init__(self) -> None:
        champs = (
            self.identifiant, self.domaine, self.predicat, self.definition_fr,
            self.preuve_id, self.extrait_preuve, self.localisateur,
        )
        if any(not str(x).strip() for x in champs):
            raise ErreurMemoire("observation_incomplete")
        if self.polarite not in POLARITES:
            raise ErreurMemoire("polarite_invalide")
        if not self.roles or len(set(self.roles)) != len(self.roles):
            raise ErreurMemoire("roles_absents_ou_dupliques")
        types = dict(self.types_par_role)
        if len(types) != len(self.types_par_role) or set(types) != set(self.roles):
            raise ErreurMemoire("types_par_role_incomplets_ou_dupliques")
        if any(not role.strip() or not type_.strip() for role, type_ in self.types_par_role):
            raise ErreurMemoire("type_par_role_vide")
        attendu = hashlib.sha256(self.extrait_preuve.encode("utf-8")).hexdigest()
        if self.sha256_extrait != attendu:
            raise ErreurMemoire("empreinte_extrait_incorrecte")


@dataclass(frozen=True)
class JugementContrastif:
    identifiant: str
    gauche: ObservationRelation
    droite: ObservationRelation
    decision: str
    decideur: str
    justification: str
    reference_jugement: str
    remplace: str | None = None

    def __post_init__(self) -> None:
        if any(not x.strip() for x in (
            self.identifiant, self.decideur, self.justification, self.reference_jugement
        )):
            raise ErreurMemoire("jugement_sans_provenance")
        if self.gauche.identifiant == self.droite.identifiant:
            raise ErreurMemoire("une_relation_ne_peut_pas_etre_comparee_a_elle_meme")
        if self.decision not in DECISIONS:
            raise ErreurMemoire("decision_invalide")


@dataclass(frozen=True)
class ResultatApprentissage:
    statut: str
    decision_candidate: str | None = None
    score_equivalent: float = 0.0
    score_distinct: float = 0.0
    marge: float = 0.0
    voisins: tuple[str, ...] = ()
    empreinte_memoire: str = ""
    raisons: tuple[str, ...] = ()


@dataclass(frozen=True)
class MemoireContrastive:
    """Historique append-only : une correction remplace explicitement un jugement."""

    jugements: tuple[JugementContrastif, ...] = ()
    seuil: float = 0.62
    marge_minimale: float = 0.12

    def __post_init__(self) -> None:
        if not 0.0 < self.seuil <= 1.0:
            raise ErreurMemoire("seuil_hors_limites")
        if not 0.0 <= self.marge_minimale <= 1.0:
            raise ErreurMemoire("marge_hors_limites")
        ids = [j.identifiant for j in self.jugements]
        if len(ids) != len(set(ids)):
            raise ErreurMemoire("identifiant_jugement_duplique")
        positions = {ident: i for i, ident in enumerate(ids)}
        remplaces: dict[str, str] = {}
        observations: dict[str, ObservationRelation] = {}
        decisions_par_paire: dict[tuple[str, str], str] = {}

        for i, jugement in enumerate(self.jugements):
            for obs in (jugement.gauche, jugement.droite):
                precedente = observations.get(obs.identifiant)
                if precedente is not None and precedente != obs:
                    raise ErreurMemoire("identifiant_observation_reutilise_avec_contenu_different")
                observations[obs.identifiant] = obs

            if jugement.remplace:
                if jugement.remplace not in positions:
                    raise ErreurMemoire("correction_sans_jugement_original")
                if positions[jugement.remplace] >= i:
                    raise ErreurMemoire("correction_anticipee_ou_cyclique")
                ancien = self.jugements[positions[jugement.remplace]]
                if _cle_paire(ancien) != _cle_paire(jugement):
                    raise ErreurMemoire("correction_sur_une_autre_paire")
                if jugement.remplace in remplaces:
                    raise ErreurMemoire("jugement_original_deja_remplace")
                remplaces[jugement.remplace] = jugement.identifiant

        remplaces_ids = set(remplaces)
        for jugement in self.jugements:
            if jugement.identifiant in remplaces_ids:
                continue
            cle = _cle_paire(jugement)
            decision_precedente = decisions_par_paire.get(cle)
            if decision_precedente is not None and decision_precedente != jugement.decision:
                raise ErreurMemoire("contradiction_sans_correction_explicite")
            decisions_par_paire[cle] = jugement.decision

    @property
    def jugements_actifs(self) -> tuple[JugementContrastif, ...]:
        remplaces = {j.remplace for j in self.jugements if j.remplace}
        return tuple(j for j in self.jugements if j.identifiant not in remplaces)

    @property
    def empreinte(self) -> str:
        contenu = {
            "version": "D5-P15-1.0",
            "seuil": self.seuil,
            "marge_minimale": self.marge_minimale,
            "historique": [asdict(j) for j in self.jugements],
        }
        brut = json.dumps(contenu, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(brut.encode("utf-8")).hexdigest()

    def ajouter_jugement(self, jugement: JugementContrastif) -> "MemoireContrastive":
        """Retourne une nouvelle mémoire; l'instance initiale reste inchangée."""
        return MemoireContrastive(
            self.jugements + (jugement,), self.seuil, self.marge_minimale
        )


def _cle_paire(jugement: JugementContrastif) -> tuple[str, str]:
    return jugement.gauche.identifiant, jugement.droite.identifiant


def _tokens(texte: str) -> set[str]:
    normalise = unicodedata.normalize("NFKD", texte.casefold())
    sans_accents = "".join(c for c in normalise if not unicodedata.combining(c))
    return set(re.findall(r"[a-z0-9]+", sans_accents))


def _jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    union = a | b
    return len(a & b) / len(union) if union else 0.0


def _similarite_observation(a: ObservationRelation, b: ObservationRelation) -> float:
    lexical = _jaccard(_tokens(a.definition_fr), _tokens(b.definition_fr))
    contexte_a = set().union(*(_tokens(x) for x in a.contexte)) if a.contexte else set()
    contexte_b = set().union(*(_tokens(x) for x in b.contexte)) if b.contexte else set()
    contexte = _jaccard(contexte_a, contexte_b)
    roles = float(set(a.roles) == set(b.roles))
    types_a = set(a.types_par_role)
    types_b = set(b.types_par_role)
    types = _jaccard(types_a, types_b)
    polarite = float(a.polarite == b.polarite)
    # Les noms de domaines et de prédicats ne sont pas des preuves de sens.
    return 0.45 * lexical + 0.15 * contexte + 0.15 * roles + 0.15 * types + 0.10 * polarite


def _similarite_paire(
    gauche: ObservationRelation,
    droite: ObservationRelation,
    exemple: JugementContrastif,
) -> float:
    return (
        _similarite_observation(gauche, exemple.gauche)
        + _similarite_observation(droite, exemple.droite)
    ) / 2.0


def apprendre_et_proposer(
    memoire: MemoireContrastive,
    gauche: ObservationRelation,
    droite: ObservationRelation,
) -> ResultatApprentissage:
    """Compare une paire aux exemples retenus; abstention en cas de preuve faible."""
    if set(gauche.roles) != set(droite.roles):
        return ResultatApprentissage(
            "REFUS", empreinte_memoire=memoire.empreinte,
            raisons=("roles_argumentaux_incompatibles",),
        )
    if gauche.polarite != droite.polarite:
        return ResultatApprentissage(
            "REFUS", empreinte_memoire=memoire.empreinte,
            raisons=("polarites_contradictoires",),
        )
    actifs = memoire.jugements_actifs
    if not actifs:
        return ResultatApprentissage(
            "INDETERMINE", empreinte_memoire=memoire.empreinte,
            raisons=("memoire_sans_exemple_supervise",),
        )

    scores = []
    for jugement in actifs:
        score = _similarite_paire(gauche, droite, jugement)
        scores.append((score, jugement.decision, jugement.identifiant))
    max_equiv = max((s for s, d, _ in scores if d == "EQUIVALENT"), default=0.0)
    max_distinct = max((s for s, d, _ in scores if d == "DISTINCT"), default=0.0)
    classement = sorted(scores, reverse=True)
    voisins = tuple(f"{identifiant}:{decision}:{score:.3f}" for score, decision, identifiant in classement[:5])
    marge = abs(max_equiv - max_distinct)

    if max(max_equiv, max_distinct) < memoire.seuil:
        return ResultatApprentissage(
            "INDETERMINE", score_equivalent=max_equiv, score_distinct=max_distinct,
            marge=marge, voisins=voisins, empreinte_memoire=memoire.empreinte,
            raisons=("aucun_exemple_suffisamment_proche", "abstention_prudente"),
        )
    if max_equiv >= memoire.seuil and max_distinct >= memoire.seuil and marge < memoire.marge_minimale:
        return ResultatApprentissage(
            "AMBIGUE", score_equivalent=max_equiv, score_distinct=max_distinct,
            marge=marge, voisins=voisins, empreinte_memoire=memoire.empreinte,
            raisons=("exemples_positifs_et_negatifs_concurrents",),
        )
    decision = "EQUIVALENT" if max_equiv > max_distinct else "DISTINCT"
    meilleur = max(max_equiv, max_distinct)
    if marge < memoire.marge_minimale:
        return ResultatApprentissage(
            "AMBIGUE", decision, max_equiv, max_distinct, marge, voisins,
            memoire.empreinte, ("marge_insuffisante",),
        )
    return ResultatApprentissage(
        "CANDIDAT_A_VERIFIER", decision, max_equiv, max_distinct, marge,
        voisins, memoire.empreinte,
        ("generalisation_par_exemples_supervises", "sortie_non_validante",
         f"score_du_meilleur_exemple:{meilleur:.3f}"),
    )
