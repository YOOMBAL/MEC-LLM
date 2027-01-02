# -*- coding: utf-8 -*-
"""D5-P114 — porte de préparation à une véritable VAL indépendante.

Le module vérifie les preuves déclaratives et les métadonnées d'une campagne.
Il ne lit jamais les phrases ni les références VAL et ne prétend pas prouver
l'indépendance réelle du dépositaire.
"""
from __future__ import annotations
import re
from pathlib import Path
import sys

_D5 = Path(__file__).resolve().parent.parent
_P82 = str(_D5 / "d5_p82")
if _P82 not in sys.path:
    sys.path.insert(0, _P82)
from porte_admission_droits import qualifier_admission, ErreurAdmissionDroits

SCHEMA = "MEC-LLM-D5-P114-1"
CATEGORIES = {
    "TRANSFERT_LEXICAL": 60,
    "TRANSFERT_STRUCTUREL": 60,
    "CONTRE_EXEMPLE_MINIMAL": 60,
    "HORS_DOMAINE_AMBIGU": 60,
}
SYSTEMES_REQUIS = {"B0", "B1", "B2", "M", "A"}
_HEX64 = re.compile(r"^[0-9a-f]{64}$")
_HEX40 = re.compile(r"^[0-9a-f]{40}$")

class ErreurP114(ValueError):
    """Manifestes de préparation non interprétables."""

def _sha_ok(v):
    return isinstance(v, str) and bool(_HEX64.fullmatch(v))

def _objet(v, nom):
    if not isinstance(v, dict):
        raise ErreurP114(nom + "_objet_requis")
    return v

def _non_vide(v, nom):
    if not isinstance(v, str) or not v.strip():
        raise ErreurP114(nom + "_texte_non_vide_requis")
    return v.strip()

