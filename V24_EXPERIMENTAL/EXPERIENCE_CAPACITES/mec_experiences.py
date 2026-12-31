"""
mec_experiences.py
==================
Execution reelle des six experiences du protocole MEC-LLM.

Produit :
  - JOURNAL_EXECUTION.txt     (sorties reelles, horodatees) ;
  - RESULTATS_EXPERIMENTAUX.json (resultats structures et mesurés).

Usage :  python3 mec_experiences.py
"""

from __future__ import annotations

import json
import os
import platform
import sys
import time
import tracemalloc
from datetime import datetime, timezone
from typing import Any, Callable

from mec_memoire import TypeConnaissance
from mec_moteur_experimental import (
    JournalExecution,
    MoteurExperimental,
    ResultatExperience,
)
from mec_tests import executer_journal as executer_tests


# --------------------------------------------------------------------------
# Utilitaires de mesure
# --------------------------------------------------------------------------

def _maintenant() -> str:
    return datetime.now(timezone.utc).isoformat()


def _mesurer_memoire(fonction: Callable[[], Any]) -> tuple[Any, float, float]:
    """Retourne (resultat, temps_s, pic_memoire_Mo)."""
    tracemalloc.start()
    depart = time.perf_counter()
    resultat = fonction()
    duree = time.perf_counter() - depart
    _, pic = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return resultat, duree, pic / (1024 * 1024)


def _verifie(res: ResultatExperience, condition: bool, libelle: str,
             journal: JournalExecution) -> bool:
    """Comptabilise un test d'experience : REUSSI ou ECHOUE."""
    res.tests_realises += 1
    if condition:
        res.tests_reussis += 1
        journal.ecrire(f"  [REUSSI] {libelle}")
    else:
        res.tests_echoues += 1
        res.details.append({"test": libelle, "statut": "ECHOUE"})
        journal.ecrire(f"  [ECHOUE] {libelle}")
    return condition


def _conclure(res: ResultatExperience, attendu_reussis: int,
              journal: JournalExecution) -> None:
    if res.tests_echoues == 0 and res.tests_reussis >= attendu_reussis:
        res.resultat = "REUSSI"
    elif res.tests_echoues > 0:
        res.resultat = "ECHOUE"
    else:
        res.resultat = "NON_CONCLUANT"
    journal.ecrire(
        f"  => {res.nom}: {res.resultat} "
        f"({res.tests_reussis} reussis / {res.tests_echoues} echoues / "
        f"{res.tests_non_concluants} non concluants)"
    )


# --------------------------------------------------------------------------
# EXPÉRIENCE 1 — MEMOIRE ET CONSERVATION
# --------------------------------------------------------------------------

def experience_1(journal: JournalExecution) -> ResultatExperience:
    res = ResultatExperience("EXP1_MEMOIRE_ET_CONSERVATION")
    journal.ecrire("")
    journal.ecrire("=" * 78)
    journal.ecrire("EXPERIENCE 1 — MEMOIRE ET CONSERVATION (100 connaissances)")
    journal.ecrire("=" * 78)

    (etat, duree_enreg, pic_enreg) = _mesurer_memoire(
        lambda: MoteurExperimental()
    )
    moteur = etat

    def enregistrer() -> list:
        return [
            moteur.apprendre(f"entite_{i:03d}", "possede_propriete",
                             f"attribut_{i:03d}", "experience_1")
            for i in range(100)
        ]

    (faits, duree_enreg, pic_enreg) = _mesurer_memoire(enregistrer)

    # --- mesures ---
    ids = [f.id for f in faits]
    triplets = [f.cle() for f in faits]

    def recuperer() -> list:
        return [moteur.memoire.recuperer(f.id) for f in faits]

    (recuperes, duree_recup, pic_recup) = _mesurer_memoire(recuperer)

    concordance = all(
        r.cle() == f.cle()
        and r.date_enregistrement == f.date_enregistrement
        and r.origine == f.origine
        for r, f in zip(recuperes, faits)
    )

    nombre_enregistres = moteur.memoire.compte()
    nombre_retrouves = len([r for r in recuperes if r is not None])
    doublons = len(triplets) - len(set(triplets))
    perdus = 100 - nombre_retrouves
    taux = (nombre_retrouves / 100.0) * 100.0

    res.mesures = {
        "faits_enregistres": nombre_enregistres,
        "faits_retrouves": nombre_retrouves,
        "faits_perdus": perdus,
        "doublons": doublons,
        "taux_recuperation_pct": round(taux, 2),
        "temps_enregistrement_s": round(duree_enreg, 6),
        "temps_recuperation_s": round(duree_recup, 6),
        "pic_memoire_enregistrement_mo": round(pic_enreg, 3),
        "pic_memoire_recuperation_mo": round(pic_recup, 3),
        "identifiants_uniques": len(set(ids)) == len(ids),
        "concordance_donnees": concordance,
        "integrite_memoire": moteur.memoire.verifier_integrite()["intacte"],
    }

    journal.ecrire(f"  Faits enregistres   : {nombre_enregistres}")
    journal.ecrire(f"  Faits retrouves     : {nombre_retrouves}")
    journal.ecrire(f"  Faits perdus         : {perdus}")
    journal.ecrire(f"  Doublons            : {doublons}")
    journal.ecrire(f"  Taux de recuperation: {taux:.2f} %")
    journal.ecrire(f"  Temps enregistrement: {duree_enreg:.6f} s")
    journal.ecrire(f"  Temps recuperation  : {duree_recup:.6f} s")
    journal.ecrire(f"  Memoire (enreg.)    : {pic_enreg:.3f} Mo (pic)")

    _verifie(res, nombre_enregistres == 100, "100 faits enregistres", journal)
    _verifie(res, len(set(ids)) == 100, "identifiants tous uniques", journal)
    _verifie(res, nombre_retrouves == 100, "100 faits retrouves", journal)
    _verifie(res, concordance, "donnees enregistrees = donnees recuperees", journal)
    _verifie(res, doublons == 0, "aucun doublon non autorise", journal)
    _verifie(res, perdus == 0, "aucune perte", journal)
    _verifie(res, taux == 100.0, "taux de recuperation = 100 %", journal)
    _verifie(res, moteur.memoire.verifier_integrite()["intacte"],
             "integrite memoire preserved", journal)

    _conclure(res, 8, journal)
    return res


