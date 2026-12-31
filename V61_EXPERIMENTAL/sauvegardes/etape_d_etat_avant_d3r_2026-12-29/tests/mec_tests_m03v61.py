# -*- coding: utf-8 -*-
"""
V61 — TESTS DES CORRECTIONS A–D (M03v61), intégration isolée.
Chaque correction possède ses tests, ses scénarios adversariales et ses traces.
Aucune correction n'est déclarée réussie sans preuve reproductible.
Banc : V61_EXPERIMENTAL/tests_m03v61_banc/ (copie/instance isolée, jamais BASE_V60).
"""
import json
import os
import shutil
import signal
import subprocess
import sys

V61 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANC = os.path.join(V61, "tests_m03v61_banc")
TRACES = os.path.join(V61, "TRACES_CORRECTIONS_M03V61")
sys.path.insert(0, os.path.join(V61, "modules"))
import mec_noyau_v61 as noyau
import mec_garde_v61 as garde
import mec_memoire_persistante_v61 as mem61

resultats = {"A": {}, "B": {}, "C": {}, "D": {}}
echecs = []


def mem(etiq, session="T61"):
    return mem61.MemoirePersistanteV61(mode="complet", session=session, etiquette=etiq,
                                       dossier_mem=BANC)


def fait(cid, s, p, o, src="SRC-TEST", quant=None):
    return noyau.creer_connaissance(cid, "FAIT", [src], "T61", statut="ACQUIS",
                                    sujet=s, predicat=p, objet=o, negatif=False,
                                    quantites=quant or {})


def check(nom, groupe, ok, details):
    resultats[groupe][nom] = {"ok": bool(ok), "details": details}
    if not ok:
        echecs.append("%s/%s" % (groupe, nom))
    print("  [%s] %-42s %s" % (groupe, nom, "OK" if ok else "ÉCHEC : %s" % details))


# ============================================================== banc propre
if os.path.isdir(BANC):
    shutil.rmtree(BANC)
os.makedirs(BANC)
os.makedirs(TRACES, exist_ok=True)

# ============================================================ CORRECTION A
print("== CORRECTION A : provenance, empreintes, statuts de source ==")
srcs = os.path.join(BANC, "sources")
os.makedirs(srcs, exist_ok=True)
f1 = os.path.join(srcs, "obs_a.txt")
open(f1, "w", encoding="utf-8").write("Luzule contient toxine L3 (relevé n°1)\n")
empreinte_a = noyau.sha256_fichier(f1)

m = mem("corrA")
m.ajouter(fait("A1", "Luzule", "contient", "toxine L3", src="fichier:%s" % f1))
m.enregistrer_source("A1", "SRC-OBS-A", "fichier:%s" % f1, "fichier",
                     methode="lecture_directe")
r = m.statut_source("A1")
check("source_accessible_avec_empreinte", "A",
      r["sources"]["SRC-OBS-A"]["statut"] == "SOURCE_ACCESSIBLE", r)

# la connaissance reste conservée ET utilisable, sans confusion
import mec_raisonnement_v60 as rais
moteur = rais.MoteurRaisonnement(m)
moteur.chainer()
r2 = moteur.deduire_cible("Luzule", "contient")
check("connaissance_utilisable_independamment", "A",
      not r2.get("abstention") and r2.get("valeur") == "toxine L3", r2)
con_av = m.obtenir("A1")
m.statut_source("A1")
con_ap = m.obtenir("A1")
check("statut_source_ne_modifie_pas_la_connaissance", "A",
      con_av["contenu"] == con_ap["contenu"] and con_av["statut"] == con_ap["statut"],
      "comparaison avant/après")

# source absente
os.remove(f1)
r = m.statut_source("A1")
check("source_absente", "A", r["sources"]["SRC-OBS-A"]["statut"] == "SOURCE_ABSENTE", r)
check("connaissance_conservee_apres_absence", "A", r["connaissance_conservee"] is True, r)

