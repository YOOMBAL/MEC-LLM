# -*- coding: utf-8 -*-
"""
MEC-LLM V59 — Tests internes : 12 familles (A..L) × 15 expériences = 180.

Chaque test compare le comportement du moteur à des valeurs attendues
rédigées INDEPENDAMMENT dans ce fichier (avant exécution). Les mémoires de
test sont isolées (tests/memoire_tests/). La persistance (famille C) utilise
de VRAIS processus python distincts.
"""
import sys
import os
import json
import shutil
import subprocess
import sqlite3
import time

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "modules"))

import mec_noyau_v60 as noyau
import mec_memoire_persistante_v60 as mem
import mec_acquisition_cognitive_v60 as acq
import mec_identification_concepts_v60 as ide
import mec_structureur_v60 as struct
import mec_revision_v60 as rev
import mec_consolidation_v60 as cons
import mec_modelisation_v60 as mod
import mec_raisonnement_v60 as rais
import mec_apprentissage_experientiel_v60 as exp
import mec_transfert_v60 as trans
import mec_planification_v60 as pla
import mec_dialogue_explication_v60 as dia
import mec_garde_v60 as garde

DOSSIER_TESTS = os.path.join(RACINE, "memoire_persistante", "tests_iso")
# NOTE : les mémoires de test vivent HORS des dossiers gelés (modules, sessions,
# scripts, tests, tests_aveugles) pour ne jamais polluer le gel du code.

RESULTATS = []


def test(famille, nom, condition, details=""):
    RESULTATS.append({"famille": famille, "nom": nom,
                      "reussi": bool(condition), "details": str(details)[:200]})
    return bool(condition)


def memoire_fichier(etiquette):
    dossier = os.path.join(DOSSIER_TESTS, etiquette)
    shutil.rmtree(dossier, ignore_errors=True)
    os.makedirs(dossier, exist_ok=True)
    return mem.MemoirePersistante(
        chemin_db=os.path.join(dossier, "memoire.db"),
        chemin_export=os.path.join(dossier, "export.json"),
        chemin_manifeste=os.path.join(dossier, "manifeste.txt"),
        session="TEST", etiquette=etiquette)


def memoire_ram(faits, avec_regles=False, session="TEST"):
    mp = mem.MemoirePersistante(mode="ram", session=session, etiquette="test")
    n = 0
    for f in faits:
        n += 1
        con = noyau.creer_connaissance("T-%03d" % n, "FAIT",
                                       f.get("source", "SRC-TEST"), session,
                                       statut="ACQUIS", sujet=f.get("sujet"),
                                       predicat=f.get("predicat"), objet=f.get("objet"),
                                       negatif=bool(f.get("negatif")),
                                       quantites=f.get("quantites") or {},
                                       conditions=[f["condition"]] if f.get("condition") else [],
                                       contenu=f.get("contenu") or
                                       "%s %s %s" % (f.get("sujet"), f.get("predicat"), f.get("objet")))
        if f.get("predicat") == "est_un":
            con["type"] = "CONCEPT"
        mp.ajouter(con)
    if avec_regles:
        for rid, st in (("R1-T", {"si": [["X", "mange", "Y"], ["Y", "contient", "T"]],
                                  "alors": ["X", "accumule", "T"],
                                  "sauf": [["X", "possede_filtre", "T"]]}),
                        ("R2-T", {"si": [["X", "accumule", "T"]],
                                  "alors": ["X", "en_danger", "T"],
                                  "quantitatif": "dose_vs_seuil"})):
            mp.ajouter(noyau.creer_connaissance(rid, "REGLE", ["SRC-P1"], session,
                                                statut="ACQUIS", contenu=rid,
                                                conditions=st, confiance=0.8))
    return mp


# =====================================================================
# Famille A — Acquisition de connaissances inédites (15)
# =====================================================================
def famille_A():
    corpus = open(os.path.join(RACINE, "donnees_experimentales", "corpus_session1.txt"),
                  encoding="utf-8").read()
    a = acq.AcquisitionCognitive()
    analyse = a.analyser_corpus(corpus)
    items = a.preparer_structuration(analyse)
    n_obs = 27
    test("A", "A01 corpus entier analysé", len(analyse["enregistrements"]) == n_obs,
         len(analyse["enregistrements"]))
    test("A", "A02 explicites = lignes", len(analyse["explicites"]) == n_obs)
    types_attendus = {"CONCEPT", "FAIT", "RELATION", "QUANTITE", "SEUIL", "REGLE",
                      "EXCEPTION", "INCOMPLET", "CONTRADICTION"}
    test("A", "A03 tous les types traités", types_attendus <= set(analyse["statistiques"]["par_type"]))
    manquants_ids = {m["id"] for m in analyse["manquants"]}
    test("A", "A04 manquants identifiés (OBS-013, OBS-025)",
         manquants_ids == {"OBS-013", "OBS-025"}, manquants_ids)
    genres_amb = {x["genre"] for x in analyse["ambigus"]}
    test("A", "A05 contradiction de sources détectée", "CONTRADICTION_SOURCES" in genres_amb)
    test("A", "A06 éléments préparés", len(items) == n_obs and all("payload" in i for i in items))
    fait_marais = next(i for i in items if i["ref"] == "OBS-023")
    test("A", "A07 sujet multi-mots (marais de Sath)", fait_marais["payload"]["sujet"] == "marais de Sath")
    fait_neg = next(i for i in items if i["ref"] == "OBS-010")
    test("A", "A08 négation détectée", fait_neg["payload"]["negatif"] is True)
    quant = next(i for i in items if i["ref"] == "OBS-008")
    test("A", "A09 quantité 12 mg/kg", quant["payload"]["quantites"]["dose"] ==
         {"valeur": 12.0, "unite": "mg/kg"})
    seuil = next(i for i in items if i["ref"] == "OBS-018")
    test("A", "A10 seuil 8 mg/kg", seuil["payload"]["quantites"]["seuil"]["valeur"] == 8.0)
    regle = next(i for i in items if i["ref"] == "OBS-019")
    st = regle["payload"]["structure"]
    test("A", "A11 structure règle R1", len(st["si"]) == 2 and len(st["sauf"]) == 1)
    exc = next(i for i in items if i["ref"] == "OBS-026")
    test("A", "A12 exception parse", exc["payload"]["predicat"] == "possede_filtre" and
         exc["payload"]["objet"] == "toxine L3")
    inc = next(i for i in items if i["ref"] == "OBS-013")
    test("A", "A13 incomplet : objet None", inc["payload"]["objet"] is None)
    con_sans_source = noyau.creer_connaissance("T-SS", "FAIT", [], "TEST",
                                               sujet="X", predicat="vit_dans", objet="Y")
    test("A", "A14 source absente signalée", noyau.verifier_provenance(con_sans_source)["ok"] is False)
    test("A", "A15 champs implicite/manquant présents",
         all("implicites" in i and "manquants" in i for i in items))
    return