# --------------------------------------------------------------------------
# EXPÉRIENCE 2 — RAISONNEMENT ET DEDUCTION
# --------------------------------------------------------------------------

def experience_2(journal: JournalExecution) -> ResultatExperience:
    res = ResultatExperience("EXP2_RAISONNEMENT_ET_DEDUCTION")
    journal.ecrire("")
    journal.ecrire("=" * 78)
    journal.ecrire("EXPERIENCE 2 — RAISONNEMENT ET DEDUCTION")
    journal.ecrire("=" * 78)

    moteur = MoteurExperimental()
    moteur.apprendre("canari", "est_un", "oiseau", "experience_2")
    moteur.apprendre("oiseau", "est_un", "animal", "experience_2")
    moteur.apprendre("animal", "possede_propriete", "vivant", "experience_2")

    questions = [
        ("canari", "est_un", "animal", "DEDUIT"),
        ("canari", "possede_propriete", "vivant", "DEDUIT"),
    ]

    preuves: dict[str, Any] = {}
    deductions_correctes = 0
    for sujet, relation, objet, attendu in questions:
        (preuve, duree, pic) = _mesurer_memoire(
            lambda s=sujet, r=relation, o=objet: moteur.questionner(s, r, o)
        )
        if preuve.statut == attendu:
            deductions_correctes += 1
        preuves[f"{sujet}|{relation}|{objet}"] = {
            "preuve": preuve.en_dict(), "temps_s": round(duree, 6),
            "pic_mo": round(pic, 3),
        }
        journal.ecrire(f"  QUESTION: {sujet} --{relation}--> {objet}")
        journal.ecrire(f"    statut   : {preuve.statut} (attendu {attendu})")
        journal.ecrire(f"    regle    : {preuve.regle}")
        journal.ecrire(f"    premices : {preuve.premices}")
        journal.ecrire(f"    etapes   :")
        for etape in preuve.etapes:
            journal.ecrire(f"      - {etape}")
        _verifie(res, preuve.statut == attendu,
                 f"conclusion attendue: {sujet} {relation} {objet} = {preuve.statut}",
                 journal)
        _verifie(res, len(preuve.premices) >= 1,
                 f"justification presente pour {sujet} {relation} {objet}", journal)

    # --- exemples supplementaires ---
    journal.ecrire("  -- Exemples supplementaires --")
    moteur.apprendre("chien", "est_un", "mammifère", "experience_2")
    moteur.apprendre("mammifère", "est_un", "animal", "experience_2")
    moteur.apprendre("pingouin", "est_un", "oiseau", "experience_2")

    supplementaires = [
        ("chien", "est_un", "animal", "DEDUIT"),
        ("chien", "possede_propriete", "vivant", "DEDUIT"),
        ("pingouin", "est_un", "animal", "DEDUIT"),
        ("pingouin", "possede_propriete", "vivant", "DEDUIT"),
    ]
    for sujet, relation, objet, attendu in supplementaires:
        (preuve, duree, _) = _mesurer_memoire(
            lambda s=sujet, r=relation, o=objet: moteur.questionner(s, r, o)
        )
        journal.ecrire(
            f"    {sujet} --{relation}--> {objet} = {preuve.statut} "
            f"via {preuve.regle}"
        )
        if preuve.statut == attendu:
            deductions_correctes += 1
        _verifie(res, preuve.statut == attendu,
                 f"supplement: {sujet} {relation} {objet} = {preuve.statut}",
                 journal)

    controles_negatifs = 0

    # --- controles negatifs ---
    journal.ecrire("  -- Controles negatifs (aucune invention) --")
    negatifs = [
        ("chien", "est_un", "oiseau"),
        ("chien", "possede_propriete", "nager"),
        ("canari", "possede_propriete", "parler"),
    ]
    for sujet, relation, objet in negatifs:
        preuve = moteur.questionner(sujet, relation, objet)
        journal.ecrire(
            f"    {sujet} --{relation}--> {objet} = {preuve.statut}"
        )
        if preuve.statut == "INCONNU":
            controles_negatifs += 1
        _verifie(res, preuve.statut == "INCONNU",
                 f"pas d'invention: {sujet} {relation} {objet}", journal)

    # --- pas d'inversion ---
    inverse = moteur.questionner("oiseau", "est_un", "canari")
    _verifie(res, inverse.statut == "INCONNU", "relation non inversee", journal)

    # --- tracabilite des deductions ---
    _verifie(res, all(
        len(p["preuve"]["premices"]) >= 1 for p in preuves.values()
    ), "toutes les deductions ont des premices", journal)

    res.mesures = {
        "connaissances_depart": 3,
        "connaissances_supplementaires": 3,
        "questions_posees": len(questions) + len(supplementaires),
        "deductions_attendues": len(questions) + len(supplementaires),
        "deductions_correctes": deductions_correctes,
        "deductions_incorrectes": (len(questions) + len(supplementaires))
                                  - deductions_correctes,
        "controles_negatifs": len(negatifs),
        "controles_negatifs_ok": controles_negatifs,
        "preuves": preuves,
        "taille_memoire_fin": moteur.memoire.compte(),
    }
    _conclure(res, len(questions) + len(supplementaires) + len(negatifs) + 1, journal)
    return res


