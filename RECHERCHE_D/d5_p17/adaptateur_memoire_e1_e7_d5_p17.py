# -*- coding: utf-8 -*-
"""D5-P17 — adaptateur entre apprentissage contrastif et mémoire native E1/E7.

Aucun stockage parallèle : E1 conserve les jugements et leur historique;
E7 les retrouve par les mêmes identifiants. P15 reconstruit une vue de travail.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
import hashlib
import json
from typing import Sequence

from apprentissage_contrastif_d5_p15 import (
    JugementContrastif, MemoireContrastive, ObservationRelation,
    ResultatApprentissage,
)
from memoire_persistante_d5_p16 import (
    PaireCandidate, QuestionApprentissage, classer_paire_symetrique,\n    selectionner_questions_humaines,
)

SCHEMA = "MEC-LLM/D5-P17/JUGEMENT_CONTRASTIF/1"
STATUTS_E1 = {"hypothese", "validee", "contested", "refutee"}


class ErreurAdaptateurP17(ValueError):
    """Violation du contrat entre P15/P16 et la mémoire E1/E7."""


@dataclass(frozen=True)
class ReferenceE1:
    jugement_id: str
    entree_e1: str
    statut_e1: str


@dataclass(frozen=True)
class SnapshotP17:
    memoire: MemoireContrastive
    references: tuple[ReferenceE1, ...]
    nombre_entrees_e1: int
    empreinte_memoire: str
    empreinte_references: str

    @property
    def nombre_jugements_utilisables(self) -> int:
        return len(self.memoire.jugements)


@dataclass(frozen=True)
class EnregistrementP17:
    jugement_id: str
    entree_e1: str
    statut_e1: str
    visible_dans_e7: bool
    nombre_jugements_actifs: int
    empreinte_memoire: str


@dataclass(frozen=True)
class EvaluationP17:
    resultat: ResultatApprentissage
    references_e1: tuple[str, ...]
    empreinte_memoire: str


def _exiger_e1_e7(e1, e7):
    if e1 is None or e7 is None or getattr(e7, "memoire", None) is not e1:
        raise ErreurAdaptateurP17(
            "E1 et E7 doivent partager exactement le même objet mémoire"
        )


def _normaliser(j: JugementContrastif) -> JugementContrastif:
    if not isinstance(j, JugementContrastif):
        raise ErreurAdaptateurP17("JugementContrastif P15 requis")
    if j.gauche.identifiant == j.droite.identifiant:
        raise ErreurAdaptateurP17("paire autoréférente interdite")
    if j.gauche.identifiant <= j.droite.identifiant:
        return j
    return replace(j, gauche=j.droite, droite=j.gauche)


def _paire(j):
    n = _normaliser(j)
    return n.gauche.identifiant, n.droite.identifiant


def _observation(data):
    champs = {
        "identifiant", "domaine", "predicat", "definition_fr", "roles",
        "types_par_role", "polarite", "contexte", "preuve_id",
        "extrait_preuve", "localisateur", "sha256_extrait",
    }
    if not isinstance(data, dict) or set(data) != champs:
        raise ErreurAdaptateurP17("schéma d'observation P15 invalide")
    try:
        return ObservationRelation(
            identifiant=data["identifiant"], domaine=data["domaine"],
            predicat=data["predicat"], definition_fr=data["definition_fr"],
            roles=tuple(data["roles"]),
            types_par_role=tuple(tuple(x) for x in data["types_par_role"]),
            polarite=data["polarite"], contexte=tuple(data["contexte"]),
            preuve_id=data["preuve_id"], extrait_preuve=data["extrait_preuve"],
            localisateur=data["localisateur"], sha256_extrait=data["sha256_extrait"],
        )
    except (TypeError, ValueError) as exc:
        raise ErreurAdaptateurP17(f"observation P15 invalide : {exc}") from exc


def _jugement(data):
    champs = {
        "identifiant", "gauche", "droite", "decision", "decideur",
        "justification", "reference_jugement", "remplace",
    }
    if not isinstance(data, dict) or set(data) != champs:
        raise ErreurAdaptateurP17("schéma de jugement P15 invalide")
    try:
        return _normaliser(JugementContrastif(
            identifiant=data["identifiant"],
            gauche=_observation(data["gauche"]),
            droite=_observation(data["droite"]),
            decision=data["decision"], decideur=data["decideur"],
            justification=data["justification"],
            reference_jugement=data["reference_jugement"],
            remplace=data["remplace"],
        ))
    except (TypeError, ValueError) as exc:
        raise ErreurAdaptateurP17(f"jugement P15 invalide : {exc}") from exc


def _lire_e1_e7(e1, e7):
    _exiger_e1_e7(e1, e7)
    records = []
    for entree in e1.chercher(type_entree="decision"):
        contenu = entree.get("contenu", {})
        if not isinstance(contenu, dict) or contenu.get("schema") != SCHEMA:
            continue
        eid = entree.get("id")
        recuperes = e7.recuperer(identifiant=eid, limite=2)
        if len(recuperes) != 1 or recuperes[0].get("identifiant") != eid:
            raise ErreurAdaptateurP17(f"E7 ne retrouve pas l'entrée E1 {eid}")
        statut = entree.get("statut")
        if statut not in STATUTS_E1:
            raise ErreurAdaptateurP17(f"statut E1 inconnu pour {eid}")
        if set(contenu) != {"schema", "jugement"}:
            raise ErreurAdaptateurP17(f"contenu P17 invalide dans {eid}")
        records.append((eid, statut, _jugement(contenu["jugement"])))
    return records


def charger_depuis_e1_e7(e1, e7, seuil=0.62, marge_minimale=0.12) -> SnapshotP17:
    """Reconstruit la mémoire de travail à partir des jugements E1 retrouvés par E7."""
    records = _lire_e1_e7(e1, e7)
    par_id, eids, statuts, ordre = {}, {}, {}, []
    for eid, statut, j in records:
        if j.identifiant in par_id:
            raise ErreurAdaptateurP17(f"identifiant de jugement dupliqué : {j.identifiant}")
        par_id[j.identifiant] = j
        eids[j.identifiant] = eid
        statuts[j.identifiant] = statut
        ordre.append(j.identifiant)
    positions = {jid: i for i, jid in enumerate(ordre)}

    remplaces = {}
    for jid in ordre:
        j = par_id[jid]
        if statuts[jid] != "validee" or not j.remplace:
            continue
        cible = j.remplace
        if cible not in par_id or positions[cible] >= positions[jid]:
            raise ErreurAdaptateurP17(f"cible de correction absente ou anticipée : {cible}")
        if _paire(par_id[cible]) != _paire(j):
            raise ErreurAdaptateurP17(f"correction {jid} sur une autre paire")
        if statuts[cible] != "validee":
            raise ErreurAdaptateurP17(f"jugement remplacé non validé : {cible}")
        if cible in remplaces:
            raise ErreurAdaptateurP17(f"plusieurs corrections validées de {cible}")
        remplaces[cible] = jid

    actifs, refs, paires = [], [], {}
    for jid in ordre:
        if statuts[jid] != "validee" or jid in remplaces:
            continue
        j = par_id[jid]
        cle = _paire(j)
        if cle in paires:
            raise ErreurAdaptateurP17(
                f"deux étiquettes actives sur la même paire : {paires[cle]} et {jid}"
            )
        paires[cle] = jid
        actifs.append(replace(j, remplace=None))
        refs.append(ReferenceE1(jid, eids[jid], statuts[jid]))

    memoire = MemoireContrastive(tuple(actifs), seuil, marge_minimale)
    brut_refs = json.dumps(
        [asdict(r) for r in refs], sort_keys=True, ensure_ascii=False,
        separators=(",", ":")
    ).encode("utf-8")
    return SnapshotP17(
        memoire=memoire, references=tuple(refs), nombre_entrees_e1=len(records),
        empreinte_memoire=memoire.empreinte,
        empreinte_references=hashlib.sha256(brut_refs).hexdigest(),
    )


def enregistrer_jugement_humain(e1, e7, jugement, statut_e1="validee") -> EnregistrementP17:
    """Écrit un jugement déclaré humain dans E1; vérifie sa visibilité dans E7.

    Le statut validee signifie que l'étiquette a été explicitement fournie comme
    supervision humaine. Il ne prouve ni vérité universelle ni authenticité externe.
    """
    _exiger_e1_e7(e1, e7)
    if statut_e1 not in STATUTS_E1:
        raise ErreurAdaptateurP17(f"statut E1 invalide : {statut_e1}")
    j = _normaliser(jugement)
    records = _lire_e1_e7(e1, e7)
    connus = {ancien.identifiant: (ancien, statut) for _, statut, ancien in records}
    if j.identifiant in connus:
        raise ErreurAdaptateurP17(f"jugement déjà enregistré : {j.identifiant}")
    if j.remplace:
        cible = connus.get(j.remplace)
        if cible is None:
            raise ErreurAdaptateurP17(f"correction sans jugement original : {j.remplace}")
        ancien, ancien_statut = cible
        if ancien_statut != "validee" or _paire(ancien) != _paire(j):
            raise ErreurAdaptateurP17("correction incompatible avec l'original")
        if any(statut == "validee" and ancien_j.remplace == j.remplace
               for _, statut, ancien_j in records):
            raise ErreurAdaptateurP17(f"jugement déjà remplacé : {j.remplace}")

    if statut_e1 == "validee":
        remplaces_actifs = {
            ancien.remplace for _, statut, ancien in records
            if statut == "validee" and ancien.remplace
        }
        for _, statut, ancien in records:
            if (statut == "validee" and ancien.identifiant not in remplaces_actifs
                    and not j.remplace and _paire(ancien) == _paire(j)):
                raise ErreurAdaptateurP17(
                    "paire déjà étiquetée activement; une correction explicite est requise"
                )

    contenu = {"schema": SCHEMA, "jugement": asdict(j)}
    source = (
        f"D5-P17 jugement humain | décideur={j.decideur} | "
        f"référence={j.reference_jugement}"
    )
    # La confiance 1.0 atteste l'attribution déclarée, pas la vérité du jugement.
    eid = e1.ajouter("decision", contenu, source, confiance=1.0, statut=statut_e1)
    trouve = e7.recuperer(identifiant=eid, limite=2)
    visible = len(trouve) == 1 and trouve[0].get("identifiant") == eid
    if not visible:
        raise ErreurAdaptateurP17(f"écriture E1 {eid} non retrouvée par E7")
    snapshot = charger_depuis_e1_e7(e1, e7)
    return EnregistrementP17(
        j.identifiant, eid, statut_e1, visible,
        len(snapshot.references), snapshot.empreinte_memoire,
    )


def proposer_depuis_e1_e7(e1, e7, gauche, droite, seuil=0.62, marge_minimale=0.12):
    """Retourne une hypothèse P15 et les identifiants E1 réellement consultés."""
    snapshot = charger_depuis_e1_e7(e1, e7, seuil, marge_minimale)
    resultat = classer_paire_symetrique(snapshot.memoire, gauche, droite)
    return EvaluationP17(
        resultat, tuple(r.entree_e1 for r in snapshot.references),
        snapshot.empreinte_memoire,
    )


def selectionner_questions_depuis_e1_e7(
    e1, e7, candidats: Sequence[PaireCandidate], limite=5,
    seuil=0.62, marge_minimale=0.12,
) -> tuple[QuestionApprentissage, ...]:
    """Réutilise P16 pour prioriser les prochaines décisions humaines."""
    snapshot = charger_depuis_e1_e7(e1, e7, seuil, marge_minimale)
    return selectionner_questions_humaines(snapshot.memoire, candidats, limite=limite)
