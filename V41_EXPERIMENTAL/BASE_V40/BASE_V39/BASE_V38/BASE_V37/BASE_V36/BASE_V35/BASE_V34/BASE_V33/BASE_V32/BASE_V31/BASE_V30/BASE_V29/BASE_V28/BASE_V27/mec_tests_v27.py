"""
mec_tests_v27.py — SUITE EXPERIMENTALE ET VALIDATION MEC-LLM V27
=================================================================
Evalue separement :
  1. Paraphrases et equivalence semantique
  2. Coreference et contexte multi-phrases
  3. Polysemie contextuelle
  4. Comprehension etendue et gestion de l'incertitude
  5. Evaluation scellee SHA-256 sur textes inedits
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

from mec_comprehension_v27 import CompreneurV27  # noqa: E402
from mec_contexte_v27 import ContexteDiscoursV27  # noqa: E402
from mec_paraphrases_v27 import sont_equivalentes  # noqa: E402
from mec_sens_contextuel_v27 import desambiguiser  # noqa: E402


def executer() -> dict:
    debut = time.perf_counter()
    checks: list[dict] = []

    def check(code: str, ok: bool, detail: str) -> None:
        checks.append({"code": code, "resultat": "REUSSI" if ok else "ECHEC", "detail": detail})
        print(f"[{'REUSSI' if ok else 'ECHEC'}] {code} — {detail}")

    print("=" * 72)
    print("MEC-LLM V27 — COMPREHENSION DU FRANCAIS NATUREL ET DU CONTEXTE")
    print("=" * 72)

    # 1. Paraphrases et equivalence semantique
    print("\n--- 1. Paraphrases ---")
    eq1 = sont_equivalentes(
        "Le mécanicien possède une voiture.",
        "La voiture appartient au mécanicien.",
    )
    eq2 = sont_equivalentes(
        "Le mécanicien possède une voiture.",
        "Cette voiture est celle du mécanicien.",
    )
    eq3 = sont_equivalentes(
        "Le mécanicien détient une clé.",
        "Le voisin possède une maison.",
    )
    eq4 = sont_equivalentes(
        "Le soleil brille.",
        "La lune tourne.",
    )
    check("PARA.1 possede == appartient a", eq1["equivalentes"] is True, f"statut={eq1['statut']}")
    check("PARA.2 possede == est celle de", eq2["equivalentes"] is True, f"statut={eq2['statut']}")
    check("PARA.3 paires distinctes", eq3["equivalentes"] is False and eq3["statut"] == "DISTINCT",
          f"statut={eq3['statut']}")
    check("PARA.4 non reconnues -> INSUFFISANT", eq4["statut"] == "INSUFFISANT", f"statut={eq4['statut']}")

    # 2. Coreference et contexte multi-phrases
    print("\n--- 2. Coreference ---")
    ctx1 = ContexteDiscoursV27()
    ctx1.enregistrer_entite("mécanicien")
    ctx1.enregistrer_entite("voiture")
    r1 = ctx1.resoudre_pronom("il")
    r2 = ctx1.resoudre_pronom("celle-ci")
    ctx2 = ContexteDiscoursV27()
    ctx2.enregistrer_entite("mécanicien")
    ctx2.enregistrer_entite("client")
    r3 = ctx2.resoudre_pronom("il")
    r4 = ctx2.resoudre_pronom("elle")
    check("COR.1 il -> mecanicien (unique masculin)", r1["statut"] == "RESOLU" and r1["referent"] == "mécanicien",
          f"{r1}")
    check("COR.2 celle-ci -> voiture (anaphore proche)", r2["statut"] == "RESOLU" and r2["referent"] == "voiture",
          f"{r2}")
    check("COR.3 il ambigu (2 masculins)", r3["statut"] == "AMBIGU", f"{r3}")
    check("COR.4 elle inconnu (aucun feminin)", r4["statut"] == "INCONNU", f"{r4}")

    # 3. Polysemie contextuelle
    print("\n--- 3. Polysemie contextuelle ---")
    s1 = desambiguiser("avocat", "L'avocat plaide devant le tribunal pour son client.")
    s2 = desambiguiser("avocat", "Je mange un avocat mûr dans une salade.")
    s3 = desambiguiser("avocat", "Il a vu un avocat hier.")
    s4 = desambiguiser("souris", "La souris clique sur l'écran de l'ordinateur.")
    check("POL.1 avocat -> metier", s1["statut"] == "DESAMBIGUISE" and s1["sens"] == "avocat_metier", f"{s1}")
    check("POL.2 avocat -> fruit", s2["statut"] == "DESAMBIGUISE" and s2["sens"] == "avocat_fruit", f"{s2}")
    check("POL.3 avocat sans indice -> AMBIGU", s3["statut"] == "AMBIGU", f"{s3}")
    check("POL.4 souris -> informatique", s4["statut"] == "DESAMBIGUISE" and s4["sens"] == "souris_informatique", f"{s4}")

    # 4. Evaluation scellee SHA-256 sur texte inedit multi-phrases
    print("\n--- 4. Texte inedit scelle ---")
    texte_inedit = [
        "Le mécanicien possède une voiture.",
        "Il détient une clé.",
        "La voiture appartient au mécanicien.",
        "Une formulation libre et inconnue survient ici.",
    ]
    attendus = [
        ("REUSSI", "mécanicien", "possede_propriete", "voiture"),
        ("REUSSI", "mécanicien", "possede_propriete", "clé"),
        ("REUSSI", "mécanicien", "possede_propriete", "voiture"),
        ("INSUFFISANT", None, None, None),
    ]

    # Etape A : prediction AVANT revelation
    comp = CompreneurV27()
    predictions = comp.traiter_texte(texte_inedit)
    empreinte = hashlib.sha256(
        json.dumps(predictions, ensure_ascii=False, sort_keys=True).encode("utf-8")
    ).hexdigest()

    # Etape B : revelation et scoring
    ok_texte = 0
    for pred, (st_att, sj_att, rel_att, obj_att) in zip(predictions, attendus):
        ext = pred["extraction"]
        if (
            pred["statut"] == st_att
            and ext.get("sujet") == sj_att
            and ext.get("relation") == rel_att
            and ext.get("objet") == obj_att
        ):
            ok_texte += 1
    check("TEXTE.1 evaluation scellee multi-phrases", ok_texte == len(attendus),
          f"{ok_texte}/{len(attendus)} conformes sha256={empreinte[:16]}...")

    # Test negatif : texte avec coreference ambigue
    comp_amb = CompreneurV27()
    res_amb = comp_amb.traiter_texte([
        "Le mécanicien possède une voiture.",
        "Le voisin possède une maison.",
        "Il possède un chien.",
    ])
    check("TEXTE.2 coreference ambigue signalee", res_amb[2]["statut"] == "AMBIGU",
          f"statut={res_amb[2]['statut']}")

    duree_ms = round((time.perf_counter() - debut) * 1000, 2)
    ok = sum(1 for c in checks if c["resultat"] == "REUSSI")
    tot = len(checks)
    out = {
        "ok": ok,
        "total": tot,
        "duree_ms": duree_ms,
        "empreinte_predictions_sha256": empreinte,
        "checks": checks,
        "predictions_texte_inedit": predictions,
    }
    with open(os.path.join(DOSSIER, "RESULTATS_V27.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"\nBILAN MEC-LLM V27 : {ok}/{tot} ({duree_ms} ms)")
    return out


if __name__ == "__main__":
    r = executer()
    sys.exit(0 if r["ok"] == r["total"] else 1)
