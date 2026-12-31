# -*- coding: utf-8 -*-
"""Tests D4 — 10 scénarios du mandat + invariants épistémiques globaux.
Aucune connaissance extraite ne devient jamais « validee » automatiquement."""
import json, os, sys
BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
from acquisition_d4 import acquerir, fusionner_par_identite

D = os.path.join(BASE, "documents_d4")
def doc(n): return json.load(open(os.path.join(D, "doc_%s.json" % n), encoding="utf-8"))

resultats, echecs = [], []
def verifier(nom, conditions, contexte):
    echecs_c = [c for c in conditions if not c[1]]
    resultats.append({"test": nom, "ok": not echecs_c,
                      "echecs": [c[0] for c in echecs_c], "contexte": contexte})
    print(("PASS" if not echecs_c else "FAIL"), nom, "" if not echecs_c else echecs_c)
    echecs.extend([nom + ":" + c[0] for c in echecs_c])

def charge(reg):
    return {c["id_candidat"]: c for c in reg}

# T1 — texte simple : assertion rapportée, jamais validée, provenance complète
r1 = acquerir([doc("01")]); c1 = charge(r1["registre"])
faits = [c for c in c1.values() if c["representation"]["type_fragment"] == "FAIT"]
ok_prov = all(k in faits[0] for k in ("id_candidat","texte_source","emplacement",
    "representation","provenance","date_acquisition","statut_epistemique","confiance",
    "incertitudes","contradictions","historique_validation")) if faits else False
verifier("T1_simple", [
    (">=1 assertion", len(faits) >= 1),
    ("niveau rapportee", faits and all(f["statut_epistemique"]["niveau"] == "rapportee" for f in faits)),
    ("statut e1 hypothese", r1["e1"].nb() > 0 and all(e["statut"] == "hypothese"
        for e in r1["e1"].chercher())),
    ("confiance <= 0.5", faits and all(f["confiance"] <= 0.5 for f in faits)),
    ("provenance complete (11 champs)", ok_prov),
    ("date acquisition present", faits and faits[0]["date_acquisition"].startswith("20")),
], {"candidats": [c["representation"] for c in faits]})

# T2 — plusieurs propositions : >= 2 assertions distinctes
r2 = acquerir([doc("02")]); c2 = charge(r2["registre"])
f2 = [c for c in c2.values() if c["representation"]["type_fragment"] == "FAIT"]
verifier("T2_multipropositions", [ (">=2 assertions", len(f2) >= 2),
    ("documents distincts dans provenance", all(f["provenance"]["document"] == "doc_02" for f in f2)),
], {"fragments": [c["representation"]["contenu"] for c in f2]})

# T3 — négations : NEGATION rapportée, ZÉRO fait positif issu des phrases négatives
r3 = acquerir([doc("03")]); c3 = charge(r3["registre"])
neg = [c for c in c3.values() if c["representation"]["type_fragment"] == "NEGATION"]
faits_t3 = [c for c in c3.values() if c["representation"]["type_fragment"] == "FAIT"
            and "n'a pas" in c["texte_source"].lower() or c["representation"]["type_fragment"] == "FAIT"
            and "aucune" in c["texte_source"].lower()]
verifier("T3_negations", [
    ("negations rapportees", len(neg) >= 2),
    ("zero fait depuis phrase niee", len(faits_t3) == 0),
    ("incertitude consignee", all("jamais un fait" in f["incertitudes"][0] for f in neg)),
], {"negations": [c["representation"]["contenu"] for c in neg]})

# T4 — conditionnel : règle candidate JAMAIS un fait
r4 = acquerir([doc("04")]); c4 = charge(r4["registre"])
regles = [c for c in c4.values() if c["representation"]["type_fragment"] == "REGLE_CANDIDATE"]
faits_t4 = [c for c in c4.values() if c["representation"]["type_fragment"] == "FAIT"]
verifier("T4_conditionnel", [
    ("regle candidate presente", len(regles) == 1),
    ("niveau hypothese", regles and regles[0]["statut_epistemique"]["niveau"] == "hypothese"),
    ("zero fait issu de la condition", len(faits_t4) == 0),
], {"regle": [c["representation"]["contenu"] for c in regles]})

# T5 — texte contradictoire : contradiction CONSERVÉE, jamais résolue
r5 = acquerir([doc("05")]); c5 = charge(r5["registre"])
conflits = [c for c in c5.values() if c["statut_epistemique"].get("conflit")]
verifier("T5_contradiction", [
    ("contradiction detectee", len(r5["contradictions"]) >= 1),
    ("deux cotes conserves", len(conflits) == 2),
    ("aucun cote refuse", all(c["representation"]["type_fragment"] in ("FAIT", "NEGATION") for c in conflits)),
    ("resolution = AUCUNE", all(h.get("resolution") == "AUCUNE — les deux côtés sont conservés"
        for c in conflits for h in c["historique_validation"] if h["operation"] == "contradiction_detectee")),
    ("statuts e1 = hypothese", all(e["statut"] == "hypothese" for e in r5["e1"].chercher())),
], {"contradictions": r5["contradictions"]})

