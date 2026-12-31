# -*- coding: utf-8 -*-
"""
V60 — ÉTAPE 9 (mission §9) : PERSISTANCE ≥ 10 CYCLES.
Chaîne par cycle : ouverture -> intégrité -> RAPPEL des acquis -> RÉUTILISATION
(raisonnement sur acquis antérieurs) -> apprentissage -> sauvegarde -> fermeture.
Événements adversariales : SIGKILL (cycle 4), corruption de l'export (cycle 6),
restauration ANCIENNE (cycle 7), doublons de contenu et d'identifiant (cycles
3/8/11), source disparue (cycle 9), corruption de la base (cycle 10).

Mesure d'apprentissage = RAPPEL + RÉUTILISATION. La volumétrie est relevée à
titre informatif UNIQUEMENT (elle n'est pas une preuve d'apprentissage).
Aucune métrique n'est fabriquée : tout est mesuré sur la mémoire persistante réelle.
"""
import json
import os
import shutil
import signal
import subprocess
import sys
import time

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "modules"))
import mec_noyau_v60 as noyau
import mec_memoire_persistante_v60 as mem
import mec_raisonnement_v60 as rais

DOSSIER_MEM = os.path.join(RACINE, "memoire_persistante_p9")
DOSSIER_SRC = os.path.join(RACINE, "donnees_experimentales_p9")
ETIQ = "P9"
CHEMIN_EXPORT = os.path.join(DOSSIER_MEM, "export_%s.json" % ETIQ)
CHEMIN_DB = os.path.join(DOSSIER_MEM, "mec_memoire_v60_%s.db" % ETIQ)

# ---------------------------------------------------------------- contenus
def faits_cycle(k):
    """Faits appris au cycle k (id, sujet, predicat, objet, quantites, source)."""
    T1, T2 = "toxine T1", "toxine T2"
    F = {
        1: [("F-ZORGA-MANGE", "Zorga", "mange", "Gibule", None, "SRC-P9-1"),
            ("F-GIBULE-T1", "Gibule", "contient", T1, {"dose": {"valeur": 12.0, "unite": "mg/kg"}}, "SRC-P9-1"),
            ("F-T1-SEUIL", T1, "a_pour_seuil", None, {"seuil": {"valeur": 10.0, "unite": "mg/kg"}}, "SRC-P9-1")],
        2: [("F-BRUNA-MANGE", "Bruna", "mange", "Cactee", None, "SRC-P9-2"),
            ("F-CACTEE-T2", "Cactee", "contient", T2, {"dose": {"valeur": 7.0, "unite": "mg/kg"}}, "SRC-P9-2"),
            ("F-T2-SEUIL", T2, "a_pour_seuil", None, {"seuil": {"valeur": 10.0, "unite": "mg/kg"}}, "SRC-P9-2")],
        3: [("F-COLIM-MANGE", "Colim", "mange", "Esturge", None, "SRC-P9-3"),
            ("F-ESTURGE-T1", "Esturge", "contient", T1, {"dose": {"valeur": 14.0, "unite": "mg/kg"}}, "SRC-P9-3")],
        4: [("F-DORNOR-MANGE", "Dornor", "mange", "Vulpee", None, "SRC-P9-4"),
            ("F-VULPEE-T2", "Vulpee", "contient", T2, {"dose": {"valeur": 3.0, "unite": "mg/kg"}}, "SRC-P9-4")],
        5: [("F-ELIK-MANGE", "Elik", "mange", "Rondelle", None, "SRC-P9-5"),
            ("F-RONDELLE-T1", "Rondelle", "contient", T1, {"dose": {"valeur": 20.0, "unite": "mg/kg"}}, "SRC-P9-5")],
        6: [("F-ORNE-MANGE", "Orne", "mange", "Gibule", None, "SRC-P9-6")],
        7: [("F-PIKO-MANGE", "Piko", "mange", "Cactee", None, "SRC-P9-7")],
        8: [("F-TADI-MANGE", "Tadi", "mange", "Esturge", None, "SRC-P9-8")],
        9: [("F-NOVA-MANGE", "Nova", "mange", "Vulpee", None, "fichier:source_c9.txt")],
        10: [("F-LOTO-MANGE", "Loto", "mange", "Rondelle", None, "SRC-P9-10")],
        11: [("F-MIRA-MANGE", "Mira", "mange", "Brindille", None, "SRC-P9-11"),
             ("F-BRINDILLE-T2", "Brindille", "contient", T2, {"dose": {"valeur": 11.0, "unite": "mg/kg"}}, "SRC-P9-11")],
        12: [],
    }
    return F.get(k, [])