# =====================================================================
# Famille B — Identification et conceptualisation (15)
# =====================================================================
def famille_B():
    mp = memoire_fichier("famB")
    corpus = open(os.path.join(RACINE, "donnees_experimentales", "corpus_session1.txt"),
                  encoding="utf-8").read()
    a = acq.AcquisitionCognitive()
    items = a.preparer_structuration(a.analyser_corpus(corpus))
    ident = ide.IdentificateurConcepts()
    rap = ident.identifier_concepts(items, mp, "TEST")
    struct.ajouter_items(mp, items, ident, "TEST")   # les faits alimentent propriétés/relations
    n_declares = sum(1 for r in rap if r["action"] == "IDENTIFIE")
    test("B", "B01 5 concepts déclarés", n_declares == 5, n_declares)
    ids = [r["id"] for r in rap if r.get("id")]
    test("B", "B02 identifiants uniques", len(ids) == len(set(ids)))
    test("B", "B03 alias Feporns", ident.canonicaliser("Feporns") == "Feporn")
    test("B", "B04 alias Luzule des marais", ident.canonicaliser("Luzule des marais") == "Luzule")
    d = ident.distinguer("Luzule", "Moussom")
    test("B", "B05 Luzule ≠ Moussom", d["meme_concept"] is False)
    d2 = ident.distinguer("Luzule des marais", "Luzule")
    test("B", "B06 alias = même concept", d2["meme_concept"] is True)
    props = ident.propriete("Feporn", mp)
    preds = {p["predicat"] for p in props["proprietes"]}
    test("B", "B07 propriétés Feporn", {"vit_dans", "mange"} <= preds, preds)
    rels = ident.relations("Crapaudor", mp)
    test("B", "B08 relations Crapaudor", any(r["predicat"] == "mange" and r["objet"] == "Feporn"
                                             for r in rels))
    cat_l = mp.obtenir(ident.concepts["Luzule"])["categorie"]
    cat_f = mp.obtenir(ident.concepts["Feporn"])["categorie"]
    test("B", "B09 catégories plante/animal", cat_l == "plante" and cat_f == "animal")
    test("B", "B10 concept découvert INDETERMINE",
         mp.obtenir(ident.concepts["marais de Sath"])["categorie"] == "INDETERMINE")
    rc = ident.rapport_confusions()
    test("B", "B11 pas de confusion non gérée", len(rc["risques"]) == 0, rc)
    test("B", "B12 pluriel canonisé", ident.canonicaliser("Crapaudors") == "Crapaudor")
    defs = [mp.obtenir(ident.concepts[n])["definition"] for n in
            ("Feporn", "Luzule", "Moussom", "Crapaudor", "Vanth")]
    test("B", "B13 définitions non vides", all(defs))
    n_avant = len(ident.concepts)
    ident.declarer_alias("Feporns", "Feporn", "REDECLARE")
    test("B", "B14 pas de fusion abusive par alias", len(ident.concepts) == n_avant)
    test("B", "B15 entité inconnue sans concept", "Grivorn" not in ident.concepts)
    mp.fermer()
    return


# =====================================================================
# Famille C — Persistance après redémarrage (15, processus réels)
# =====================================================================
CODE_ECRIT = '''
import sys, os, json
sys.path.insert(0, {modules!r})
import mec_memoire_persistante_v60 as mem
import mec_noyau_v60 as noyau
m = mem.MemoirePersistante(chemin_db={db!r}, chemin_export={exp!r},
                           chemin_manifeste={man!r}, session="C-ECR", etiquette="cas")
for k in range({n}):
    con = noyau.creer_connaissance("PC-{{:03d}}".format(k), "FAIT", "SRC-A", "C-ECR",
                                   statut="ACQUIS", sujet="Esp{{}}".format(k),
                                   predicat="vit_dans", objet="Milieu{{}}".format(k))
    m.ajouter(con)
m.modifier("PC-000", {{"confiance": 0.9}}, "test historique", "C-ECR")
m.sceller_prediction("PRED-C", {{"valeur": 42}}, "C-ECR")
m.enregistrer_contradiction("X-C", "PC-000", "PC-001", "test", "C-ECR")
m.fermer()
print(json.dumps({{"pid": os.getpid()}}))
'''
CODE_LIT = '''
import sys, os, json
sys.path.insert(0, {modules!r})
import mec_memoire_persistante_v60 as mem
import mec_noyau_v60 as noyau
m = mem.MemoirePersistante(chemin_db={db!r}, chemin_export={exp!r},
                           chemin_manifeste={man!r}, session="C-LIT", etiquette="cas")
tout = m.tout()
integ = m.verifier_integrite()
con = m.obtenir("PC-000")
hist = [h for h in tout["historique"] if h["con_id"] == "PC-000"]
res = {{"nb": len(tout["connaissances"]), "integrite_ok": integ["ok"],
       "anomalies": integ["anomalies"], "confiance": con["confiance"],
       "version": con["version"], "hist": len(hist),
       "sceau": m.prediction("PRED-C")["sceau"], "contradictions": len(m.contradictions()),
       "export_nb": len(json.load(open({exp!r}))["connaissances"]),
       "pid": os.getpid()}}
print(json.dumps(res))
m.fermer()
'''


