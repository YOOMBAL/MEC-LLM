# -*- coding: utf-8 -*-
"""MEC-LLM D5-P01 — abstraction typée et transfert structurel."""
from __future__ import annotations
from dataclasses import dataclass, field, asdict
from typing import Any, Mapping, Sequence
import hashlib, json
class ErreurAbstraction(ValueError): pass
@dataclass(frozen=True)
class Variable:
    nom: str
    type: str
@dataclass(frozen=True)
class Atome:
    predicat: str
    arguments: tuple[str, ...]
@dataclass(frozen=True)
class RegleAbstraite:
    identifiant: str
    variables: tuple[Variable, ...]
    premisses: tuple[Atome, ...]
    conclusion: Atome
    preconditions: tuple[str, ...] = ()
    exceptions: tuple[str, ...] = ()
    contre_exemples: tuple[str, ...] = ()
    domaines_valides: tuple[str, ...] = ()
    provenance: tuple[str, ...] = ()
    version: str = "D5-P01"
    confiance_declarative: float = 0.0
    def __post_init__(self):
        if not self.identifiant.strip(): raise ErreurAbstraction("identifiant obligatoire")
        if not self.variables or not self.premisses: raise ErreurAbstraction("variables et prémisses obligatoires")
        if not 0 <= self.confiance_declarative <= 1: raise ErreurAbstraction("confiance hors [0,1]")
        noms=[v.nom for v in self.variables]
        if len(noms)!=len(set(noms)): raise ErreurAbstraction("variables dupliquées")
        types={v.nom:v.type for v in self.variables}
        for a in (*self.premisses,self.conclusion):
            for arg in a.arguments:
                if arg not in types: raise ErreurAbstraction(f"variable non déclarée : {arg}")
        if not self.domaines_valides: raise ErreurAbstraction("domaine de validité explicite obligatoire")
        if not self.provenance: raise ErreurAbstraction("provenance obligatoire")
@dataclass(frozen=True)
class FaitStructure:
    atome: Atome
    types_arguments: Mapping[str,str]
    source: str
    statut: str = "hypothese"
    domaine: str = "inconnu"
@dataclass
class ResultatTransfert:
    statut: str
    regle: str
    correspondance: dict[str,str] = field(default_factory=dict)
    conclusion_candidate: dict[str,Any] | None = None
    raisons: list[str] = field(default_factory=list)
    statut_epistemique: str = "hypothese"
    confiance_max: float = 0.0
def _canon(obj): return json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(",",":"))
def empreinte_regle(regle): return hashlib.sha256(_canon(asdict(regle)).encode("utf-8")).hexdigest()
def _unifier(atome,fait,regle,liaison):
    if atome.predicat!=fait.atome.predicat or len(atome.arguments)!=len(fait.atome.arguments): return False
    types={v.nom:v.type for v in regle.variables}
    for var,valeur in zip(atome.arguments,fait.atome.arguments):
        if fait.types_arguments.get(valeur)!=types[var]: return False
        if var in liaison and liaison[var]!=valeur: return False
        liaison[var]=valeur
    return True
def proposer_transfert(regle:RegleAbstraite,faits:Sequence[FaitStructure],domaine_cible:str,
                       conditions_presentes:Sequence[str]=(),exceptions_presentes:Sequence[str]=()):
    refus=[]
    if domaine_cible not in regle.domaines_valides: refus.append("domaine_hors_validite")
    manq=sorted(set(regle.preconditions)-set(conditions_presentes))
    if manq: refus.append("preconditions_manquantes:"+",".join(manq))
    exc=sorted(set(regle.exceptions)&set(exceptions_presentes))
    if exc: refus.append("exception_active:"+",".join(exc))
    if refus: return ResultatTransfert("REFUS",regle.identifiant,raisons=refus)
    liaison={}; utilises=set()
    for premisse in regle.premisses:
        ok=False
        for i,fait in enumerate(faits):
            if i in utilises: continue
            essai=dict(liaison)
            if _unifier(premisse,fait,regle,essai):
                liaison=essai;utilises.add(i);ok=True;break
        if not ok: return ResultatTransfert("REFUS",regle.identifiant,liaison,raisons=["premisse_absente_ou_types_incompatibles"])
    raisons=(["au_moins_une_premisse_non_validee"] if any(faits[i].statut!="validee" for i in utilises)
             else ["premisses_declarees_validees; verification externe encore requise"])
    return ResultatTransfert("CANDIDAT_A_VERIFIER",regle.identifiant,liaison,
        {"predicat":regle.conclusion.predicat,"arguments":[liaison[x] for x in regle.conclusion.arguments],
         "domaine":domaine_cible,"empreinte_regle":empreinte_regle(regle)},
        raisons,"hypothese",min(.4,regle.confiance_declarative))
def serialiser_resultat(resultat): return asdict(resultat)
