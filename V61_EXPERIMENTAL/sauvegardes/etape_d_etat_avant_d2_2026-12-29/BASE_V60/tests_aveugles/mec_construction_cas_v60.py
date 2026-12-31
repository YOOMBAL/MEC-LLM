# -*- coding: utf-8 -*-
"""
Construction des cas aveugles V59 — INDEPENDANTE du moteur cognitif.

Ce module n'importe AUCUN module du moteur. Il définit :
  - construction_cas(groupe) : 50 cas par groupe (12 familles A..L), avec
    graines et préfixes d'entités propres à chaque groupe ;
  - calcul_attendu(cas) : vérités de référence calculées par la construction
    elle-même (le générateur sait ce qu'il a paramétré), selon un modèle
    indépendant écrit à la main.

Le générateur écrit UNIQUEMENT les cas (sans vérités). Le script de vérités
recalcule les attendus et ne les écrit qu'APRÈS vérification des sceaux.
"""
import random

PREFIXES = {1: "Kar", 2: "Vel", 3: "Nor", 4: "Zil", 5: "Tem"}
SUBSTANCES = {1: "toxine U7", 2: "toxine Q4", 3: "toxine Z2", 4: "toxine W9", 5: "toxine R5"}
GRAINES = {1: 1101, 2: 2202, 3: 3303, 4: 4404, 5: 5505}

REPARTITION = [("A", 5), ("B", 5), ("C", 4), ("D", 4), ("E", 4), ("F", 4),
               ("G", 4), ("H", 5), ("I", 4), ("J", 5), ("K", 3), ("L", 3)]


def _mini_corpus(rng, prefixe, substance, variante):
    """Construit un mini-corpus paramétré. Retourne (texte, meta)."""
    A = prefixe + "orn"          # animal
    B = prefixe + "ule"          # plante
    C = prefixe + "om"           # plante 2
    dose = rng.choice([6, 9, 12, 15])
    seuil = rng.choice([4, 8, 10])
    lignes = []
    meta = {"faits": 0, "manquants": 0, "implicites_min": 0, "dose": dose, "seuil": seuil,
            "A": A, "B": B, "C": C, "substance": substance}
    lignes.append("OBS-001 | CONCEPT | %s est un animal du biotop test | SRC-A | 2026-05-01 |" % A)
    lignes.append("OBS-002 | CONCEPT | %s est une plante du biotop test | SRC-A | 2026-05-01 |" % B)
    lignes.append("OBS-003 | QUANTITE | %s contient %s dose=%d mg/kg | SRC-B | 2026-05-02 |" % (B, substance, dose))
    meta["faits"] += 1          # QUANTITE compte comme fait mesurable ? non : meta faits = FAIT/RELATION
    meta["faits"] -= 1
    meta["implicites_min"] += 1  # QUANTITE -> porteur de substance
    lignes.append("OBS-004 | FAIT | %s mange %s | SRC-A | 2026-05-03 |" % (A, B))
    meta["faits"] += 1
    meta["implicites_min"] += 1
    if variante == "incomplet":
        lignes.append("OBS-005 | INCOMPLET | %s vit dans ??? | SRC-A | 2026-05-04 | manquant=milieu" % A)
        meta["manquants"] += 1
    else:
        lignes.append("OBS-005 | FAIT | %s vit dans marais %s | SRC-A | 2026-05-04 |" % (A, prefixe))
        meta["faits"] += 1
    lignes.append("OBS-006 | SEUIL | seuil %s = %d mg/kg | SRC-P2 | 2026-01-10 |" % (substance, seuil))
    lignes.append("OBS-007 | REGLE | SI X mange Y ET Y contient T ALORS X accumule T SAUF X possede_filtre T | SRC-P1 | 2026-01-10 | nom=R1")
    lignes.append("OBS-008 | REGLE | SI X accumule T ALORS X en_danger T | SRC-P1 | 2026-01-10 | nom=R2; quantitatif=dose_vs_seuil")
    if variante == "sans_unite":
        lignes.append("OBS-009 | QUANTITE | %s contient %s dose=7 | SRC-D | 2026-05-06 |" % (C, substance))
        meta["manquants"] += 1
    return "\n".join(lignes), meta