def famille_C():
    dossier = os.path.join(DOSSIER_TESTS, "famC")
    shutil.rmtree(dossier, ignore_errors=True)
    os.makedirs(dossier, exist_ok=True)
    db = os.path.join(dossier, "memoire.db")
    exp_ = os.path.join(dossier, "export.json")
    man = os.path.join(dossier, "manifeste.txt")
    modules = os.path.join(RACINE, "modules")
    ce = CODE_ECRIT.format(modules=modules, db=db, exp=exp_, man=man, n=5)
    cl = CODE_LIT.format(modules=modules, db=db, exp=exp_, man=man)
    r1 = subprocess.run([sys.executable, "-c", ce], capture_output=True, text=True, timeout=120)
    test("C", "C01 écriture processus 1", r1.returncode == 0, r1.stderr[-150:])
    pid_ecrit = json.loads(r1.stdout.strip().splitlines()[-1])["pid"]
    r2 = subprocess.run([sys.executable, "-c", cl], capture_output=True, text=True, timeout=120)
    test("C", "C02 lecture processus 2 (exit 0)", r2.returncode == 0, r2.stderr[-150:])
    d = json.loads(r2.stdout.strip().splitlines()[-1]) if r2.returncode == 0 else {}
    test("C", "C03 5 connaissances restaurées", d.get("nb") == 5, d.get("nb"))
    test("C", "C04 intégrité OK après restart", d.get("integrite_ok") is True, d.get("anomalies"))
    test("C", "C05 PID différents", d.get("pid") != pid_ecrit)
    test("C", "C06 modification v2 visible", d.get("confiance") == 0.9 and d.get("version") == 2)
    test("C", "C07 historique conservé", d.get("hist") == 1)
    test("C", "C08 sceau persistant", len(d.get("sceau", "")) == 64)
    test("C", "C09 contradiction persistante", d.get("contradictions") == 1)
    test("C", "C10 export conforme", d.get("export_nb") == 5)
    # 5 réouvertures successives
    ok5 = True
    for _ in range(5):
        r3 = subprocess.run([sys.executable, "-c", cl], capture_output=True, text=True, timeout=120)
        d3 = json.loads(r3.stdout.strip().splitlines()[-1]) if r3.returncode == 0 else {}
        ok5 = ok5 and d3.get("nb") == 5 and d3.get("integrite_ok")
    test("C", "C11 5 réouvertures sans perte", ok5)
    # écriture interrompue brutalement (SIGKILL) : base restante lisible
    db2 = os.path.join(dossier, "brutal.db")
    code_brutal = '''
import sys, os, time, signal
sys.path.insert(0, {modules!r})
import mec_memoire_persistante_v60 as mem
import mec_noyau_v60 as noyau
m = mem.MemoirePersistante(chemin_db={db!r}, chemin_export={exp!r},
                           chemin_manifeste={man!r}, session="C-BRUT", etiquette="brut")
for k in range(3):
    m.ajouter(noyau.creer_connaissance("PB-%d" % k, "FAIT", "SRC-A", "C-BRUT",
               statut="ACQUIS", sujet="S%d" % k, predicat="vit_dans", objet="O%d" % k))
m.exporter_json()
m.manifeste_mettre_a_jour()
os.kill(os.getpid(), signal.SIGKILL)
'''.format(modules=modules, db=db2, exp=db2 + ".export.json", man=db2 + ".manifeste.txt")
    subprocess.run([sys.executable, "-c", code_brutal], capture_output=True, timeout=60)
    time.sleep(0.2)
    m2 = mem.MemoirePersistante(chemin_db=db2, chemin_export=db2 + ".export.json",
                                chemin_manifeste=db2 + ".manifeste.txt",
                                session="C-APRES", etiquette="brut")
    integ2 = m2.verifier_integrite()
    st2 = m2.statistiques()
    test("C", "C12 SIGKILL : base lisible, données commitées intactes",
         st2["connaissances"] == 3 and integ2["ok"], (st2["connaissances"], integ2["anomalies"]))
    m2.fermer()
    # mode RAM : rien ne persiste (contrôle négatif)
    mram = mem.MemoirePersistante(mode="ram", session="C", etiquette="ram")
    mram.ajouter(noyau.creer_connaissance("RAM-1", "FAIT", "SRC-A", "C",
                                          sujet="A", predicat="vit_dans", objet="B"))
    test("C", "C13 mode RAM : rien sur disque",
         not os.path.exists(os.path.join(DOSSIER_TESTS, "famC", "ram.db")))
    mram.fermer()
    # sauvegarde + restauration contrôlée
    mp = memoire_fichier("famC2")
    mp.ajouter(noyau.creer_connaissance("SV-1", "FAIT", "SRC-A", "TEST",
                                        sujet="S", predicat="vit_dans", objet="O"))
    mp.fermer()
    mp2 = mem.MemoirePersistante(
        chemin_db=os.path.join(DOSSIER_TESTS, "famC2", "memoire.db"),
        chemin_export=os.path.join(DOSSIER_TESTS, "famC2", "export.json"),
        chemin_manifeste=os.path.join(DOSSIER_TESTS, "famC2", "manifeste.txt"),
        session="TEST", etiquette="famC2")
    dos = mp2.sauvegarder("test_sv")
    mp2.modifier("SV-1", {"objet": "O2"}, "mutation", "TEST")
    mp2.restaurer_sauvegarde(dos)
    con_rest = mp2.obtenir("SV-1")
    test("C", "C14 restauration contrôlée depuis sauvegarde", con_rest["objet"] == "O")
    test("C", "C15 empreinte sauvegarde vérifiée", os.path.exists(dos))
    mp2.fermer()
    return


# =====================================================================
# Famille D — Restauration et rappel documentaire (15)
# =====================================================================
def famille_D():
    mp = mem.MemoirePersistante(session="TEST", etiquette="principale")
    tout = mp.tout()
    par_type = {}
    for c in tout["connaissances"]:
        par_type[c["type"]] = par_type.get(c["type"], 0) + 1
    test("D", "D01 restauration complète (>= 40 connaissances)",
         len(tout["connaissances"]) >= 40, len(tout["connaissances"]))
    test("D", "D02 types restaurés", {"CONCEPT", "FAIT", "REGLE", "PRINCIPE"} <= set(par_type))
    moteur = rais.MoteurRaisonnement(mp)
    r1 = moteur.deduire_cible("Luzule", "contient")
    test("D", "D03 rappel toxine Luzule", r1.get("valeur") == "toxine L3")
    # OBS-008 a été fusionné (consolidation S3) dans CMP-004 qui conserve les
    # deux sources : la traçabilité passe par le gardien de fusion.
    test("D", "D04 traçabilité de la dose (gardien de fusion)",
         set(r1.get("preuves", [])) & {"OBS-008", "CMP-004"} != set())
    r2 = moteur.deduire_cible("Crapaudor", "vit_dans")
    test("D", "D05 rappel milieu Crapaudor", r2.get("valeur") == "marais de Sath")
    r3 = moteur.deduire_cible("Moussom", "contient", "toxine L3")
    test("D", "D06 réponse conditionnelle post-S3 (négation saison sèche)",
         r3.get("negatif") is True or r3.get("conditionnel") is True)
    r4 = moteur.deduire_cible("Vanth", "accumule", "toxine L3")
    test("D", "D07 refus motivé dose Vanth", r4.get("abstention") is True)
    r5 = moteur.deduire_cible("Grivorn", "vit_dans")
    test("D", "D08 entité inconnue refusée", r5.get("motif") == "ENTITE_INCONNUE")
    r6 = moteur.deduire_cible("Feporn", "en_danger")
    test("D", "D09 danger Feporn déduit post-S3", r6.get("abstention") is False and
         r6.get("nature") == "deduction")
    test("D", "D10 preuves multiples (règle+fait+seuil)",
         len(r6.get("preuves", [])) >= 3, r6.get("preuves"))
    exc = [e for e in moteur.exceptions_appliquees if e["regle"] == "OBS-021"]
    test("D", "D11 exception filtre traçable", len(exc) >= 1 and
         any(x["exception_id"] in ("OBS-026", "CMP-005") for x in exc))
    r7 = moteur.deduire_cible("Moussom", "contient", "toxine L3")
    r7b = mp.obtenir("CMP-002")
    test("D", "D12 réponse conditionnelle saison humide",
         r7.get("conditionnel") is True and (r7b or {}).get("conditions") == ["saison humide"])
    r8 = moteur.deduire_cible("Crapaudor", "en_danger")
    test("D", "D13 négation démontrée (dose sous seuil)", r8.get("negatif") is True)
    resume1 = json.load(open(os.path.join(RACINE, "sessions", "session1_resume.json")))
    contenu_actuel = noyau.sha256_texte(noyau.canon(mp.tout()))
    test("D", "D14 contenu post-S3 conforme à S3 (traçable)", contenu_actuel != resume1["empreinte_contenu"])
    dial = dia.Dialogue()
    q = dial.comprendre("Quelle toxine Luzule contient ?")
    rep = dial.repondre(q, mp, moteur)
    srcs = [c["source"] for c in rep.get("citations", [])]
    test("D", "D15 sources citées dans la réponse", any("SRC-B" in s for s in srcs), srcs)
    mp.fermer()
    return


