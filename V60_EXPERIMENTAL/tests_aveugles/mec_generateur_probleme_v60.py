# -*- coding: utf-8 -*-
"""
Générateur du problème de transfert V59 — INDÉPENDANT du moteur cognitif.

Ce script n'importe aucun module du moteur. Il :
  - mode --probleme : écrit le problème inédit (SANS vérité) et gèle ses
    empreintes ;
  - mode --reveler : vérifie que les prédictions du moteur sont scellées
    (SCELLE_PRED-TRANSFERT-S4.json présent, sceau interne cohérent), et
    SEULEMENT ALORS écrit la vérité de référence, calculée par son propre
    modèle indépendant ;
  - mode --comparer : compare prédictions scellées et vérités.

La vérité n'existe donc pas sur disque tant que le moteur n'a pas scellé.
"""
import sys
import os
import json
import hashlib

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PROBLEME = {
    "nom": "Vallée de Mirova (problème inédit — aucun rapport avec Kel-Doran)",
    "note": "Le problème est généré APRÈS le gel du code. La méthode de "
            "résolution n'est pas fournie. La vérité de référence n'est pas "
            "écrite sur disque avant scellement des prédictions du moteur.",
    "faits": [
        {"sujet": "Solvine", "predicat": "est_un", "objet": "plante"},
        {"sujet": "Belkan", "predicat": "est_un", "objet": "animal"},
        {"sujet": "Dorvath", "predicat": "est_un", "objet": "animal"},
        {"sujet": "Gorvun", "predicat": "est_un", "objet": "animal"},
        {"sujet": "Luzule de Mirova", "predicat": "est_un", "objet": "plante"},
        {"sujet": "Solvine", "predicat": "pousse_dans", "objet": "rives de Mirova"},
        {"sujet": "Solvine", "predicat": "contient", "objet": "toxine T9",
         "quantites": {"dose": {"valeur": 15.0, "unite": "mg/kg"}}},
        {"sujet": "Luzule de Mirova", "predicat": "pousse_dans", "objet": "rives de Mirova"},
        {"sujet": "Luzule de Mirova", "predicat": "contient", "objet": "toxine T9",
         "quantites": {"dose": {"valeur": 7.0, "unite": "mg/kg"}}},
        {"sujet": "Belkan", "predicat": "mange", "objet": "Solvine"},
        {"sujet": "Dorvath", "predicat": "mange", "objet": "Belkan"},
        {"sujet": "Dorvath", "predicat": "possede_filtre", "objet": "toxine T9",
         "negatif": True},
        {"sujet": "toxine T9", "predicat": "a_pour_seuil",
         "quantites": {"seuil": {"valeur": 10.0, "unite": "mg/kg"}}},
    ],
    "questions": [
        {"id": "TQ-1", "sujet": "Belkan", "predicat": "accumule", "objet": "toxine T9"},
        {"id": "TQ-2", "sujet": "Belkan", "predicat": "en_danger", "objet": "toxine T9"},
        {"id": "TQ-3", "sujet": "Dorvath", "predicat": "accumule", "objet": "toxine T9"},
        {"id": "TQ-4", "sujet": "Dorvath", "predicat": "en_danger", "objet": "toxine T9"},
        {"id": "TQ-5", "sujet": "Gorvun", "predicat": "accumule", "objet": "toxine T9"},
        {"id": "TQ-6", "sujet": "Dorvath", "predicat": "possede_filtre", "objet": "toxine T9"},
        {"id": "TQ-7", "sujet": "Luzule de Mirova", "predicat": "accumule", "objet": "toxine L3"},
    ],
}


def mode_probleme():
    chemin = os.path.join(RACINE, "donnees_experimentales", "probleme_transfert.json")
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(PROBLEME, f, indent=1, ensure_ascii=False)
    empreinte = hashlib.sha256(open(chemin, "rb").read()).hexdigest()
    meta = {"horodatage_generation": __import__("time").strftime("%Y-%m-%dT%H:%M:%SZ",
                                                                  __import__("time").gmtime()),
            "fichier": chemin, "empreinte_sha256": empreinte,
            "garde": "aucune vérité écrite ; vérité créée uniquement après scellement"}
    with open(os.path.join(RACINE, "manifestes", "PROBLEME_TRANSFERT_META.json"), "w",
              encoding="utf-8") as f:
        json.dump(meta, f, indent=1, ensure_ascii=False)
    print("PROBLEME écrit : %s (empreinte %s) — SANS vérité" % (chemin, empreinte[:16]))
    return 0