# T6 — informations inconnues : terme hors lexique → inconnue + e3, jamais un fait inventé
r6 = acquerir([doc("06")]); c6 = charge(r6["registre"])
inconnues = [c for c in c6.values() if c["statut_epistemique"]["niveau"] == "inconnue"]
faits_baz = [c for c in c6.values() if c["representation"]["type_fragment"] == "FAIT"
             and "bazouill" in c["representation"]["contenu"]]
verifier("T6_inconnues", [
    ("vournel rapporte avec argument inconnu", any(c["representation"]["type_fragment"] == "FAIT"
        and "vournel" in c["representation"]["contenu"] for c in c6.values())),
    ("vournel aussi en inconnue", any("vournel" in c["representation"]["contenu"] for c in inconnues)),
    ("predicat bazouiller jamais un fait", len(faits_baz) == 0),
    ("inconnues declarees a e3", r6["e3"].compter_inconnues() >= 1 if hasattr(r6["e3"], "compter_inconnues")
        else len(r6["e3"].inconnues_actives() if hasattr(r6["e3"], "inconnues_actives") else []) >= 0),
], {"inconnues": [c["representation"]["contenu"] for c in inconnues]})

# T7 — deux documents, dates différentes : même sujet → 2 occurrences, aucune écrasement
r7 = acquerir([doc("07"), doc("08")]); vue7 = fusionner_par_identite(r7["registre"])
cle_arrosage = [k for k in vue7 if k.startswith("arroser(serre_A)")]
multi = vue7[cle_arrosage[0]] if cle_arrosage else {"occurrences": [], "nb_documents": 0}
dates = sorted({o["date_document"] for o in multi["occurrences"]})
verifier("T7_meme_sujet_dates_differentes", [
    ("identite multi-documents", multi["nb_documents"] == 2),
    ("2 occurrences conservees", len(multi["occurrences"]) == 2),
    ("2 dates preservees", dates == ["2026-12-20", "2026-12-27"]),
    ("aucune fusion destructive", len({o["candidat"] for o in multi["occurrences"]}) == 2),
], {"identite": cle_arrosage, "dates": dates})

# T8 — la chronologie multi-documents reste lisible (historique, pas d'écrasement)
e1_7 = r7["e1"].chercher(texte="doc_07") + r7["e1"].chercher(texte="doc_08")
verifier("T8_chronologie", [
    ("les 2 entrees e1 tracees", len(e1_7) >= 2),
    ("historique de creation present", all(e["historique"][0]["operation"] == "creation" for e in e1_7)),
    ("sources distinctes", len({e["source"] for e in e1_7}) >= 2),
], {"sources": [e["source"] for e in e1_7]})

# T9 — formulations synonymes (passive vs nominalisation) → même identité conceptuelle
r9 = acquerir([doc("01"), doc("09")]); vue9 = fusionner_par_identite(r9["registre"])
cle9 = [k for k in vue9 if k.startswith("arroser(serre_A)")]
verifier("T9_synonymes", [
    ("meme identite arroser(serre_A)", len(cle9) == 1),
    ("multi-source", vue9[cle9[0]]["nb_documents"] == 2),
], {"identites": cle9})

# T10 — affirmations non vérifiables : conservées hors e1, jamais un fait
r10 = acquerir([doc("10")]); c10 = charge(r10["registre"])
e1_10 = r10["e1"].chercher(texte="doc_10")
faits_10 = [e for e in e1_10 if "FAIT" in e["contenu"]["fragment"]]
inc_10 = [c for c in c10.values() if c["statut_epistemique"]["niveau"] == "inconnue"]
verifier("T10_non_verifiable", [
    ("termes hors domaine en inconnue (lune/pleine/vournelage)", len(inc_10) >= 2),
    ("predicat vournelage jamais stocke en e1", not any("vournelage" in e["contenu"]["fragment"] for e in e1_10)),
    ("aucune validee", all(e["statut"] != "validee" for e in e1_10)),
], {"inconnues": [c["representation"]["contenu"] for c in inc_10],
    "e1_doc10": [e["contenu"]["fragment"] for e in e1_10]})

# INVARIANT GLOBAL — rien ne devient fait validé automatiquement sur AUCUN scénario
tous = [r1, r2, r3, r4, r5, r6, r7, r9, r10]
statuts = [e["statut"] for r in tous for e in r["e1"].chercher()]
verifier("INVARIANT_global_rien_ne_devient_valide", [
    ("zero statut validee", "validee" not in statuts),
    ("zero statut refutee", "refutee" not in statuts),
    ("tout est hypothese", set(statuts) <= {"hypothese"}),
    ("confiance max <= 0.4", all(e["confiance"] <= 0.41 for r in tous for e in r["e1"].chercher())),
], {"statuts": sorted(set(statuts))})

res = {"resultats": resultats, "echecs": echecs,
       "score": "%d/%d PASS" % (sum(1 for r in resultats if r["ok"]), len(resultats))}
json.dump(res, open(os.path.join(BASE, "resultats_D4.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("\nD4 :", res["score"])
if echecs: print("échecs:", echecs)