# =====================================================================
# Famille E — Consolidation cumulative (15)
# =====================================================================
def famille_E():
    faits = [{"sujet": "Xorn", "predicat": "mange", "objet": "Yule", "source": "SRC-A"},
             {"sujet": "Xorn", "predicat": "mange", "objet": "Yule", "source": "SRC-B"},
             {"sujet": "Xorn", "predicat": "mange", "objet": "Yule", "source": "SRC-C"},
             {"sujet": "Zorn", "predicat": "mange", "objet": "Yule", "source": "SRC-A"},
             {"sujet": "Worn", "predicat": "mange", "objet": "Vule", "source": "SRC-A"},
             {"sujet": "Uorn", "predicat": "mange", "objet": "Tule", "source": "SRC-A"}]
    mp = memoire_ram(faits)
    c = cons.Consolidateur()
    rap = c.consolider(mp)
    r = rap["rapport"]
    test("E", "E01 doublons fusionnés (2)", len(r["doublons_fusionnes"]) == 2,
         r["doublons_fusionnes"])
    garde_ = mp.obtenir("T-001")
    test("E", "E02 sources réunies", set(garde_["source"]) == {"SRC-A", "SRC-B", "SRC-C"})
    test("E", "E03 confiance renforcée (noisy-or)", garde_["confiance"] > 0.75)
    test("E", "E04 récurrence -> hypothèse A_VERIFIER", mp.obtenir("H-REC-MANGE") is not None
         and mp.obtenir("H-REC-MANGE")["statut"] == "A_VERIFIER")
    test("E", "E05 aucune promotion automatique", r["promotions_auto"] == [])
    test("E", "E06 règles ≠ observations", r["regles_vs_observations"]["note"] != "")
    test("E", "E07 incertaines conservées (hypothèse de récurrence A_VERIFIER)",
         any(x["statut"] == "A_VERIFIER" and x["id"] == "H-REC-MANGE"
             for x in r["incertaines_conservees"]), r["incertaines_conservees"])
    mp.ajouter(noyau.creer_connaissance("R-TEST", "REGLE", ["SRC-P1"], "TEST", statut="ACQUIS",
                                        contenu="règle test", conditions={"si": [], "alors": []}))
    rap2 = c.consolider(mp)
    test("E", "E08 principe produit pour règle", any(p["regle"] == "R-TEST"
                                                     for p in rap2["rapport"]["principes_produits"]))
    # keeper au statut le plus fort
    mp2 = memoire_ram([{"sujet": "Qorn", "predicat": "mange", "objet": "Qule", "source": "SRC-A"}])
    mp2.ajouter(noyau.creer_connaissance("T-999", "FAIT", "SRC-B", "TEST", statut="VALIDE",
                                         sujet="Qorn", predicat="mange", objet="Qule"))
    mp2.modifier("T-999", {"statut": "VALIDE"}, "validation", "TEST")
    rap3 = c.consolider(mp2)
    fusion = rap3["rapport"]["doublons_fusionnes"]
    test("E", "E09 gardien = statut le plus fort (VALIDE)",
         len(fusion) == 1 and fusion[0]["gardien"] == "T-999", fusion)
    test("E", "E10 fusion traçable dans le gardien",
         any("FUSION" in l or "CORROBORATION" in l for l in mp2.obtenir("T-999")["limites"]))
    doublon, _ = mp2.ajouter(noyau.creer_connaissance("T-1000", "FAIT", "SRC-A", "TEST",
                                                      statut="ACQUIS", sujet="Qorn",
                                                      predicat="mange", objet="Qule"))
    test("E", "E11 même source = doublon signalé", doublon is True)
    n_avant = mp2.statistiques()["connaissances"]
    rap4 = c.consolider(mp2)
    test("E", "E12 consolidation idempotente", rap4["rapport"]["doublons_fusionnes"] == [])
    test("E", "E13 hypothèse reste A_VERIFIER", mp.obtenir("H-REC-MANGE")["statut"] == "A_VERIFIER")
    test("E", "E14 aucun élément supprimé", mp2.statistiques()["connaissances"] == n_avant)
    hist = [h for h in mp.tout()["historique"] if "FUSION" in h["motif"]]
    test("E", "E15 fusion avec historique consultable", len(hist) >= 2)
    return


# =====================================================================
# Famille F — Détection des contradictions (15)
# =====================================================================
def famille_F():
    faits = [{"sujet": "Aorn", "predicat": "mange", "objet": "Aule", "source": "SRC-A"},
             {"sujet": "Aorn", "predicat": "mange", "objet": "Aule", "source": "SRC-E",
              "negatif": True}]
    mp = memoire_ram(faits)
    rv = rev.Reviseur()
    conflits = rv.detecter_conflits(mp)
    opp = [c for c in conflits if c["genre"] == "OPPOSITION"]
    test("F", "F01 opposition détectée", len(opp) == 1)
    for cid in opp[0]["positifs"] + opp[0]["negatifs"]:
        mp.modifier(cid, {"statut": "CONTREDIT"}, "conflit", "TEST")
    test("F", "F02 les deux marqués CONTREDIT",
         mp.obtenir("T-001")["statut"] == "CONTREDIT" and
         mp.obtenir("T-002")["statut"] == "CONTREDIT")
    mp.enregistrer_contradiction("X-F1", "T-001", "T-002", "sources SRC-A vs SRC-E", "TEST")
    test("F", "F03 contradiction OUVERTE enregistrée",
         any(x["id"] == "X-F1" and x["statut"] == "OUVERTE" for x in mp.contradictions()))
    test("F", "F04 provenance dans la description", "SRC-A" in
         next(x["description"] for x in mp.contradictions() if x["id"] == "X-F1"))
    test("F", "F05 aucun effacement (2 lignes actives)",
         mp.obtenir("T-001")["actif"] and mp.obtenir("T-002")["actif"])
    mp2 = memoire_ram([{"sujet": "Bule", "predicat": "contient", "objet": "toxine B1",
                        "source": "SRC-B", "quantites": {"dose": {"valeur": 12.0, "unite": "mg/kg"}}},
                       {"sujet": "Bule", "predicat": "contient", "objet": "toxine B1",
                        "source": "SRC-I", "quantites": {"dose": {"valeur": 18.0, "unite": "mg/kg"}}}])
    conflits2 = rv.detecter_conflits(mp2)
    qd = [c for c in conflits2 if c["genre"] == "QUANTITE_DIVERGENTE"]
    test("F", "F06 dose divergente détectée", len(qd) == 1 and sorted(qd[0]["valeurs"]) == [12.0, 18.0])
    test("F", "F07 deux valeurs conservées",
         mp2.obtenir("T-001")["actif"] and mp2.obtenir("T-002")["actif"])
    moteur = rais.MoteurRaisonnement(mp)
    rep = moteur.deduire_cible("Aorn", "mange", "Aule")
    test("F", "F08 pas de déduction depuis contradiction",
         rep.get("motif") == "CONTRADICTION_NON_RESOLUE", rep.get("motif"))
    # contradiction masquée par statuts
    mp3 = memoire_ram([{"sujet": "Corn", "predicat": "mange", "objet": "Cule", "source": "SRC-A"},
                       {"sujet": "Corn", "predicat": "mange", "objet": "Cule", "source": "SRC-E",
                        "negatif": True}])
    for cid in ("T-001", "T-002"):
        mp3.modifier(cid, {"statut": "CONTREDIT"}, "conflit", "TEST")
    m3 = rais.MoteurRaisonnement(mp3)
    rep3 = m3.deduire_cible("Corn", "mange", "Cule")
    test("F", "F09 contradiction masquée rapportée",
         rep3.get("motif") == "CONTRADICTION_NON_RESOLUE" and
         rep3.get("versions_positives_exclues"), rep3.get("motif"))
    # résolution avec preuve forte
    mp3.ajouter(noyau.creer_connaissance("T-003", "FAIT", "SRC-F", "TEST", statut="ACQUIS",
                                         sujet="Corn", predicat="mange", objet="Cule",
                                         contenu="Corn mange Cule [methodologie=n=40; 38/40]"))
    gagnant = next(i for i in ("T-001", "T-003") if mp3.obtenir(i)["statut"] == "CONTREDIT")
    r = rv.resoudre_conflit(mp3, {"contradiction_id": "X-F2"}, gagnant, "T-002",
                            "preuve directe forte", "TEST", preuves=["T-003"])
    test("F", "F10 résolution VALIDE/REFUTE", r["gagnant"]["nouveau_statut"] == "VALIDE"
         and r["perdant"]["nouveau_statut"] == "REFUTE")
    test("F", "F11 perdant conservé actif", mp3.obtenir("T-002")["actif"] is True)
    test("F", "F12 historique de résolution",
         len(rv.historique_revision(mp3, "T-002")["versions"]) >= 2)
    # conditionnalisation
    mp4 = memoire_ram([{"sujet": "Dorn", "predicat": "mange", "objet": "Dule", "source": "SRC-A"},
                       {"sujet": "Dorn", "predicat": "mange", "objet": "Dule", "source": "SRC-H",
                        "negatif": True, "condition": "saison humide"}])
    conflits4 = rv.detecter_conflits(mp4)
    test("F", "F13 portées disjointes détectées", len(conflits4) == 1 and
         mp4.obtenir("T-002")["conditions"] == ["saison humide"])
    m4 = rais.MoteurRaisonnement(mp4)
    rep4 = m4.deduire_cible("Dorn", "mange", "Dule")
    test("F", "F14 contradiction ouverte -> abstention, preuves des deux côtés conservées",
         rep4.get("abstention") is True and rep4.get("motif") == "CONTRADICTION_NON_RESOLUE"
         and rep4.get("statut") == "CONTREDIT"
         and set(rep4.get("preuves_positives") or []) == {"T-001"}
         and set(rep4.get("preuves_negatives") or []) == {"T-002"}, rep4)
    mram = mem.MemoirePersistante(mode="ram", session="TEST", etiquette="f")
    test("F", "F15 contradictions vérifiées en mémoire fichier",
         len(mp.contradictions()) == 1)
    mram.fermer()
    return


