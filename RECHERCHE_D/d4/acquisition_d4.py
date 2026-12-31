# -*- coding: utf-8 -*-
"""D4 — CHAÎNE D'ACQUISITION DE CONNAISSANCES DEPUIS DES TEXTES FRANÇAIS.

TEXTE → SEGMENTATION → ANALYSE H1 (verrouillé, empreinte 8859c67bfc69c2d1)
→ REPRÉSENTATION STRUCTURÉE → EXTRACTION DE CANDIDATS → MÉMOIRE e1
→ RELATIONS e2 (associations seulement) → INCONNUES/QUESTIONS e3.

RÈGLES ÉPISTÉMIQUES (mandat) :
- une information extraite d'un texte n'est JAMAIS un fait vérifié : niveau
  « rapportee », statut e1 « hypothese », confiance ≤ 0.5 ;
- une causalité extraite reste une candidate (association ≠ causalité) ;
- une règle conditionnelle reste une hypothèse de règle (jamais appliquée) ;
- les termes hors lexique → niveau « inconnue » (registre + e3, jamais e1-fait) ;
- les affirmations non vérifiables → niveau « non_verifiable » (jamais un fait) ;
- les contradictions sont CONSERVÉES (deux côtés gardés, jamais résolues
  automatiquement) ; la validation éventuelle relève d'e5/e4/e6, hors D4.
Chaque candidat porte : identifiant, texte source, emplacement, représentation,
provenance, date d'acquisition, statut épistémique, règles d'extraction,
incertitudes, contradictions, historique.
"""
import datetime
import json
import os
import re
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
D2 = os.path.join(BASE, "..", "d2")
ESPACE = os.path.join(BASE, "..", "..", "ESPACE_EXP_E")
_cwd = os.getcwd()
os.chdir(D2)                                   # lexique chargé relatif à d2
sys.path.insert(0, D2)
sys.path.insert(0, ESPACE)
from prototypes_d2 import H1                   # noqa: E402  (front-end scellé)
from memoire_connaissances_e1 import MemoireConnaissances  # noqa: E402
from questions_hypotheses_e3 import MoteurQuestionsHypotheses  # noqa: E402
os.chdir(_cwd)

EMPREINTE_MOTEUR = "8859c67bfc69c2d1"
CONFIANCE_RAPPORTEE = 0.4
CONFIANCE_INCOMPLETE = 0.2
CONFIANCE_REGLE = 0.3

_Frag = re.compile(r"^(FAIT|NEGATION|PROPRIETE|CAUSE_CANDIDATE|REGLE_CANDIDATE|"
                   r"QUESTION|INCONNU|OBJET|TEMPORALITE|RELATION|AMBIGU): (.+)$")


def segmenter(texte):
    """Segmente en phrases en conservant les offsets (début, fin)."""
    phrases = []
    for m in re.finditer(r"[^.!?]+[.!?]?", texte):
        phrases.append({"texte": m.group(0).strip(),
                        "debut": m.start(), "fin": m.end()})
    return [p for p in phrases if p["texte"]]


def analyser(phrase):
    """Analyse grammaticale H1 → représentation structurée (fragments)."""
    return H1(phrase)


def _niveau_et_confiance(frag, reste):
    """Statut épistémique par type de fragment — JAMAIS de fait validé ici."""
    if frag == "FAIT":
        # argument x ou INCONNU porté par l'assertion → assertion incomplète
        if "(x)" in reste or ",x)" in reste:
            return "incomplete", CONFIANCE_INCOMPLETE, ["argument non résolu (x)"]
        return "rapportee", CONFIANCE_RAPPORTEE, []
    if frag == "NEGATION":
        return "rapportee", CONFIANCE_RAPPORTEE, ["négation explicite — jamais un fait"]
    if frag == "PROPRIETE":
        return "rapportee", CONFIANCE_RAPPORTEE, []
    if frag == "CAUSE_CANDIDATE":
        return "rapportee", CONFIANCE_RAPPORTEE, \
            ["association ≠ causalité — candidate, preuve unique, jamais validée"]
    if frag == "REGLE_CANDIDATE":
        return "hypothese", CONFIANCE_REGLE, \
            ["règle candidate — jamais appliquée sans validation e5"]
    if frag in ("INCONNU",):
        return "inconnue", None, ["terme hors lexique — conservé, jamais inventé"]
    if frag in ("AMBIGU",):
        return "incomplete", CONFIANCE_INCOMPLETE, ["deux lectures concurrentes — aucun choix"]
    return None, None, []                       # OBJET/TEMPORALITE/RELATION : contexte