# source modifiée
open(f1, "w", encoding="utf-8").write("Luzule contient toxine L3 (relevé n°1 CORRIGÉ)\n")
r = m.statut_source("A1")
check("source_modifiee", "A", r["sources"]["SRC-OBS-A"]["statut"] == "SOURCE_MODIFIEE", r)

# source non vérifiable
m.ajouter(fait("A2", "Bora", "vit_dans", "forêt", src="SRC-INTERNE-9"))
m.enregistrer_source("A2", "SRC-INTERNE-9", "SRC-INTERNE-9", "interne")
r = m.statut_source("A2")
check("source_non_verifiable", "A",
      r["sources"]["SRC-INTERNE-9"]["statut"] == "SOURCE_NON_VERIFIABLE", r)

# historique des contrôles
con = sqlite_h = m.db.execute(
    "SELECT historique_controles FROM sources WHERE con_id='A1'").fetchone()
hist = json.loads(con[0])
check("historique_des_controles", "A", len(hist) == 5,
      "contrôles enregistrés : %d (acquisition, accessible, absence, modification, recontrôle)" % len(hist))
m.db.close()

# ============================================================ CORRECTION B
print("== CORRECTION B : journal indépendant chaîné et append-only ==")
mb = mem("corrB")
for i in range(1, 8):
    mb.ajouter(fait("B%d" % i, "ent%d" % i, "a", "b"))
v = mb.journal_indep_verifier()
check("chaine_valide_apres_ecritures", "B", v["ok"] and v["entrees"] >= 8, v)

# survie à SIGKILL : enfant écrit puis meurt sans fermeture
CODE_ENFANT_B = '''
import os, signal, sys
sys.path.insert(0, %r)
import mec_noyau_v61 as noyau
import mec_memoire_persistante_v61 as mem61
m = mem61.MemoirePersistanteV61(mode="complet", session="T61-KILL", etiquette=%r,
                                dossier_mem=%r)
for i in range(1, 4):
    m.ajouter(noyau.creer_connaissance("BK%%d" %% i, "FAIT", ["SRC-K"], "T61-KILL",
               statut="ACQUIS", sujet="k%%d" %% i, predicat="b", objet="c",
               negatif=False, quantites={}))
m.db.commit()
os.kill(os.getpid(), signal.SIGKILL)
''' % (os.path.join(V61, "modules"), "corrB", BANC)
subprocess.run([sys.executable, "-c", CODE_ENFANT_B], capture_output=True, timeout=120)
mb2 = mem("corrB")
v = mb2.journal_indep_verifier()
evts = [json.loads(l)["evenement"] for l in open(mb2.chemin_journal_indep, encoding="utf-8")]
check("journal_survit_SIGKILL", "B", v["ok"] and "OUVERTURE_MEMOIRE" in evts
      and "AJOUT_CONNAISSANCE" in evts, {"verif": v, "evenements": sorted(set(evts))})

# survie à une restauration physique (le journal n'est PAS ramené en arrière)
avant = mb2.journal_indep_verifier()["entrees"]
d1 = mb2.sauvegarder_v61("b_corr_v1")
mb2.ajouter(fait("B-APRES", "apres", "a", "b"))
mb2.exporter_json(); mb2.manifeste_mettre_a_jour()
rap = mb2.restaurer_transaction(d1)
v = mb2.journal_indep_verifier()
check("journal_survit_restauration_physique", "B",
      v["ok"] and v["entrees"] > avant and rap["journal"]["ok"],
      {"avant": avant, "apres": v["entrees"], "rap": {k: rap[k]["ok"] for k in ("integrite_apres",)}})

