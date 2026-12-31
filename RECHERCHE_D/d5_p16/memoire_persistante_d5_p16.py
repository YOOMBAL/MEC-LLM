# -*- coding: utf-8 -*-
"""D5-P16 — mémoire persistante vérifiable et sélection active des exemples.

P16 ajoute une journalisation JSONL append-only à chaîne de hachage et une
sélection de questions humaines informatives. Les jugements restent humains;
les propositions restent non validantes.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import json
import os
from pathlib import Path
import sys
from typing import Sequence

_ROOT = Path(__file__).resolve().parents[1]
_P15 = str(_ROOT / "d5_p15")
if _P15 not in sys.path:
    sys.path.insert(0, _P15)

from apprentissage_contrastif_d5_p15 import (
    DECISIONS,
    ErreurMemoire,
    JugementContrastif,
    MemoireContrastive,
    ObservationRelation,
    ResultatApprentissage,
    _similarite_observation,
)


VERSION_JOURNAL = "D5-P16-1.0"


class ErreurJournal(ValueError):
    """Journal absent, tronqué, altéré ou chaîné de façon incohérente."""


def _canonique(objet: object) -> bytes:
    return json.dumps(
        objet, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")


def _hash_enregistrement(seq: int, precedent: str, payload: dict) -> str:
    return hashlib.sha256(
        _canonique({"seq": seq, "prev_hash": precedent, "payload": payload})
    ).hexdigest()


def _enveloppe(seq: int, precedent: str, payload: dict) -> dict:
    return {
        "seq": seq,
        "prev_hash": precedent,
        "payload": payload,
        "record_hash": _hash_enregistrement(seq, precedent, payload),
    }


def _observation_depuis_dict(data: dict) -> ObservationRelation:
    attendus = {
        "identifiant", "domaine", "predicat", "definition_fr", "roles",
        "types_par_role", "polarite", "contexte", "preuve_id",
        "extrait_preuve", "localisateur", "sha256_extrait",
    }
    if set(data) != attendus:
        raise ErreurJournal("schema_observation_invalide")
    return ObservationRelation(
        identifiant=data["identifiant"],
        domaine=data["domaine"],
        predicat=data["predicat"],
        definition_fr=data["definition_fr"],
        roles=tuple(data["roles"]),
        types_par_role=tuple(tuple(x) for x in data["types_par_role"]),
        polarite=data["polarite"],
        contexte=tuple(data["contexte"]),
        preuve_id=data["preuve_id"],
        extrait_preuve=data["extrait_preuve"],
        localisateur=data["localisateur"],
        sha256_extrait=data["sha256_extrait"],
    )


def _jugement_depuis_dict(data: dict) -> JugementContrastif:
    attendus = {
        "identifiant", "gauche", "droite", "decision", "decideur",
        "justification", "reference_jugement", "remplace",
    }
    if set(data) != attendus:
        raise ErreurJournal("schema_jugement_invalide")
    return JugementContrastif(
        identifiant=data["identifiant"],
        gauche=_observation_depuis_dict(data["gauche"]),
        droite=_observation_depuis_dict(data["droite"]),
        decision=data["decision"],
        decideur=data["decideur"],
        justification=data["justification"],
        reference_jugement=data["reference_jugement"],
        remplace=data["remplace"],
    )


class JournalMemoireContrastive:
    """Journal JSONL append-only. Un seul processus écrivain est pris en charge.

    La chaîne SHA-256 détecte les altérations accidentelles et les ruptures de
    séquence. Elle ne constitue pas une signature et ne résiste pas à un acteur
    qui réécrit tout le journal puis recalcule les empreintes.
    """

    def __init__(self, chemin: str | Path):
        self.chemin = Path(chemin)

    def initialiser(self, memoire: MemoireContrastive | None = None) -> None:
        if self.chemin.exists():
            raise ErreurJournal("journal_deja_existant_refus_ecrasement")
        memoire = memoire or MemoireContrastive()
        payloads = [{
            "type": "configuration",
            "version": VERSION_JOURNAL,
            "seuil": memoire.seuil,
            "marge_minimale": memoire.marge_minimale,
        }]
        payloads.extend(
            {"type": "jugement", "jugement": asdict(j)}
            for j in memoire.jugements
        )
        lignes = []
        precedent = ""
        for seq, payload in enumerate(payloads):
            record = _enveloppe(seq, precedent, payload)
            lignes.append(_canonique(record) + b"\n")
            precedent = record["record_hash"]

        self.chemin.parent.mkdir(parents=True, exist_ok=True)
        try:
            with self.chemin.open("xb") as fichier:
                for ligne in lignes:
                    fichier.write(ligne)
                fichier.flush()
                os.fsync(fichier.fileno())
        except FileExistsError as exc:
            raise ErreurJournal("journal_deja_existant_refus_ecrasement") from exc

    def _charger_et_meta(self) -> tuple[MemoireContrastive, int, str]:
        if not self.chemin.exists():
            raise ErreurJournal("journal_introuvable")
        brut = self.chemin.read_bytes()
        if not brut or not brut.endswith(b"\n"):
            raise ErreurJournal("journal_vide_ou_derniere_ligne_incomplete")

        lignes = brut.splitlines()
        if not lignes:
            raise ErreurJournal("journal_vide")

        jugements = []
        seuil = None
        marge = None
        precedent = ""
        for attendu_seq, ligne in enumerate(lignes):
            if not ligne:
                raise ErreurJournal("ligne_vide_interdite")
            try:
                record = json.loads(ligne.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                raise ErreurJournal(f"json_invalide_ligne_{attendu_seq}") from exc
            if not isinstance(record, dict) or set(record) != {
                "seq", "prev_hash", "payload", "record_hash"
            }:
                raise ErreurJournal("enveloppe_invalide")
            if type(record["seq"]) is not int or record["seq"] != attendu_seq:
                raise ErreurJournal("sequence_invalide")
            if record["prev_hash"] != precedent:
                raise ErreurJournal("chaine_precedente_invalide")
            payload = record["payload"]
            if not isinstance(payload, dict):
                raise ErreurJournal("payload_invalide")
            calcule = _hash_enregistrement(
                record["seq"], record["prev_hash"], payload
            )
            if record["record_hash"] != calcule:
                raise ErreurJournal("empreinte_enregistrement_invalide")
            if attendu_seq == 0:
                if set(payload) != {
                    "type", "version", "seuil", "marge_minimale"
                } or payload.get("type") != "configuration":
                    raise ErreurJournal("configuration_initiale_invalide")
                if payload.get("version") != VERSION_JOURNAL:
                    raise ErreurJournal("version_journal_non_prise_en_charge")
                seuil = payload["seuil"]
                marge = payload["marge_minimale"]
            else:
                if set(payload) != {"type", "jugement"} or payload.get("type") != "jugement":
                    raise ErreurJournal("evenement_journal_invalide")
                try:
                    jugements.append(_jugement_depuis_dict(payload["jugement"]))
                except (KeyError, TypeError, ValueError) as exc:
                    raise ErreurJournal(
                        f"jugement_invalide_ligne_{attendu_seq}:{exc}"
                    ) from exc
            precedent = calcule

        try:
            memoire = MemoireContrastive(tuple(jugements), seuil, marge)
        except (ErreurMemoire, TypeError, ValueError) as exc:
            raise ErreurJournal(f"memoire_reconstruite_invalide:{exc}") from exc
        return memoire, len(lignes) - 1, precedent

    def charger(self) -> MemoireContrastive:
        """Relit et vérifie l'intégralité du journal avant de livrer la mémoire."""
        return self._charger_et_meta()[0]

    @property
    def empreinte_journal(self) -> str:
        return self._charger_et_meta()[2]

    def ajouter_jugement(
        self,
        jugement: JugementContrastif,
        empreinte_attendue: str | None = None,
    ) -> MemoireContrastive:
        """Ajoute une décision après vérification; aucune mise à jour en place.

        empreinte_attendue protège contre une écriture fondée sur un état périmé.
        Il n'existe pas de verrou interprocessus : utiliser un seul écrivain.
        """
        memoire, seq, precedent = self._charger_et_meta()
        if empreinte_attendue is not None and empreinte_attendue != precedent:
            raise ErreurJournal("conflit_memoire_etat_perime")
        nouvelle = memoire.ajouter_jugement(jugement)
        payload = {"type": "jugement", "jugement": asdict(jugement)}
        record = _enveloppe(seq + 1, precedent, payload)
        ligne = _canonique(record) + b"\n"
        try:
            with self.chemin.open("ab") as fichier:
                fichier.write(ligne)
                fichier.flush()
                os.fsync(fichier.fileno())
        except OSError as exc:
            raise ErreurJournal(f"ecriture_journal_echouee:{exc}") from exc
        rechargee, _, _ = self._charger_et_meta()
        if rechargee.empreinte != nouvelle.empreinte:
            raise ErreurJournal("verification_apres_ecriture_incoherente")
        return rechargee


