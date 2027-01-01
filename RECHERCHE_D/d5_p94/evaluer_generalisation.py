# -*- coding: utf-8 -*-
"""D5-P94 — scorer aveugle de généralisation compositionnelle et hors domaine.

Le moteur reçoit uniquement les identifiants et les entrées du paquet VAL.
Le présent scorer, côté évaluateur, rapproche ensuite les prédictions des attendus.
"""
from __future__ import annotations
from collections import Counter, defaultdict
from typing import Any, Iterable, Mapping
import hashlib, json

SCHEMA_P94 = "MEC-LLM-D5-P94-1"
CHAMPS_PREDICTION = {"case_id", "prediction", "abstention", "motif_abstention"}

class ErreurEvaluationGeneralisation(ValueError):
    pass

def _canonique(x: Any) -> bytes:
    return json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")

def _empreinte(x: Any) -> str:
    return hashlib.sha256(_canonique(x)).hexdigest()

def _taux(num: int, den: int) -> float | None:
    return round(num / den, 6) if den else None

def _wilson(successes: int, total: int, z: float = 1.96) -> dict:
    if total == 0: return {"borne_basse": None, "borne_haute": None}
    p = successes / total
    den = 1 + z*z/total
    centre = (p + z*z/(2*total))/den
    marge = z*((p*(1-p)/total + z*z/(4*total*total))**0.5)/den
    return {"borne_basse": round(max(0.0, centre-marge),6), "borne_haute": round(min(1.0, centre+marge),6)}

def _valider_manifest(cas: list[Mapping[str, Any]]) -> dict:
    if not cas: raise ErreurEvaluationGeneralisation("manifest_val_vide")
    ids, result = set(), {}
    for item in cas:
        if not isinstance(item, Mapping): raise ErreurEvaluationGeneralisation("cas_manifest_invalide")
        cid = item.get("case_id")
        attendu = item.get("attendu")
        if not isinstance(cid,str) or not cid.strip() or cid in ids: raise ErreurEvaluationGeneralisation("case_id_absent_ou_duplique")
        if not isinstance(attendu,str) or not attendu: raise ErreurEvaluationGeneralisation("attendu_invalide")
        stratum = item.get("stratum")
        if stratum not in ("GENERALISATION_COMPOSITIONNELLE","GENERALISATION_LEXICALE","TRANSFERT_CONSTRUCTION","CONTROLE_DISTRIBUTION"): raise ErreurEvaluationGeneralisation("stratum_invalide")
        source = item.get("source_id")
        construction = item.get("construction_id")
        if not isinstance(source,str) or not source.strip(): raise ErreurEvaluationGeneralisation("source_id_absent")
        if not isinstance(construction,str) or not construction.strip(): raise ErreurEvaluationGeneralisation("construction_id_absent")
        ids.add(cid); result[cid] = item
    return result

def _valider_predictions(predictions: Iterable[Mapping[str, Any]], ids_attendus: set[str]) -> dict:
    result = {}
    for item in predictions:
        if not isinstance(item, Mapping): raise ErreurEvaluationGeneralisation("prediction_invalide")
        if set(item.keys()) != CHAMPS_PREDICTION: raise ErreurEvaluationGeneralisation("champs_prediction_non_conformes")
        cid = item.get("case_id")
        if not isinstance(cid,str) or cid not in ids_attendus: raise ErreurEvaluationGeneralisation("prediction_inconnue")
        if cid in result: raise ErreurEvaluationGeneralisation("prediction_dupliquee")
        abst = item.get("abstention")
        if type(abst) is not bool: raise ErreurEvaluationGeneralisation("abstention_booleenne_requise")
        pred = item.get("prediction")
        motif = item.get("motif_abstention")
        if abst:
            if pred is not None: raise ErreurEvaluationGeneralisation("prediction_et_abstention_simultanees")
            if not isinstance(motif,str) or not motif.strip(): raise ErreurEvaluationGeneralisation("motif_abstention_requis")
        else:
            if not isinstance(pred,str) or not pred: raise ErreurEvaluationGeneralisation("prediction_non_abstenue_invalide")
            if motif is not None: raise ErreurEvaluationGeneralisation("motif_interdit_sans_abstention")
        result[cid] = item
    missing = ids_attendus - set(result)
    if missing: raise ErreurEvaluationGeneralisation("predictions_manquantes")
    return result

