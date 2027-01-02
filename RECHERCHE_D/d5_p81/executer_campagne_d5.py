# -*- coding: utf-8 -*-
"""D5-P81 — orchestrateur local de la campagne de recherche D5.

Le lanceur relie l'ingestion P71, la provenance P73, l'induction P74,
la stabilité P75, le transfert gelé P76, l'audit P78, le jackknife P79
et le paquet d'annotation P80. Il ne télécharge aucun corpus et n'exporte
pas les textes complets du TRAIN/TEST.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys
from typing import Any


_D5_DIR = Path(__file__).resolve().parent.parent
_DOSSIERS = (
    "d5_p63", "d5_p71", "d5_p73", "d5_p74", "d5_p75",
    "d5_p76", "d5_p78", "d5_p79", "d5_p80",
)
for _nom in _DOSSIERS:
    _chemin = str(_D5_DIR / _nom)
    if _chemin not in sys.path:
        sys.path.insert(0, _chemin)

from charger_corpus_externe import lire_manifeste_jsonl, partitionner_documents
from registre_provenance import construire_registre
from induction_classes_distributionnelles import induire_classes_distributionnelles
from stabilite_classes_distributionnelles import evaluer_stabilite_classes
from transfert_classes_distributionnelles import evaluer_transfert_classes
from audit_heterogeneite_contextuelle import auditer_heterogeneite_contextuelle
from jackknife_classes_distributionnelles import evaluer_sensibilite_retrait_unitaire
from paquet_annotation_independante import construire_paquet_annotation


SCHEMA_RAPPORT = "MEC-LLM-D5-P81-1"


class ErreurCampagneD5(ValueError):
    """Campagne impossible à exécuter ou rapport non conforme."""


def _json_canonique(objet: object) -> bytes:
    return json.dumps(
        objet, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")


def _sha256(contenu: bytes) -> str:
    return hashlib.sha256(contenu).hexdigest()


def executer_campagne_d5(
    chemin_manifeste: str | Path,
    *,
    graine_partition: str = "MEC-LLM-D5-P81-v1",
    proportion_test: float = 0.25,
    graine_annotation: str = "MEC-LLM-D5-P80-v1",
    seuil_similarite: float = 0.35,
    contextes_communs_minimaux: int = 2,
    support_forme_minimal: int = 2,
    taille_classe_minimale: int = 2,
) -> dict[str, Any]:
    """Exécute une campagne complète sur un manifeste local déjà qualifié."""
    if not isinstance(graine_partition, str) or not graine_partition.strip():
        raise ErreurCampagneD5("graine_partition_invalide")
    if not isinstance(graine_annotation, str) or not graine_annotation.strip():
        raise ErreurCampagneD5("graine_annotation_invalide")

    documents, empreinte_manifeste = lire_manifeste_jsonl(chemin_manifeste)
    partition = partitionner_documents(
        documents,
        empreinte_manifeste,
        graine=graine_partition,
        proportion_test=proportion_test,
    )
    registre = construire_registre(documents, partition)

    modele_train = induire_classes_distributionnelles(
        partition.train,
        seuil_similarite=seuil_similarite,
        contextes_communs_minimaux=contextes_communs_minimaux,
        support_forme_minimal=support_forme_minimal,
        taille_classe_minimale=taille_classe_minimale,
    )
    stabilite = evaluer_stabilite_classes(
        partition.train,
        partition.test,
        graine_permutation=graine_partition + ":P75",
        seuil_similarite=seuil_similarite,
        contextes_communs_minimaux=contextes_communs_minimaux,
        support_forme_minimal=support_forme_minimal,
        taille_classe_minimale=taille_classe_minimale,
    )
    transfert = evaluer_transfert_classes(
        partition.train,
        partition.test,
        graine_permutation=graine_partition + ":P76",
        seuil_similarite=seuil_similarite,
        contextes_communs_minimaux=contextes_communs_minimaux,
        support_forme_minimal=support_forme_minimal,
        taille_classe_minimale=taille_classe_minimale,
    )
    heterogeneite = auditer_heterogeneite_contextuelle(
        partition.train,
        seuil_similarite=seuil_similarite,
        contextes_communs_minimaux=contextes_communs_minimaux,
        support_forme_minimal=support_forme_minimal,
        taille_classe_minimale=taille_classe_minimale,
    )
    jackknife = evaluer_sensibilite_retrait_unitaire(
        partition.train,
        seuil_similarite=seuil_similarite,
        contextes_communs_minimaux=contextes_communs_minimaux,
        support_forme_minimal=support_forme_minimal,
        taille_classe_minimale=taille_classe_minimale,
    )

    if modele_train.classes:
        paquet_annotation = construire_paquet_annotation(
            modele_train.classes,
            partition.test,
            empreinte_train=modele_train.empreinte_train,
            graine=graine_annotation,
        )
        statut_annotation = (
            "PAQUET_PRET_A_ETRE_TRANSMIS_A_DES_EVALUATEURS_INDEPENDANTS"
            if paquet_annotation["nombre_items_evaluables"]
            else "AUCUN_ITEM_TEST_EVALUABLE"
        )
    else:
        paquet_annotation = None
        statut_annotation = "AUCUNE_CLASSE_CANDIDATE_SUR_TRAIN"

    corps = {
        "schema": SCHEMA_RAPPORT,
        "protocole": "MEC-LLM-D5-P56_A_P81",
        "configuration": {
            "graine_partition": graine_partition,
            "proportion_test": proportion_test,
            "graine_annotation": graine_annotation,
            "seuil_similarite": seuil_similarite,
            "contextes_communs_minimaux": contextes_communs_minimaux,
            "support_forme_minimal": support_forme_minimal,
            "taille_classe_minimale": taille_classe_minimale,
        },
        "source": {
            "empreinte_manifeste_sha256": empreinte_manifeste,
            "nombre_documents": len(documents),
            "nombre_documents_train": len(partition.documents_train),
            "nombre_documents_test": len(partition.documents_test),
            "documents_train": list(partition.documents_train),
            "documents_test": list(partition.documents_test),
            "empreinte_registre_sha256": registre["empreinte_registre_sha256"],
        },
        "partitions": {
            "nombre_phrases_train": len(partition.train),
            "nombre_phrases_test": len(partition.test),
            "empreinte_train": modele_train.empreinte_train,
            "empreinte_test": transfert.empreinte_test,
        },
        "resultats": {
            "P73_provenance": registre,
            "P74_induction_train": modele_train.vers_dict(),
            "P75_stabilite": stabilite.vers_dict(),
            "P76_transfert_gel": transfert.vers_dict(),
            "P78_heterogeneite": heterogeneite.vers_dict(),
            "P79_sensibilite_retrait": jackknife.vers_dict(),
        },
        "annotation_independante": {
            "statut": statut_annotation,
            "paquet": paquet_annotation,
            "annotations_humaines_recueillies": False,
        },
        "limites": [
            "Le lanceur ne télécharge aucun corpus et ne vérifie pas juridiquement les licences.",
            "Les attestations de droits du manifeste restent humaines.",
            "Les résultats ne prouvent pas une catégorie grammaticale ni une compréhension du français.",
            "Les annotations P80 ne sont pas encore recueillies et ne sont pas réinjectées dans le moteur.",
            "La qualité scientifique dépend de l'indépendance réelle et de la diversité des documents TEST.",
        ],
    }
    return {
        **corps,
        "empreinte_rapport_sha256": _sha256(_json_canonique(corps)),
    }


def verifier_rapport_campagne(rapport: object) -> bool:
    if not isinstance(rapport, dict):
        raise ErreurCampagneD5("objet_rapport_requis")
    empreinte = rapport.get("empreinte_rapport_sha256")
    if (
        not isinstance(empreinte, str)
        or len(empreinte) != 64
        or any(c not in "0123456789abcdef" for c in empreinte)
    ):
        raise ErreurCampagneD5("empreinte_rapport_invalide")
    corps = {
        cle: valeur
        for cle, valeur in rapport.items()
        if cle != "empreinte_rapport_sha256"
    }
    if _sha256(_json_canonique(corps)) != empreinte:
        raise ErreurCampagneD5("empreinte_rapport_non_conforme")
    if rapport.get("schema") != SCHEMA_RAPPORT:
        raise ErreurCampagneD5("schema_rapport_inconnu")
    return True


def ecrire_rapport_campagne(
    rapport: dict[str, Any],
    chemin: str | Path,
    *,
    autoriser_remplacement: bool = False,
) -> Path:
    """Écrit un rapport vérifié ; refuse d'écraser un fichier par défaut."""
    verifier_rapport_campagne(rapport)
    cible = Path(chemin)
    cible.parent.mkdir(parents=True, exist_ok=True)
    mode = "w" if autoriser_remplacement else "x"
    with cible.open(mode, encoding="utf-8", newline="\n") as fichier:
        json.dump(rapport, fichier, ensure_ascii=False, indent=2, sort_keys=True)
        fichier.write("\n")
    return cible


def _main() -> int:
    parser = argparse.ArgumentParser(
        description="Exécuter localement la campagne MEC-LLM D5-P81."
    )
    parser.add_argument("--manifeste", required=True, help="Chemin vers le manifeste JSONL UTF-8.")
    parser.add_argument("--sortie", required=True, help="Chemin du rapport JSON à créer.")
    parser.add_argument("--graine", default="MEC-LLM-D5-P81-v1")
    parser.add_argument("--proportion-test", type=float, default=0.25)
    parser.add_argument("--remplacer", action="store_true")
    args = parser.parse_args()

    rapport = executer_campagne_d5(
        args.manifeste,
        graine_partition=args.graine,
        proportion_test=args.proportion_test,
    )
    chemin = ecrire_rapport_campagne(
        rapport,
        args.sortie,
        autoriser_remplacement=args.remplacer,
    )
    print(json.dumps({
        "rapport": str(chemin),
        "empreinte_rapport_sha256": rapport["empreinte_rapport_sha256"],
        "nombre_documents_train": rapport["source"]["nombre_documents_train"],
        "nombre_documents_test": rapport["source"]["nombre_documents_test"],
        "statut_annotation": rapport["annotation_independante"]["statut"],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())
