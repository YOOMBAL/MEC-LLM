#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Vérification ré-exécutable R1–R5 d'un lexique d'infinitifs MEC-LLM.
Contrôle mécanique indépendant des métadonnées déclarées.
Usage : python3 outils/verif_lexique_infinitifs.py [chemin_lexique.json]"""
import json, sys, re, unicodedata, hashlib

G = ["irreguliers", "deuxieme_groupe", "troisieme_groupe", "premier_groupe", "pronominaux"]
# Liste R2 déclarée dans les métadonnées de la v1.0.3 (bases volontairement absentes) —
# toute modification = nouvelle version du lexique.
R2_SET = {"moquer", "repentir", "souvenir", "blottir", "evanouir", "enfuir", "enquerir"}

def cle(s):
    s = unicodedata.normalize("NFD", s.lower().replace("’", "'"))
    s = "".join(c for c in s if not (0x0300 <= ord(c) <= 0x036F))
    return re.sub(r"\s+", " ", s).strip()

def verifier(chemin):
    d = json.load(open(chemin, encoding="utf-8"))
    F = d["fiches"]
    res, ok = [], True
    def ctrl(nom, cond, detail=""):
        nonlocal ok
        res.append((nom, bool(cond), detail))
        if not cond:
            ok = False
    # R1 — formes réfléchies uniquement en pronominaux
    intrus = [v for g in G[:4] for v in F[g] if " " in v or v.startswith(("se ", "s'"))]
    ctrl("R1 aucune forme réfléchie dans les groupes", not intrus, str(intrus))
    # R2 — bases absentes uniquement pour la liste R2 ; présentes sinon
    bases = {cle(v): g for g in G[:4] for v in F[g]}
    mauvaises = []
    for v in F["pronominaux"]:
        b = v[3:] if v.startswith("se ") else v[2:]
        kb = cle(b)
        if kb not in bases and kb not in R2_SET:
            mauvaises.append(b)
    ctrl("R2 cohérence bases/pronominaux", not mauvaises, str(mauvaises))
    # R3 — zéro doublon (exact + normalisé)
    exact, norm = {}, {}
    for g in G:
        for v in F[g]:
            exact.setdefault(v.lower().replace("’", "'"), []).append(g)
            norm.setdefault(cle(v), []).append(g)
    d1 = {k: g for k, g in exact.items() if len(g) > 1}
    d2 = {k: g for k, g in norm.items() if len(g) > 1}
    ctrl("R3 zéro doublon exact", not d1, str(d1))
    ctrl("R3 zéro doublon normalisé", not d2, str(d2))
    # R4 — critère conjoint et exceptions
    irr = {cle(v) for v in F["irreguliers"]}
    g2 = {cle(v) for v in F["deuxieme_groupe"]}
    g3 = {cle(v) for v in F["troisieme_groupe"]}
    g1 = F["premier_groupe"]
    ctrl("R4 g1 tout -er", all(cle(v).endswith("er") for v in g1),
         str([v for v in g1 if not cle(v).endswith("er")]))
    ctrl("R4 aller hors g1", "aller" not in {cle(v) for v in g1})
    ctrl("R4 g2 tout -ir", all(k2.endswith("ir") for k2 in g2),
         str([v for v in F["deuxieme_groupe"] if not cle(v).endswith("ir")]))
    ctrl("R4 bouillir hors g2 (bouillant)", "bouillir" not in g2)
    ctrl("R4 bouillir en 3ᵉ", "bouillir" in g3 or "bouillir" in irr)
    ctrl("R4 haïr en g2 (exception -ïr)", "hair" in g2)
    ctrl("R4 maudire en 3ᵉ", "maudire" in irr or "maudire" in g3)
    ctrl("R4 ouïr en 3ᵉ", "ouir" in irr or "ouir" in g3)
    ctrl("R4 seoir en 3ᵉ", "seoir" in irr or "seoir" in g3)
    ctrl("R4 forfaire en 3ᵉ", "forfaire" in irr or "forfaire" in g3)
    r4 = d.get("regles", {}).get("R4", "")
    r4l = r4.lower()
    ctrl("R4 doctrine documentée (maudire)", "maudire" in r4l)
    ctrl("R4 doctrine documentée (ouïr/oyant)", "oyant" in r4l)
    ctrl("R4 doctrine : critère non automatisable", "ne suffisent jamais" in r4l)
    # R5 — pas de normalisation silencieuse : leçons + aucun non-verbe connu
    ctrl("R5 leçon doutre enregistrée", "doutre" in d.get("lecons_doutre", "").lower() or
         "doutre" in json.dumps(d.get("regles", {}), ensure_ascii=False).lower())
    ctrl("R5 doutre absent des données", "doutre" not in json.dumps(F, ensure_ascii=False).lower())
    ctrl("R5 se lamenter restauré", "se lamenter" in {v for v in F["pronominaux"]})
    ctrl("R5 lamenter (base) présent", "lamenter" in {cle(v) for v in g1})
    # Comptabilité
    tot = sum(len(F[g]) for g in G)
    ctrl("total déclaré = réel", d.get("total_entrees") == tot, "%s vs %s" % (d.get("total_entrees"), tot))
    tpg = d.get("total_par_groupe", {})
    ctrl("comptes par groupe exacts", all(tpg.get(g) == len(F[g]) for g in G),
         str({g: (tpg.get(g), len(F[g])) for g in G}))
    ctrl("980 entrées", tot == 980, str(tot))
    # Identité
    h = hashlib.sha256(open(chemin, "rb").read()).hexdigest()
    print("fichier : %s" % chemin)
    print("sha256  : %s" % h)
    n_pass = sum(1 for _, c, _ in res if c)
    for nom, c, det in res:
        print("  [%s] %s %s" % ("PASS" if c else "FAIL", nom, det if det else ""))
    print("RÉSULTAT : %d/%d contrôles PASS — %s" % (n_pass, len(res),
          "LEXIQUE CONFORME" if ok else "ANOMALIES DÉTECTÉES"))
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(verifier(sys.argv[1] if len(sys.argv) > 1
                      else "ETAPE_D/D3_R/cloture_lexique/lexique_infinitifs_v1_0_3_CANDIDAT.json"))