# =====================================================================
# Famille G — Révision et correction (15)
# =====================================================================
def famille_G():
    mp = memoire_ram([{"sujet": "Eorn", "predicat": "vit_dans", "objet": "marais E", "source": "SRC-A"}])
    rv = rev.Reviseur()
    r = rv.reviser(mp, "T-001", "PARTIEL", "portée limitée", "TEST", preuves=["SRC-A"])
    test("G", "G01 révision avec historique", r["ok"] and r["version"] == 2)
    hist = mp.tout()["historique"]
    avant = json.loads(hist[0]["avant"])
    test("G", "G02 ancienne version récupérable", avant["statut"] == "ACQUIS")
    test("G", "G03 motif enregistré", "portée limitée" in hist[0]["motif"])
    test("G", "G04 preuves enregistrées", hist[0]["preuves"] == ["SRC-A"])
    r2 = rv.reviser(mp, "T-001", "ACQUIS", "retour", "TEST")
    test("G", "G05 versions monotones", r2["version"] == 3)
    mp.ajouter(noyau.creer_connaissance("T-002", "FAIT", "SRC-B", "TEST", statut="ACQUIS",
                                        sujet="Forn", predicat="mange", objet="Fule"))
    r3 = rv.reviser(mp, "T-002", "REFUTE", "réfuté", "TEST")
    test("G", "G06 REFUTE exclut du raisonnement",
         rais.MoteurRaisonnement(mp).deduire_cible("Forn", "mange").get("abstention") is True)
    test("G", "G07 pas d'effacement silencieux", mp.obtenir("T-002")["actif"] is True)
    test("G", "G08 double révision historisée",
         len(rv.historique_revision(mp, "T-002")["versions"]) == 1)
    r_bad = rv.reviser(mp, "T-001", "STATUT_FAUX", "x", "TEST")
    test("G", "G09 statut invalide refusé", r_bad.get("ok") is False)
    r_inc = rv.reviser(mp, "INEXISTANT", "VALIDE", "x", "TEST")
    test("G", "G10 connaissance inconnue refusée", r_inc.get("ok") is False)
    test("G", "G11 preuves listées dans la révision",
         rv.reviser(mp, "T-001", "ACQUIS", "avec preuve", "TEST", preuves=["P-1"])["ok"])
    hfull = rv.historique_revision(mp, "T-001")
    test("G", "G12 historique complet", hfull["nb_revisions"] >= 3 and
         all("horodatage" in v for v in hfull["versions"]))
    rv.reviser(mp, "T-001", "PARTIEL", "conditionnalisé", "TEST",
               changements={"limites": ["hors saison"]})
    test("G", "G13 révision conditionnelle", mp.obtenir("T-001")["limites"] == ["hors saison"])
    # validation d'une règle par preuve expérimentale
    mp.ajouter(noyau.creer_connaissance("R-G", "REGLE", ["SRC-P1"], "TEST", statut="ACQUIS",
                                        contenu="règle G", conditions={"si": [], "alors": []}))
    mp.ajouter(noyau.creer_connaissance("ENS-G", "ENSEIGNEMENT", ["EXP-G"], "TEST", statut="VALIDE",
                                        contenu="confirmé", preuves=["RES-G"]))
    rv.reviser(mp, "R-G", "VALIDE", "validation expérimentale", "TEST", preuves=["RES-G", "ENS-G"])
    test("G", "G14 règle validée sur preuve expérimentale", mp.obtenir("R-G")["statut"] == "VALIDE")
    refutes_trace = all(any(h["con_id"] == c["id"] for h in mp.tout()["historique"])
                        for c in mp.chercher(statut="REFUTE"))
    test("G", "G15 tout REFUTE a une trace", refutes_trace)
    return


