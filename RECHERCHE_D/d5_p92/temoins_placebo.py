# -*- coding: utf-8 -*-
"""D5-P92 — témoins placebo : permuter l'ordre des tokens dans chaque phrase."""
from __future__ import annotations
from pathlib import Path
from typing import Any, Iterable, Mapping
import hashlib, json, random, sys

_D5 = Path(__file__).resolve().parent.parent / "d5_p89"
if str(_D5) not in sys.path: sys.path.insert(0, str(_D5))
from dossier_confrontation import construire_dossier_confrontation, verifier_dossier_confrontation, ErreurDossierConfrontation

SCHEMA_P92 = "MEC-LLM-D5-P92-1"

class ErreurTemoinsPlacebo(ValueError):
    pass

def _canonique(x: Any) -> bytes:
    return json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")

def _hash(x: Any) -> str:
    return hashlib.sha256(_canonique(x)).hexdigest()

def _comparaisons(dossier: Mapping[str, Any]) -> dict:
    raw = dossier.get("comparaison_p88", {}).get("comparaisons")
    if not isinstance(raw, list): raise ErreurTemoinsPlacebo("comparaisons_p88_absentes")
    result = {}
    for c in raw:
        if not isinstance(c, Mapping): raise ErreurTemoinsPlacebo("comparaison_invalide")
        a, b = c.get("hypothese_a"), c.get("hypothese_b")
        if not isinstance(a, str) or not isinstance(b, str): raise ErreurTemoinsPlacebo("paire_invalide")
        key = tuple(sorted((a,b)))
        if key in result: raise ErreurTemoinsPlacebo("paire_dupliquee")
        result[key] = {"statut": c.get("statut"), "dominante": c.get("hypothese_dominante_exploratoire")}
    return result

def _corpus_placebo(documents: list[Mapping[str, Any]], seed: int) -> list[dict]:
    output = []
    for doc in documents:
        phrases = doc["phrases"]
        transformed = []
        for i, phrase in enumerate(phrases):
            tokens = phrase.split()
            if len(tokens) < 2: raise ErreurTemoinsPlacebo("phrase_moins_de_deux_tokens")
            derived = int(hashlib.sha256(f"{seed}\0{doc['document_id']}\0{i}".encode()).hexdigest()[:16], 16)
            rng = random.Random(derived)
            shuffled = tokens[:]
            rng.shuffle(shuffled)
            if shuffled == tokens and len(set(tokens)) > 1: shuffled = shuffled[1:] + shuffled[:1]
            transformed.append(" ".join(shuffled))
        clone = dict(doc); clone["phrases"] = transformed; output.append(clone)
    return output

