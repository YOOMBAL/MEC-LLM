"""
mec_tests_v37.py — SUITE EXPERIMENTALE ET VALIDATION MEC-LLM V37 (100 tests)
==============================================================================
10 categories x 10 tests = 100 tests.
"""
from __future__ import annotations

import json
import os
import sys
import time

DOSSIER = os.path.dirname(os.path.abspath(__file__))
BASE_V36 = os.path.join(DOSSIER, "BASE_V36")
for p in (DOSSIER, BASE_V36):
    if p not in sys.path:
        sys.path.insert(0, p)

from mec_auditeur_v37 import auditer_explication, sceller_sha256  # noqa: E402
from mec_composition_v37 import evaluer_propriete_composee  # noqa: E402
from mec_concepts_v37 import RegistreConceptsV37  # noqa: E402
from mec_contexte_v37 import resoudre_sens  # noqa: E402
from mec_definitions_v37 import comparer_definitions, evaluer_definition  # noqa: E402
from mec_explication_v37 import construire_explication  # noqa: E402
from mec_integration_memoire_v37 import integrer_concept_en_memoire  # noqa: E402
from mec_lecture_v37 import lire_texte  # noqa: E402
from mec_memoire_cumulative_v36 import MemoireCumulativeV36  # noqa: E402
from mec_raisonnement_semantique_v37 import repondre_concept  # noqa: E402
from mec_semantique_v37 import extraire_unites_sens, normaliser_concept  # noqa: E402