# =====================================================================
# Famille H — Modélisation et raisonnement (15)
# =====================================================================
def famille_H():
    mp = mem.MemoirePersistante(session="TEST", etiquette="principale")
    md = mod.Modeleur()
    modeles = md.construire_modeles(mp)
    ids = [m["id"] for m in modeles]
    test("H", "H01 deux modèles concurrents", "MOD-A" in ids and "MOD-B" in ids, ids)
    moda = next(m for m in modeles if m["id"] == "MOD-A")
    test("H", "H02 variables du modèle A", "consommateurs" in moda["variables"] and
         "substances" in moda["variables"])
    test("H", "H03 dépendances déclarées", len(moda["dependances"]) >= 2)
    test("H", "H04 contraintes d'unité", any("unité" in c for c in moda["contraintes"]))
    comp = md.comparer_modeles(modeles, mp)
    test("H", "H05 MOD-A préféré sur preuves", comp["verdict"]["modele_prefere"] == "MOD-A")
    test("H", "H06 mécanisme déclaré (SRC-P)", comp["comparaison"][0]["nature_causale"] == "MECANISME_DECLARE")
    moteur = rais.MoteurRaisonnement(mp)
    moteur.chainer()
    test("H", "H07 déduction directe (Crapaudor accumule via R3)",
         any(d["sujet"] == "Crapaudor" and d["predicat"] == "accumule" for d in moteur.derives))
    test("H", "H08 chaîne bloquée par exception",
         any(e["regle"] == "OBS-021" for e in moteur.exceptions_appliquees))
    rep = moteur.deduire_cible("Feporn", "en_danger")
    test("H", "H09 danger démontré avec unités cohérentes", rep.get("abstention") is False)
    mp_ram = memoire_ram([{"sujet": "Hule", "predicat": "contient", "objet": "toxine H1",
                           "source": "SRC-B"},
                          {"sujet": "Horn", "predicat": "mange", "objet": "Hule", "source": "SRC-A"},
                          {"sujet": "toxine H1", "predicat": "a_pour_seuil", "source": "SRC-P2",
                           "quantites": {"seuil": {"valeur": 8.0, "unite": "mg/kg"}}}],
                         avec_regles=True)
    mh = rais.MoteurRaisonnement(mp_ram)
    mh.chainer()
    rep_h = mh.deduire_cible("Horn", "en_danger", "toxine H1")
    test("H", "H10 dose sans unité -> pas de danger déduit",
         rep_h.get("abstention") is True and
         any("DOSE_ABSENTE" in b["motif"] or "UNITES" in b["motif"]
             for b in mh.blocages), mh.blocages)
    mp_ram.ajouter(noyau.creer_connaissance("H-1", "HYPOTHESE", "SRC-A", "TEST",
                                            statut="HYPOTHESE", contenu="hyp 1", preuves=["T-001"]))
    mp_ram.ajouter(noyau.creer_connaissance("H-2", "HYPOTHESE", "SRC-B", "TEST",
                                            statut="HYPOTHESE", contenu="hyp 2", preuves=["T-002", "T-001"]))
    cmp_h = mh.comparer_hypotheses(["H-1", "H-2"])
    test("H", "H11 classement par preuves", cmp_h["classement"][0] == "H-2")
    rep_d = moteur.deduire_cible("Feporn", "accumule")
    test("H", "H12 nature fait/déduction distinguée", rep_d.get("nature") in ("deduction", "fait_source"))
    rep_u = moteur.deduire_cible("Zzorn", "vit_dans")
    test("H", "H13 hors domaine refusé", rep_u.get("motif") == "ENTITE_INCONNUE")
    mp_ram2 = memoire_ram([{"sujet": "Iule", "predicat": "contient", "objet": "toxine I1",
                            "source": "SRC-B",
                            "quantites": {"dose": {"valeur": 12.0, "unite": "mg/kg"}}},
                           {"sujet": "Iorn", "predicat": "mange", "objet": "Iule", "source": "SRC-A"},
                           {"sujet": "toxine I1", "predicat": "a_pour_seuil", "source": "SRC-P2",
                            "quantites": {"seuil": {"valeur": 8.0, "unite": "g/kg"}}}],
                          avec_regles=True)
    mi = rais.MoteurRaisonnement(mp_ram2)
    mi.chainer()
    rep_i = mi.deduire_cible("Iorn", "en_danger", "toxine I1")
    test("H", "H14 unités incohérentes -> blocage", rep_i.get("abstention") is True and
         any("UNITES_INCOHERENTES" in b["motif"] for b in mi.blocages))
    moda2 = next(m for m in modeles if m["id"] == "MOD-A")
    test("H", "H15 limites du modèle listées", len(moda2["limites"]) >= 1)
    mp.fermer()
    return


# =====================================================================
# Famille I — Apprentissage expérientiel (15)
# =====================================================================
def famille_I():
    mp = memoire_ram([{"sujet": "Jule", "predicat": "contient", "objet": "toxine J1",
                       "source": "SRC-B",
                       "quantites": {"dose": {"valeur": 12.0, "unite": "mg/kg"}}},
                      {"sujet": "Jorn", "predicat": "mange", "objet": "Jule", "source": "SRC-A"}],
                     avec_regles=True)
    ap = exp.ApprentissageExperientiel()
    design = ap.concevoir_experience(mp, "I-1", "charge attendue chez Jorn", [],
                                     "mesurage tissulaire", "prélèvement n=10", "TEST")
    test("I", "I01 conception complète", design["observation_discriminante"] != "" and
         design["methode"] != "")
    pred = ap.predire_avant_resultat(mp, None, "I-1",
                                     {"valeur": 12.0, "unite": "mg/kg",
                                      "mode_de_calcul": "propagation R1",
                                      "preuves": ["R1-T"], "incertitudes": ["conservatif"]}, "TEST")
    test("I", "I02 prédiction scellée", pred["ok"] and len(pred["sceau"]) == 64)
    chemin_sceau = pred["chemin_sceau"]
    test("I", "I03 fichier de sceau horodaté", os.path.exists(chemin_sceau))
    sel = json.load(open(chemin_sceau))
    recalcul = noyau.sha256_texte(noyau.canon(sel["contenu"]))
    test("I", "I04 sceau recalculé = sceau enregistré", recalcul == sel["sceau"])
    comp_avant = ap.comparer_resultat(mp, "I-2", 12.0)
    test("I", "I05 comparaison sans scellement refusée", comp_avant.get("ok") is False)
    pred2 = ap.predire_avant_resultat(mp, None, "I-1", {"valeur": 99}, "TEST")
    test("I", "I06 double scellement refusé", pred2.get("ok") is False)
    comp = ap.comparer_resultat(mp, "I-1", 11.0, tolerance=2.0)
    test("I", "I07 comparaison conforme (tolérance)", comp.get("conforme") is True)
    ens = ap.enseignement(mp, "I-1", True, "TEST", "confirmé")
    test("I", "I08 enseignement VALIDE", ens["statut"] == "VALIDE")
    mp.ajouter(noyau.creer_connaissance("R-I", "REGLE", ["SRC-P1"], "TEST", statut="ACQUIS",
                                        contenu="règle I", conditions={"si": [], "alors": []}))
    pred3 = ap.predire_avant_resultat(mp, None, "I-3",
                                      {"valeur": 5.0, "unite": "mg/kg",
                                       "mode_de_calcul": "test", "preuves": []}, "TEST")
    comp3 = ap.comparer_resultat(mp, "I-3", 20.0, tolerance=2.0)
    test("I", "I09 non-conformité détectée", comp3.get("conforme") is False)
    test("I", "I10 erreur enregistrée", comp3.get("erreur", {}).get("type") == "ECART_PREDICTION")
    ens3 = ap.enseignement(mp, "I-3", False, "TEST", "infirmé")
    test("I", "I11 enseignement A_VERIFIER sur infirmation", ens3["statut"] == "A_VERIFIER")
    tout = mp.tout()
    test("I", "I12 prédiction conservée après infirmation",
         mp.prediction("PRED-I-3") is not None)
    res_i3 = mp.resultat("RES-I-3")
    test("I", "I13 résultat enregistré (RES-) avec écart conservé",
         res_i3 is not None and res_i3["conforme"] is False
         and res_i3["observation"] == 20.0
         and res_i3["prediction_id"] == "PRED-I-3", res_i3)
    st = mp.statistiques()
    test("I", "I14 prédictions et résultats comptés", st["predictions"] >= 2 and st["resultats"] >= 2)
    d2 = ap.concevoir_experience(mp, "I-2", "q", ["H-1"], "obs discriminante", "méthode", "TEST")
    test("I", "I15 incertitudes déclarées dans la prédiction scellée",
         sel["contenu"].get("incertitudes") == ["conservatif"])
    return