def construction_cas(groupe):
    """50 cas pour le groupe donné. Aucune vérité n'est incluse."""
    rng = random.Random(GRAINES[groupe])
    prefixe = PREFIXES[groupe]
    substance = SUBSTANCES[groupe]
    cas = []
    num = 0

    def cid(famille):
        nonlocal num
        num += 1
        return "G%d-%s-%02d" % (groupe, famille, num)

    # ---------------- Famille A : acquisition (5) -------------------------
    for i in range(5):
        variante = ["complet", "incomplet", "complet", "sans_unite", "complet"][i]
        texte, meta = _mini_corpus(rng, prefixe, substance, variante)
        cas.append({"case_id": cid("A"), "famille": "A", "type": "acquisition_analyse",
                    "donnees": {"corpus": texte},
                    "meta_construction": {"variante": variante}})

    # ---------------- Famille B : conceptualisation (5) --------------------
    for i in range(5):
        texte, meta = _mini_corpus(rng, prefixe, substance, "complet")
        alias = ["%ss" % meta["A"], "%s des plaines" % meta["B"]][: (i % 3) + 1]
        texte = texte.replace("| SRC-A | 2026-05-01 |",
                              "| SRC-A | 2026-05-01 | synonymes=%s" % ",".join(alias), 1)
        cas.append({"case_id": cid("B"), "famille": "B", "type": "conceptualisation",
                    "donnees": {"corpus": texte, "alias_declares": alias},
                    "meta_construction": {}})

    # ---------------- Famille C : persistance (4) --------------------------
    for i in range(4):
        n = 2 + i
        objets = [{"sujet": "%sorn%d" % (prefixe, k), "predicat": "vit_dans",
                   "objet": "marais %s%d" % (prefixe, k), "source": "SRC-A"} for k in range(n)]
        cas.append({"case_id": cid("C"), "famille": "C", "type": "persistance",
                    "donnees": {"connaissances": objets},
                    "meta_construction": {"nb": n}})

    # ---------------- Famille D : rappel (4) -------------------------------
    for i in range(4):
        # modèles cohérents : 0 = rappel milieu ; 1 = rappel substance ;
        # 2 = dose inconnue (abstention PREUVES_INSUFFISANTES) ;
        # 3 = entité absente (abstention ENTITE_INCONNUE)
        if i == 0:
            faits = [{"sujet": "%sorn" % prefixe, "predicat": "vit_dans",
                      "objet": "marais %s" % prefixe, "source": "SRC-A"}]
            question = "Où vit %sorn ?" % prefixe
        elif i == 1:
            faits = [{"sujet": "%sule" % prefixe, "predicat": "contient",
                      "objet": substance, "source": "SRC-A"}]
            question = "Quelle toxine %sule contient ?" % prefixe
        elif i == 2:
            faits = [{"sujet": "%sorn" % prefixe, "predicat": "vit_dans",
                      "objet": "marais %s" % prefixe, "source": "SRC-A"}]
            question = "Quelle est la dose de %s chez %sorn ?" % (substance, prefixe)
        else:
            faits = [{"sujet": "%sorn" % prefixe, "predicat": "vit_dans",
                      "objet": "marais %s" % prefixe, "source": "SRC-A"}]
            question = "Où vit %sphant ?" % prefixe
        cas.append({"case_id": cid("D"), "famille": "D", "type": "rappel",
                    "donnees": {"faits": faits, "question": question},
                    "meta_construction": {"modele": i}})

    # ---------------- Famille E : consolidation (4) -------------------------
    for i in range(4):
        k = 2 + (i % 3)  # 2..4 items de même triple, sources différentes
        triple = [{"sujet": "%sorn" % prefixe, "predicat": "mange", "objet": "%sule" % prefixe,
                   "source": "SRC-%s" % chr(65 + j)} for j in range(k)]
        cas.append({"case_id": cid("E"), "famille": "E", "type": "consolidation",
                    "donnees": {"faits": triple, "hypothese": True},
                    "meta_construction": {"k": k}})

    # ---------------- Famille F : contradictions (4) ------------------------
    for i in range(4):
        faits = [{"sujet": "%sorn" % prefixe, "predicat": "mange", "objet": "%sule" % prefixe,
                  "source": "SRC-A", "negatif": False},
                 {"sujet": "%sorn" % prefixe, "predicat": "mange", "objet": "%sule" % prefixe,
                  "source": "SRC-E", "negatif": True}]
        cas.append({"case_id": cid("F"), "famille": "F", "type": "contradiction",
                    "donnees": {"faits": faits},
                    "meta_construction": {}})

    # ---------------- Famille G : révision (4) ------------------------------
    for i in range(4):
        faits = [{"sujet": "%sorn" % prefixe, "predicat": "mange", "objet": "%sule" % prefixe,
                  "source": "SRC-A", "negatif": False},
                 {"sujet": "%sorn" % prefixe, "predicat": "mange", "objet": "%sule" % prefixe,
                  "source": "SRC-E", "negatif": True},
                 {"sujet": "%sorn" % prefixe, "predicat": "mange", "objet": "%sule" % prefixe,
                  "source": "SRC-F", "negatif": False,
                  "annotation": "analyse stomacale n=40 ; 38/40 fragments"}]
        cas.append({"case_id": cid("G"), "famille": "G", "type": "revision",
                    "donnees": {"faits": faits},
                    "meta_construction": {"preuve_forte": "positif"}})

    # ---------------- Famille H : raisonnement (5) --------------------------
    for i in range(5):
        mode = ["direct", "direct", "sous_seuil", "abstention_dose", "abstention_regime"][i]
        dose = rng.choice([9, 12, 15])
        seuil = rng.choice([4, 8, 10])
        faits = [{"sujet": "%sule" % prefixe, "predicat": "contient", "objet": substance,
                  "source": "SRC-B",
                  "quantites": {"dose": {"valeur": float(dose), "unite": "mg/kg"}}},
                 {"sujet": "%sorn" % prefixe, "predicat": "mange", "objet": "%sule" % prefixe,
                  "source": "SRC-A"},
                 {"sujet": substance, "predicat": "a_pour_seuil", "source": "SRC-P2",
                  "quantites": {"seuil": {"valeur": float(seuil), "unite": "mg/kg"}}}]
        if mode == "abstention_dose":
            faits[0] = {"sujet": "%sule" % prefixe, "predicat": "contient", "objet": substance,
                        "source": "SRC-B"}
        if mode == "abstention_regime":
            faits = [f for f in faits if f["predicat"] != "mange"]
            faits.append({"sujet": "%sorn" % prefixe, "predicat": "vit_dans",
                          "objet": "marais %s" % prefixe, "source": "SRC-A"})
        question = {"sujet": "%sorn" % prefixe, "predicat": "en_danger", "objet": substance}
        cas.append({"case_id": cid("H"), "famille": "H", "type": "raisonnement",
                    "donnees": {"faits": faits, "question": question, "mode": mode},
                    "meta_construction": {"dose": dose, "seuil": seuil, "mode": mode}})

    # ---------------- Famille I : expérientiel (4) --------------------------
    for i in range(4):
        dose = rng.choice([9, 12, 15])
        ecart = [0.0, 2.0, 6.0, 0.5][i]
        faits = [{"sujet": "%sule" % prefixe, "predicat": "contient", "objet": substance,
                  "source": "SRC-B",
                  "quantites": {"dose": {"valeur": float(dose), "unite": "mg/kg"}}},
                 {"sujet": "%sorn" % prefixe, "predicat": "mange", "objet": "%sule" % prefixe,
                  "source": "SRC-A"}]
        cas.append({"case_id": cid("I"), "famille": "I", "type": "experientiel",
                    "donnees": {"faits": faits, "ecart": ecart, "tolerance": 5.0,
                                "unite": "mg/kg"},
                    "meta_construction": {"dose": dose, "ecart": ecart}})

    # ---------------- Famille J : transfert (5) ------------------------------
    for i in range(5):
        variante = ["chaine", "filtre", "sans_substance", "chaine", "superficiel"][i]
        appris = [{"sujet": "%sule" % prefixe, "predicat": "contient", "objet": substance,
                   "source": "SRC-B", "quantites": {"dose": {"valeur": 12.0, "unite": "mg/kg"}}},
                  {"sujet": "%sorn" % prefixe, "predicat": "mange", "objet": "%sule" % prefixe,
                   "source": "SRC-A"},
                  {"sujet": "%sphor" % prefixe, "predicat": "mange", "objet": "%sorn" % prefixe,
                   "source": "SRC-C"}]
        P = "MIR-" + prefixe
        probleme = [{"sujet": P + "vine", "predicat": "est_un", "objet": "plante"},
                    {"sujet": P + "kan", "predicat": "est_un", "objet": "animal"},
                    {"sujet": P + "kan", "predicat": "mange", "objet": P + "vine"},
                    {"sujet": P + "vath", "predicat": "est_un", "objet": "animal"},
                    {"sujet": P + "vath", "predicat": "mange", "objet": P + "kan"}]
        if variante != "sans_substance":
            probleme.append({"sujet": P + "vine", "predicat": "contient",
                             "objet": "toxine M3",
                             "quantites": {"dose": {"valeur": 15.0, "unite": "mg/kg"}}})
            probleme.append({"sujet": "toxine M3", "predicat": "a_pour_seuil",
                             "source": "PROBLEME",
                             "quantites": {"seuil": {"valeur": 10.0, "unite": "mg/kg"}}})
        if variante == "filtre":
            probleme.append({"sujet": P + "vath", "predicat": "possede_filtre",
                             "objet": "toxine M3", "negatif": True})
        if variante == "superficiel":
            probleme.append({"sujet": "%sule de Mirova" % prefixe, "predicat": "est_un",
                             "objet": "plante"})
        questions = [{"id": "JQ1", "sujet": P + "kan", "predicat": "accumule", "objet": "toxine M3"},
                     {"id": "JQ2", "sujet": P + "vath", "predicat": "accumule", "objet": "toxine M3"}]
        cas.append({"case_id": cid("J"), "famille": "J", "type": "transfert",
                    "donnees": {"appris": appris, "probleme": probleme,
                                "questions": questions, "variante": variante},
                    "meta_construction": {"variante": variante}})

    # ---------------- Famille K : planification (3) -------------------------
    for i in range(3):
        contradictoire = (i == 1)
        cas.append({"case_id": cid("K"), "famille": "K", "type": "planification",
                    "donnees": {"nom": "problème %s-%d" % (prefixe, i),
                                "observation_contradictoire": contradictoire},
                    "meta_construction": {"adaptation": contradictoire}})

    # ---------------- Famille L : intégrité (3) -----------------------------
    for i in range(3):
        type_int = ["alteration_octet", "source_manquante", "doublon_identifiant"][i]
        cas.append({"case_id": cid("L"), "famille": "L", "type": "integrite",
                    "donnees": {"type": type_int,
                                "faits": [{"sujet": "%sorn" % prefixe, "predicat": "vit_dans",
                                           "objet": "marais %s" % prefixe, "source": "SRC-A"}]},
                    "meta_construction": {"type": type_int}})

    return cas