def extraire_candidats(doc, phrases, reps, compteur):
    """Extraction des candidats avec la traçabilité complète exigée.
    compteur : dict partagé {"n": int} — les identifiants sont uniques sur
    TOUTE l'exécution d'acquisition (jamais par document)."""
    candidats = []
    for pi, (ph, rep) in enumerate(zip(phrases, reps)):
        contexte_tempo = [r.split(": ", 1)[1] for r in rep["fragments"]
                          if r.startswith("TEMPORALITE: ")]
        for frag in rep["fragments"]:
            m = _Frag.match(frag)
            if not m:
                continue
            t, reste = m.group(1), m.group(2)
            if t in ("OBJET", "TEMPORALITE", "RELATION"):
                continue                        # portés par les assertions
            niveau, conf, incert = _niveau_et_confiance(t, reste)
            if niveau is None:
                continue
            compteur["n"] += 1
            seq = compteur["n"]
            candidats.append({
                "id_candidat": "C-%04d" % seq,
                "texte_source": ph["texte"],
                "emplacement": {"document": doc["id"], "phrase": pi,
                                "debut": ph["debut"], "fin": ph["fin"]},
                "representation": {"type_fragment": t, "contenu": reste},
                "provenance": {
                    "document": doc["id"], "date_document": doc.get("date"),
                    "titre_document": doc.get("titre"),
                    "span_justification": rep.get("justif", {}).get(frag, ph["texte"]),
                    "version_moteur": EMPREINTE_MOTEUR,
                    "regles_extraction": _regles(t, reste, ph["texte"])},
                "date_acquisition": datetime.datetime.now(
                    datetime.timezone.utc).isoformat(timespec="seconds"),
                "statut_epistemique": {"niveau": niveau,
                                       "statut_e1": ("hypothese" if niveau in
                                                     ("rapportee", "hypothese", "incomplete")
                                                     else None)},
                "confiance": conf,
                "temporalites": contexte_tempo,
                "incertitudes": incert,
                "contradictions": [],
                "historique_validation": [{"horodatage": datetime.datetime.now(
                    datetime.timezone.utc).isoformat(timespec="seconds"),
                    "operation": "acquisition", "niveau": niveau}]})
    return candidats


def _regles(t, reste, texte):
    """Règles d'extraction appliquées (traçabilité du procédé)."""
    r = ["analyse_H1(%s)" % EMPREINTE_MOTEUR, "fragment_%s" % t]
    if re.search(r"\bn['’]?(a|ont)\s+pas\b|\baucun", texte, re.I):
        r.append("negation_detectee")
    if re.search(r"\bsi\b", texte, re.I):
        r.append("condition_si")
    if re.search(r"parce que|car |puisqu'", texte, re.I):
        r.append("causalite_exprimee")
    if " a eu lieu" in texte:
        r.append("nominalisation_avoir_lieu")
    return r


def _cle_assertion(representation):
    """Clé d'identité d'une assertion (pour contradictions et fusion)."""
    c = representation["contenu"]
    return representation["type_fragment"] + ":" + c