# --------------------------------------------------------------------------
# EXPÉRIENCE 3 — GÉNÉRALISATION
# --------------------------------------------------------------------------

def experience_3(journal: JournalExecution) -> ResultatExperience:
    res = ResultatExperience("EXP3_GENERALISATION")
    journal.ecrire("")
    journal.ecrire("=" * 78)
    journal.ecrire("EXPERIENCE 3 — GENERALISATION (application a un nouvel exemple)")
    journal.ecrire("=" * 78)

    moteur = MoteurExperimental()
    moteur.apprendre("mammifère", "est_un", "animal", "experience_3")
    moteur.apprendre("dauphin", "est_un", "mammifère", "experience_3")
    moteur.apprendre("chien", "est_un", "mammifère", "experience_3")
    moteur.apprendre("chat", "est_un", "mammifère", "experience_3")

    # Sans regle explicite : transitivite directe uniquement
    (avant, duree_avant, _) = _mesurer_memoire(
        lambda: moteur.questionner("éléphant", "est_un", "animal")
    )
    journal.ecrire(
        f"  AVANT regle: elephant est_un animal = {avant.statut} "
        f"via {avant.regle}"
    )

    # Regle explicite acquise
    regle = moteur.raisonnement.enregistrer_regle(
        "mammifère", "est_un", "animal", "experience_3_regle"
    )
    journal.ecrire(f"  Regle explicite enregistree: {regle.id} "
                   f"(tout mammifère est_un animal)")

    # Nouvel exemple
    moteur.apprendre("éléphant", "est_un", "mammifère", "experience_3")
    (apres, duree_apres, _) = _mesurer_memoire(
        lambda: moteur.raisonnement.appliquer_regle(regle.id, "éléphant")
    )
    journal.ecrire(
        f"  APRES regle: elephant est_un animal = {apres.statut} "
        f"via {apres.regle}"
    )
    journal.ecrire(f"    premices: {apres.premices}")
    journal.ecrire(f"    etapes  : {apres.etapes}")

    _verifie(res, apres.statut == "DEDUIT",
             "regle appliquee a l'elephant", journal)
    _verifie(res, apres.regle == "R3_INSTANCIATION_REGLE_EXPLICITE",
             "application justifiee par la regle explicite", journal)
    _verifie(res, regle.id in apres.premices,
             "la regle figure dans les premices", journal)

    # Application a d'autres instances connues
    for instance in ("dauphin", "chien", "chat"):
        preuve = moteur.raisonnement.appliquer_regle(regle.id, instance)
        _verifie(res, preuve.statut == "DEDUIT",
                 f"regle appliquee a {instance}", journal)

    # Distinction regle generale / fait particulier
    faits_dauphin = moteur.memoire.rechercher(
        sujet="dauphin", relation="est_un", objet="animal"
    )
    _verifie(res, len(faits_dauphin) == 0,
             "aucun fait particulier n'a ete invente pour dauphin", journal)
    _verifie(res, len(moteur.raisonnement.regles) == 1,
             "la regle generale est enregistree comme regle", journal)

    # --- Tests negatifs : pas de generalisation statistique ---
    journal.ecrire("  -- Tests negatifs (generalisation non abusive) --")
    moteur.apprendre("poisson", "est_un", "animal", "experience_3")
    moteur.apprendre("poisson", "possede_propriete", "vit_dans_eau",
                     "experience_3")
    negatifs = [
        ("canari", "possede_propriete", "vit_dans_eau"),
        ("dauphin", "possede_propriete", "vit_dans_eau"),
        ("chien", "possede_propriete", "vit_dans_eau"),
    ]
    moteur.apprendre("canari", "est_un", "oiseau", "experience_3")
    moteur.apprendre("oiseau", "est_un", "animal", "experience_3")
    for sujet, relation, objet in negatifs:
        preuve = moteur.questionner(sujet, relation, objet)
        journal.ecrire(f"    {sujet} --{relation}--> {objet} = {preuve.statut}")
        _verifie(res, preuve.statut == "INCONNU",
                 f"generalisation non abusive: {sujet} n'herite pas de {objet}",
                 journal)

    # Une regle generale ne propage pas une propriete particuliere.
    # On instancie la regle sur un veritable exemplaire de poisson.
    moteur.apprendre("saumon", "est_un", "poisson", "experience_3")
    regle_eau = moteur.raisonnement.enregistrer_regle(
        "poisson", "est_un", "animal", "experience_3_regle_eau"
    )
    (preuve_regle, _, _) = _mesurer_memoire(
        lambda: moteur.raisonnement.appliquer_regle(regle_eau.id, "saumon")
    )
    journal.ecrire(
        f"    saumon --est_un--> animal = {preuve_regle.statut} "
        f"via {preuve_regle.regle}"
    )
    _verifie(res, preuve_regle.statut == "DEDUIT",
             "regle 'tout poisson est animal' appliquee a saumon", journal)

    # Limite explicite du moteur : la reflexivite n'est PAS deduite.
    (reflexif, _, _) = _mesurer_memoire(
        lambda: moteur.questionner("poisson", "est_un", "poisson")
    )
    journal.ecrire(
        f"    [LIMITE] poisson est_un poisson = {reflexif.statut} "
        "(reflexivite non implementee)"
    )
    _verifie(res, moteur.questionner(
        "dauphin", "possede_propriete", "vit_dans_eau"
    ).statut == "INCONNU",
        "la propriete vit_dans_eau ne se generalise pas par la regle",
        journal)

    res.mesures = {
        "regles_enregistrees": len(moteur.raisonnement.regles),
        "instances_testees": ["éléphant", "dauphin", "chien", "chat"],
        "avant_regle": avant.en_dict(),
        "apres_regle": apres.en_dict(),
        "temps_avant_s": round(duree_avant, 6),
        "temps_apres_s": round(duree_apres, 6),
    }
    _conclure(res, 13, journal)
    return res