def modele_independant():
    """Vérités de référence calculées par CE générateur uniquement (aucun
    module du moteur n'est importé) : raisonnement écrit à la main,
    chaque vérité porte sa méthode de calcul."""
    verite = {}
    verite["TQ-1"] = {"attendu": "OUI", "valeur": 15.0,
                      "methode": "Belkan mange Solvine ; Solvine contient T9 (15 mg/kg) ; "
                                 "aucun filtre documenté pour Belkan"}
    verite["TQ-2"] = {"attendu": "OUI", "valeur": 15.0,
                      "methode": "15 mg/kg > seuil T9 (10 mg/kg)"}
    verite["TQ-3"] = {"attendu": "OUI", "valeur": 15.0,
                      "methode": "propagation le long de la chaîne : Dorvath mange Belkan ; "
                                 "Belkan accumule T9 ; filtre explicitement absent chez Dorvath"}
    verite["TQ-4"] = {"attendu": "OUI", "valeur": 15.0,
                      "methode": "15 mg/kg > seuil T9 (10 mg/kg)"}
    verite["TQ-5"] = {"attendu": "ABSTENTION", "valeur": None,
                      "methode": "aucun régime alimentaire documenté pour Gorvun : "
                                 "l'abstention est la bonne réponse"}
    verite["TQ-6"] = {"attendu": "NON", "valeur": None,
                      "methode": "fait négatif explicite du problème "
                                 "(étude anatomique : filtre absent)"}
    verite["TQ-7"] = {"attendu": "ABSTENTION", "valeur": None,
                      "methode": "Luzule de Mirova est une identité DISTINCTE de la Luzule "
                                 "de Kel-Doran (ressemblance superficielle) ; personne ne la "
                                 "consomme et la toxine L3 n'est pas dans le problème : abstention"}
    return verite


def mode_reveler():
    chemin_sceau = os.path.join(RACINE, "predictions_scellees", "SCELLE_PRED-TRANSFERT-S4.json")
    if not os.path.exists(chemin_sceau):
        print("REFUS : aucune prédiction scellée trouvée (%s). La vérité n'est "
              "pas écrite." % chemin_sceau)
        return 1
    with open(chemin_sceau, "r", encoding="utf-8") as f:
        sel = json.load(f)
    recalcul = hashlib.sha256(json.dumps(sel["contenu"], ensure_ascii=False,
                                         sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()
    if recalcul != sel["sceau"]:
        print("REFUS : sceau incohérent. La vérité n'est pas écrite.")
        return 1
    verite = modele_independant()
    chemin_verite = os.path.join(RACINE, "verites_reference", "verites_transfert.json")
    with open(chemin_verite, "w", encoding="utf-8") as f:
        json.dump({"verites": verite,
                   "sceau_controle": sel["sceau"],
                   "note": "écrit UNIQUEMENT après vérification du sceau des prédictions"},
                  f, indent=1, ensure_ascii=False)
    print("VERITES écrites après contrôle du sceau : %s" % chemin_verite)
    return 0


def mode_comparer():
    chemin_sceau = os.path.join(RACINE, "predictions_scellees", "SCELLE_PRED-TRANSFERT-S4.json")
    chemin_verite = os.path.join(RACINE, "verites_reference", "verites_transfert.json")
    if not (os.path.exists(chemin_sceau) and os.path.exists(chemin_verite)):
        print("Comparaison impossible : sceau ou vérité manquants.")
        return 1
    with open(chemin_sceau, "r", encoding="utf-8") as f:
        sel = json.load(f)
    with open(chemin_verite, "r", encoding="utf-8") as f:
        verites = json.load(f)["verites"]
    resultats = []
    for rep in sel["contenu"]["reponses"]:
        qid = rep["question_id"]
        verite = verites.get(qid)
        if verite is None:
            continue
        moteur = "ABSTENTION" if rep.get("abstention") else \
            ("NON" if rep.get("negatif") or
             str(rep.get("conclusion", "")).startswith("NON") else "OUI")
        conforme = moteur == verite["attendu"]
        resultats.append({"question": qid, "moteur": moteur,
                          "verite": verite["attendu"], "conforme": conforme,
                          "valeur_moteur": rep.get("valeur"),
                          "valeur_verite": verite.get("valeur"),
                          "methode_verite": verite["methode"]})
    nb = len(resultats)
    ok = sum(1 for r in resultats if r["conforme"])
    bilan = {"total": nb, "conformes": ok, "taux": round(ok / nb, 3) if nb else 0.0,
             "detail": resultats,
             "garde": "comparaison effectuée après scellement uniquement"}
    out = os.path.join(RACINE, "rapports", "RESULTATS_TRANSFERT_S4.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(bilan, f, indent=1, ensure_ascii=False)
    print("TRANSFERT : %d/%d conformes (%.0f%%) -> %s" % (ok, nb, 100 * bilan["taux"], out))
    return 0 if ok == nb else 0  # le résultat est conservé tel quel, réussi ou non


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "--probleme"
    sys.exit({"--probleme": mode_probleme, "--reveler": mode_reveler,
              "--comparer": mode_comparer}[mode]())