@dataclass(frozen=True)
class PaireCandidate:
    identifiant: str
    gauche: ObservationRelation
    droite: ObservationRelation

    def __post_init__(self) -> None:
        if not self.identifiant.strip():
            raise ErreurMemoire("identifiant_candidat_absent")
        if self.gauche.identifiant == self.droite.identifiant:
            raise ErreurMemoire("paire_candidate_autoreferente")


@dataclass(frozen=True)
class QuestionApprentissage:
    identifiant: str
    gauche_id: str
    droite_id: str
    score_information: float
    score_equivalent: float
    score_distinct: float
    decision_actuelle: str | None
    statut_actuel: str
    voisins: tuple[str, ...]
    raison: str


def _similarite_paire_symetrique(
    gauche: ObservationRelation,
    droite: ObservationRelation,
    exemple: JugementContrastif,
) -> float:
    direct = (
        _similarite_observation(gauche, exemple.gauche)
        + _similarite_observation(droite, exemple.droite)
    ) / 2.0
    inverse = (
        _similarite_observation(gauche, exemple.droite)
        + _similarite_observation(droite, exemple.gauche)
    ) / 2.0
    return max(direct, inverse)


def classer_paire_symetrique(
    memoire: MemoireContrastive,
    gauche: ObservationRelation,
    droite: ObservationRelation,
) -> ResultatApprentissage:
    """Classification expérimentale : inverser l'ordre de la paire ne change rien."""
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
    scores = [
        (_similarite_paire_symetrique(gauche, droite, j), j.decision, j.identifiant)
        for j in actifs
    ]
    positif = max((s for s, d, _ in scores if d == "EQUIVALENT"), default=0.0)
    negatif = max((s for s, d, _ in scores if d == "DISTINCT"), default=0.0)
    marge = abs(positif - negatif)
    voisins = tuple(
        f"{ident}:{decision}:{score:.3f}"
        for score, decision, ident in sorted(scores, reverse=True)[:5]
    )
    if max(positif, negatif) < memoire.seuil:
        return ResultatApprentissage(
            "INDETERMINE", score_equivalent=positif, score_distinct=negatif,
            marge=marge, voisins=voisins, empreinte_memoire=memoire.empreinte,
            raisons=("aucun_exemple_suffisamment_proche", "comparaison_symetrique"),
        )
    if positif >= memoire.seuil and negatif >= memoire.seuil and marge < memoire.marge_minimale:
        return ResultatApprentissage(
            "AMBIGUE", score_equivalent=positif, score_distinct=negatif,
            marge=marge, voisins=voisins, empreinte_memoire=memoire.empreinte,
            raisons=("exemples_positifs_et_negatifs_concurrents", "comparaison_symetrique"),
        )
    decision = "EQUIVALENT" if positif > negatif else "DISTINCT"
    if marge < memoire.marge_minimale:
        return ResultatApprentissage(
            "AMBIGUE", decision, positif, negatif, marge, voisins,
            memoire.empreinte, ("marge_insuffisante", "comparaison_symetrique"),
        )
    return ResultatApprentissage(
        "CANDIDAT_A_VERIFIER", decision, positif, negatif, marge,
        voisins, memoire.empreinte,
        ("generalisation_par_exemples_supervises", "sortie_non_validante",
         "comparaison_symetrique"),
    )