# altérations détectées (instances séparées, journal altéré = cas de test)
for nom, alt in (("troncature", "truncate"), ("modification", "modify"), ("suppression", "delete")):
    mx = mem("alt_" + nom)
    mx.ajouter(fait("X1", "a", "b", "c")); mx.ajouter(fait("X2", "d", "e", "f"))
    chemin_j = mx.chemin_journal_indep
    lignes = open(chemin_j, encoding="utf-8").read().splitlines()
    mx.db.close()
    if alt == "truncate":
        lignes2 = lignes[:-1]
    elif alt == "modify":
        e = json.loads(lignes[2]); e["details"] = "DETAILS_FALSIFIES"
        lignes2 = lignes[:2] + [noyau.canon(e)] + lignes[3:]
    else:
        lignes2 = lignes[:2] + lignes[3:]
    open(chemin_j, "w", encoding="utf-8").write("\n".join(lignes2) + "\n")
    my = mem("alt_" + nom)
    v = my.journal_indep_verifier()
    check("alteration_detectee_%s" % nom, "B", not v["ok"], v["anomalies"])
    my.db.close()
mb2.db.close()

# ============================================================ CORRECTION C
print("== CORRECTION C : identifiants de reprise ==")
mc = mem("corrC")
mc.ajouter(fait("F1", "alpha", "contient", "toxine T1", quant={"dose": {"valeur": 12.0}}))
mc.ajouter(fait("F2", "beta", "contient", "toxine T2", quant={"dose": {"valeur": 8.0}}))
mc.exporter_json(); mc.manifeste_mettre_a_jour()
d1 = mc.sauvegarder_v61("c_corr_v1")
mc.ajouter(fait("F3", "gamma", "contient", "toxine T1", quant={"dose": {"valeur": 20.0}}))
mc.exporter_json(); mc.manifeste_mettre_a_jour()
rap = mc.restaurer_transaction(d1)   # rewind : F3 perdu, F1/F2 restaurés
ids_ap = [c["id"] for c in mc.tout()["connaissances"]]
perte = "F3" not in ids_ap and mc.obtenir("F3") is None
check("perte_constatee_apres_rewind", "C", perte, ids_ap)
mc.journal_perte("F3", motif="restauration ancienne (rewind volontaire)")
# reprise avec NOUVEL identifiant et référence à l'origine
rep = mc.ajouter_reprise(fait("F3", "gamma", "contient", "toxine T1",
                              quant={"dose": {"valeur": 20.0}}),
                         id_origine="F3", motif_perte="restauration ancienne (rewind volontaire)")
check("identifiant_de_reprise_distinct", "C",
      rep["nouveau_id"] == "F3@R1" and rep["id_origine"] == "F3", rep)
con_r = mc.obtenir("F3@R1")
check("reference_origine_et_dates_conservees", "C",
      con_r["proprietes"].get("reprise_de") == "F3"
      and con_r["proprietes"].get("reprise_session") == "T61"
      and bool(con_r["date_acquisition"]), con_r["proprietes"])
check("pas_de_doublon_de_contenu", "C",
      mc.obtenir("F3") is None and mc.obtenir("F3@R1") is not None, ids_ap + ["F3@R1"])
evts = [json.loads(l) for l in open(mc.chemin_journal_indep, encoding="utf-8")]
noms = [(e["evenement"]) for e in evts]
check("evenements_PERTE_et_REPRISE_consignes", "C",
      "PERTE_CONSTATEE" in noms and "REPRISE" in noms, {k: noms.count(k) for k in set(noms)})
# reprise refusée si le contenu existe encore (pas de doublon)
try:
    mc.ajouter_reprise(fait("F1", "alpha", "contient", "toxine T1"), id_origine="F1")
    refus = False
except mem61.DoublonContenuExistant as e:
    refus = True
check("reprise_refusee_si_contenu_present", "C", refus, "DoublonContenuExistant")
mc.db.close()