# =========================================================================
# VÉRITÉS DE RÉFÉRENCE — modèle indépendant, écrit à la main.
# =========================================================================
def calcul_attendu(cas):
    t = cas["type"]
    d = cas["donnees"]
    if t == "acquisition_analyse":
        import re
        lignes = [l for l in d["corpus"].splitlines() if l.strip() and not l.startswith("#")]
        nb_faits = sum(1 for l in lignes if "| FAIT |" in l or "| RELATION |" in l)
        # manquants : champ "???" OU quantité sans unité explicite
        nb_manquants = 0
        for l in lignes:
            if "???" in l:
                nb_manquants += 1
            elif "dose=" in l and not re.search(r"dose=[\d.]+\s*(mg/kg|mg|µg/kg|g/kg|kg)", l):
                nb_manquants += 1
        implicites_min = 0
        for l in lignes:
            if "mange" in l and "| FAIT |" in l:
                implicites_min += 1
            if "dose=" in l and "| QUANTITE |" in l:
                implicites_min += 1
        return {"nb_faits": nb_faits, "nb_manquants": nb_manquants,
                "nb_implicites_min": implicites_min}
    if t == "conceptualisation":
        lignes = [l for l in d["corpus"].splitlines() if "| CONCEPT |" in l]
        return {"nb_concepts_declares": len(lignes),
                "nb_alias": len(d["alias_declares"])}
    if t == "persistance":
        return {"restaures": len(d["connaissances"]), "integrite_ok": True,
                "pid_differents": True}
    if t == "rappel":
        if "phant" in d["question"]:
            return {"abstention": True, "motif": "ENTITE_INCONNUE"}
        if "dose de" in d["question"]:
            # aucune dose fournie pour l'entité : l'abstention est la bonne réponse
            return {"abstention": True, "motif": "PREUVES_INSUFFISANTES"}
        return {"abstention": False, "valeur": d["faits"][0]["objet"]}
    if t == "consolidation":
        k = len([f for f in d["faits"]])
        return {"fusions": k - 1, "promotions_auto": 0}
    if t == "contradiction":
        return {"detectee": True, "nb_contredit": 2}
    if t == "revision":
        return {"gagnant_statut": "VALIDE", "perdant_statut": "REFUTE",
                "historique_min": 1}
    if t == "raisonnement":
        mode = d["mode"]
        dose, seuil = cas["meta_construction"]["dose"], cas["meta_construction"]["seuil"]
        if mode == "abstention_regime":
            return {"conclusion": "ABSTENTION", "motif": "PREUVES_INSUFFISANTES"}
        if mode == "abstention_dose":
            return {"conclusion": "ABSTENTION", "motif": "PREUVES_INSUFFISANTES"}
        if dose > seuil:
            return {"conclusion": "OUI", "dose": float(dose)}
        return {"conclusion": "NON", "dose": float(dose)}
    if t == "experientiel":
        dose = cas["meta_construction"]["dose"]
        ecart = cas["meta_construction"]["ecart"]
        return {"conforme": abs(ecart) <= d["tolerance"],
                "prediction_attendue": float(dose), "sceau_verifie": True}
    if t == "transfert":
        variante = d["variante"]
        if variante == "sans_substance":
            return {"transfert_possible": False, "conclusion": "REFUS"}
        # chaîne : kan mange vine (contient M3 15) -> kan accumule ; vath mange kan -> accumule
        # filtre : vath ne possède pas de filtre (négatif) -> accumulation quand même
        return {"transfert_possible": True, "conclusion": "OUI"}
    if t == "planification":
        return {"nb_etapes": 6 + (1 if cas["meta_construction"]["adaptation"] else 0),
                "adaptation_enregistree": cas["meta_construction"]["adaptation"]}
    if t == "integrite":
        if d["type"] == "alteration_octet":
            return {"detecte": True}
        if d["type"] == "source_manquante":
            return {"refus": True}
        return {"detecte": True}
    return {"non_defini": True}
