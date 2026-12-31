"""
mec_audit_livrables.py — AUDIT FINAL V25, Point 5
=================================================
Verification des livrables V25 : modules, jeux de donnees, journaux,
resultats JSON, empreintes SHA-256, coherence rapport/fichiers/executions.
Ne modifie RIEN dans V25 (lecture seule).
"""
import hashlib
import json
import os
import sys

V25 = "/home/user/MEC-LLM/V25_EXPERIMENTAL/EXPERIENCE_INDUCTION"
resultats = {"controles": []}


def controle(nom, ok, detail):
    resultats["controles"].append(
        {"controle": nom, "resultat": "OK" if ok else "ECART", "detail": detail})
    print(f"[{'OK' if ok else 'ECART'}] {nom} — {detail}")


def sha256(chemin):
    h = hashlib.sha256()
    with open(chemin, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


# --- 1. modules ---
modules = sorted(f for f in os.listdir(V25) if f.endswith(".py"))
controle("9 modules Python presents", len(modules) == 9,
         f"{len(modules)} modules : {modules}")
import py_compile
try:
    for m in modules:
        py_compile.compile(os.path.join(V25, m), doraise=True)
    controle("les 9 modules compilent", True, "py_compile OK")
except Exception as e:
    controle("les 9 modules compilent", False, repr(e))

# --- 2. jeux de donnees ---
donnees = sorted(os.listdir(os.path.join(V25, "DONNEES")))
controle("6 jeux de donnees presents", len(donnees) == 6, f"{donnees}")
for d in donnees:
    try:
        json.load(open(os.path.join(V25, "DONNEES", d), encoding="utf-8"))
        controle(f"jeu {d} : JSON valide", True, "parse OK")
    except Exception as e:
        controle(f"jeu {d} : JSON valide", False, repr(e))

# --- 3. journaux et resultats ---
for f in ("JOURNAL_EXECUTION.txt", "RESULTATS_V25.json",
          "RAPPORT_SCIENTIFIQUE_MEC_LLM_V25.md", "EMPREINTES_SHA256.txt"):
    controle(f"livrable {f} present", os.path.exists(os.path.join(V25, f)),
             f"taille={os.path.getsize(os.path.join(V25, f)) if os.path.exists(os.path.join(V25, f)) else 'ABSENT'}")

# --- 4. empreintes SHA-256 ---
empreintes = {}
for ligne in open(os.path.join(V25, "EMPREINTES_SHA256.txt"), encoding="utf-8"):
    parties = ligne.split()
    if len(parties) == 2:
        empreintes[parties[1]] = parties[0]
mismatch = []
for nom, attendu in empreintes.items():
    chemin = os.path.join(V25, nom)
    if not os.path.exists(chemin):
        mismatch.append(f"{nom}: ABSENT")
    elif sha256(chemin) != attendu:
        mismatch.append(f"{nom}: empreinte differente")
controle("empreintes SHA-256 conformes", not mismatch,
         f"{len(empreintes)} empreintes verifiees" +
         (f" ; ECARTS: {mismatch}" if mismatch else " ; 0 ecart"))

# --- 5. coherence du JSON de resultats ---
d = json.load(open(os.path.join(V25, "RESULTATS_V25.json"), encoding="utf-8"))
controle("RESULTATS_V25.json : version V25", d.get("version") == "V25",
         f"version={d.get('version')}")
bilan = d["corrections"]["bilan"]
controle("35 tests de corrections annonces = 35/35",
         bilan.get("REUSSI") == 35 and bilan.get("ECHOUE", 0) == 0,
         f"{bilan}")
controle("7 experiences reussies annoncees",
         d["synthese"]["experiences_reussies"] == 7,
         f"{d['synthese']['experiences_reussies']}/7")
controle("evaluateur 11/11 annonce",
         d["synthese"]["evaluateur_conformes"] == 11
         and d["synthese"]["evaluateur_ecarts"] == 0,
         f"{d['synthese']['evaluateur_conformes']} conformes, "
         f"{d['synthese']['evaluateur_ecarts']} ecarts")
controle("verification 14/14 CONFORME annoncee",
         d["synthese"]["verification_ok"] == 14
         and d["synthese"]["verification_verdict"] == "CONFORME",
         f"{d['synthese']['verification_ok']}/14 {d['synthese']['verification_verdict']}")

# --- 6. coherence rapport / JSON ---
rapport = open(os.path.join(V25, "RAPPORT_SCIENTIFIQUE_MEC_LLM_V25.md"),
               encoding="utf-8").read()
for motif, libelle in [("35/35", "35/35"), ("7/7", "7/7"),
                       ("11/11", "11/11"), ("14/14", "14/14"),
                       ("9 modules", "9 modules")]:
    controle(f"rapport mentionne '{motif}'", motif in rapport,
             f"present={motif in rapport}")

# --- 7. journal : nombre de lignes de tests ---
journal = open(os.path.join(V25, "JOURNAL_EXECUTION.txt"), encoding="utf-8").read()
controle("journal contient les 35 tests de corrections",
         journal.count("TEST F") + journal.count("TEST G") >= 35,
         f"lignes TEST F/G = {journal.count('TEST F') + journal.count('TEST G')}")

ok = sum(1 for c in resultats["controles"] if c["resultat"] == "OK")
tot = len(resultats["controles"])
print(f"\nCONTROLES LIVRABLES : {ok}/{tot}")
resultats["ok"] = ok
resultats["total"] = tot
json.dump(resultats, open("/home/user/MEC-LLM/V25_AUDIT_FINAL/"
                          "RESULTATS_LIVRABLES.json", "w",
                          encoding="utf-8"), ensure_ascii=False, indent=2)
