# -*- coding: utf-8 -*-
"""
V61 — ÉTAPE D / D1 : TESTS OFFICIELS DE M13_PERCEPTION (mec_m13_perception_v61.py).

Portée D1 (GO du 2026-12-29, autorisation stricte : D1 uniquement) :
  Partie 1 — tests unitaires (tokenisation, élisions, morphologie, catégories) ;
  Partie 2 — tests des 11 structures du cahier D v2 + cas pièges déclarés ;
  Partie 3 — tests de robustesse (aucune entrée ne doit lever d'exception) ;
  Partie 4 — tests de non-régression (corrections A–D 26/26, équivalences 20/20) ;
  Partie 5 — banc de développement 20 phrases (exécution structurée, aucune
             exception ; sert de BASELINE de non-régression pour D2+).

Principe impératif testé méta-niveau : position grammaticale ≠ fonction
sémantique — toute sortie de M13 porte des statuts « _probable » et aucune
décision sémantique finale n'est produite par M13 (M14 construira les rôles).

INTERDIT pendant D1 : consulter ou exécuter le banc d'évaluation 130
(ETAPE_D/banc_evaluation/) et adapter une règle à ses attendus.
"""
import json
import os
import subprocess
import sys
import unicodedata

V61 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(V61, "modules"))
from mec_m13_perception_v61 import PerceptionLinguistique

P = PerceptionLinguistique()
echecs = []
compteurs = {"partie1": [0, 0], "partie2": [0, 0], "partie3": [0, 0],
             "partie4": [0, 0], "partie5": [0, 0]}


def verif(partie, nom, condition, detail=""):
    compteurs[partie][1] += 1
    if condition:
        compteurs[partie][0] += 1
        print("  [OK] %s" % nom)
    else:
        echecs.append((partie, nom, detail))
        print("  [ECHEC] %s — %s" % (nom, detail))


def structures_de(phrase):
    r = P.analyser(phrase, "T-" + unicodedata.normalize("NFKD", phrase)[:6])
    return r, r["phrases"][0]["structures"]


print("=" * 72)
print("PARTIE 1 — TESTS UNITAIRES M13 (tokenisation / élisions / morphologie)")
print("=" * 72)

# 1.x tokenisation
r = P.analyser("L'enfant qu'il regarde arrive.", "U1")
formes = [t["forme"] for t in r["phrases"][0]["tokens"]]
verif("partie1", "elision_l_detache", "l'" in formes, str(formes))
verif("partie1", "elision_qu_detache", "qu'" in formes, str(formes))
r = P.analyser("Quand partirons-nous ?", "U2")
formes = [t["forme"] for t in r["phrases"][0]["tokens"]]
verif("partie1", "inversion_decoupee", formes == ["Quand", "partirons", "nous", "?"],
      str(formes))
r = P.analyser("Où va-t-il ?", "U3")
formes = [t["forme"] for t in r["phrases"][0]["tokens"]]
verif("partie1", "inversion_t_liaison", "-t-" in formes, str(formes))

# 1.x morphologie
fv = P.analyser_forme_verbale("mangeront")
verif("partie1", "futur_mangeront", fv and fv["temps_probable"] == "futur" and
      fv["lemme_probable"] == "manger", str(fv))
fv = P.analyser_forme_verbale("pleuvait")
verif("partie1", "imparfait_pleuvait", fv and fv["temps_probable"] == "imparfait",
      str(fv))
fv = P.analyser_forme_verbale("signées")
verif("partie1", "participe_signees_ambigu", fv and fv.get("ambigu") is True and
      fv["temps_probable"] == "participe_passe", str(fv))
fv = P.analyser_forme_verbale("dit")
verif("partie1", "irregulier_dit", fv and fv["lemme_probable"] == "dire" and
      fv["methode"] == "table_irreguliers", str(fv))
verif("partie1", "a_accentue_pas_avoir",
      P.analyser_forme_verbale("à") is None, "« à » ≠ avoir « a »")