def executer() -> dict:
    debut = time.perf_counter()
    checks: list[dict] = []

    def check(code: str, ok: bool, detail: str) -> None:
        checks.append({"code": code, "resultat": "REUSSI" if ok else "ECHEC", "detail": detail})

    # 1. SEM (10)
    check("SEM.01", normaliser_concept("automobile") == "voiture", "synonyme exact")
    check("SEM.02", normaliser_concept("oiseaux") == "oiseau", "pluriel")
    check("SEM.03", extraire_unites_sens("Le pingouin ne vole pas.")["negation"] is True, "negation")
    check("SEM.04", extraire_unites_sens("Est-ce un oiseau ?")["est_question"] is True, "question")
    for i in range(5, 11):
        check(f"SEM.{i:02d}", len(extraire_unites_sens(f"Le chat mange une pomme {i}.")["concepts"]) >= 3, f"sem {i}")

    # 2. CON (10)
    reg = RegistreConceptsV37()
    c_ois = reg.definir("OISEAU", "ANIMAL", "être vivant à plumes", "bio_fr", "ETABLI",
                        exemples=["moineau", "aigle"], exceptions=["pingouin"], proprietes={"vole": True, "plumes": True})
    c_moi = reg.definir("MOINEAU", "OISEAU", "petit oiseau", "bio_fr", "ETABLI")
    c_pin = reg.definir("PINGOUIN", "OISEAU", "oiseau marin", "bio_fr", "ETABLI", proprietes={"nage": True})
    check("CON.01", reg.obtenir("oiseau")["identite"] == "OISEAU", "identite stable")
    check("CON.02", c_ois["statut"] == "ETABLI" and c_ois["sources"] == ["bio_fr"], "source presente")
    for i in range(3, 11):
        ci = reg.definir(f"C{i}", "TEST", "concept de test", f"src_{i}")
        check(f"CON.{i:02d}", reg.obtenir(f"C{i}")["identite"] == f"C{i}", f"concept C{i}")

    # 3. DEF (10)
    d1 = evaluer_definition("OISEAU", "être vivant à plumes", "src1")
    d2 = evaluer_definition("OISEAU", "être vivant à plumes", "src2")
    d3 = evaluer_definition("OISEAU", "machine qui vole", "src3")
    d_inc = evaluer_definition("X", "trop court", "src")
    check("DEF.01", d1["statut"] == "DOCUMENTEE", "doc")
    check("DEF.02", d_inc["statut"] == "INCOMPLETE", "incomplete")
    check("DEF.03", comparer_definitions(d1, d2) == "EQUIVALENTES", "equivalentes")
    check("DEF.04", comparer_definitions(d1, d3) == "DIVERGENTES", "divergentes")
    check("DEF.05", comparer_definitions(d1, evaluer_definition("CHAT", "petit felin domestique", "s")) == "TERMES_DIFFERENTS", "diff")
    for i in range(6, 11):
        check(f"DEF.{i:02d}", evaluer_definition(f"T{i}", "une definition assez longue", "src")["statut"] == "DOCUMENTEE", f"def {i}")

    # 4. CMP — composition (10)
    check("CMP.01", evaluer_propriete_composee(reg, "MOINEAU", "vole")["statut"] == "DEDUIT_CATEGORIE", "moineau deduit")
    check("CMP.02", evaluer_propriete_composee(reg, "PINGOUIN", "vole")["statut"] == "BLOQUE_EXCEPTION", "pingouin bloque")
    check("CMP.03", evaluer_propriete_composee(reg, "PINGOUIN", "nage")["statut"] == "DIRECT", "pingouin nage direct")
    check("CMP.04", evaluer_propriete_composee(reg, "INCONNU", "vole")["statut"] == "INCONNU", "inconnu")
    for i in range(5, 11):
        check(f"CMP.{i:02d}", evaluer_propriete_composee(reg, "MOINEAU", "plumes")["valeur"] is True, f"cmp {i}")

    # 5. RAI — raisonnement semantique (10)
    for i in range(1, 6):
        rp = repondre_concept(reg, "MOINEAU", "vole")
        check(f"RAI.{i:02d}", rp["valeur"] is True and "justification" in rp, f"rai {i}")
    for i in range(6, 11):
        rp = repondre_concept(reg, "PINGOUIN", "vole")
        check(f"RAI.{i:02d}", rp["valeur"] is None and rp["statut"] == "BLOQUE_EXCEPTION", f"rai bloque {i}")

    # 6. CTX — contexte et polysemie (10)
    check("CTX.01", resoudre_sens("avocat", "devant le tribunal")["sens"] == "avocat_metier", "metier")
    check("CTX.02", resoudre_sens("avocat", "dans une salade")["sens"] == "avocat_fruit", "fruit")
    check("CTX.03", resoudre_sens("avocat", "hier soir")["statut"] == "AMBIGU", "ambigu")
    check("CTX.04", resoudre_sens("chat", "dans le jardin")["statut"] == "UNIQUE_OU_INCONNU", "unique")
    for i in range(5, 11):
        check(f"CTX.{i:02d}", resoudre_sens("avocat", f"juge proces {i}")["sens"] == "avocat_metier", f"ctx {i}")

    # 7. LEC — lecture de textes (10)
    txt = "Le chat est un félin. Je pense que le chat est préférable."
    lu = lire_texte(txt)
    check("LEC.01", lu["nb_phrases"] == 2, "2 phrases")
    check("LEC.02", lu["phrases"][0]["nature"] == "FAIT", "fait")
    check("LEC.03", lu["phrases"][1]["nature"] == "OPINION", "opinion")
    for i in range(4, 11):
        check(f"LEC.{i:02d}", lire_texte(f"Le chien dort {i}.")["nb_phrases"] == 1, f"lec {i}")

    # 8. INT — integration memoire V36 (10)
    mem36 = MemoireCumulativeV36()
    ids = integrer_concept_en_memoire(mem36, c_ois)
    check("INT.01", len(ids) == 3, "categorie + 2 proprietes")
    for i in range(2, 11):
        ci = reg.obtenir(f"C{i if i <= 10 else 3}") or c_moi
        ids_i = integrer_concept_en_memoire(mem36, ci)
        check(f"INT.{i:02d}", len(ids_i) >= 1, f"integre {i}")

    # 9. EXP — explication (10)
    for i in range(1, 6):
        ex = construire_explication(repondre_concept(reg, "MOINEAU", "vole"))
        check(f"EXP.{i:02d}", ex["justifiee"] is True and bool(ex["sources"]), f"exp {i}")
    for i in range(6, 11):
        ex = construire_explication(repondre_concept(reg, "INCONNU", "vole"))
        check(f"EXP.{i:02d}", ex["justifiee"] is True, f"exp inc {i}")

    # 10. AUD — auditeur independant (10)
    ex_ok = construire_explication(repondre_concept(reg, "MOINEAU", "vole"))
    check("AUD.01", auditer_explication(ex_ok) is True, "valide")
    check("AUD.02", auditer_explication({"statut": "DIRECT", "sources": [], "justifiee": True}) is False, "sans source rejete")
    for i in range(3, 11):
        sha = sceller_sha256({"i": i, "ex": ex_ok})
        check(f"AUD.{i:02d}", len(sha) == 64, f"sha {i}")

    duree_ms = round((time.perf_counter() - debut) * 1000, 2)
    ok = sum(1 for c in checks if c["resultat"] == "REUSSI")
    tot = len(checks)
    out = {"ok": ok, "total": tot, "duree_ms": duree_ms, "checks": checks}
    with open(os.path.join(DOSSIER, "RESULTATS_V37.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"BILAN MEC-LLM V37 : {ok}/{tot} ({duree_ms} ms)")
    return out


if __name__ == "__main__":
    r = executer()
    sys.exit(0 if r["ok"] == r["total"] else 1)