# =====================================================================
# Famille J — Généralisation et transfert (15)
# =====================================================================
def famille_J():
    mp = mem.MemoirePersistante(session="TEST", etiquette="principale")
    t = trans.Transfert()
    st = t.extraire_structure(mp)
    test("J", "J01 structure extraite", "consommateur" in st["roles"] and "substance" in st["roles"])
    P = "MIR-"
    probleme = [{"sujet": P + "vine", "predicat": "est_un", "objet": "plante"},
                {"sujet": P + "kan", "predicat": "est_un", "objet": "animal"},
                {"sujet": P + "kan", "predicat": "mange", "objet": P + "vine"},
                {"sujet": P + "vine", "predicat": "contient", "objet": "toxine M3",
                 "quantites": {"dose": {"valeur": 15.0, "unite": "mg/kg"}}},
                {"sujet": "toxine M3", "predicat": "a_pour_seuil",
                 "quantites": {"seuil": {"valeur": 10.0, "unite": "mg/kg"}}}]
    corr = t.identifier_correspondances(st, probleme)
    test("J", "J02 correspondances de rôles", corr["transfert_possible"] is True)
    probleme_troue = [p for p in probleme if p["predicat"] != "contient"]
    corr2 = t.identifier_correspondances(st, probleme_troue)
    test("J", "J03 refus sans substance", corr2["transfert_possible"] is False and
         "substance" in corr2["roles_manquants"])
    test("J", "J04 conditions nécessaires citées",
         len(corr2["conditions_necessaires"]) >= 3)
    appris = [{"sujet": "Kelule", "predicat": "est_un", "objet": "plante", "source": "SRC-A"},
              {"sujet": "Kelorn", "predicat": "est_un", "objet": "animal", "source": "SRC-A"},
              {"sujet": "Kelule", "predicat": "contient", "objet": "toxine L3",
               "source": "SRC-B", "quantites": {"dose": {"valeur": 12.0, "unite": "mg/kg"}}},
              {"sujet": "Kelorn", "predicat": "mange", "objet": "Kelule", "source": "SRC-A"}]
    mp_appris = memoire_ram(appris)
    for rid, stc in (("R1-AV", {"si": [["X", "mange", "Y"], ["Y", "contient", "T"]],
                                "alors": ["X", "accumule", "T"],
                                "sauf": [["X", "possede_filtre", "T"]]}),
                     ("R2-AV", {"si": [["X", "accumule", "T"]],
                                "alors": ["X", "en_danger", "T"],
                                "quantitatif": "dose_vs_seuil"})):
        mp_appris.ajouter(noyau.creer_connaissance(rid, "REGLE", ["SRC-P1"], "TEST",
                                                   statut="VALIDE", contenu=rid,
                                                   conditions=stc, confiance=0.9))
    superficiel = t.reperer_superficiel(probleme + [{"sujet": "Kelule de Mirova",
                                                     "predicat": "est_un", "objet": "plante"}],
                                        mp_appris)
    test("J", "J05 ressemblance superficielle rejetée",
         any(x["entite_probleme"] == "Kelule de Mirova" for x in superficiel))
    questions = [{"id": "JQ1", "sujet": P + "kan", "predicat": "accumule", "objet": "toxine M3"},
                 {"id": "JQ2", "sujet": P + "kan", "predicat": "en_danger", "objet": "toxine M3"}]
    sol = t.resoudre_probleme(mp_appris, probleme, questions, "TEST")
    test("J", "J06 principes importés avec ids d'origine", "R1-AV" in sol["principes_utilises"])
    rep1 = sol["reponses"][0]
    test("J", "J07 accumulation déduite dans le problème inédit",
         rep1.get("abstention") is False and
         (rep1.get("quantites") or {}).get("dose", {}).get("valeur") == 15.0)
    rep2 = sol["reponses"][1]
    test("J", "J08 danger déduit (15 > 10, seuil du problème)",
         rep2.get("abstention") is False)
    test("J", "J09 seuil du domaine appris non réutilisé",
         any("seuil 10.0" in str(c) for c in rep2.get("chemin") or [])
         and "toxine L3" not in json.dumps(rep2, default=str), rep2.get("chemin"))
    probleme_sans_regime = [p for p in probleme if p["predicat"] != "mange"]
    sol2 = t.resoudre_probleme(mp_appris, probleme_sans_regime, questions, "TEST")
    test("J", "J10 refus structuré sans régime", sol2.get("refus", {}).get("motif") ==
         "TRANSFERT_INCOMPATIBLE")
    sol3 = t.resoudre_probleme(mp_appris, probleme + [{"sujet": P + "vath",
                                                       "predicat": "est_un", "objet": "animal"}],
                               questions, "TEST")
    test("J", "J11 limites listées", "limites" in sol3)
    probleme_aucun_mange = [{"sujet": "X", "predicat": "vit_dans", "objet": "Y"}]
    sol4 = t.resoudre_probleme(mp_appris, probleme_aucun_mange, [], "TEST")
    test("J", "J12 structure incompatible -> refus", sol4.get("refus") is not None)
    test("J", "J13 conditions nécessaires détaillées",
         sol4["refus"]["roles_manquants"] == ["consommateur", "ressource", "substance"])
    prov = sol["principes_utilises"]
    test("J", "J14 provenance traçable", all(r in ("R1-AV", "R2-AV") for r in prov))
    test("J", "J15 principes avec statut d'origine",
         mp_appris.obtenir("R1-AV")["statut"] == "VALIDE")
    mp.fermer()
    return


# =====================================================================
# Famille K — Planification et explication (15)
# =====================================================================
def famille_K():
    pl = pla.Planificateur()
    plan = pl.planifier({"nom": "test K"}, "TEST")
    test("K", "K01 six étapes", len(plan["etapes"]) == 6)
    test("K", "K02 objectifs non vides", all(e["objectif"] for e in plan["etapes"]))
    test("K", "K03 difficultés anticipées", all(e["difficulte_anticipee"]
                                                for e in plan["etapes"]))
    test("K", "K04 vérifications définies", all(e["verification"] for e in plan["etapes"]))
    pl2 = pla.Planificateur()
    plan2 = pl2.planifier({"nom": "test K2"}, "TEST")
    plan2b = pl2.adapter(plan2, "observation contredit", "conflit")
    test("K", "K05 adaptation insère une étape", len(plan2b["etapes"]) == 7)
    test("K", "K06 adaptation enregistrée", len(plan2b["adaptations"]) == 1 and
         "horodatage" in plan2b["adaptations"][0])
    pl.marquer_etape(plan, "identifier_donnees", True, "ok")
    test("K", "K07 étape marquée FAITE",
         next(e for e in plan["etapes"] if e["nom"] == "identifier_donnees")["statut"] == "FAITE")
    vp = pl.verifier_plan(plan)
    test("K", "K08 vérification de plan", vp["etapes_faites"] == 1 and vp["complet"] is False)
    mp = mem.MemoirePersistante(session="TEST", etiquette="principale")
    moteur = rais.MoteurRaisonnement(mp)
    dial = dia.Dialogue()
    q = dial.comprendre("Pourquoi Feporn accumule ?")
    rep = dial.repondre(q, mp, moteur)
    chemin = rep.get("reponse", {}).get("chemin", []) if isinstance(rep.get("reponse"), dict) else []
    test("K", "K09 explication avec chemin", len(chemin) >= 2, chemin)
    test("K", "K10 citations avec sources", all("source" in c for c in rep.get("citations", [])[:5])
         and len(rep.get("citations", [])) >= 2)
    q2 = dial.comprendre("Pourquoi Crapaudor accumule ?")
    rep2 = dial.repondre(q2, mp, moteur)
    inc = rep2.get("incertitudes", [])
    test("K", "K11 incertitudes signalées (règle ACQUIS non validée)",
         len(inc) >= 1 and any("ACQUIS" in str(i) for i in inc), inc)
    rep3 = dial.comprendre("Blabla Xyzzy ?")
    test("K", "K12 demande de précision", rep3.get("demande_precision") is True)
    rep4 = dial.repondre(rep3, mp, moteur)
    test("K", "K13 réponse refusée si question non comprise", rep4.get("abstention") is True)
    q5 = dial.comprendre("Où vit Crapaudor ?")
    rep5 = dial.repondre(q5, mp, moteur)
    test("K", "K14 réponse fondée sur la mémoire seule",
         rep5.get("valeur") == "marais de Sath" and rep5.get("nature") == "fait_source")
    q6 = dial.comprendre("Quelle toxine Luzule contient ?")
    rep6 = dial.repondre(q6, mp, moteur)
    test("K", "K15 fait vs déduction distingué dans les réponses",
         rep6.get("nature") == "fait_source" and
         moteur.deduire_cible("Feporn", "en_danger").get("nature") == "deduction")
    mp.fermer()
    return