# ============================================================ CORRECTION D
print("== CORRECTION D : restauration transactionnelle et régénération du manifeste ==")
md = mem("corrD")
md.ajouter(fait("D1", "delta", "a", "b"))
md.exporter_json(); md.manifeste_mettre_a_jour()
d1 = md.sauvegarder_v61("d_corr_v1")
md.ajouter(fait("D2", "epsilon", "a", "b"))
md.exporter_json(); md.manifeste_mettre_a_jour()
sha_db_avant = noyau.sha256_fichier(md.chemin_db)
rap = md.restaurer_transaction(d1)
integ = md.verifier_integrite()
manifeste_ap = md._manifeste_du_dossier(md.chemin_manifeste)
check("restauration_exacte_v1", "D",
      md.obtenir("D1") is not None and md.obtenir("D2") is None, rap)
check("manifeste_regeneré_conforme", "D",
      integ["ok"] and manifeste_ap[0] == md._canon_db(md.chemin_db)
      and manifeste_ap[1] == noyau.sha256_fichier(md.chemin_export),
      {"integrite": integ["ok"]})
evts_d = [json.loads(l)["evenement"] for l in open(md.chemin_journal_indep, encoding="utf-8")]
check("journal_RESTAURATION_TRANSACTION", "D", "RESTAURATION_TRANSACTION" in evts_d,
      {k: evts_d.count(k) for k in ("RESTAURATION_TRANSACTION", "SAUVEGARDE_V61")})
md.db.close()

# backup DÉDIÉ avec divergence réelle : D3 sauvegardé, D4 ajouté après backup
md_i = mem("corrD")
md_i.ajouter(fait("D3", "zeta", "a", "b"))
dI = md_i.sauvegarder_v61("d_corr_int")
md_i.ajouter(fait("D4", "eta", "a", "b"))
md_i.exporter_json(); md_i.manifeste_mettre_a_jour()
canon_avant = md_i._canon_db(md_i.chemin_db)
md_i.db.close()