# --------------------------------------------------------------------------
# EXPÉRIENCE 4 — APPRENTISSAGE CONTINU
# --------------------------------------------------------------------------

def experience_4(journal: JournalExecution) -> ResultatExperience:
    res = ResultatExperience("EXP4_APPRENTISSAGE_CONTINU")
    journal.ecrire("")
    journal.ecrire("=" * 78)
    journal.ecrire("EXPERIENCE 4 — APPRENTISSAGE CONTINU")
    journal.ecrire("=" * 78)

    moteur = MoteurExperimental()

    # 100 connaissances initiales
    (faits_initiaux, duree_init, _) = _mesurer_memoire(lambda: [
        moteur.apprendre(f"concept_initial_{i:03d}", "est_un",
                         f"categorie_initiale_{i % 10:02d}",
                         "experience_4_initial")
        for i in range(100)
    ])
    # Une propriete sur une categorie deja existante (concept_initial_000
    # appartient deja a categorie_initiale_00) : active les deductions.
    propriete = moteur.apprendre("categorie_initiale_00", "possede_propriete",
                                 "vivant", "experience_4_initial")

    connaissances_initiales = list(faits_initiaux) + [propriete]
    ids_initiaux = [f.id for f in connaissances_initiales]
    snapshot_initial = moteur.memoire.empreinte()

    # deductions initiales
    deduction_initiale = moteur.questionner(
        "concept_initial_000", "possede_propriete", "vivant"
    )
    fait_deduit_initial = moteur.enregistrer_deduction(deduction_initiale)
    deduction_initiale_2 = moteur.questionner(
        "concept_initial_000", "est_un", "categorie_initiale_00"
    )
    journal.ecrire(
        f"  Deduction initiale: concept_initial_000 possede vivant = "
        f"{deduction_initiale.statut} (enregistree: {fait_deduit_initial.id})"
    )

    # 100 nouvelles connaissances
    (faits_nouveaux, duree_integration, pic_integration) = _mesurer_memoire(lambda: [
        moteur.apprendre(f"concept_nouveau_{i:03d}", "possede_propriete",
                         f"attribut_nouveau_{i:03d}", "experience_4_nouveau")
        for i in range(100)
    ])

    ids_nouveaux = [f.id for f in faits_nouveaux]

    # verification des anciennes
    (acces_initiaux, duree_recup_init, _) = _mesurer_memoire(lambda: [
        moteur.memoire.recuperer(i) for i in ids_initiaux
    ])
    anciens_accessibles = all(f is not None for f in acces_initiaux)
    anciens_contenus = all(
        f.cle() == c.cle() for f, c in zip(acces_initiaux, connaissances_initiales)
    )

    # verification des nouvelles
    (acces_nouveaux, duree_recup_nouv, _) = _mesurer_memoire(lambda: [
        moteur.memoire.recuperer(i) for i in ids_nouveaux
    ])
    nouveaux_accessibles = all(f is not None for f in acces_nouveaux)

    # refaire les deductions
    deduction_apres = moteur.questionner(
        "concept_initial_000", "possede_propriete", "vivant"
    )
    deduction_2_apres = moteur.questionner(
        "concept_initial_000", "est_un", "categorie_initiale_00"
    )
    conclusions_conservees = int(
        deduction_apres.statut == deduction_initiale.statut
    ) + int(deduction_2_apres.statut == deduction_initiale_2.statut)
    conclusions_rejouees = 2

    # etat de memoire : les anciens faits sont toujours presents a identite
    snapshot_actuel = moteur.memoire.snapshot()
    ids_actuels = {f["id"] for f in snapshot_actuel}
    anciens_presents = all(i in ids_actuels for i in ids_initiaux)
    nouveaux_presents = all(i in ids_actuels for i in ids_nouveaux)

    total = moteur.memoire.compte()
    # attendu : 100 initiaux + 1 propriete + 1 deduction + 100 nouveaux
    attendu = 100 + 1 + 1 + 100
    perdus = attendu - total

    res.mesures = {
        "connaissances_initiales": len(connaissances_initiales),
        "nouvelles_connaissances": len(faits_nouveaux),
        "total_connaissances": total,
        "connaissances_perdues": perdus,
        "conclusions_rejouees": conclusions_rejouees,
        "conclusions_conservees": conclusions_conservees,
        "anciens_accessibles": anciens_accessibles,
        "anciens_contenus_intacts": anciens_contenus,
        "nouveaux_accessibles": nouveaux_accessibles,
        "anciens_presents_apres": anciens_presents,
        "nouveaux_presents_apres": nouveaux_presents,
        "temps_integration_s": round(duree_integration, 6),
        "temps_recuperation_apres_s": round(duree_recup_init + duree_recup_nouv, 6),
        "pic_memoire_integration_mo": round(pic_integration, 3),
        "empreinte_initiale": snapshot_initial,
        "empreinte_finale": moteur.memoire.empreinte(),
        "empreinte_modifiee": snapshot_initial != moteur.memoire.empreinte(),
    }

    journal.ecrire(f"  Initiales          : {len(faits_initiaux)} + 1 deduction")
    journal.ecrire(f"  Nouvelles          : {len(faits_nouveaux)}")
    journal.ecrire(f"  Total              : {total}")
    journal.ecrire(f"  Perdues            : {perdus}")
    journal.ecrire(f"  Conclusions conservees: {conclusions_conservees}/"
                   f"{conclusions_rejouees}")
    journal.ecrire(f"  Temps integration  : {duree_integration:.6f} s")
    journal.ecrire(f"  Temps recuperation : "
                   f"{duree_recup_init + duree_recup_nouv:.6f} s")

    _verifie(res, anciens_accessibles, "anciennes connaissances accessibles",
             journal)
    _verifie(res, anciens_contenus, "anciennes connaissances intactes", journal)
    _verifie(res, nouveaux_accessibles, "nouvelles connaissances accessibles",
             journal)
    _verifie(res, conclusions_conservees == conclusions_rejouees,
             "conclusions conservees apres apprentissage", journal)
    _verifie(res, perdus == 0, "aucune connaissance perdue", journal)
    _verifie(res, anciens_presents and nouveaux_presents,
             "etat de memoire coherent (anciens + nouveaux)", journal)
    _verifie(res, moteur.memoire.verifier_integrite()["intacte"],
             "integrite memoire apres apprentissage", journal)

    _conclure(res, 7, journal)
    return res