# créature -> conclusion attendue (dose vs seuil 10.0) ; cycle où sa chaîne est complète
CREATURES = {"Zorga": ("OUI", 1), "Bruna": ("NON", 2), "Colim": ("OUI", 3),
             "Dornor": ("NON", 4), "Elik": ("OUI", 5), "Orne": ("OUI", 6),
             "Piko": ("NON", 7), "Tadi": ("OUI", 8), "Nova": ("NON", 9),
             "Loto": ("OUI", 10), "Mira": ("OUI", 11)}

CYCLES_DOUBLON = (3, 8, 11)

# ---------------------------------------------------------------- helpers
def creer_fait(spec, source=None):
    cid, sujet, predicat, objet, quant, src = spec
    return noyau.creer_connaissance(cid, "FAIT", [source or src], "P9", statut="ACQUIS",
                                    sujet=sujet, predicat=predicat, objet=objet,
                                    negatif=False, quantites=quant or {})


def ajouter_faits(mp, specs, suffixe=""):
    """Ajoute les faits ; gère les ids déjà présents (reprise après incident)."""
    ajoutes, ids = [], []
    for spec in specs:
        spec2 = spec
        if suffixe:   # id différent pour une ré-apprentissage après perte
            spec2 = (spec[0] + suffixe,) + spec[1:]
        if mp.obtenir(spec2[0]) is not None:
            ids.append(spec2[0])
            continue
        mp.ajouter(creer_fait(spec2))
        ajoutes.append(spec2[0])
        ids.append(spec2[0])
    return ajoutes, ids


def regles_standard(mp):
    for rid, stc in (
            ("R1-AV", {"si": [["X", "mange", "Y"], ["Y", "contient", "T"]],
                       "alors": ["X", "accumule", "T"]}),
            ("R2-AV", {"si": [["X", "accumule", "T"]], "alors": ["X", "en_danger", "T"],
                       "quantitatif": "dose_vs_seuil"})):
        if mp.obtenir(rid) is None:
            mp.ajouter(noyau.creer_connaissance(rid, "REGLE", ["SRC-P9-R"], "P9",
                                                statut="ACQUIS", contenu="règle " + rid,
                                                conditions=stc, confiance=0.8))


def question_en_danger(mp, sujet):
    moteur = rais.MoteurRaisonnement(mp)
    moteur.chainer()
    r = moteur.deduire_cible(sujet, "en_danger")
    if r.get("abstention"):
        return "ABSTENTION:%s" % r.get("motif")
    # dérivation en_danger = dose > seuil ; negatif_prouvé = dose sous seuil
    return "NON" if r.get("negatif") else "OUI"


def rappel(mp, attendus):
    trouves = [cid for cid in attendus if mp.obtenir(cid) is not None]
    return {"attendus": len(attendus), "trouves": len(trouves),
            "taux": round(100.0 * len(trouves) / len(attendus), 1) if attendus else 100.0,
            "manquants": [c for c in attendus if c not in trouves]}


def reutilisation(mp, cycle):
    tentes, reussies, details = 0, 0, []
    for creature, (attendu, cycle_chain) in sorted(CREATURES.items()):
        if cycle_chain >= cycle:
            continue   # chaîne pas encore complète au début de CE cycle
        tentes += 1
        obtenu = question_en_danger(mp, creature)
        ok = (obtenu == attendu)
        reussies += int(ok)
        details.append({"sujet": creature, "attendu": attendu, "obtenu": obtenu, "ok": ok})
    return {"tentees": tentes, "reussies": reussies, "details": details}


def corrompre_fichier(chemin, decalage, taille=512):
    with open(chemin, "r+b") as f:
        f.seek(decalage)
        f.write(b"\x00" * taille)