fv = P.analyser_forme_verbale("né")
verif("partie1", "ne_accentue_est_pp", fv and fv["lemme_probable"] == "naître",
      str(fv))

# 1.x catégories
cat, _ = P.categoriser("né")
verif("partie1", "ne_est_negation_brute", cat == "forme_verbale" or
      cat == "forme_verbale_ambigue", str(cat))
cat, _ = P.categoriser("-t-")
verif("partie1", "liaison_t", cat == "liaison", str(cat))
cat, _ = P.categoriser("cinq")
verif("partie1", "cinq_nombre", cat == "nombre", str(cat))
cat, _ = P.categoriser("123")
verif("partie1", "chiffre_nombre_chiffre", cat == "nombre_chiffre", str(cat))
cat, _ = P.categoriser("ne")
verif("partie1", "ne_negation", cat == "negation", str(cat))
cat, _ = P.categoriser("à")
verif("partie1", "a_preposition", cat == "preposition", str(cat))

# 1.x méta : statuts probables partout (position ≠ fonction sémantique)
r = P.analyser("Le chef remet la médaille au soldat.", "U4")
toks = r["phrases"][0]["tokens"]
verif("partie1", "champs_probables", all("categorie_probable" in t for t in toks),
      "chaque token porte categorie_probable (statut non définitif)")
verif("partie1", "pas_de_categorie_definitive",
      all("categorie" not in t or t.get("categorie") == "ponctuation"
          for t in toks), "aucune catégorie n'est présentée comme définitive")

print("=" * 72)
print("PARTIE 2 — LES 11 STRUCTURES DU CAHIER D v2 + CAS PIÈGES DÉCLARÉS")
print("=" * 72)

cas = [
    ("S1 passive avec agent", "Les clés ont été perdues par le gardien.",
     ["passive", "complement_agent_par"], []),
    ("S1b passive sans agent", "La porte a été fermée.",
     ["passive"], []),
    ("S2 interrogation inversion pronominale", "Où va-t-il ?",
     ["inversion_sujet_verbe"], []),
    ("S2b interrogation est-ce que (pas d'inversion)", "Est-ce que tu viens ?",
     [], ["inversion_sujet_verbe", "subordonnee"]),
    ("S2c interrogation inversion -nous", "Quand partirons-nous ?",
     ["inversion_sujet_verbe"], []),
    ("S3 dislocation à gauche", "Le bébé, il pleure.",
     ["dislocation_gauche"], []),
    ("S4 apposition de groupe nominal", "Paris, la capitale, est grand.",
     ["apposition_groupe_nominal"], []),
    ("S5 incise disruptive", "Le chercheur, après des années de travail, publie son livre.",
     ["incise_disruptive"], []),
    ("S6 négation ni…ni", "Ni le bruit ni la lumière ne le réveillent.",
     ["negation_portee_complexe"], ["multi_evenements_probable"]),
    ("S7 subordonnée (qu' élidé)", "Il dit qu'il viendra.",
     ["subordonnee"], []),
    ("S7b subordonnée (que)", "Il dit que Marie viendra.",
     ["subordonnee"], []),
    ("S8 comparatif plus…que (pas de subordonnée)", "Elle court plus vite que son frère.",
     [], ["subordonnee"]),
    ("S9 ne…que restrictif", "Elle ne fait que travailler.",
     ["negation_portee_complexe"], []),
    ("S10 COD + complément à", "Le gardien donne la clef au visiteur.",
     ["multi_participants_probable"], []),
    ("S11 tour pronominal ≠ passive", "Il s'est arrêté net.",
     [], ["passive"]),
    ("S12 nom en -e ≠ verbe (pèse)", "Le colis pèse cinq kilogrammes.",
     [], ["passive"]),
    ("S13 série verbale avec coordination", "Il allume la lampe, ouvre le dossier et commence sa lettre.",
     ["multi_evenements_probable", "coordonnees_propositions"], []),
    ("S14 coordination de groupes nominaux sujets", "Le vin et le fromage suffiront.",
     ["multi_participants_probable"], []),
    ("S15 participe irrégulier né", "Le bébé est né à l'aube.",
     ["passive"], []),
    ("S16 attribut adjectif (pas de passive)", "La robe est rouge.",
     [], ["passive"]),
    ("S17 idée = nom (pas de passive)", "L'idée est bonne.",
     [], ["passive"]),
    ("S18 passé composé actif ≠ passive", "Le maire a inauguré le pont.",
     [], ["passive"]),
    ("S19 futur + coordination de propositions", "Ils mangeront tôt et partiront vite.",
     ["multi_evenements_probable", "coordonnees_propositions"], []),
    ("S20 subordonnée imparfait", "Quand il pleuvait, nous restions là.",
     ["subordonnee"], []),
    ("S21 conditionnelle", "Elle viendrait si tu l'invitais.",
     ["subordonnee"], []),
    ("S22 dislocation incise tonique", "Il est têtu, mon frère.",
     ["dislocation_incise_tonique"], []),
    ("S23 relative avec qui", "L'ingénieur qui construit le pont arrive demain.",
     ["relative"], []),
    ("S24 négation simple ne…pas", "Il ne dort pas.",
     [], ["passive"]),
]
for nom, phrase, attendus, interdits in cas:
    r, st = structures_de(phrase)
    ok = all(a in st for a in attendus) and not any(i in st for i in interdits)
    verif("partie2", nom, ok, "structures=%s attendus=%s interdits=%s" %
          (st, attendus, interdits))

