# -*- coding: utf-8 -*-
"""D5-P95 — induction contrôlée, confrontation et révision de règles.

Les exemples étiquetés fournis constituent les seules observations d'apprentissage.
Aucun attendu de validation n'est accepté par l'API d'induction.
Les hypothèses restent expérimentales et ne sont jamais promues automatiquement.
"""
from __future__ import annotations
from itertools import combinations, product
from collections import Counter
import hashlib, json

SCHEMA = "MEC-LLM-D5-P95-1"

class ErreurP95(ValueError):
    pass

def _canonique(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")

def _hash(obj):
    return hashlib.sha256(_canonique(obj)).hexdigest()

def _valider(exemples):
    data = list(exemples)
    if not data:
        raise ErreurP95("observations_vides")
    ids = set()
    for i, row in enumerate(data):
        if not isinstance(row, dict) or set(row) != {"observation_id", "features", "label"}:
            raise ErreurP95("contrat_observation_invalide")
        oid, features, label = row["observation_id"], row["features"], row["label"]
        if not isinstance(oid, str) or not oid.strip() or oid in ids:
            raise ErreurP95("identifiant_absent_ou_duplique")
        if not isinstance(features, dict) or not features:
            raise ErreurP95("features_non_vides_requises")
        if not isinstance(label, str) or not label.strip():
            raise ErreurP95("label_invalide")
        for key, value in features.items():
            if not isinstance(key, str) or not key.strip() or isinstance(value, (dict, list, set)):
                raise ErreurP95("feature_non_scalaire_ou_cle_invalide")
        ids.add(oid)
    return data

def induire_hypotheses(observations, *, max_conditions=2, support_minimal=2, plafond=20000):
    """Énumère les conjonctions homogènes observées ; ne voit aucun jeu de test."""
    data = _valider(observations)
    if type(max_conditions) is not int or max_conditions < 1:
        raise ErreurP95("max_conditions_invalide")
    if type(support_minimal) is not int or support_minimal < 1:
        raise ErreurP95("support_minimal_invalide")
    if type(plafond) is not int or plafond < 1:
        raise ErreurP95("plafond_invalide")
    keys = sorted({k for row in data for k in row["features"]})
    domains = {k: sorted({row["features"][k] for row in data if k in row["features"]},
                         key=lambda x: (type(x).__name__, repr(x))) for k in keys}
    estimate = sum(
        __import__("math").prod(len(domains[k]) for k in group)
        for size in range(1, min(max_conditions, len(keys)) + 1)
        for group in combinations(keys, size)
    )
    if estimate > plafond:
        raise ErreurP95("espace_hypotheses_depasse_plafond")
    hypotheses = []
    for size in range(1, min(max_conditions, len(keys)) + 1):
        for group in combinations(keys, size):
            for values in product(*(domains[k] for k in group)):
                conditions = tuple(zip(group, values))
                matched = [r for r in data if all(r["features"].get(k, object()) == v for k, v in conditions)]
                labels = {r["label"] for r in matched}
                if len(matched) >= support_minimal and len(labels) == 1:
                    hypotheses.append({
                        "label": next(iter(labels)),
                        "conditions": [{"attribut": k, "valeur": v} for k, v in conditions],
                        "support": len(matched),
                        "observation_ids": sorted(r["observation_id"] for r in matched),
                        "status": "HYPOTHESE_NON_VALIDEE",
                    })
    hypotheses.sort(key=lambda h: (len(h["conditions"]), -h["support"], h["label"],
                                   _canonique(h["conditions"])))
    return {"schema": SCHEMA, "empreinte_observations": _hash(data),
            "nombre_observations": len(data), "hypotheses": hypotheses,
            "qualification": "INDUCTION_SUR_OBSERVATIONS_STRUCTUREES; PAS_DECOUVERTE_SEMANTIQUE"}

def predire(hypotheses, features):
    if not isinstance(features, dict):
        raise ErreurP95("features_prediction_invalides")
    matched = []
    for i, h in enumerate(hypotheses.get("hypotheses", [])):
        if all(k in features and features[k] == c["valeur"] for c in h["conditions"]
               for k in [c["attribut"]]):
            matched.append((len(h["conditions"]), h["support"], h["label"], i))
    if not matched:
        return {"status": "ABSTENTION", "label": None, "hypotheses": []}
    min_size = min(x[0] for x in matched)
    best = [x for x in matched if x[0] == min_size]
    labels = sorted({x[2] for x in best})
    if len(labels) != 1:
        return {"status": "CONFLIT", "label": None, "hypotheses": [x[3] for x in best]}
    return {"status": "PREDICTION_CANDIDATE", "label": labels[0],
            "hypotheses": [x[3] for x in best]}

def confronter_et_reviser(observations, contre_exemples, *, max_conditions=2, support_minimal=2, plafond=20000):
    """Ajoute des contre-exemples explicitement étiquetés puis réinduit.

    Les données de confrontation doivent être des observations distinctes, jamais
    des cas de validation finale. Le journal est append-only dans le rapport.
    """
    base = _valider(observations)
    counter = _valider(contre_exemples) if contre_exemples else []
    ids = {x["observation_id"] for x in base}
    if any(x["observation_id"] in ids for x in counter):
        raise ErreurP95("reutilisation_identifiant_observation")
    before = induire_hypotheses(base, max_conditions=max_conditions,
                                support_minimal=support_minimal, plafond=plafond)
    combined = base + counter
    after = induire_hypotheses(combined, max_conditions=max_conditions,
                               support_minimal=support_minimal, plafond=plafond)
    return {
        "schema": SCHEMA,
        "empreinte_avant": before["empreinte_observations"],
        "empreinte_contre_exemples": _hash(counter),
        "empreinte_apres": after["empreinte_observations"],
        "hypotheses_avant": before["hypotheses"],
        "hypotheses_apres": after["hypotheses"],
        "nombre_hypotheses_avant": len(before["hypotheses"]),
        "nombre_hypotheses_apres": len(after["hypotheses"]),
        "contre_exemples_integres": len(counter),
        "journal_evenement": {
            "type": "CONFRONTATION_ET_REINDUCTION",
            "empreinte_precedente": before["empreinte_observations"],
            "empreinte_evenement": _hash({"avant": before["empreinte_observations"],
                                          "contre_exemples": _hash(counter),
                                          "apres": after["empreinte_observations"]})
        },
        "promotion_automatique": False,
        "qualification": "REVISION_EXPERIMENTALE; VALIDATION_INDEPENDANTE_REQUISE"
    }

def evaluer_sur_cas_caches(hypotheses, cas_caches):
    """Évalue des cas séparés ; ne les ajoute jamais aux observations d'induction."""
    rows = list(cas_caches)
    if not rows:
        raise ErreurP95("cas_caches_vides")
    ids = set()
    correct = erreurs = abstentions = conflits = 0
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"case_id", "features", "attendu"}:
            raise ErreurP95("contrat_cas_cache_invalide")
        if not isinstance(row["case_id"], str) or not row["case_id"] or row["case_id"] in ids:
            raise ErreurP95("case_id_absent_ou_duplique")
        ids.add(row["case_id"])
        if not isinstance(row["attendu"], str) or not row["attendu"]:
            raise ErreurP95("attendu_cache_invalide")
        result = predire(hypotheses, row["features"])
        if result["status"] == "ABSTENTION": abstentions += 1
        elif result["status"] == "CONFLIT": conflits += 1
        elif result["label"] == row["attendu"]: correct += 1
        else: erreurs += 1
    total = len(rows)
    return {"cas": total, "corrects": correct, "erreurs_affirmees": erreurs,
            "abstentions": abstentions, "conflits": conflits,
            "exactitude_tous_cas": round(correct / total, 6),
            "couverture": round((total - abstentions - conflits) / total, 6),
            "empreinte_cas_caches": _hash(rows),
            "attendus_non_integres_aux_hypotheses": True,
            "decision_automatique": None,
            "qualification": "EVALUATION_LOCALE; PAS_VALIDATION_AVEUGLE_INDEPENDANTE"}