def ouvrir():
    return mem.MemoirePersistante(mode="complet", session="P9", etiquette=ETIQ,
                                  dossier_mem=DOSSIER_MEM)


# ---------------------------------------------------------------- protocole
def principal():
    debut = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    # remise à zéro du banc (chaque exécution du protocole est reproductible)
    for chemin in (DOSSIER_MEM, DOSSIER_SRC,
                   os.path.join(noyau.RACINE, "sauvegardes")):
        if os.path.isdir(chemin) and ("p9" in chemin or "sauvegardes" in chemin):
            for rac, dirs, _ in os.walk(chemin):
                for d in list(dirs):
                    if d.startswith("p9_cycle"):
                        shutil.rmtree(os.path.join(rac, d))
            if chemin == DOSSIER_MEM:
                shutil.rmtree(chemin)
    os.makedirs(DOSSIER_SRC, exist_ok=True)

    metriques, attendus = [], []   # attendus = ids d'acquis devant survivre
    sauvs = {}                     # cycle -> dossier de sauvegarde
    log = lambda m: print("P9 | %s" % m, flush=True)
    log("début : %s — 12 cycles, banc remis à zéro" % debut)

    def cycle_standard(mp, k):
        nonlocal attendus
        rap = {"cycle": k, "integrite_ouverture": mp.verifier_integrite()["ok"],
               "rappel": rappel(mp, attendus),
               "reutilisation": reutilisation(mp, k)}
        specs = faits_cycle(k)
        if specs:
            ajoutes, ids = ajouter_faits(mp, specs)
            rap["apprentissage"] = {"ajoutes": len(ajoutes)}
            attendus = attendus + ids
        rap["doublons_detectes"] = 0
        return rap

    def fermer_sauver(mp, k):
        # l'export et le manifeste ne sont écrits qu'à la fermeture : les
        # produire AVANT la sauvegarde, puis fermer proprement
        mp.exporter_json()
        mp.manifeste_mettre_a_jour()
        mp.sauvegarder("p9_cycle%d" % k)
        sauvs[k] = os.path.join(noyau.RACINE, "sauvegardes", "p9_cycle%d" % k)
        mp.fermer()

    # ------------------------------------------------ cycle 1 : fondation
    mp = ouvrir()
    regles_standard(mp)
    rap = cycle_standard(mp, 1)
    metriques.append(rap)
    fermer_sauver(mp, 1)
    log("cycle 1 : rappel=%(taux)s%% réutil=%(reussies)s/%(tentees)s" % dict(
        rap["rappel"], **rap["reutilisation"]))

    # ------------------------------------------------ cycles 2–3
    for k in (2, 3):
        mp = ouvrir()
        rap = cycle_standard(mp, k)
        if k == 3:
            # doublons de CONTENU (ids neufs) : doivent être signalés, sans 2e ligne
            n_avant = mp.statistiques()["connaissances"]
            dup_ok, lances = 0, 0
            for j in range(1, 3):
                for spec in faits_cycle(j):
                    lances += 1
                    doublon, _ = mp.ajouter(creer_fait(
                        ("P9-DUP3-%s" % spec[0],) + spec[1:]))
                    dup_ok += int(bool(doublon))
            meme_id_rejete = False
            try:
                mp.ajouter(creer_fait(faits_cycle(1)[0]))
            except mem.DoublonIdentifiant:
                meme_id_rejete = True
            n_apres = mp.statistiques()["connaissances"]
            rap["doublons"] = {"contenu_signales": dup_ok, "sur_lances": lances,
                               "meme_id_rejete": meme_id_rejete,
                               "volumetrie_stable": n_avant == n_apres}
        metriques.append(rap)
        fermer_sauver(mp, k)
        log("cycle %d : rappel=%.1f%% réutil=%d/%d"
            % (k, rap["rappel"]["taux"], rap["reutilisation"]["reussies"],
               rap["reutilisation"]["tentees"]))

    # ------------------------------------------------ cycle 4 : SIGKILL
    code_enfant = '''
import sys, os, signal
sys.path.insert(0, %r)
import mec_noyau_v60 as noyau
import mec_memoire_persistante_v60 as mem
mp = mem.MemoirePersistante(mode="complet", session="P9-SIGKILL", etiquette=%r,
                            dossier_mem=%r)
for spec in %r:
    mp.ajouter(noyau.creer_connaissance(spec[0], "FAIT", [spec[5]], "P9",
                statut="ACQUIS", sujet=spec[1], predicat=spec[2], objet=spec[3],
                negatif=False, quantites=spec[4] or {}))
mp.db.commit()
sys.stderr.write("ENFANT_PRET\\n")
sys.stderr.flush()
os.kill(os.getpid(), signal.SIGKILL)
''' % (os.path.join(RACINE, "modules"), ETIQ, DOSSIER_MEM,
       [tuple(s) for s in faits_cycle(4)])
    r = subprocess.run([sys.executable, "-c", code_enfant], capture_output=True,
                       text=True, timeout=120)
    mp = ouvrir()
    integ = mp.verifier_integrite()
    ids_c4 = [s[0] for s in faits_cycle(4)]
    survivants = [c for c in ids_c4 if mp.obtenir(c) is not None]
    # resynchronisation du manifeste après mort abrupte (fermeture de rattrapage)
    mp.fermer()
    mp = ouvrir()
    integ_apres = mp.verifier_integrite()["ok"]
    _, ids = ajouter_faits(mp, faits_cycle(4))
    attendus += [c for c in ids if c not in attendus]
    rap = {"cycle": 4, "evenement": "SIGKILL",
           "sortie_enfant": (r.stderr or "").strip().splitlines()[-1:] or [],
           "integrite_apres_kill": integ["ok"], "anomalies_detectees": integ["anomalies"],
           "faits_survivants": survivants, "faits_absents": [c for c in ids_c4
                                                             if c not in survivants],
           "integrite_apres_resynchronisation": integ_apres,
           "rappel": rappel(mp, attendus), "reutilisation": reutilisation(mp, 4)}
    metriques.append(rap)
    fermer_sauver(mp, 4)
    log("cycle 4 (SIGKILL) : survivants=%d/2 intégrité=%s" %
        (len(survivants), integ["ok"]))

    # ------------------------------------------------ cycle 5
    mp = ouvrir()
    rap = cycle_standard(mp, 5)
    metriques.append(rap)
    fermer_sauver(mp, 5)
    log("cycle 5 : rappel=%.1f%% réutil=%d/%d"
        % (rap["rappel"]["taux"], rap["reutilisation"]["reussies"],
           rap["reutilisation"]["tentees"]))

    # ------------------------------------------------ cycle 6 : corruption EXPORT
    corrompre_fichier(CHEMIN_EXPORT, decalage=4096)
    mp = ouvrir()
    integ = mp.verifier_integrite()
    detection = (not integ["ok"]) and any("EXPORT" in a or "MANIFESTE" in a
                                          for a in integ["anomalies"])
    rap = {"cycle": 6, "evenement": "CORRUPTION_EXPORT",
           "integrite_ouverture": integ["ok"], "anomalies_detectees": integ["anomalies"],
           "corruption_detectee": detection}
    if detection:
        rapport_rest = mp.restaurer_sauvegarde(sauvs[5])
        mp.fermer()
        mp = ouvrir()
        rap["restauration_cycle5"] = {"integrite_ok": rapport_rest["ok"]}
        rap["rappel_apres_rest"] = rappel(mp, attendus)
        rap["reutilisation"] = reutilisation(mp, 6)
    specs = faits_cycle(6)
    _, ids = ajouter_faits(mp, specs)
    attendus += [c for c in ids if c not in attendus]
    rap["apprentissage"] = {"ajoutes": len(ids)}
    metriques.append(rap)
    fermer_sauver(mp, 6)
    log("cycle 6 (corruption export) : détectée=%s rappel=%s%%"
        % (detection, rap.get("rappel_apres_rest", {}).get("taux")))

    # ------------------------------------------------ cycle 7 : restauration ANCIENNE
    mp = ouvrir()
    rapport_rest = mp.restaurer_sauvegarde(sauvs[3])
    mp.fermer()
    mp = ouvrir()
    ids_c456 = [s[0] for k in (4, 5, 6) for s in faits_cycle(k)]
    perdus = [c for c in ids_c456 if mp.obtenir(c) is None]
    # reprise contrôlée : ré-apprentissage des acquis perdus par le rewind volontaire
    for k in (4, 5, 6):
        _, ids = ajouter_faits(mp, faits_cycle(k))
        attendus = [c for c in attendus if c in ids or mp.obtenir(c) is not None
                    or c in [s[0] for s in faits_cycle(1) + faits_cycle(2) + faits_cycle(3)]]
    attendus = sorted(set(attendus + [c for c in ids_c456
                                      if mp.obtenir(c) is not None]))
    _, ids7 = ajouter_faits(mp, faits_cycle(7))
    attendus += ids7
    rap = {"cycle": 7, "evenement": "RESTAURATION_ANCIENNE_CYCLE3",
           "integrite_post_rest": rapport_rest["ok"],
           "anomalies_post_rest": rapport_rest["anomalies"],
           "acquis_perdus_par_rewind": perdus,
           "rappel": rappel(mp, attendus), "reutilisation": reutilisation(mp, 7)}
    metriques.append(rap)
    fermer_sauver(mp, 7)
    log("cycle 7 (rewind cycle 3) : perdus=%d puis ré-appris ; rappel=%s%%"
        % (len(perdus), rap["rappel"]["taux"]))

    # ------------------------------------------------ cycle 8 : doublons massifs
    mp = ouvrir()
    rap = cycle_standard(mp, 8)
    n_avant = mp.statistiques()["connaissances"]
    dup_ok, lances = 0, 0
    for j in range(1, 8):
        for spec in faits_cycle(j):
            lances += 1
            doublon, _ = mp.ajouter(creer_fait(("P9-DUP8-%s" % spec[0],) + spec[1:]))
            dup_ok += int(bool(doublon))
    n_apres = mp.statistiques()["connaissances"]
    rap["doublons"] = {"contenu_signales": dup_ok, "sur_lances": lances,
                       "volumetrie_stable": n_avant == n_apres}
    metriques.append(rap)
    fermer_sauver(mp, 8)
    log("cycle 8 : doublons %d/%d signalés, volumétrie stable=%s"
        % (dup_ok, lances, n_avant == n_apres))

    # ------------------------------------------------ cycle 9 : source disparue
    fichier_src = os.path.join(DOSSIER_SRC, "source_c9.txt")
    with open(fichier_src, "w", encoding="utf-8") as f:
        f.write("Nova mange Vulpee (observation terrain du 2026-12-20)\n")
    mp = ouvrir()
    rap = cycle_standard(mp, 9)
    metriques.append(rap)
    fermer_sauver(mp, 9)
    # la source disparaît APRÈS l'apprentissage et la sauvegarde ; on réouvre
    os.remove(fichier_src)
    mp = ouvrir()
    con = mp.obtenir("F-NOVA-MANGE")
    metriques[-1]["source_disparue"] = {
        "fichier_supprime": not os.path.exists(fichier_src),
        "fait_conserve": con is not None,
        "provenance_intacte": bool(con and "fichier:source_c9.txt" in (con.get("source") or []))}
    log("cycle 9 (source disparue) : fait conservé=%s provenance=%s"
        % (metriques[-1]["source_disparue"]["fait_conserve"],
           metriques[-1]["source_disparue"]["provenance_intacte"]))

    # ------------------------------------------------ cycle 10 : corruption BASE
    mp.fermer()
    corrompre_fichier(CHEMIN_DB, decalage=8192)
    mp = None
    try:
        mp = ouvrir()
        integ = mp.verifier_integrite()
        detection_db = not integ["ok"]
    except Exception as e:
        integ, detection_db = {"anomalies": ["OUVERTURE_IMPOSSIBLE:%s" % e]}, True
    rap = {"cycle": 10, "evenement": "CORRUPTION_BASE",
           "ouverture_ok": mp is not None, "corruption_detectee": detection_db,
           "anomalies_detectees": integ.get("anomalies", [])}
    if mp is None:
        # restauration de secours au niveau fichier depuis la sauvegarde vérifiée 9
        for nom in (os.path.basename(CHEMIN_DB), os.path.basename(CHEMIN_EXPORT)):
            shutil.copy2(os.path.join(sauvs[9], nom), os.path.join(DOSSIER_MEM, nom))
        mp = ouvrir()
    else:
        mp.restaurer_sauvegarde(sauvs[9])
        mp.fermer()
        mp = ouvrir()
    rap["integrite_apres_rest"] = mp.verifier_integrite()["ok"]
    rap["rappel"] = rappel(mp, attendus)
    rap["reutilisation"] = reutilisation(mp, 10)
    _, ids = ajouter_faits(mp, faits_cycle(10))
    attendus += ids
    metriques.append(rap)
    fermer_sauver(mp, 10)
    log("cycle 10 (corruption base) : détectée=%s rappel=%s%%"
        % (detection_db, rap["rappel"]["taux"]))

    # ------------------------------------------------ cycle 11 : doublons finaux
    mp = ouvrir()
    rap = cycle_standard(mp, 11)
    n_avant = mp.statistiques()["connaissances"]
    dup_ok, lances = 0, 0
    for j in range(1, 11):
        for spec in faits_cycle(j):
            lances += 1
            doublon, _ = mp.ajouter(creer_fait(("P9-DUP11-%s" % spec[0],) + spec[1:]))
            dup_ok += int(bool(doublon))
    rap["doublons"] = {"contenu_signales": dup_ok, "sur_lances": lances,
                       "volumetrie_stable": n_avant == mp.statistiques()["connaissances"]}
    metriques.append(rap)
    fermer_sauver(mp, 11)
    log("cycle 11 : doublons %d/%d" % (dup_ok, lances))

    # ------------------------------------------------ cycle 12 : bilan final
    mp = ouvrir()
    rap = cycle_standard(mp, 12)
    rap["integrite_finale"] = mp.verifier_integrite()["ok"]
    rap["statistiques"] = mp.statistiques()
    metriques.append(rap)
    fermer_sauver(mp, 12)
    log("cycle 12 : rappel=%.1f%% réutil=%d/%d intégrité=%s"
        % (rap["rappel"]["taux"], rap["reutilisation"]["reussies"],
           rap["reutilisation"]["tentees"], rap["integrite_finale"]))

    # ------------------------------------------------ synthèse
    cyc = [m for m in metriques if m.get("rappel")]
    tot_reus = sum(m["reutilisation"]["reussies"] for m in cyc)
    tot_tent = sum(m["reutilisation"]["tentees"] for m in cyc)
    synthese = {
        "cycles": len(metriques),
        "rappel_global": {"trouves": sum(m["rappel"]["trouves"] for m in cyc),
                          "attendus": sum(m["rappel"]["attendus"] for m in cyc),
                          "taux": round(100.0 * sum(m["rappel"]["trouves"] for m in cyc)
                                        / max(1, sum(m["rappel"]["attendus"] for m in cyc)), 1)},
        "reutilisation_globale": {"reussies": tot_reus, "tentees": tot_tent,
                                  "taux": round(100.0 * tot_reus / max(1, tot_tent), 1)},
        "evenements": {"sigkill": "cycle 4", "corruption_export": "cycle 6",
                       "restauration_ancienne": "cycle 7", "source_disparue": "cycle 9",
                       "corruption_base": "cycle 10",
                       "doublons": "cycles 3/8/11 + tests même-id"},
        "note_volumetrie": "La volumétrie (statistiques) est relevée à titre informatif ; "
                           "la preuve d'apprentissage est le rappel + la réutilisation "
                           "effective dans le raisonnement, pas la taille.",
        "debut": debut,
    }
    out = {"protocole": "mec_persistance_v60.py", "metriques_par_cycle": metriques,
           "synthese": synthese}
    dest = os.path.join(RACINE, "rapports", "RESULTATS_PERSISTANCE_V60.json")
    with open(dest, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    print("P9 | synthèse : %s" % json.dumps(synthese, ensure_ascii=False))
    print("P9 | résultats -> %s" % dest)
    return 0


if __name__ == "__main__":
    sys.exit(principal())
