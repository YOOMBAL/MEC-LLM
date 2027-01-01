# -*- coding: utf-8 -*-
"""D5-P80 — paquet d'annotation indépendante et mesure d'accord inter-évaluateurs.

Le paquet expose les formes candidates et des contextes TEST, sans scores,
classe prédite, décision du moteur ou catégorie grammaticale. Les annotations
restent dans un outil séparé : elles ne sont jamais retournées à l'inducteur.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import sys
from typing import Iterable

_D5_DIR = Path(__file__).resolve().parent.parent
_P63_DIR = _D5_DIR / "d5_p63"
if str(_P63_DIR) not in sys.path:
    sys.path.insert(0, str(_P63_DIR))

from induction_cadre_surface import tokeniser_phrase


class ErreurAnnotationIndependante(ValueError):
    """Paquet ou annotations humaines invalides."""


LABELS_AUTORISES = ("OUI", "NON", "INDETERMINE")
_HEX_256 = set("0123456789abcdef")


@dataclass(frozen=True)
class ResultatAccordInterEvaluateurs:
    empreinte_paquet: str
    nombre_evaluateurs: int
    nombre_items: int
    accords_par_paire: tuple[dict, ...]
    accord_brut_moyen: float
    kappa_moyen: float | None
    decisions_majoritaires: tuple[dict, ...]
    nombre_desaccords: int

    def vers_dict(self) -> dict:
        return {
            "schema": "MEC-LLM-D5-P80-1",
            "empreinte_paquet": self.empreinte_paquet,
            "nombre_evaluateurs": self.nombre_evaluateurs,
            "nombre_items": self.nombre_items,
            "accords_par_paire": list(self.accords_par_paire),
            "accord_brut_moyen": self.accord_brut_moyen,
            "kappa_moyen": self.kappa_moyen,
            "decisions_majoritaires": list(self.decisions_majoritaires),
            "nombre_desaccords": self.nombre_desaccords,
            "statut": "MESURE_D_ACCORD_INTER_EVALUATEURS_SANS_VERITE_DE_REFERENCE",
            "limite": (
                "Un accord entre évaluateurs ne prouve pas que leur jugement est vrai. "
                "Le protocole mesure la reproductibilité humaine, pas la justesse "
                "linguistique des classes ni la compréhension du moteur."
            ),
        }


def _sha256(contenu: bytes) -> str:
    return hashlib.sha256(contenu).hexdigest()


def _json_canonique(objet: object) -> bytes:
    return json.dumps(
        objet, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")


def _empreinte_valide(valeur: object) -> bool:
    return (
        isinstance(valeur, str)
        and len(valeur) == 64
        and all(caractere in _HEX_256 for caractere in valeur)
    )


def _preparer_test(phrases_test: Iterable[str]) -> list[tuple[str, ...]]:
    uniques: dict[tuple[str, ...], None] = {}
    for phrase in phrases_test:
        if not isinstance(phrase, str) or not phrase.strip():
            raise ErreurAnnotationIndependante("phrase_test_vide_ou_invalide")
        tokens = tuple(tokeniser_phrase(phrase))
        if tokens:
            uniques.setdefault(tokens, None)
    if len(uniques) < 2:
        raise ErreurAnnotationIndependante(
            "au_moins_deux_phrases_test_distinctes_requises"
        )
    return sorted(uniques)


def _paires_classes(classes_train: Iterable[dict]) -> list[tuple[str, str]]:
    paires = set()
    classes = list(classes_train)
    if not classes:
        raise ErreurAnnotationIndependante("classes_train_vides")
    for classe in classes:
        if not isinstance(classe, dict):
            raise ErreurAnnotationIndependante("classe_train_invalide")
        formes = classe.get("formes")
        if not isinstance(formes, list) or len(formes) < 2:
            raise ErreurAnnotationIndependante("formes_classe_invalides")
        if any(not isinstance(forme, str) or not forme.strip() for forme in formes):
            raise ErreurAnnotationIndependante("forme_classe_invalide")
        if len(formes) != len(set(formes)):
            raise ErreurAnnotationIndependante("forme_dupliquee_dans_classe")
        for index, forme_a in enumerate(formes):
            for forme_b in formes[index + 1:]:
                paires.add(tuple(sorted((forme_a, forme_b))))
    if not paires:
        raise ErreurAnnotationIndependante("aucune_paire_candidate")
    return sorted(paires)


def construire_paquet_annotation(
    classes_train: Iterable[dict],
    phrases_test: Iterable[str],
    *,
    empreinte_train: str,
    graine: str = "MEC-LLM-D5-P80-v1",
    contextes_minimaux_par_forme: int = 2,
    contextes_maximaux_par_forme: int = 6,
) -> dict:
    """Construit un paquet anonymisé à partir des paires TRAIN et du texte TEST.

    Les noms de classes, les scores, les seuils et les décisions du moteur
    ne sont pas inclus dans les items. Seuls des contextes gauche/droite issus
    du TEST sont montrés aux évaluateurs.
    """
    if not _empreinte_valide(empreinte_train):
        raise ErreurAnnotationIndependante("empreinte_train_invalide")
    if not isinstance(graine, str) or not graine.strip():
        raise ErreurAnnotationIndependante("graine_invalide")
    if (
        type(contextes_minimaux_par_forme) is not int
        or contextes_minimaux_par_forme < 1
    ):
        raise ErreurAnnotationIndependante("contextes_minimaux_invalides")
    if (
        type(contextes_maximaux_par_forme) is not int
        or contextes_maximaux_par_forme < contextes_minimaux_par_forme
    ):
        raise ErreurAnnotationIndependante("contextes_maximaux_invalides")

    phrases = _preparer_test(phrases_test)
    empreinte_test = _sha256(
        "\n".join(" ".join(tokens) for tokens in phrases).encode("utf-8")
    )
    paires = _paires_classes(classes_train)

    contextes: dict[str, set[str]] = {}
    for tokens in phrases:
        for position, forme in enumerate(tokens):
            gauche = tokens[position - 1] if position > 0 else "<DEBUT>"
            droite = tokens[position + 1] if position + 1 < len(tokens) else "<FIN>"
            contextes.setdefault(forme, set()).add(
                "GAUCHE:" + gauche + " | DROITE:" + droite
            )

    items = []
    non_evaluables = []
    for forme_a, forme_b in paires:
        ctx_a = sorted(contextes.get(forme_a, set()))
        ctx_b = sorted(contextes.get(forme_b, set()))
        if (
            len(ctx_a) < contextes_minimaux_par_forme
            or len(ctx_b) < contextes_minimaux_par_forme
        ):
            non_evaluables.append({
                "paire": [forme_a, forme_b],
                "raison": "CONTEXTES_TEST_INSUFFISANTS",
            })
            continue

        ordre = sorted(
            (forme_a, forme_b),
            key=lambda forme: hashlib.sha256(
                (graine + "\0forme\0" + forme_a + "\0" + forme_b + "\0" + forme)
                .encode("utf-8")
            ).hexdigest(),
        )
        forme_1, forme_2 = ordre
        identifiant = _sha256(
            (graine + "\0item\0" + "\0".join(sorted((forme_a, forme_b))))
            .encode("utf-8")
        )[:16]
        items.append({
            "item_id": identifiant,
            "forme_A": forme_1,
            "forme_B": forme_2,
            "contextes_A": sorted(contextes[forme_1])[:contextes_maximaux_par_forme],
            "contextes_B": sorted(contextes[forme_2])[:contextes_maximaux_par_forme],
            "jugement_demande": (
                "Les deux formes présentent-elles des contextes d'emploi "
                "comparables dans les exemples fournis ?"
            ),
            "labels_autorises": list(LABELS_AUTORISES),
        })

    items.sort(
        key=lambda item: hashlib.sha256(
            (graine + "\0ordre\0" + item["item_id"]).encode("utf-8")
        ).hexdigest()
    )
    corps = {
        "schema": "MEC-LLM-D5-P80-1",
        "empreinte_train_sha256": empreinte_train,
        "empreinte_test_sha256": empreinte_test,
        "graine": graine,
        "nombre_paires_candidates_train": len(paires),
        "nombre_items_evaluables": len(items),
        "non_evaluables": non_evaluables,
        "instructions": (
            "Évaluer uniquement les exemples affichés. Ne pas rechercher les "
            "réponses du moteur. Choisir OUI, NON ou INDETERMINE. Les contextes "
            "présentés ne suffisent pas toujours à trancher."
        ),
        "items": items,
        "scores_modele_inclus": False,
        "classes_modele_incluses": False,
        "texte_integral_test_inclus": False,
    }
    return {
        **corps,
        "empreinte_paquet_sha256": _sha256(_json_canonique(corps)),
    }


def creer_gabarit_evaluateur(
    paquet: dict,
    identifiant_evaluateur: str,
) -> dict:
    """Crée un fichier de réponses vide indépendant du paquet modèle."""
    verifier_paquet_annotation(paquet)
    if (
        not isinstance(identifiant_evaluateur, str)
        or not identifiant_evaluateur.strip()
    ):
        raise ErreurAnnotationIndependante("identifiant_evaluateur_invalide")
    return {
        "schema": "MEC-LLM-D5-P80-ANNOTATION-1",
        "identifiant_evaluateur": identifiant_evaluateur.strip(),
        "empreinte_paquet_sha256": paquet["empreinte_paquet_sha256"],
        "annotations": [
            {"item_id": item["item_id"], "jugement": None}
            for item in paquet["items"]
        ],
    }


def verifier_paquet_annotation(paquet: object) -> bool:
    if not isinstance(paquet, dict):
        raise ErreurAnnotationIndependante("objet_paquet_requis")
    empreinte = paquet.get("empreinte_paquet_sha256")
    if not _empreinte_valide(empreinte):
        raise ErreurAnnotationIndependante("empreinte_paquet_invalide")
    corps = {
        cle: valeur
        for cle, valeur in paquet.items()
        if cle != "empreinte_paquet_sha256"
    }
    if _sha256(_json_canonique(corps)) != empreinte:
        raise ErreurAnnotationIndependante("integrite_paquet_non_conforme")
    if paquet.get("schema") != "MEC-LLM-D5-P80-1":
        raise ErreurAnnotationIndependante("schema_paquet_inconnu")
    if paquet.get("scores_modele_inclus") is not False:
        raise ErreurAnnotationIndependante("scores_modele_interdits")
    if paquet.get("classes_modele_incluses") is not False:
        raise ErreurAnnotationIndependante("classes_modele_interdites")
    if paquet.get("texte_integral_test_inclus") is not False:
        raise ErreurAnnotationIndependante("texte_integral_interdit")
    items = paquet.get("items")
    if not isinstance(items, list):
        raise ErreurAnnotationIndependante("liste_items_invalide")
    ids = []
    for item in items:
        if not isinstance(item, dict):
            raise ErreurAnnotationIndependante("item_invalide")
        identifiant = item.get("item_id")
        if not isinstance(identifiant, str) or not identifiant:
            raise ErreurAnnotationIndependante("item_id_invalide")
        ids.append(identifiant)
        for cle in ("forme_A", "forme_B"):
            if not isinstance(item.get(cle), str) or not item[cle].strip():
                raise ErreurAnnotationIndependante(f"{cle}_invalide")
        if item.get("labels_autorises") != list(LABELS_AUTORISES):
            raise ErreurAnnotationIndependante("labels_autorises_invalides")
        for cle in ("contextes_A", "contextes_B"):
            valeurs = item.get(cle)
            if not isinstance(valeurs, list) or not valeurs:
                raise ErreurAnnotationIndependante(f"{cle}_invalides")
            if any(not isinstance(v, str) or not v for v in valeurs):
                raise ErreurAnnotationIndependante(f"{cle}_invalides")
    if len(ids) != len(set(ids)):
        raise ErreurAnnotationIndependante("item_id_duplique")
    return True


def _valider_annotateur(
    annotation: object,
    empreinte_paquet: str,
    item_ids_attendus: set[str],
) -> tuple[str, dict[str, str]]:
    if not isinstance(annotation, dict):
        raise ErreurAnnotationIndependante("objet_annotateur_requis")
    identifiant = annotation.get("identifiant_evaluateur")
    if not isinstance(identifiant, str) or not identifiant.strip():
        raise ErreurAnnotationIndependante("identifiant_evaluateur_invalide")
    if annotation.get("empreinte_paquet_sha256") != empreinte_paquet:
        raise ErreurAnnotationIndependante("empreinte_paquet_annotateur_incompatible")
    entrees = annotation.get("annotations")
    if not isinstance(entrees, list):
        raise ErreurAnnotationIndependante("liste_annotations_invalide")
    resultats: dict[str, str] = {}
    for entree in entrees:
        if not isinstance(entree, dict):
            raise ErreurAnnotationIndependante("entree_annotation_invalide")
        item_id = entree.get("item_id")
        jugement = entree.get("jugement")
        if item_id not in item_ids_attendus:
            raise ErreurAnnotationIndependante("item_annotation_inconnu")
        if item_id in resultats:
            raise ErreurAnnotationIndependante("item_annote_plusieurs_fois")
        if jugement not in LABELS_AUTORISES:
            raise ErreurAnnotationIndependante("jugement_invalide_ou_manquant")
        resultats[item_id] = jugement
    if set(resultats) != item_ids_attendus:
        raise ErreurAnnotationIndependante("annotations_incompletes")
    return identifiant.strip(), resultats


def scorer_accord_inter_evaluateurs(
    paquet: dict,
    annotations_evaluateurs: Iterable[dict],
) -> ResultatAccordInterEvaluateurs:
    """Calcule accord brut et kappa de Cohen pour chaque paire d'évaluateurs."""
    verifier_paquet_annotation(paquet)
    empreinte = paquet["empreinte_paquet_sha256"]
    item_ids = {item["item_id"] for item in paquet["items"]}
    if len(item_ids) < 1:
        raise ErreurAnnotationIndependante("aucun_item_evaluable")

    evaluateurs = [
        _valider_annotateur(entree, empreinte, item_ids)
        for entree in annotations_evaluateurs
    ]
    if len(evaluateurs) < 2:
        raise ErreurAnnotationIndependante("au_moins_deux_evaluateurs_requis")
    identifiants = [identifiant for identifiant, _ in evaluateurs]
    if len(set(identifiants)) != len(identifiants):
        raise ErreurAnnotationIndependante("identifiant_evaluateur_duplique")

    accords = []
    kappas = []
    for index_a, (nom_a, jugements_a) in enumerate(evaluateurs):
        for nom_b, jugements_b in evaluateurs[index_a + 1:]:
            nombres_a = Counter(jugements_a.values())
            nombres_b = Counter(jugements_b.values())
            total = len(item_ids)
            observes = sum(
                jugements_a[item_id] == jugements_b[item_id]
                for item_id in item_ids
            )
            accord_observe = observes / total
            accord_attendu = sum(
                (nombres_a[label] / total) * (nombres_b[label] / total)
                for label in LABELS_AUTORISES
            )
            kappa = (
                (accord_observe - accord_attendu) / (1.0 - accord_attendu)
                if accord_attendu < 1.0
                else None
            )
            if kappa is not None:
                kappas.append(kappa)
            accords.append({
                "evaluateur_A": nom_a,
                "evaluateur_B": nom_b,
                "accord_brut": accord_observe,
                "kappa_cohen": kappa,
                "nombre_items": total,
            })

    decisions = []
    desaccords = 0
    for item_id in sorted(item_ids):
        votes = Counter(jugements[item_id] for _, jugements in evaluateurs)
        maximum = max(votes.values())
        gagnants = sorted(label for label, compte in votes.items() if compte == maximum)
        consensus = gagnants[0] if len(gagnants) == 1 else None
        if consensus is None:
            desaccords += 1
        decisions.append({
            "item_id": item_id,
            "jugement_majoritaire": consensus,
            "votes": dict(sorted(votes.items())),
            "statut": "CONSENSUS_MAJORITAIRE" if consensus else "DESACCORD",
        })

    return ResultatAccordInterEvaluateurs(
        empreinte_paquet=empreinte,
        nombre_evaluateurs=len(evaluateurs),
        nombre_items=len(item_ids),
        accords_par_paire=tuple(accords),
        accord_brut_moyen=sum(
            item["accord_brut"] for item in accords
        ) / len(accords),
        kappa_moyen=sum(kappas) / len(kappas) if kappas else None,
        decisions_majoritaires=tuple(decisions),
        nombre_desaccords=desaccords,
    )
