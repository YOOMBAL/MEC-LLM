# -*- coding: utf-8 -*-
"""
SESSION 1 — APPRENDRE (processus Python indépendant).

Acquiert le domaine inédit « biotop de Kel-Doran » : concepts, faits,
relations, règles, exceptions, informations incomplètes, contradictions
contrôlées. Sauvegarde sur disque + empreintes + rapport d'acquisition.
Puis le processus se termine complètement (vérifié par l'orchestrateur).
"""
import sys
import os
import json

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "modules"))

import mec_noyau_v59 as noyau
import mec_memoire_persistante_v59 as mem
import mec_acquisition_cognitive_v59 as acq
import mec_identification_concepts_v59 as ide
import mec_structureur_v59 as struct
import mec_revision_v59 as rev
import mec_consolidation_v59 as cons
import mec_modelisation_v59 as mod

SID = "S1"
PID = os.getpid()
CHEMIN_LOG = os.path.join(RACINE, "journaux", "session1_apprendre.log")


def log(message):
    with open(CHEMIN_LOG, "a", encoding="utf-8") as f:
        f.write("%s | S1 | pid=%d | %s\n" % (noyau.horodatage(), PID, message))


def main():
    log("SESSION_DEBUT S1 (processus python indépendant)")
    memoire = mem.MemoirePersistante(session=SID, etiquette="principale")
    memoire.journaliser("SESSION_DEBUT", "S1 APPRENDRE")

    integrite_ouverture = memoire.verifier_integrite()
    log("INTEGRITE_OUVERTURE: %s" % json.dumps(integrite_ouverture))

    # --- 1-2. Domaine expérimental nouveau : lecture du corpus --------------
    chemin_corpus = os.path.join(RACINE, "donnees_experimentales", "corpus_session1.txt")
    with open(chemin_corpus, "r", encoding="utf-8") as f:
        corpus = f.read()
    log("CORPUS_CHARGE: %s (%d octets)" % (chemin_corpus, len(corpus)))

    # --- 3-5. Observation -> acquisition -> structuration --------------------
    acquiereur = acq.AcquisitionCognitive()
    analyse = acquiereur.analyser_corpus(corpus)
    items = acquiereur.preparer_structuration(analyse)
    log("ANALYSE: %d enregistrements ; %d implicites ; %d manquants ; %d ambiguïtés" %
        (len(analyse["enregistrements"]), len(analyse["implicites"]),
         len(analyse["manquants"]), len(analyse["ambigus"])))

    # --- 6. Concepts et identités (M02) ---------------------------------------
    ident = ide.IdentificateurConcepts()
    rap_concepts = ident.identifier_concepts(items, memoire, SID)
    log("CONCEPTS: %d identifiés" % len(rap_concepts))

    # --- 7. Faits, relations, règles, exceptions, incomplets (M03) -----------
    rap_items = struct.ajouter_items(memoire, items, ident, SID)
    modifs_canon = struct.canonicaliser_faits(memoire, ident)
    log("STRUCTURATION: %d ajoutées, %d doublons, %d canonisations" %
        (len(rap_items["ajoutees"]), len(rap_items["doublons"]), modifs_canon))

    # --- 8-9. Contradictions contrôlées : détection (M08), jamais d'effacement
    reviseur = rev.Reviseur()
    conflits = reviseur.detecter_conflits(memoire)
    contradictions_creees = []
    num_con = 1
    for conflit in conflits:
        if conflit["genre"] == "OPPOSITION":
            ids_pos, ids_neg = conflit["positifs"], conflit["negatifs"]
            description = "opposition sur %s : %s vs %s (sources : %s vs %s)" % (
                conflit["cle"], ids_pos, ids_neg,
                ", ".join(sum([memoire.obtenir(i)["source"] for i in ids_pos], [])),
                ", ".join(sum([memoire.obtenir(i)["source"] for i in ids_neg], [])))
            for cid in ids_pos + ids_neg:
                memoire.modifier(cid, {"statut": "CONTREDIT"},
                                 "CONFLIT_DETECTED_SANS_PREUVE_TRANCHANTE : les deux "
                                 "versions restent en mémoire (aucun effacement)", SID)
            xid = "X-CON-%02d" % num_con
            memoire.enregistrer_contradiction(xid, ids_pos[0], ids_neg[0], description, SID)
            contradictions_creees.append({"id": xid, "description": description})
            num_con += 1
    log("CONFLITS_S1: %d opposition(s) marquée(s) CONTREDIT" % (num_con - 1))

    # --- 10. Consolidation (M04) ----------------------------------------------
    rapport_consol = cons.Consolidateur().consolider(memoire)
    log("CONSOLIDATION: %d doublons fusionnés, %d principes, promotions_auto=%s" %
        (len(rapport_consol["rapport"]["doublons_fusionnes"]),
         len(rapport_consol["rapport"]["principes_produits"]),
         rapport_consol["rapport"]["promotions_auto"]))

    # --- 11. Modélisation initiale (M05) --------------------------------------
    modeles = mod.Modeleur().construire_modeles(memoire)
    comparaison = mod.Modeleur().comparer_modeles(modeles, memoire)
    log("MODELES: %s" % [m["id"] for m in modeles])

    # --- 12. Sauvegarde disque + empreintes SHA-256 ---------------------------
    memoire.exporter_json()
    memoire.manifeste_mettre_a_jour()
    dossier_sauv = memoire.sauvegarder("apres_S1")
    empreintes = {
        "db": noyau.sha256_fichier(memoire.chemin_db),
        "export": noyau.sha256_fichier(memoire.chemin_export),
        "contenu": noyau.sha256_texte(noyau.canon(memoire.tout())),
    }
    log("SAUVEGARDE: %s ; empreinte_contenu=%s" % (dossier_sauv, empreintes["contenu"][:16]))

    stats = memoire.statistiques()
    # --- Rapport d'acquisition -------------------------------------------------
    rapport = {
        "session": SID, "pid": PID,
        "debut": os.path.getmtime(CHEMIN_LOG),
        "domaine": "biotop de Kel-Doran (inédit, fictif)",
        "acquisition": {
            "corpus": chemin_corpus,
            "explicites": len(analyse["explicites"]),
            "implicites": len(analyse["implicites"]),
            "manquants": analyse["manquants"],
            "ambigus": analyse["ambigus"],
            "concepts": rap_concepts,
            "elements_ajoutes": rap_items,
        },
        "contradictions": contradictions_creees,
        "consolidation": rapport_consol,
        "modeles": {"liste": [m["id"] for m in modeles],
                    "comparaison": comparaison},
        "memoire": stats,
        "sauvegarde": dossier_sauv,
        "empreintes_sha256": empreintes,
        "memoire_processus_ko": noyau.mémoire_utilisée_ko(),
    }
    chemin_rapport = os.path.join(RACINE, "rapports", "RAPPORT_ACQUISITION_S1.json")
    with open(chemin_rapport, "w", encoding="utf-8") as f:
        json.dump(rapport, f, indent=1, ensure_ascii=False)

    # --- Résumé pour l'orchestrateur (compteurs uniquement, sans contenu) ----
    par_type = {}
    for c in memoire.chercher():
        par_type[c["type"]] = par_type.get(c["type"], 0) + 1
    resume = {
        "session": SID, "pid": PID,
        "debut": rapport["debut"],
        "fin": noyau.horodatage(),
        "connaissances": stats["connaissances"],
        "par_type": par_type,
        "historique": stats["historique"],
        "contradictions": stats["contradictions"],
        "principes": len(rapport_consol["rapport"]["principes_produits"]),
        "empreinte_db": empreintes["db"],
        "empreinte_export": empreintes["export"],
        "empreinte_contenu": empreintes["contenu"],
        "sauvegarde": dossier_sauv,
    }
    with open(os.path.join(RACINE, "sessions", "session1_resume.json"), "w",
              encoding="utf-8") as f:
        json.dump(resume, f, indent=1, ensure_ascii=False)

    memoire.journaliser("SESSION_FIN", "S1 APPRENDRE — %d connaissances" % stats["connaissances"])
    memoire.fermer()
    log("SESSION_FIN S1 — processus sur le point de se terminer complètement")
    print(json.dumps(resume, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
