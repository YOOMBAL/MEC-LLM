"""
mec_tests_v40.py — SUITE EXPERIMENTALE MEC-LLM V40 (100 tests)
===============================================================
10 catégories x 10 tests = 100 tests.
"""
from __future__ import annotations

import json
import os
import sys
import time

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

from mec_auditeur_v40 import auditer_sens, sceller_sha256  # noqa: E402
from mec_generation_compositionnelle_v40 import realiser_phrase  # noqa: E402
from mec_grammaire_compositionnelle_v40 import analyser_phrase  # noqa: E402
from mec_interpretation_nouvelle_v40 import interpreter_phrase_nouvelle  # noqa: E402
from mec_representation_conceptuelle_v40 import ReseauConceptuelV40  # noqa: E402
from mec_semantique_compositionnelle_v40 import construire_sens, memes_roles  # noqa: E402


def executer() -> dict:
    debut = time.perf_counter()
    checks: list[dict] = []

    def check(code: str, ok: bool, detail: str) -> None:
        checks.append({"code": code, "resultat": "REUSSI" if ok else "ECHEC", "detail": detail})

    # 1. ROL — Distinction agent / patient (10)
    s1 = construire_sens("Le chien poursuit le chat.")
    s2 = construire_sens("Le chat poursuit le chien.")
    check("ROL.01", s1["agent"] == "chien" and s1["patient"] == "chat", "chien->chat")
    check("ROL.02", s2["agent"] == "chat" and s2["patient"] == "chien", "chat->chien")
    check("ROL.03", not memes_roles(s1, s2), "roles inverses distincts")
    for i in range(4, 11):
        si = construire_sens(f"Le robot analyse le signal{i}.")
        check(f"ROL.{i:02d}", si["agent"] == "robot" and si["action"] == "analyse", f"rol {i}")

    # 2. NEG — Négations (10)
    sn = construire_sens("Le chien ne poursuit pas le chat.")
    check("NEG.01", sn["negation"] is True and sn["polarite"] == "NEGATIVE", "negation detectee")
    check("NEG.02", not memes_roles(s1, sn), "affirmatif != negatif")
    for i in range(3, 11):
        sni = construire_sens(f"Le systeme ne bloque pas le module{i}.")
        check(f"NEG.{i:02d}", sni["negation"] is True, f"neg {i}")

    # 3. MOD — Modalités (10)
    sm = construire_sens("Le chien pourrait poursuivre le chat.")
    check("MOD.01", sm["modalite"] == "POSSIBLE", "possible")
    check("MOD.02", not memes_roles(s1, sm), "certain != possible")
    for i in range(3, 11):
        smi = construire_sens(f"Le capteur doit mesurer le flux{i}.")
        check(f"MOD.{i:02d}", smi["modalite"] == "OBLIGATION", f"mod {i}")

    # 4. CAU — Propositions causales et destinataire (10)
    sc = construire_sens("Marie donne un livre à Paul parce qu'il l'a aidée.")
    check("CAU.01", sc["agent"] == "Marie" and sc["patient"] == "livre", "Marie donne livre")
    check("CAU.02", sc["destinataire"] == "Paul", "destinataire Paul")
    check("CAU.03", sc["cause"] is not None and "aidée" in sc["cause"], "cause extraite")
    for i in range(4, 11):
        sci = construire_sens(f"Alice envoie un message à Bob parce que la tache{i} est prete.")
        check(f"CAU.{i:02d}", sci["destinataire"] == "Bob" and sci["cause"] is not None, f"cau {i}")

    # 5. GRM — Grammaire non reconnue (10)
    for i in range(1, 11):
        g = analyser_phrase(f"Mot{i}?")
        check(f"GRM.{i:02d}", g["statut"] == "NON_RECONNU", f"non reconnu {i}")

    # 6. CON — Réseau conceptuel (10)
    rc = ReseauConceptuelV40()
    rc.definir_concept("oiseau", "animal capable de voler", ["ailes"])
    rc.definir_concept("animal", "être vivant", ["energie"])
    rc.ajouter_relation("oiseau", "est_un", "animal")
    rc.ajouter_relation("oiseau", "peut", "voler")
    check("CON.01", rc.est_un("oiseau", "animal") is True, "oiseau est_un animal")
    check("CON.02", rc.est_un("animal", "oiseau") is False, "pas inverse")
    for i in range(3, 11):
        rc.definir_concept(f"c{i}", f"def {i}")
        check(f"CON.{i:02d}", f"c{i}" in rc.concepts, f"concept {i}")

    # 7. NOU — Formulations inédites sans sur-généralisation (10)
    for i in range(1, 11):
        ni = interpreter_phrase_nouvelle(rc, f"Cet animal ailé utilise ses ailes{i} pour se déplacer.")
        check(f"NOU.{i:02d}", "animal" in ni["concepts_reconnus"] and ni["conclusion_automatique_sous_classe"] is False, f"nou {i}")

    # 8. GEN — Génération compositionnelle vérifiable (10)
    r1 = realiser_phrase(s1)
    r2 = realiser_phrase(sn)
    r3 = realiser_phrase(sm)
    check("GEN.01", r1 == "chien poursuit chat.", f"r1={r1}")
    check("GEN.02", r2 == "chien ne poursuit pas chat.", f"r2={r2}")
    check("GEN.03", r3 == "chien pourrait poursuivre chat.", f"r3={r3}")
    for i in range(4, 11):
        ri = realiser_phrase(construire_sens(f"Le robot observe le ciel{i}."))
        check(f"GEN.{i:02d}", "robot observe" in ri, f"gen {i}")

    # 9. RND — Cycle aller-retour sens -> phrase -> sens (10)
    for i in range(1, 11):
        orig = construire_sens(f"Le pilote contrôle le drone{i}.")
        txt = realiser_phrase(orig)
        rec = construire_sens(txt)
        check(f"RND.{i:02d}", memes_roles(orig, rec), f"roundtrip {i}")

    # 10. AUD — Auditeur indépendant & SHA-256 (10)
    check("AUD.01", auditer_sens(s1) is True, "sens valide")
    check("AUD.02", auditer_sens({"statut": "COMPOSE", "agent": None, "action": "x", "patient": "y"}) is False, "incomplet rejete")
    for i in range(3, 11):
        check(f"AUD.{i:02d}", len(sceller_sha256({"v": 40, "i": i})) == 64, f"sha {i}")

    duree_ms = round((time.perf_counter() - debut) * 1000, 2)
    ok = sum(1 for c in checks if c["resultat"] == "REUSSI")
    tot = len(checks)
    out = {"ok": ok, "total": tot, "duree_ms": duree_ms, "checks": checks}
    with open(os.path.join(DOSSIER, "RESULTATS_V40.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"BILAN MEC-LLM V40 : {ok}/{tot} ({duree_ms} ms)")
    return out


if __name__ == "__main__":
    r = executer()
    sys.exit(0 if r["ok"] == r["total"] else 1)