def analyser_temoins_placebo(
    hypotheses: Iterable[Mapping[str, Any]], documents_evaluation: Iterable[Mapping[str, Any]],
    *, nombre_temoins: int = 19, graine: int = 9201,
    repetitions_permutation_p87: int = 99, support_documents_minimal: int = 2,
    seuil_alpha: float = 0.05,
) -> dict:
    hs, docs = list(hypotheses), list(documents_evaluation)
    if len(hs) < 2: raise ErreurTemoinsPlacebo("deux_hypotheses_minimum")
    if len(docs) < 2: raise ErreurTemoinsPlacebo("deux_documents_minimum")
    if type(nombre_temoins) is not int or nombre_temoins < 19: raise ErreurTemoinsPlacebo("19_temoins_minimum")
    if type(graine) is not int: raise ErreurTemoinsPlacebo("graine_entiere_requise")
    if type(repetitions_permutation_p87) is not int or repetitions_permutation_p87 < 1: raise ErreurTemoinsPlacebo("repetitions_p87_invalides")
    if type(support_documents_minimal) is not int or support_documents_minimal < 1: raise ErreurTemoinsPlacebo("support_minimal_invalide")
    if not isinstance(seuil_alpha, (int,float)) or not 0 < seuil_alpha < 1: raise ErreurTemoinsPlacebo("alpha_invalide")
    ids = []
    for d in docs:
        if not isinstance(d, Mapping): raise ErreurTemoinsPlacebo("document_invalide")
        did, phrases = d.get("document_id"), d.get("phrases")
        if not isinstance(did,str) or not did.strip() or did in ids: raise ErreurTemoinsPlacebo("identifiant_document_absent_ou_duplique")
        if not isinstance(phrases,list) or not phrases or any(not isinstance(p,str) or len(p.split()) < 2 for p in phrases):
            raise ErreurTemoinsPlacebo("phrases_absentes_ou_invalides")
        ids.append(did)
    try:
        observed = construire_dossier_confrontation(hs, docs, repetitions_permutation=repetitions_permutation_p87, graine=graine, support_documents_minimal=support_documents_minimal)
        verifier_dossier_confrontation(observed)
    except ErreurDossierConfrontation as exc: raise ErreurTemoinsPlacebo(f"corpus_observe_invalide:{exc}") from exc
    observed_pairs = _comparaisons(observed)
    controls, control_pairs = [], {}
    for i in range(nombre_temoins):
        control_seed = graine + i + 1
        placebo = _corpus_placebo(docs, control_seed)
        try:
            dossier = construire_dossier_confrontation(hs, placebo, repetitions_permutation=repetitions_permutation_p87, graine=control_seed, support_documents_minimal=support_documents_minimal)
            verifier_dossier_confrontation(dossier)
        except ErreurDossierConfrontation as exc: raise ErreurTemoinsPlacebo(f"temoin_{i+1}_invalide:{exc}") from exc
        pairs = _comparaisons(dossier)
        controls.append({"index": i+1, "graine": control_seed, "empreinte_corpus": dossier["corpus_evaluation"]["empreinte_sha256"], "empreinte_dossier_p89": dossier["empreinte_dossier_sha256"]})
        control_pairs[i+1] = pairs
    summary = []
    for pair, obs in sorted(observed_pairs.items()):
        same = sum(1 for i in range(1, nombre_temoins+1) if control_pairs[i].get(pair, {}).get("dominante") == obs["dominante"] and obs["dominante"] is not None)
        p_emp = (1 + same)/(1 + nombre_temoins) if obs["dominante"] is not None else 1.0
        status = "SIGNAL_OBSERVE_RARE_DANS_TEMOINS_PLACEBO" if obs["dominante"] is not None and p_emp <= seuil_alpha else "AUCUNE_DOMINANTE_OBSERVEE" if obs["dominante"] is None else "SIGNAL_NON_DISTINGUE_DES_TEMOINS_PLACEBO"
        summary.append({"hypothese_a":pair[0],"hypothese_b":pair[1],"statut_observe_p88":obs["statut"],"dominante_observee":obs["dominante"],"temoins_avec_meme_dominante":same,"nombre_temoins":nombre_temoins,"p_empirique_placebo":round(p_emp,6),"seuil_alpha":seuil_alpha,"statut_placebo":status})
    body = {
        "schema": SCHEMA_P92,
        "configuration":{"nombre_temoins":nombre_temoins,"graine":graine,"repetitions_permutation_p87":repetitions_permutation_p87,"support_documents_minimal":support_documents_minimal,"seuil_alpha":seuil_alpha,"temoin":"permutation_tokens_dans_chaque_phrase"},
        "corpus_observe":{"empreinte_dossier_p89":observed["empreinte_dossier_sha256"],"empreinte_corpus":observed["corpus_evaluation"]["empreinte_sha256"],"identifiants_documents":sorted(ids)},
        "temoins":controls,"synthese":summary,"decision_automatique":None,"interpretation_semantique":None,
        "limites":["Le placebo conserve les fréquences de tokens par phrase mais détruit leur ordre.","Il ne neutralise pas les biais de sélection, de provenance, de longueur ou d'annotation.","Un signal rare dans ces témoins ne prouve ni vérité ni compréhension linguistique.","Avec 19 témoins, la résolution minimale de p empirique est 0,05.","Les témoins synthétiques ne sont pas des sources naturelles indépendantes."]
    }
    return {**body,"empreinte_placebo_sha256":_hash(body)}

def verifier_temoins_placebo(rapport: object) -> bool:
    if not isinstance(rapport,dict): raise ErreurTemoinsPlacebo("rapport_objet_requis")
    fp=rapport.get("empreinte_placebo_sha256")
    if not isinstance(fp,str) or len(fp)!=64: raise ErreurTemoinsPlacebo("empreinte_absente_ou_invalide")
    body={k:v for k,v in rapport.items() if k!="empreinte_placebo_sha256"}
    try: calculated=_hash(body)
    except (TypeError,ValueError) as exc: raise ErreurTemoinsPlacebo("rapport_non_canonicalisable") from exc
    if calculated!=fp: raise ErreurTemoinsPlacebo("empreinte_non_conforme")
    if rapport.get("schema")!=SCHEMA_P92: raise ErreurTemoinsPlacebo("schema_inconnu")
    config=rapport.get("configuration")
    if not isinstance(config,Mapping): raise ErreurTemoinsPlacebo("configuration_invalide")
    n=config.get("nombre_temoins")
    if type(n) is not int or n<19 or not isinstance(rapport.get("temoins"),list) or len(rapport["temoins"])!=n:
        raise ErreurTemoinsPlacebo("nombre_temoins_invalide")
    if rapport.get("decision_automatique") is not None: raise ErreurTemoinsPlacebo("decision_automatique_interdite")
    return True