def acquerir(documents):
    """Chaîne complète : acquisition d'un lot de documents datés."""
    e1 = MemoireConnaissances()
    e3 = MoteurQuestionsHypotheses(e1)
    registre, eid_par_candidat = [], {}
    idn = 0
    compteur = {"n": 0}

    for doc in documents:
        phrases = segmenter(doc["texte"])
        reps = [analyser(p["texte"]) for p in phrases]
        candidats = extraire_candidats(doc, phrases, reps, compteur)
        # entrées e1 + inconnues e3
        for c in candidats:
            niv = c["statut_epistemique"]["niveau"]
            if niv == "inconnue":
                idn += 1
                try:
                    e3.declarer_inconnue(c["representation"]["contenu"],
                                         raison="terme hors lexique (document %s)"
                                                % doc["id"], priorite=0.5)
                except Exception as exc:
                    c["incertitudes"].append("e3: %s" % exc)
                continue
            if niv == "non_verifiable":
                continue                    # registre seul, jamais e1
            contenu = {"fragment": "%s: %s" % (c["representation"]["type_fragment"],
                                               c["representation"]["contenu"]),
                       "document": doc["id"], "date_document": doc.get("date"),
                       "temporalites": c["temporalites"]}
            try:
                eid = e1.ajouter("fait" if c["representation"]["type_fragment"]
                                 in ("FAIT", "NEGATION", "PROPRIETE") else
                                 ("regle" if c["representation"]["type_fragment"]
                                  == "REGLE_CANDIDATE" else "relation"),
                                 contenu,
                                 source="%s (%s) « %s »" % (doc.get("titre", doc["id"]),
                                                            doc.get("date", "?"),
                                                            c["texte_source"][:60]),
                                 confiance=c["confiance"], statut="hypothese")
                eid_par_candidat[c["id_candidat"]] = eid
                c["statut_epistemique"]["e1_id"] = eid
            except Exception as exc:
                c["incertitudes"].append("e1: %s" % exc)
        registre.extend(candidats)

    # contradictions : même assertion affirmée et niée (toutes provenances)
    par_cle = {}
    for c in registre:
        if c["representation"]["type_fragment"] in ("FAIT", "NEGATION"):
            cle = _cle_assertion(c["representation"])
            par_cle.setdefault(cle.replace("FAIT:", "").replace("NEGATION:", ""),
                               []).append(c)
    contradictions = []
    for cle, groupe in par_cle.items():
        affirmes = [c for c in groupe if c["representation"]["type_fragment"] == "FAIT"]
        niaz = [c for c in groupe if c["representation"]["type_fragment"] == "NEGATION"]
        if affirmes and niaz:
            for a in affirmes:
                for n in niaz:
                    a["contradictions"].append(n["id_candidat"])
                    n["contradictions"].append(a["id_candidat"])
                    a["statut_epistemique"]["conflit"] = True
                    n["statut_epistemique"]["conflit"] = True
                    for c in (a, n):
                        c["historique_validation"].append({
                            "horodatage": datetime.datetime.now(
                                datetime.timezone.utc).isoformat(timespec="seconds"),
                            "operation": "contradiction_detectee",
                            "avec": (n if c is a else a)["id_candidat"],
                            "resolution": "AUCUNE — les deux côtés sont conservés"})
            contradictions.append({"cle": cle, "affirmations": [a["id_candidat"] for a in affirmes],
                                   "negations": [n["id_candidat"] for n in niaz],
                                   "documents": sorted({c["emplacement"]["document"]
                                                        for c in groupe})})
    # RELATIONS e2 — causalités extraites → ASSOCIATIONS candidates uniquement
    # (jamais CAUSALITE : aucun mécanisme vérifié à ce stade ; e5 décidera) ;
    # échecs de reliure consignés honnêtement, jamais masqués.
    relations_e2, e2_obj, e7_obj = [], None, None
    try:
        from relations_typees_e2 import MemoireRelations
        e2_obj = MemoireRelations(e1)
        for c in registre:
            if c["representation"]["type_fragment"] != "CAUSE_CANDIDATE":
                continue
            cause, effet = [s.strip() for s in
                            c["representation"]["contenu"].split(" -> ")]
            ids_c = [e["id"] for e in e1._entries.values()
                     if e["contenu"]["fragment"] == "FAIT: " + cause]
            ids_e = [e["id"] for e in e1._entries.values()
                     if e["contenu"]["fragment"] == "FAIT: " + effet]
            if ids_c and ids_e and ids_c[0] != ids_e[0]:
                try:
                    rid = e2_obj.ajouter("ASSOCIATION", ids_c[0], ids_e[0],
                                         preuves=[{"description":
                                                   "span : « %s »" % c["texte_source"],
                                                   "source": "document %s (%s)" % (
                                                       c["provenance"]["document"],
                                                       c["provenance"]["date_document"]),
                                                   "confiance": c["confiance"],
                                                   "date": c["provenance"]["date_document"]}],
                                         note="candidate issue de CAUSE_CANDIDATE — "
                                              "association ≠ causalité")
                    relations_e2.append({"relation": rid, "cause": cause,
                                         "effet": effet,
                                         "candidat": c["id_candidat"]})
                except Exception as exc:
                    c["incertitudes"].append("e2: %s" % exc)
            else:
                c["incertitudes"].append(
                    "e2: reliure incomplète (cause=%s effet=%s)" % (ids_c, ids_e))
        from memoire_longue_e7 import MemoireLongue
        e7_obj = MemoireLongue(e1, relations=e2_obj)
    except Exception as exc:
        registre.append({"id_candidat": "E2-RELIURE", "incertitudes":
                         ["e2/e7 indisponibles : %s" % exc],
                         "statut_epistemique": {"niveau": "incomplete"}})

    return {"registre": registre, "e1": e1, "e3": e3,
            "contradictions": contradictions,
            "e1_ids": eid_par_candidat, "e2": e2_obj,
            "relations_e2": relations_e2, "e7": e7_obj}


def fusionner_par_identite(registre):
    """Vue d'identité multi-documents : même prédicat/argument, toutes les
    versions datées conservées (jamais d'écrasement)."""
    vue = {}
    for c in registre:
        if c["representation"]["type_fragment"] not in ("FAIT", "NEGATION"):
            continue
        cle = _cle_assertion(c["representation"]).replace("FAIT:", "").replace("NEGATION:", "")
        vue.setdefault(cle, []).append({
            "candidat": c["id_candidat"], "fragment": "%s: %s" % (
                c["representation"]["type_fragment"], c["representation"]["contenu"]),
            "document": c["emplacement"]["document"],
            "date_document": c["provenance"]["date_document"],
            "temporalites": c["temporalites"]})
    for cle in vue:
        docs = {v["document"] for v in vue[cle]}
        vue[cle] = {"occurrences": vue[cle], "nb_documents": len(docs),
                    "multi_source": len(docs) > 1}
    return vue