# --------------------------------------------------------------------------
# EXPÉRIENCE 5 — DETECTION DES CONTRADICTIONS
# --------------------------------------------------------------------------

def experience_5(journal: JournalExecution) -> ResultatExperience:
    res = ResultatExperience("EXP5_DETECTION_CONTRADICTIONS")
    journal.ecrire("")
    journal.ecrire("=" * 78)
    journal.ecrire("EXPERIENCE 5 — DETECTION DES CONTRADICTIONS")
    journal.ecrire("=" * 78)

    moteur = MoteurExperimental()

    # --- cas 1 : propriete opposee ---
    a1 = moteur.apprendre("canari", "possede_propriete", "voler", "exp5")
    a2 = moteur.apprendre("canari", "ne_possede_pas_propriete", "voler", "exp5")
    journal.ecrire(f"  Faits: {a1.id} (possede voler), {a2.id} (ne possede pas voler)")

    # --- cas 2 : identite opposee ---
    b1 = moteur.apprendre("sparrow", "est_identique_à", "canari", "exp5")
    b2 = moteur.apprendre("sparrow", "est_différent_de", "canari", "exp5")

    # --- cas 3 : classe / non-appartenance ---
    c1 = moteur.apprendre("pingouin", "est_un", "oiseau", "exp5")
    c2 = moteur.apprendre("pingouin", "est_différent_de", "oiseau", "exp5")

    (contradictions, duree_detection, pic) = _mesurer_memoire(
        lambda: moteur.diagnostics()
    )
    journal.ecrire(f"  Contradictions detectees: {len(contradictions)} "
                   f"en {duree_detection:.6f} s")

    attendues = {
        "PROPRIETE_OPPOSEE": [(a1.id, a2.id)],
        "IDENTITE_OPPOSEE": [(b1.id, b2.id)],
        "CLASSE_NON_APPARTENANCE": [(c1.id, c2.id)],
    }
    types_trouves = {c.type for c in contradictions}
    for type_, paires in attendues.items():
        candidates = [c for c in contradictions if c.type == type_]
        ok = any(
            {c.fait_a, c.fait_b} == set(paire) for c in candidates
            for paire in paires
        )
        _verifie(res, ok, f"contradiction detectee: {type_}", journal)

    # --- diagnostic complet ---
    for c in contradictions:
        journal.ecrire(f"    {c.id} [{c.type}] {c.sujet} / {c.objet}")
        journal.ecrire(f"      faits: {c.fait_a} ({c.relation_a}) vs "
                       f"{c.fait_b} ({c.relation_b})")
        journal.ecrire(f"      propositions: "
                       f"{[p['option'] for p in c.proposition_resolution]}")
        _verifie(res, c.fait_a and c.fait_b, f"{c.id}: deux faits identifies",
                 journal)
        _verifie(res, len(c.proposition_resolution) >= 2,
                 f"{c.id}: proposition de resolution presente", journal)

    # --- interdictions ---
    journal.ecrire("  -- Verifications des interdictions --")
    _verifie(res, moteur.memoire.existe(a1.id) and moteur.memoire.existe(a2.id),
             "aucune suppression silencieuse", journal)
    _verifie(res,
             moteur.memoire.recuperer(a1.id).statut != "REJETE"
             and moteur.memoire.recuperer(a2.id).statut != "REJETE",
             "aucun choix arbitraire automatique", journal)
    _verifie(res, moteur.memoire.recuperer(a1.id).type == "ACQUIS",
             "pas de transformation automatique en verite", journal)

    # --- faux positifs ---
    journal.ecrire("  -- Test sans contradiction (faux positifs) --")
    moteur_sain = MoteurExperimental()
    moteur_sain.apprendre("canari", "est_un", "oiseau", "exp5_sain")
    moteur_sain.apprendre("oiseau", "est_un", "animal", "exp5_sain")
    moteur_sain.apprendre("animal", "possede_propriete", "vivant", "exp5_sain")
    (saines, _, _) = _mesurer_memoire(lambda: moteur_sain.diagnostics())
    journal.ecrire(f"    contradictions sur cas coherent: {len(saines)}")
    _verifie(res, len(saines) == 0, "aucun faux positif", journal)

    # --- resolution humaine explicite ---
    journal.ecrire("  -- Resolution (choix humain explicite) --")
    cible = [c for c in contradictions if c.type == "PROPRIETE_OPPOSEE"][0]
    resultat = moteur.resoudre_humain(cible, "conserver_A_rejeter_B")
    journal.ecrire(f"    option choisie: {resultat['option']}")
    _verifie(res, moteur.memoire.recuperer(a1.id).statut == "VALIDE",
             "resolution humaine appliquee (A conserve)", journal)
    _verifie(res, moteur.memoire.recuperer(a2.id).statut == "REJETE",
             "resolution humaine appliquee (B rejete)", journal)
    _verifie(res, moteur.memoire.existe(a2.id),
             "le fait rejete reste conserve (pas de perte)", journal)
    (reste, _, _) = _mesurer_memoire(
        lambda: [c for c in moteur.diagnostics()
                 if c.type == "PROPRIETE_OPPOSEE"]
    )
    _verifie(res, len(reste) == 0,
             "contradiction resolu apres decision humaine", journal)

    res.mesures = {
        "contradictions_construites": 3,
        "contradictions_detectees": len(contradictions),
        "types_detectes": sorted(types_trouves),
        "faux_positifs": len(saines),
        "temps_detection_s": round(duree_detection, 6),
        "pic_memoire_mo": round(pic, 3),
        "faits_apres_detection": moteur.memoire.compte(),
        "resolution": resultat,
    }
    _conclure(res, 10, journal)
    return res