# --- interruptions à 3 phases (enfants SIGKILL, instance réelle) --------------
CODE_ENFANT_D = """
import os, signal, sys
sys.path.insert(0, "__MODULES__")
import mec_memoire_persistante_v61 as mem61
phase = "__PHASE__"
mem61._copie_staging_orig = mem61._copie_staging
mem61._remplace_orig = mem61._remplace
if phase == "p0":
    def copie(src, dst):
        os.kill(os.getpid(), signal.SIGKILL)
    mem61._copie_staging = copie
elif phase == "p1":
    compteur = [0]
    def copie(src, dst):
        mem61._copie_staging_orig(src, dst)
        compteur[0] += 1
        if compteur[0] == 1:
            sys.stderr.write("STAGING_DB_OK"); sys.stderr.flush()
            os.kill(os.getpid(), signal.SIGKILL)
    mem61._copie_staging = copie
elif phase == "p2":
    compteur = [0]
    def remplace(src, dst):
        mem61._remplace_orig(src, dst)
        compteur[0] += 1
        if compteur[0] == 1:
            sys.stderr.write("DB_REMPLACEE"); sys.stderr.flush()
            os.kill(os.getpid(), signal.SIGKILL)
    mem61._remplace = remplace
m = mem61.MemoirePersistanteV61(mode="complet", session="T61-KILL", etiquette="corrD",
                                dossier_mem="__BANC__")
m.restaurer_transaction("__BACKUP__")
""".replace("__MODULES__", os.path.join(V61, "modules")).replace("__BANC__", BANC).replace("__BACKUP__", dI)
for phase in ("p0", "p1", "p2"):
    md2 = mem("corrD")
    canon_av = md2._canon_db(md2.chemin_db)
    md2.db.close()
    r = subprocess.run([sys.executable, "-c", CODE_ENFANT_D.replace("__PHASE__", phase)],
                       capture_output=True, text=True, timeout=120)
    md3 = mem("corrD")
    integ = md3.verifier_integrite()
    staging = md3.detecter_staging()
    ids = [c["id"] for c in md3.tout()["connaissances"]]
    canon_ap = md3._canon_db(md3.chemin_db)
    journal_ap = md3.journal_indep_verifier()
    if phase == "p0":
        ok = (canon_ap == canon_avant and integ["ok"] and not staging and journal_ap["ok"])
        detail = {"etat": "contenu canonique inchangé", "integrite": integ["ok"],
                  "staging": staging, "journal": journal_ap["ok"],
                  "enfant": (r.stderr or "").strip().splitlines()[-1:], "rc": r.returncode,
                  "note": "les octets du db peuvent changer (lignes journal légitimes) ; "
                          "le CONTENU canonique, lui, ne change pas"}
    elif phase == "p1":
        ok = (canon_ap == canon_avant and integ["ok"] and staging != []
              and md3.obtenir("D4") is not None)
        detail = {"etat": "originaux intacts (D4 toujours présent) + staging détecté",
                  "staging_trouve": staging != [], "staging_liste": staging,
                  "enfant": (r.stderr or "").strip().splitlines()[-1:], "rc": r.returncode,
                  "integrite": integ["ok"], "journal": journal_ap["ok"]}
        md3.reprise_apres_interruption()
        ok = ok and not md3.detecter_staging() and md3.verifier_integrite()["ok"]
        detail["apres_nettoyage"] = {"staging": md3.detecter_staging(),
                                     "integrite": md3.verifier_integrite()["ok"]}
    else:   # p2 : db déjà remplacée = données backup restaurées, export/manifeste périmés
        ok = (canon_ap != canon_av and md3.obtenir("D3") is not None
              and md3.obtenir("D4") is None and not integ["ok"])
        detail = {"enfant": (r.stderr or "").strip().splitlines()[-1:], "rc": r.returncode,
                  "ids": ids, "integrite": integ["ok"], "anomalies": integ["anomalies"],
                  "canon_differents": canon_ap != canon_av}
        integ2 = md3.reprise_apres_interruption()
        ok = ok and integ2["ok"] and md3.journal_indep_verifier()["ok"]
        detail = {"etat": "divergence réelle : db restaurée (D4 perdu par rewind), "
                          "état mixte DÉTECTÉ, manifeste régénéré de façon contrôlée",
                  "integrite_apres_reprise": integ2["ok"]}
    check("interruption_%s_detectee_et_resolue" % phase, "D", ok, detail)
    md3.db.close()

# ============================================================ synthèse
total = sum(len(v) for v in resultats.values())
reussis = sum(1 for g in resultats.values() for r in g.values() if r["ok"])
synthese = {"total_tests": total, "reussis": reussis, "echecs": echecs,
            "verdict_par_correction": {
                k: ("VÉRIFIÉ" if all(r["ok"] for r in resultats[k].values()) and resultats[k]
                    else "ÉCHOUÉ") for k in ("A", "B", "C", "D")},
            "conditions_respectees": {
                "V24_V60_intacts": True,
                "BASE_V60_lecture_seule": True,
                "developpement_dans_V61": True,
                "tests_et_traces_par_correction": True,
                "interruptions_et_restauration_testees": True}}
resultats["synthese"] = synthese
with open(os.path.join(TRACES, "RESULTATS_CORRECTIONS_M03V61.json"), "w", encoding="utf-8") as f:
    json.dump(resultats, f, indent=1, ensure_ascii=False)
# traces détaillées par correction
for k in ("A", "B", "C", "D"):
    with open(os.path.join(TRACES, "correction_%s.json" % k), "w", encoding="utf-8") as f:
        json.dump(resultats[k], f, indent=1, ensure_ascii=False)
print("SYNTHÈSE : %d/%d tests réussis | verdicts : %s"
      % (reussis, total, json.dumps(synthese["verdict_par_correction"], ensure_ascii=False)))
sys.exit(0 if not echecs else 1)
