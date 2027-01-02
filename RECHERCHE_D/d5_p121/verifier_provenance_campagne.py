# -*- coding: utf-8 -*-
"""D5-P121 — liaison stricte entre cas d'évaluation et registre P73."""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
from typing import Any
ROOT=Path(__file__).resolve().parents[2]
P73=ROOT/"RECHERCHE_D"/"d5_p73"
if str(P73) not in sys.path: sys.path.insert(0,str(P73))
from registre_provenance import ErreurRegistreProvenance, verifier_registre
SCHEMA="MEC-LLM-D5-P121-v1"
class ErreurP121(ValueError): pass
def lire_registre_verifie(path):
    try:
        raw=Path(path).read_bytes(); obj=json.loads(raw.decode("utf-8"))
    except (OSError,UnicodeDecodeError,json.JSONDecodeError) as exc:
        raise ErreurP121("REGISTRE_ILLISIBLE_OU_JSON_INVALIDE") from exc
    try: verifier_registre(obj)
    except ErreurRegistreProvenance as exc: raise ErreurP121("REGISTRE_P73_REFUSE:"+str(exc)) from exc
    return obj,hashlib.sha256(raw).hexdigest()
def verifier_cas_contre_registre(cases,registre):
    try: verifier_registre(registre)
    except ErreurRegistreProvenance as exc: raise ErreurP121("REGISTRE_P73_REFUSE:"+str(exc)) from exc
    docs={d["document_id"]:d for d in registre["documents"]}; mapping={}
    for case in cases:
        cid=case.get("case_id"); did=case.get("document_id")
        if not isinstance(cid,str) or not cid.strip(): raise ErreurP121("CASE_ID_INVALIDE")
        if not isinstance(did,str) or not did.strip(): raise ErreurP121("DOCUMENT_ID_ABSENT:"+cid)
        doc=docs.get(did.strip())
        if doc is None: raise ErreurP121("DOCUMENT_ABSENT_DU_REGISTRE:"+did)
        if doc["partition"]!="TEST": raise ErreurP121("DOCUMENT_TRAIN_INTERDIT_EN_EVALUATION:"+did)
        mapping[cid]=did.strip()
    if len(mapping)!=len(cases): raise ErreurP121("MAPPING_CASE_DOCUMENT_INCOMPLET")
    canonical=json.dumps(registre,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode("utf-8")
    return {"schema":SCHEMA,"status":"VERIFIED","registry_schema":registre["schema"],
      "registry_sha256":hashlib.sha256(canonical).hexdigest(),
      "registry_manifest_sha256":registre["empreinte_manifeste_sha256"],
      "case_count":len(cases),"distinct_document_count":len(set(mapping.values())),
      "case_to_document":mapping,"all_documents_from_p71_test":True,
      "source_text_read_by_p121":False,"rights_legal_validity_certified":False}
def verifier_fichier_cas(cases,path):
    registre,file_hash=lire_registre_verifie(path); report=verifier_cas_contre_registre(cases,registre)
    report["registry_file_sha256"]=file_hash
    return report,file_hash