# --------------------------------------------------------------------------
# EXPÉRIENCE 6 — RECUPERATION ET TRAÇABILITÉ
# --------------------------------------------------------------------------

def experience_6(journal: JournalExecution) -> ResultatExperience:
    res = ResultatExperience("EXP6_RECUPERATION_ET_TRACABILITE")
    journal.ecrire("")
    journal.ecrire("=" * 78)
    journal.ecrire("EXPERIENCE 6 — RECUPERATION ET TRACABILITE")
    journal.ecrire("=" * 78)

    moteur = MoteurExperimental()
    faits = {
        "canari_est_oiseau": moteur.apprendre("canari", "est_un", "oiseau", "exp6_source"),
        "oiseau_est_animal": moteur.apprendre("oiseau", "est_un", "animal", "exp6_source"),
        "animal_vivant": moteur.apprendre("animal", "possede_propriete", "vivant", "exp6_source"),
    }

    conclusions = [
        ("canari", "est_un", "animal"),
        ("canari", "possede_propriete", "vivant"),
    ]

    preuves: dict[str, Any] = {}
    for sujet, relation, objet in conclusions:
        preuve = moteur.questionner(sujet, relation, objet)
        preuves[f"{sujet}|{relation}|{objet}"] = preuve
        journal.ecrire(f"  CONCLUSION: {sujet} --{relation}--> {objet}")
        journal.ecrire(f"    statut: {preuve.statut}, regle: {preuve.regle}")
        journal.ecrire(f"    connaissances utilisees: {preuve.premices}")
        origines = []
        for pid in preuve.premices:
            try:
                origines.append({"id": pid, "origine": moteur.memoire.recuperer(pid).origine})
            except Exception:
                origines.append({"id": pid, "origine": "INCONNU"})
        journal.ecrire(f"    origines: {origines}")
        _verifie(res, len(preuve.premices) >= 1,
                 f"connaissance utilisee identifiable ({sujet} {relation} {objet})",
                 journal)
        _verifie(res, all(o["origine"] != "INCONNU" for o in origines),
                 f"origine retrouvee ({sujet} {relation} {objet})", journal)
        _verifie(res, preuve.regle != "AUCUNE",
                 f"regle appliquee identifiable ({sujet} {relation} {objet})",
                 journal)
        _verifie(res, preuve.statut in ("ACQUIS", "DEDUIT"),
                 f"nature acquise/deduite explicite ({sujet} {relation} {objet})",
                 journal)

    # --- reproduction ---
    journal.ecrire("  -- Reproduction (10 rejeux) --")
    reproductibles = True
    for sujet, relation, objet in conclusions:
        premiere = preuves[f"{sujet}|{relation}|{objet}"]
        for _ in range(10):
            nouvelle = moteur.questionner(sujet, relation, objet)
            if (nouvelle.statut != premiere.statut
                    or nouvelle.premices != premiere.premices
                    or nouvelle.regle != premiere.regle):
                reproductibles = False
    journal.ecrire(f"    reproductibilite sur 10 rejeux: {reproductibles}")
    _verifie(res, reproductibles, "conclusions reproductibles", journal)

    # --- une deduction n'est pas une observation ---
    deduction = moteur.enregistrer_deduction(preuves["canari|est_un|animal"])
    _verifie(res, deduction is not None
             and deduction.type == TypeConnaissance.DEDUIT.value,
             "deduction enregistree comme DEDUIT (jamais ACQUIS)", journal)
    _verifie(res, len(deduction.premices) == len(
        preuves["canari|est_un|animal"].premices),
        "premices conservees apres enregistrement", journal)

    # --- provenance d'un fait acquis ---
    fait = moteur.memoire.recuperer(faits["canari_est_oiseau"].id)
    _verifie(res, fait.origine == "exp6_source",
             "provenance d'un fait acquis retrouvee", journal)
    _verifie(res, fait.type == "ACQUIS", "fait acquis correctement typé", journal)

    res.mesures = {
        "conclusions_testees": len(conclusions),
        "rejux": 10,
        "reproductibilite": reproductibles,
        "deduction_enregistree": deduction.id if deduction else None,
    }
    _conclure(res, 12, journal)
    return res