# S24bis : la négation simple est portée par negations (pas une structure)
r, _ = structures_de("Il ne dort pas.")
negs = r["phrases"][0]["negations"]
verif("partie2", "S24b negation simple portée déclarée",
      len(negs) == 1 and negs[0]["noyau"] == "ne" and
      negs[0]["porteur_probable"] == "dort" and
      negs[0]["seconde_partie"] == "pas" and
      negs[0]["portee"] == "proposition_verbale", str(negs))

# S25 : interrogation oui/non par intonation
r, _ = structures_de("Tu viens ?")
interro = r["phrases"][0]["interrogation"]
verif("partie2", "S25 interrogation intonation",
      interro and interro.get("type") == "oui_non_inversion_ou_intonation",
      str(interro))

# S26 : structures globales multi-événements / multi-phrases
r = P.analyser("Il entre. Elle sort.", "U5")
verif("partie2", "S26 structures globales multi",
      r.get("structures_globales") == ["multi_evenements_ou_multi_phrases"],
      str(r.get("structures_globales")))

print("=" * 72)
print("PARTIE 3 — TESTS DE ROBUSTESSE (aucune exception tolérée)")
print("=" * 72)
entrees_robustesse = [
    ("vide", ""), ("espaces", "   "), ("ponctuation seule", "…?!"),
    ("phrase très longue", "Il " + "très " * 200 + "court."),
    ("chiffres", "3 12 456 7890 et 12/03/2024."),
    ("mots étrangers", "The quick brown fox jumps over the lazy dog."),
    ("émojis/symboles", "Il dit : « ✅ ✨ @#€ » puis part."),
    ("majuscules", "PARIS EST GRAND."),
    ("apostrophes typographiques", "L'été, on s'aime d'avantage."),
    ("une lettre", "a"),
    ("points de suspension", "Il hésite... puis part..."),
]
for nom, texte in entrees_robustesse:
    ok, detail = True, ""
    try:
        rr = P.rapport_robustesse(texte)
        ra = P.analyser(texte, "R-" + nom[:5])
        if not isinstance(rr, dict) or "phrases" not in ra:
            ok, detail = False, "sortie inattendue"
    except Exception as exc:  # noqa: BLE001
        ok, detail = False, "%s: %s" % (type(exc).__name__, exc)
    verif("partie3", "robustesse_%s" % nom.replace(" ", "_"), ok, detail)