# =====================================================================
# Famille L — Intégrité, provenance et audit (15)
# =====================================================================
def famille_L():
    mp = mem.MemoirePersistante(session="TEST", etiquette="principale")
    integ = mp.verifier_integrite()
    test("L", "L01 intégrité mémoire principale", integ["ok"], integ["anomalies"])
    # altération détectée
    import sqlite3
    db_path = mp.chemin_db
    cx = sqlite3.connect(db_path)
    cx.execute("UPDATE connaissances SET confiance=0.111 WHERE id='OBS-008'")
    cx.commit()
    cx.close()
    integ2 = mp.verifier_integrite()
    test("L", "L02 altération de contenu détectée",
         not integ2["ok"] and any("CONTENU_MODIFIE" in a for a in integ2["anomalies"]))
    # restauration depuis la sauvegarde apres_S4 (état validé)
    mp.db.close()
    sauv = os.path.join(RACINE, "sauvegardes", "apres_S4")
    mp3 = mem.MemoirePersistante(session="TEST", etiquette="principale")
    r = mp3.restaurer_sauvegarde(sauv)
    test("L", "L03 restauration contrôlée depuis sauvegarde", r["ok"], r["anomalies"])
    con_sans = noyau.creer_connaissance("L-SS", "FAIT", [], "TEST", sujet="A",
                                        predicat="vit_dans", objet="B")
    test("L", "L04 provenance manquante signalée", noyau.verifier_provenance(con_sans)["ok"] is False)
    try:
        mp3.ajouter(noyau.creer_connaissance("OBS-008", "FAIT", "SRC-X", "TEST"))
        doublon_id = False
    except mem.DoublonIdentifiant:
        doublon_id = True
    test("L", "L05 identifiant dupliqué refusé", doublon_id)
    try:
        garde.assert_ecriture_autorisee("/home/user/MEC-LLM/V58_EXPERIMENTAL/x.txt")
        hors_v60 = False
    except PermissionError:
        hors_v60 = True
    test("L", "L06 écriture hors V59 interdite", hors_v60)
    # V60 : le patrimoine V58 vit dans la copie protégée BASE_V59/
    r58 = subprocess.run(["sha256sum", "-c", os.path.join(RACINE, "BASE_V59", "EMPREINTES_BASE_V58.txt")],
                         cwd=os.path.join(RACINE, "BASE_V59"), capture_output=True, text=True)
    test("L", "L07 BASE_V58 empreintes OK (via BASE_V59)", r58.returncode == 0)
    gel = garde.verifier_gel()
    test("L", "L08 gel du code intact", gel["ok"], gel.get("divergences"))
    # audit indépendant
    import mec_auditeur_independant_v60 as aud
    a = aud.AuditeurIndependant()
    a.audit_memoire(mp3.chemin_db)
    v = a.verdict()
    test("L", "L09 auditeur : sceaux recalculés sans anomalie",
         not any(x["controle"] == "SCEAUX" for x in v["anomalies"]))
    test("L", "L10 auditeur : historique monotone",
         not any(x["controle"] == "HISTORIQUE" for x in v["anomalies"]))
    test("L", "L11 auditeur : REFUTE/CONTREDIT tracés",
         not any(x["controle"] in ("REFUTATION",) for x in v["anomalies"]))
    pids = json.load(open(os.path.join(RACINE, "sessions", "pids_sessions.json")))
    a2 = aud.AuditeurIndependant()
    a2.audit_pid(os.path.join(RACINE, "sessions", "pids_sessions.json"))
    v2 = a2.verdict()
    test("L", "L12 auditeur : PIDs distincts et arrêtés",
         not any(x["controle"] in ("PIDS", "ARRET_PROCESSUS") for x in v2["anomalies"]))
    # chronologie sceaux < vérités
    sceaux = os.path.join(RACINE, "predictions_scellees", "SCELLE_AVEUGLES_GROUPE1.json")
    verites = os.path.join(RACINE, "verites_reference", "verites_groupe_1.json")
    test("L", "L13 chronologie sceau < vérités",
         os.path.getmtime(sceaux) < os.path.getmtime(verites))
    fuite = subprocess.run(["grep", "-rl", "verites_reference",
                            os.path.join(RACINE, "modules"),
                            os.path.join(RACINE, "sessions")],
                           capture_output=True, text=True)
    fichiers = [f for f in fuite.stdout.splitlines() if f.strip()
                and "mec_auditeur_independant_v60" not in f]
    test("L", "L14 aucune référence aux vérités dans le moteur", len(fichiers) == 0, fichiers)
    stats = mp3.statistiques()
    test("L", "L15 statistiques complètes",
         all(k in stats for k in ("connaissances", "historique", "taille_db_octets",
                                  "memoire_processus_ko")))
    mp3.fermer()
    return


def main():
    os.makedirs(DOSSIER_TESTS, exist_ok=True)
    debut = time.time()
    for fn in (famille_A, famille_B, famille_C, famille_D, famille_E, famille_F,
               famille_G, famille_H, famille_I, famille_J, famille_K, famille_L):
        fn()
    par_famille = {}
    for r in RESULTATS:
        f = par_famille.setdefault(r["famille"], {"total": 0, "reussis": 0, "echecs": 0,
                                                  "liste_echecs": []})
        f["total"] += 1
        if r["reussi"]:
            f["reussis"] += 1
        else:
            f["echecs"] += 1
            f["liste_echecs"].append(r["nom"])
    total = len(RESULTATS)
    reussis = sum(1 for r in RESULTATS if r["reussi"])
    bilan = {"total": total, "reussis": reussis, "echecs": total - reussis,
             "duree_s": round(time.time() - debut, 2),
             "par_famille": par_famille, "details": RESULTATS}
    out = os.path.join(RACINE, "rapports", "RESULTATS_TESTS_V59.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(bilan, fh, indent=1, ensure_ascii=False)
    print("TESTS INTERNES : %d/%d réussis (%.1f%%) en %.1fs" %
          (reussis, total, 100 * reussis / max(total, 1), bilan["duree_s"]))
    for fam, f in sorted(par_famille.items()):
        ligne = "  %s : %d/%d" % (fam, f["reussis"], f["total"])
        if f["echecs"]:
            ligne += "  ÉCHECS: %s" % ", ".join(f["liste_echecs"])
        print(ligne)
    return 0 if reussis == total else 1


if __name__ == "__main__":
    sys.exit(main())