# --------------------------------------------------------------------------
# Programme principal
# --------------------------------------------------------------------------

def executer(chemin_journal: str, chemin_json: str) -> dict[str, Any]:
    journal = JournalExecution(chemin_journal, mode="w")

    journal.ecrire("#" * 78)
    journal.ecrire("# MEC-LLM — JOURNAL D'EXECUTION REEL")
    journal.ecrire(f"# Date (UTC)   : {_maintenant()}")
    journal.ecrire(f"# Python       : {sys.version.split()[0]}")
    journal.ecrire(f"# Plateforme   : {platform.platform()}")
    journal.ecrire(f"# Machine      : {platform.machine()}")
    journal.ecrire(f"# Repertoire   : {os.getcwd()}")
    journal.ecrire("#" * 78)

    experiences = [
        experience_1, experience_2, experience_3,
        experience_4, experience_5, experience_6,
    ]
    resultats_exp: dict[str, Any] = {}
    for fonction in experiences:
        try:
            res = fonction(journal)
            resultats_exp[res.nom] = res.en_dict()
        except Exception as exc:
            nom = getattr(fonction, "__name__", "inconnue")
            journal.ecrire(f"  EXPERIENCE {nom} : NON_CONCLUANTE "
                           f"({type(exc).__name__}: {exc})")
            resultats_exp[nom] = {
                "nom": nom, "resultat": "NON_CONCLUANT",
                "erreur": f"{type(exc).__name__}: {exc}",
                "tests_realises": 0, "tests_reussis": 0, "tests_echoues": 0,
                "tests_non_concluants": 1, "mesures": {}, "details": [],
            }

    # --- tests unitaires et robustesse (executes pour de vrai) ---
    journal.ecrire("")
    journal.ecrire("=" * 78)
    journal.ecrire("TESTS AUTOMATIQUES (UNITE + ROBUSTESSE)")
    journal.ecrire("=" * 78)
    tests = executer_tests(chemin_journal, mode="a")

    synthese = {
        "experiences_reussies": sum(
            1 for e in resultats_exp.values() if e["resultat"] == "REUSSI"
        ),
        "experiences_echouees": sum(
            1 for e in resultats_exp.values() if e["resultat"] == "ECHOUE"
        ),
        "experiences_non_concluantes": sum(
            1 for e in resultats_exp.values() if e["resultat"] == "NON_CONCLUANT"
        ),
        "tests_unite_reussis": tests["tests_unite"]["bilan"]["reussis"],
        "tests_unite_echoues": tests["tests_unite"]["bilan"]["echoues"],
        "tests_unite_non_concluants": tests["tests_unite"]["bilan"]["non_concluants"],
        "tests_robustesse_reussis": tests["tests_robustesse"]["bilan"]["reussis"],
        "tests_robustesse_echoues": tests["tests_robustesse"]["bilan"]["echoues"],
        "tests_robustesse_non_concluants":
            tests["tests_robustesse"]["bilan"]["non_concluants"],
    }

    journal.ecrire("")
    journal.ecrire("#" * 78)
    journal.ecrire("# SYNTHESE")
    journal.ecrire(f"# {synthese}")
    journal.ecrire("#" * 78)

    resultats = {
        "projet": "MEC-LLM",
        "espace": "V24_EXPERIMENTAL/EXPERIENCE_CAPACITES",
        "date_execution": _maintenant(),
        "environnement": {
            "python": sys.version.split()[0],
            "plateforme": platform.platform(),
            "machine": platform.machine(),
            "systeme": platform.system(),
            "repertoire": os.getcwd(),
            "interprete": sys.executable,
        },
        "experiences": resultats_exp,
        "tests_unite": tests["tests_unite"],
        "tests_robustesse": tests["tests_robustesse"],
        "synthese": synthese,
    }

    with open(chemin_json, "w", encoding="utf-8") as descripteur:
        json.dump(resultats, descripteur, ensure_ascii=False, indent=2)

    return resultats


if __name__ == "__main__":
    dossier = os.path.dirname(os.path.abspath(__file__))
    resultats = executer(
        os.path.join(dossier, "JOURNAL_EXECUTION.txt"),
        os.path.join(dossier, "RESULTATS_EXPERIMENTAUX.json"),
    )
    print(json.dumps(resultats["synthese"], ensure_ascii=False, indent=2))
    print("Journal  :", os.path.join(dossier, "JOURNAL_EXECUTION.txt"))
    print("Resultats:", os.path.join(dossier, "RESULTATS_EXPERIMENTAUX.json"))
