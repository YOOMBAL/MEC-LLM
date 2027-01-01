# -*- coding: utf-8 -*-
"""D5-P93 — audit descriptif de concentration des sources documentaires."""
from __future__ import annotations
from itertools import combinations
from typing import Any, Iterable, Mapping
from urllib.parse import urlparse
import hashlib, json

SCHEMA_P93 = "MEC-LLM-D5-P93-1"

class ErreurDiversiteSources(ValueError):
    pass

def _canonique(x: Any) -> bytes:
    return json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")

def _racine_url(value: str | None) -> str | None:
    if not isinstance(value, str) or not value.strip(): return None
    parsed = urlparse(value.strip())
    if parsed.scheme not in ("http","https") or not parsed.hostname: return None
    return parsed.hostname.casefold().removeprefix("www.")

def _racines(parent: dict[str,str], x: str) -> str:
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x

def auditer_diversite_sources(
    documents: Iterable[Mapping[str, Any]], *, seuil_concentration: float = 0.5
) -> dict:
    docs = list(documents)
    if len(docs) < 2: raise ErreurDiversiteSources("deux_documents_minimum")
    if not isinstance(seuil_concentration,(int,float)) or not 0 < seuil_concentration <= 1:
        raise ErreurDiversiteSources("seuil_concentration_invalide")
    ids, meta = [], {}
    for d in docs:
        if not isinstance(d, Mapping): raise ErreurDiversiteSources("document_invalide")
        did = d.get("document_id")
        if not isinstance(did,str) or not did.strip() or did in meta:
            raise ErreurDiversiteSources("identifiant_absent_ou_duplique")
        creator = d.get("createur")
        if creator is not None and (not isinstance(creator,str) or not creator.strip()):
            raise ErreurDiversiteSources("createur_invalide")
        url = d.get("source_url")
        if url is not None and _racine_url(url) is None:
            raise ErreurDiversiteSources("url_source_invalide")
        meta[did] = {"createur": creator.strip().casefold() if isinstance(creator,str) else None,
                     "hote": _racine_url(url)}
        ids.append(did)
    parent = {x:x for x in ids}
    for a,b in combinations(ids,2):
        ma,mb=meta[a],meta[b]
        meme_createur=bool(ma["createur"] and ma["createur"]==mb["createur"])
        meme_hote=bool(ma["hote"] and ma["hote"]==mb["hote"])
        if meme_createur or meme_hote:
            ra,rb=_racines(parent,a),_racines(parent,b)
            if ra!=rb: parent[rb]=ra
    groupes={}
    for did in ids: groupes.setdefault(_racines(parent,did),[]).append(did)
    groupes_tries=sorted((sorted(v) for v in groupes.values()),key=lambda v:(v[0],len(v)))
    tailles=[len(g) for g in groupes_tries]
    n=len(docs)
    parts=[x/n for x in tailles]
    hhi=sum(x*x for x in parts)
    inconnus=sum(1 for x in ids if meta[x]["createur"] is None and meta[x]["hote"] is None)
    max_part=max(parts)
    if len(groupes_tries)<2:
        statut="UNE_SEULE_COMPOSANTE_DE_SOURCE_DETECTEE"
    elif max_part>=seuil_concentration:
        statut="CONCENTRATION_DE_SOURCE_A_EXAMINER"
    elif inconnus:
        statut="METADONNEES_SOURCE_INCOMPLETES"
    else:
        statut="DIVERSITE_DESCRIPTRICE_DES_SOURCES"
    body={
      "schema":SCHEMA_P93,
      "nombre_documents":n,
      "nombre_composantes_dependance_potentielle":len(groupes_tries),
      "groupes_documents":groupes_tries,
      "taille_groupe_maximal":max(tailles),
      "part_groupe_maximal":round(max_part,6),
      "indice_concentration_hhi":round(hhi,6),
      "nombre_documents_sans_createur_ni_hote":inconnus,
      "details_sources":{k:v for k,v in sorted(meta.items())},
      "statut":statut,
      "independance_reelle_certifiee":False,
      "decision_automatique_exclusion":None,
      "limites":[
        "Même créateur ou même hôte indique une dépendance potentielle, pas une dépendance certaine.",
        "Des éditeurs distincts peuvent partager un hôte ; un même éditeur peut publier sur plusieurs hôtes.",
        "Les sources communes indirectes et les reprises de contenu ne sont pas détectées ici.",
        "Une composante distincte ne prouve pas l'indépendance intellectuelle ou éditoriale.",
        "Les métadonnées absentes ne doivent jamais être interprétées comme une preuve d'indépendance."
      ]
    }
    return {**body,"empreinte_source_sha256":hashlib.sha256(_canonique(body)).hexdigest()}

def verifier_diversite_sources(rapport: object) -> bool:
    if not isinstance(rapport,dict): raise ErreurDiversiteSources("rapport_objet_requis")
    fp=rapport.get("empreinte_source_sha256")
    if not isinstance(fp,str) or len(fp)!=64: raise ErreurDiversiteSources("empreinte_absente_ou_invalide")
    body={k:v for k,v in rapport.items() if k!="empreinte_source_sha256"}
    try: actual=hashlib.sha256(_canonique(body)).hexdigest()
    except (TypeError,ValueError) as exc: raise ErreurDiversiteSources("rapport_non_canonicalisable") from exc
    if actual!=fp: raise ErreurDiversiteSources("empreinte_non_conforme")
    if rapport.get("schema")!=SCHEMA_P93: raise ErreurDiversiteSources("schema_inconnu")
    if rapport.get("independance_reelle_certifiee") is not False: raise ErreurDiversiteSources("certification_indue")
    if rapport.get("decision_automatique_exclusion") is not None: raise ErreurDiversiteSources("exclusion_automatique_interdite")
    return True