def auditer_preparation(manifeste, catalogue_cas, documents, politique_licences,
                        audit_annotations, isolation, systemes_geles,
                        familles_train_dev=()):
    """Retourne PASS/BLOCKED avec preuves et blocages explicites.

    catalogue_cas contient uniquement des métadonnées, jamais les textes ni
    les labels de VAL. Les références demeurent chez le dépositaire.
    """
    m = _objet(manifeste, "manifeste")
    catalogue = catalogue_cas
    blocages, avertissements, preuves = [], [], []
    def bloquer(code):
        if code not in blocages:
            blocages.append(code)

    if m.get("schema_version") != SCHEMA:
        bloquer("SCHEMA_MANIFESTE_INVALIDE")
    if not isinstance(m.get("study_id"), str) or not m["study_id"].strip():
        bloquer("IDENTIFIANT_ETUDE_ABSENT")
    if not isinstance(m.get("frozen_commit"), str) or not _HEX40.fullmatch(m["frozen_commit"]):
        bloquer("COMMIT_GELE_INVALIDE")
    for key in ("cases_sha256", "references_sha256"):
        if not _sha_ok(m.get(key)):
            bloquer("EMPREINTE_"+key.upper()+"_INVALIDE")
    if not _sha_ok(m.get("custodian_attestation_sha256")):
        bloquer("EMPREINTE_ATTESTATION_DEPOSITAIRE_INVALIDE")
    custodian = m.get("custodian")
    if not isinstance(custodian, dict):
        bloquer("ATTESTATION_DEPOSITAIRE_ABSENTE")
    else:
        if custodian.get("independent") is not True:
            bloquer("DEPOSITAIRE_NON_INDEPENDANT_NON_ATTESTE")
        if custodian.get("member_of_development_team") is not False:
            bloquer("DEPOSITAIRE_MEMBRE_EQUIPE_OU_NON_DECLARE")
        if custodian.get("communicated_items_before_freeze") is not False:
            bloquer("ABSENCE_DE_FUITE_NON_ATTESTEE")

    if not isinstance(catalogue, list):
        raise ErreurP114("catalogue_cas_liste_requise")
    ids, count_by_category, seen_families = set(), {k: 0 for k in CATEGORIES}, set()
    families_conflict = set()
    known_families = set(familles_train_dev) if not isinstance(familles_train_dev, (str, bytes)) else set()
    for index, item in enumerate(catalogue):
        if not isinstance(item, dict):
            bloquer("CATALOGUE_ITEM_INVALIDE")
            continue
        allowed = {"case_id", "category", "family_id", "document_id",
                   "lexical_novelty_verified", "structural_novelty_verified",
                   "contrast_pair_id", "contrast_pair_verified", "abstention_required"}
        if set(item) - allowed:
            bloquer("CATALOGUE_CONTIENT_TEXTE_LABEL_OU_CHAMP_INTERDIT")
        cid, category, family, docid = (item.get("case_id"), item.get("category"),
                                         item.get("family_id"), item.get("document_id"))
        if not all(isinstance(v, str) and v.strip() for v in (cid, category, family, docid)):
            bloquer("METADONNEES_CAS_INCOMPLETES")
            continue
        if cid in ids:
            bloquer("CASE_ID_DUPLIQUE")
        ids.add(cid)
        if category not in CATEGORIES:
            bloquer("CATEGORIE_INCONNUE")
            continue
        count_by_category[category] += 1
        if family in known_families:
            families_conflict.add(family)
        if category == "TRANSFERT_LEXICAL" and item.get("lexical_novelty_verified") is not True:
            bloquer("NOUVEAUTE_LEXICALE_NON_ETABLIE")
        if category == "TRANSFERT_STRUCTUREL" and item.get("structural_novelty_verified") is not True:
            bloquer("NOUVEAUTE_STRUCTURELLE_NON_ETABLIE")
        if category == "CONTRE_EXEMPLE_MINIMAL":
            pair = item.get("contrast_pair_id")
            if not isinstance(pair, str) or not pair.strip() or item.get("contrast_pair_verified") is not True:
                bloquer("PAIRE_CONTRE_EXEMPLE_NON_VERIFIEE")
        if category == "HORS_DOMAINE_AMBIGU" and item.get("abstention_required") is not True:
            bloquer("ABSTENTION_REQUISE_NON_ANNOTEE")
    if families_conflict:
        bloquer("FAMILLES_TRAIN_DEV_REUTILISEES_DANS_VAL")
    if len(catalogue) < 240:
        bloquer("MOINS_DE_240_CAS_VAL")
    for category, minimum in CATEGORIES.items():
        if count_by_category[category] < minimum:
            bloquer("EFFECTIF_INSUFFISANT_"+category)
    declared_count = m.get("case_count")
    if type(declared_count) is not int or declared_count != len(catalogue):
        bloquer("NOMBRE_CAS_MANIFESTE_INCOHERENT")
    partition_counts = m.get("partition_counts")
    if not isinstance(partition_counts, dict) or partition_counts.get("VAL-AVEUGLE") != len(catalogue):
        bloquer("COMPTAGE_VAL_AVEUGLE_INCOHERENT")
    if m.get("references_stored_separately") is not True:
        bloquer("REFERENCES_NON_SEPAREES")
    if m.get("references_opened_after_prediction_seal") is not True:
        bloquer("ORDRE_PREDICTION_SCORING_NON_ATTESTE")

    docs = documents if isinstance(documents, list) else []
    doc_ids = {d.get("document_id") for d in docs if isinstance(d, dict)}
    if not docs:
        bloquer("DOCUMENTS_SOURCES_ABSENTS")
    elif len(doc_ids) < 4:
        bloquer("MOINS_DE_QUATRE_DOCUMENTS_SOURCES")
    if any(item.get("document_id") not in doc_ids for item in catalogue if isinstance(item, dict)):
        bloquer("DOCUMENT_SOURCE_CAS_INCONNU")
    try:
        pol = _objet(politique_licences, "politique_licences")
        admission = qualifier_admission(
            docs, usage_declare=pol.get("usage_declare"),
            licences_autorisees=pol.get("licences_autorisees", [])
        ).vers_dict()
        if admission["nombre_refuses"]:
            bloquer("DOCUMENTS_REFUSES_PAR_POLITIQUE_LICENCE")
        preuves.append("ADMISSION_DOCUMENTAIRE_P82:"+admission["statut_global"])
    except (ErreurAdmissionDroits, ErreurP114, TypeError) as exc:
        admission = {"statut_global": "NON_VERIFIE", "detail": str(exc)}
        bloquer("POLITIQUE_LICENCE_NON_VERIFIABLE")

    annot = audit_annotations if isinstance(audit_annotations, dict) else {}
    if type(annot.get("independent_annotators")) is not int or annot.get("independent_annotators", 0) < 2:
        bloquer("MOINS_DE_DEUX_ANNOTATEURS_INDEPENDANTS")
    if annot.get("predictions_hidden_from_annotators") is not True:
        bloquer("ANNOTATEURS_NON_AVEUGLES_AUX_PREDICTIONS")
    if annot.get("disagreements_adjudicated") is not True:
        bloquer("DESACCORDS_NON_ARBITRES")
    if annot.get("references_frozen_before_scoring") is not True:
        bloquer("REFERENCES_NON_GELEES_AVANT_SCORING")
    if not _sha_ok(annot.get("annotation_report_sha256")):
        bloquer("RAPPORT_ANNOTATION_SANS_EMPREINTE")

    iso = isolation if isinstance(isolation, dict) else {}
    for key, code in (
        ("network_disabled", "RESEAU_NON_DESACTIVE"),
        ("separate_process", "PROCESSUS_NON_ISOLE"),
        ("empty_workdir", "ESPACE_TRAVAIL_NON_VIERGE"),
        ("outputs_sealed_before_scoring", "SORTIES_NON_SCELLEES_AVANT_SCORING"),
    ):
        if iso.get(key) is not True:
            bloquer(code)
    for key in ("timeout_seconds", "memory_limit_mb"):
        if type(iso.get(key)) is not int or iso.get(key, 0) <= 0:
            bloquer("LIMITE_EXECUTION_ABSENTE_"+key.upper())

    systems = systemes_geles if isinstance(systemes_geles, dict) else {}
    missing = sorted(SYSTEMES_REQUIS - set(systems))
    if missing:
        bloquer("SYSTEMES_REQUIS_ABSENTS:"+",".join(missing))
    for name in sorted(SYSTEMES_REQUIS & set(systems)):
        s = systems[name]
        if not isinstance(s, dict) or s.get("frozen") is not True or not _sha_ok(s.get("sha256")):
            bloquer("SYSTEME_NON_GELE_OU_SANS_EMPREINTE:"+name)
        elif not isinstance(s.get("version"), str) or not s["version"].strip():
            bloquer("VERSION_SYSTEME_ABSENTE:"+name)

    if not blocages:
        preuves.extend([
            "240_CAS_MINIMUM_ET_60_PAR_CATEGORIE",
            "SYSTEMES_B0_B1_B2_M_A_GELES",
            "ISOLATION_ET_ANNOTATION_ATTESTEES",
        ])
    statut = "PRET_POUR_REVUE_HUMAINE_AVANT_VAL" if not blocages else "BLOQUE"
    return {
        "schema": SCHEMA,
        "statut": statut,
        "autorise_ouverture_val": False,
        "case_count": len(catalogue),
        "category_counts_observed": count_by_category,
        "category_minimums": CATEGORIES,
        "blockers": sorted(blocages),
        "evidence": preuves,
        "licence_admission_p82": admission,
        "warnings": [
            "Une porte automatique ne prouve pas l'indépendance réelle du dépositaire.",
            "Les attestations déclaratives doivent être contrôlées par revue humaine.",
            "Le statut PRET ne déclenche jamais l'ouverture de VAL ; une autorisation indépendante reste obligatoire.",
        ],
        "decision": "REVUE_HUMAINE_INDEPENDANTE_REQUISE",
    }