def _mesures(cas: list[Mapping[str, Any]], preds: Mapping[str, Mapping[str, Any]]) -> dict:
    total=len(cas); answered=0; correct=0; errors=0; abstentions=0
    strata=defaultdict(list); sources=defaultdict(list); constructions=defaultdict(list)
    for c in cas:
        p=preds[c["case_id"]]
        row={"correct":False,"answered":not p["abstention"],"error":False}
        if p["abstention"]: abstentions+=1
        else:
            answered+=1
            row["correct"]=p["prediction"]==c["attendu"]
            row["error"]=not row["correct"]
            correct+=int(row["correct"]); errors+=int(row["error"])
        strata[c["stratum"]].append(row)
        sources[c["source_id"]].append(row)
        constructions[c["construction_id"]].append(row)
    def aggregate(rows):
        n=len(rows); a=sum(x["answered"] for x in rows); c=sum(x["correct"] for x in rows)
        return {"cas":n,"reponses":a,"abstentions":n-a,"exactitude_tous_cas":_taux(c,n),
                "couverture":_taux(a,n),"exactitude_sur_reponses":_taux(c,a),
                "erreurs_affirmees":sum(x["error"] for x in rows),
                "intervalle_wilson_exactitude_tous_cas":_wilson(c,n)}
    return {
        "global":aggregate([{"correct":preds[c["case_id"]]["prediction"]==c["attendu"] if not preds[c["case_id"]]["abstention"] else False,
                             "answered":not preds[c["case_id"]]["abstention"],
                             "error":not preds[c["case_id"]]["abstention"] and preds[c["case_id"]]["prediction"]!=c["attendu"]} for c in cas]),
        "par_stratum":{k:aggregate(v) for k,v in sorted(strata.items())},
        "par_source":{k:aggregate(v) for k,v in sorted(sources.items())},
        "par_construction":{k:aggregate(v) for k,v in sorted(constructions.items())},
        "nombre_erreurs_affirmees":errors,"nombre_abstentions":abstentions,
        "nombre_reponses":answered,"nombre_reponses_correctes":correct,
    }

def evaluer_generalisation(
    manifeste_val: Iterable[Mapping[str, Any]],
    predictions: Iterable[Mapping[str, Any]],
    *,
    empreinte_paquet_val_attendue: str,
    empreinte_paquet_val_fournie: str,
    baseline_majoritaire_train: str | None = None,
) -> dict:
    """Score les sorties d'un moteur sans exposer les attendus au moteur."""
    if not isinstance(empreinte_paquet_val_attendue,str) or len(empreinte_paquet_val_attendue)!=64:
        raise ErreurEvaluationGeneralisation("empreinte_val_attendue_invalide")
    if empreinte_paquet_val_fournie != empreinte_paquet_val_attendue:
        raise ErreurEvaluationGeneralisation("empreinte_paquet_val_non_conforme")
    cas_map=_valider_manifest(list(manifeste_val))
    preds=_valider_predictions(list(predictions),set(cas_map))
    ordered=[cas_map[k] for k in sorted(cas_map)]
    metrics=_mesures(ordered,preds)
    if baseline_majoritaire_train is not None and (not isinstance(baseline_majoritaire_train,str) or not baseline_majoritaire_train):
        raise ErreurEvaluationGeneralisation("baseline_majoritaire_invalide")
    baseline=None
    if baseline_majoritaire_train is not None:
        n=len(ordered); good=sum(1 for c in ordered if c["attendu"]==baseline_majoritaire_train)
        baseline={"classe_apprise_sur_train":baseline_majoritaire_train,"exactitude_tous_cas":_taux(good,n),
                  "intervalle_wilson_exactitude":_wilson(good,n)}
    body={
      "schema":SCHEMA_P94,
      "empreinte_manifeste_val":_empreinte(ordered),
      "empreinte_predictions":_empreinte([preds[k] for k in sorted(preds)]),
      "empreinte_paquet_val":empreinte_paquet_val_attendue,
      "nombre_cas":len(ordered),
      "mesures":metrics,
      "baseline_majoritaire_train":baseline,
      "separation_attendus": "ATTENDUS_UTILISES_PAR_LE_SCORER_SEULEMENT",
      "decision_automatique":None,
      "qualification":"EVALUATION_DE_GENERALISATION_SUR_PAQUET_VAL; PAS_PREUVE_DE_COMPREHENSION",
      "limites":[
        "La validité des strates et des attendus dépend du dépositaire indépendant du paquet VAL.",
        "L'intervalle de Wilson suppose des observations binomiales et ne corrige pas la dépendance entre cas.",
        "Les cas d'une même source ou construction peuvent être corrélés ; les ventilations rendent cette concentration visible.",
        "La comparaison est invalide si le moteur a eu accès aux attendus ou au contenu caché du paquet VAL.",
        "Un bon score ne démontre pas à lui seul une compréhension générale du français."
      ]
    }
    return {**body,"empreinte_rapport_sha256":_empreinte(body)}

def verifier_rapport_generalisation(rapport: object) -> bool:
    if not isinstance(rapport,dict): raise ErreurEvaluationGeneralisation("rapport_objet_requis")
    fp=rapport.get("empreinte_rapport_sha256")
    if not isinstance(fp,str) or len(fp)!=64: raise ErreurEvaluationGeneralisation("empreinte_rapport_absente")
    body={k:v for k,v in rapport.items() if k!="empreinte_rapport_sha256"}
    try: actual=_empreinte(body)
    except (TypeError,ValueError) as exc: raise ErreurEvaluationGeneralisation("rapport_non_canonicalisable") from exc
    if actual!=fp: raise ErreurEvaluationGeneralisation("empreinte_rapport_non_conforme")
    if rapport.get("schema")!=SCHEMA_P94: raise ErreurEvaluationGeneralisation("schema_inconnu")
    if rapport.get("decision_automatique") is not None: raise ErreurEvaluationGeneralisation("decision_automatique_interdite")
    return True