def selectionner_questions_humaines(
    memoire: MemoireContrastive,
    candidats: Sequence[PaireCandidate],
    limite: int = 5,
) -> tuple[QuestionApprentissage, ...]:
    """Classe les paires inédites utiles à faire arbitrer par un humain.

    Le score privilégie les cas proches des exemples et pour lesquels des
    exemples positifs/négatifs concurrents créent une incertitude informative.
    Il ne prétend pas mesurer une valeur d'information probabiliste calibrée.
    """
    if type(limite) is not int or limite < 1:
        raise ErreurMemoire("limite_questions_invalide")
    ids = [c.identifiant for c in candidats]
    if len(ids) != len(set(ids)):
        raise ErreurMemoire("identifiant_candidat_duplique")
    paires = [
        frozenset((j.gauche.identifiant, j.droite.identifiant))
        for j in memoire.jugements
    ]
    questions = []
    for candidat in candidats:
        gauche, droite = candidat.gauche, candidat.droite
        paire = frozenset((gauche.identifiant, droite.identifiant))
        if paire in paires:
            continue
        resultat = classer_paire_symetrique(memoire, gauche, droite)
        if resultat.statut == "REFUS":
            continue
        support = max(resultat.score_equivalent, resultat.score_distinct)
        if support <= 0.0:
            continue
        balance = 1.0 - abs(
            resultat.score_equivalent - resultat.score_distinct
        ) / max(support, 1e-12)
        score_info = support * (0.5 + 0.5 * balance)
        questions.append(QuestionApprentissage(
            identifiant=candidat.identifiant,
            gauche_id=gauche.identifiant,
            droite_id=droite.identifiant,
            score_information=round(score_info, 6),
            score_equivalent=round(resultat.score_equivalent, 6),
            score_distinct=round(resultat.score_distinct, 6),
            decision_actuelle=resultat.decision_candidate,
            statut_actuel=resultat.statut,
            voisins=resultat.voisins,
            raison="priorite_aux_exemples_proches_et_aux_conflits",
        ))
    return tuple(sorted(
        questions,
        key=lambda q: (-q.score_information, q.identifiant),
    )[:limite])