print("=" * 72)
print("PARTIE 4 — NON-RÉGRESSION : CORRECTIONS A–D ET ÉQUIVALENCES")
print("=" * 72)
for script, attendu_re, nom in (
        ("mec_tests_m03v61.py", "26/26", "corrections A–D"),
        ("mec_tests_equivalences_v61.py", "20/20", "équivalences validateur")):
    chemin = os.path.join(V61, "tests", script)
    try:
        res = subprocess.run([sys.executable, chemin], capture_output=True,
                             text=True, timeout=600)
        ok = res.returncode == 0 and attendu_re in (res.stdout + res.stderr)
        verif("partie4", "non_regression_%s" % nom, ok,
              "rc=%s sortie=%s" % (res.returncode,
                                   (res.stdout + res.stderr)[-300:]))
    except Exception as exc:  # noqa: BLE001
        verif("partie4", "non_regression_%s" % nom, False,
              "%s: %s" % (type(exc).__name__, exc))

print("=" * 72)
print("PARTIE 5 — BANC DE DÉVELOPPEMENT D0 : 20 PHRASES (exécution structurée)")
print("=" * 72)
banc_chemin = os.path.join(V61, "ETAPE_D", "banc_developpement_d0.json")
banc = json.load(open(banc_chemin, encoding="utf-8"))
verif("partie5", "banc_dev_20_phrases", len(banc) == 20, "nb=%d" % len(banc))
erreurs_banc = []
sorties_banc = {}
for cas_banc in banc:
    ident = cas_banc["id"]
    phrase = cas_banc["phrase"]
    try:
        rr = P.analyser(phrase, ident)
        verifs = [
            rr["identifiant"] == ident,
            rr["module"] == "M13_perception",
            rr["texte_source"] == phrase,
            len(rr["phrases"]) >= 1,
            all(len(ph["tokens"]) >= 1 for ph in rr["phrases"]),
            all(all("categorie_probable" in t for t in ph["tokens"])
                for ph in rr["phrases"]),
        ]
        if not all(verifs):
            erreurs_banc.append((ident, "structure de sortie incomplète"))
        sorties_banc[ident] = rr
    except Exception as exc:  # noqa: BLE001
        erreurs_banc.append((ident, "%s: %s" % (type(exc).__name__, exc)))
verif("partie5", "banc_dev_execution_sans_erreur", not erreurs_banc,
      str(erreurs_banc[:3]))
# baseline de sortie : hash des structures par cas (non-régression D2+)
import hashlib
sig = json.dumps({k: {"structures": [p["structures"] for p in v["phrases"]],
                      "verbes": [[t["forme"] for t in p["formes_verbales_conjuguees"]]
                                 for p in v["phrases"]]}
                  for k, v in sorties_banc.items()}, sort_keys=True,
                 ensure_ascii=False)
baseline = hashlib.sha256(sig.encode("utf-8")).hexdigest()
basc_chemin = os.path.join(V61, "ETAPE_D", "BASELINE_M13_BANC_DEV.sha256")
with open(basc_chemin, "w", encoding="utf-8") as fh:
    fh.write(baseline + "\n")
print("  baseline SHA-256 (structures banc dev) : %s" % baseline[:16] + "…")
print("  (écrite dans %s)" % os.path.relpath(basc_chemin, V61))
verif("partie5", "baseline_ecrite", os.path.exists(basc_chemin), "")

print("=" * 72)
total_ok = sum(v[0] for v in compteurs.values())
total = sum(v[1] for v in compteurs.values())
print("SYNTHÈSE M13 : %d/%d tests réussis | par partie : %s" %
      (total_ok, total, {k: "%d/%d" % (v[0], v[1]) for k, v in compteurs.items()}))
if echecs:
    print("ÉCHECS :")
    for partie, nom, detail in echecs:
        print("  [%s] %s — %s" % (partie, nom, detail))
sys.exit(0 if not echecs else 1)
