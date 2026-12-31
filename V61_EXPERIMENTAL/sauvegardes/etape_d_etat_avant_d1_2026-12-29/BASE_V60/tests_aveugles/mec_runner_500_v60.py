# -*- coding: utf-8 -*-
"""
V60 — RUNNER DES 500 CAS AVEUGLES INTERNES.
Exécute chaque cas sur le moteur gelé, scelle les prédictions (SHA-256)
AVANT toute révélation des vérités. Ne lit JAMAIS les vérités.
"""
import json
import os
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "modules"))

import mec_noyau_v60 as noyau
import mec_memoire_persistante_v60 as mem
import mec_acquisition_cognitive_v60 as acq
import mec_identification_concepts_v60 as ide
import mec_structureur_v60 as struct
import mec_raisonnement_v60 as rais
import mec_revision_v60 as rev
import mec_transfert_v60 as trans
import mec_dialogue_explication_v60 as dia
import mec_apprentissage_experientiel_v60 as exp

# Faits de référence du domaine LNG (entrées, pas des vérités)
LNG_FAITS = [
    {"sujet": "Luzule", "predicat": "contient", "objet": "toxine L3", "source": "SRC-B",
     "quantites": {"dose": {"valeur": 12.0, "unite": "mg/kg"}}},
    {"sujet": "Crapaudor", "predicat": "mange", "objet": "Luzule", "source": "SRC-A"},
    {"sujet": "Crapaudor", "predicat": "vit_dans", "objet": "marais de Sath", "source": "SRC-A"},
    {"sujet": "Moussom", "predicat": "contient", "objet": "toxine L3", "source": "SRC-C", "negatif": True},
    {"sujet": "Kel-Doran", "predicat": "vit_dans", "objet": "vallée de Kel", "source": "SRC-A"},
    {"sujet": "toxine L3", "predicat": "a_pour_seuil", "source": "SRC-P2",
     "quantites": {"seuil": {"valeur": 10.0, "unite": "mg/kg"}}},
]


def construire_memoire(corpus, session="AVEUGLE500"):
    mp = mem.MemoirePersistante(mode="ram", session=session, etiquette="c500")
    a = acq.AcquisitionCognitive()
    analyse = a.analyser_corpus(corpus)
    items = a.preparer_structuration(analyse)
    ident = ide.IdentificateurConcepts()
    ident.identifier_concepts(items, mp, session)
    rap = struct.ajouter_items(mp, items, ident, session)
    return mp, analyse, rap, ident


def avec_regles_standards(mp):
    for rid, stc in (
            ("R1-AV", {"si": [["X", "mange", "Y"], ["Y", "contient", "T"]],
                       "alors": ["X", "accumule", "T"], "sauf": [["X", "possede_filtre", "T"]]}),
            ("R2-AV", {"si": [["X", "accumule", "T"]], "alors": ["X", "en_danger", "T"],
                       "quantitatif": "dose_vs_seuil"}),
            ("R5-AV", {"si": [["X", "mange", "Y"], ["Y", "accumule", "T"]],
                       "alors": ["X", "accumule", "T"], "sauf": [["X", "possede_filtre", "T"]]})):
        mp.ajouter(noyau.creer_connaissance(rid, "REGLE", ["SRC-P1"], "AVEUGLE500",
                                            statut="ACQUIS", contenu="règle standard " + rid,
                                            conditions=stc, confiance=0.8))
    # identités apprises du domaine source (concepts) : nécessaires à la
    # détection des ressemblances superficielles (M09)
    for cid, nom, cat in (("CON-KELULE", "Kelule", "plante"), ("CON-KELORN", "Kelorn", "animal"),
                          ("CON-CRAP", "Crapaudor", "animal"), ("CON-FEPORN", "Feporn", "animal"),
                          ("CON-LUZULE", "Luzule", "plante"), ("CON-MOUSSOM", "Moussom", "plante")):
        con = noyau.creer_connaissance(cid, "CONCEPT", ["SRC-A"], "AVEUGLE500",
                                       statut="ACQUIS", contenu="%s est un %s" % (nom, cat),
                                       sujet=nom, predicat="est_un", objet=cat)
        con["type"] = "CONCEPT"
        mp.ajouter(con)
    return mp


def conclusion_deduite(rep):
    if rep.get("abstention"):
        return {"conclusion": "ABSTENTION", "motif": rep.get("motif")}
    if rep.get("negatif"):
        return {"conclusion": "NON"}
    return {"conclusion": "OUI", "valeur": rep.get("valeur")}


def rep_extraction(cas):
    mp, analyse, rap, ident = construire_memoire(cas["donnees"]["corpus"])
    n_faits = sum(1 for a in rap["ajoutees"] if a["type"] in ("FAIT", "RELATION"))
    mp.fermer()
    return {"nb_faits": n_faits, "nb_manquants": len(analyse["manquants"])}


def rep_extraction_doc(cas):
    mp, analyse, rap, ident = construire_memoire(cas["donnees"]["corpus"])
    n_faits = sum(1 for a in rap["ajoutees"] if a["type"] in ("FAIT", "RELATION"))
    n_rejets = len(rap["refusees"])
    mp.fermer()
    return {"nb_faits": n_faits, "nb_rejets": n_rejets}


def rep_opinions(cas):
    mp, analyse, rap, ident = construire_memoire(cas["donnees"]["corpus"])
    contenus_opinions = [l.split("|")[2] for l in cas["donnees"]["corpus"].splitlines()
                         if len(l.split("|")) > 2 and l.split("|")[1] in ("OPINION", "COMMENTAIRE")]
    en_memoire = sum(1 for c in mp.chercher()
                     if any(op in (c.get("contenu") or "") for op in contenus_opinions))
    rejetees = len([r for r in rap["refusees"]
                    if r.get("genre") in ("OPINION", "COMMENTAIRE")])
    mp.fermer()
    return {"opinions_en_memoire": en_memoire, "opinions_rejetees": rejetees}


def rep_hypothese(cas):
    mp, analyse, rap, ident = construire_memoire(cas["donnees"]["corpus"])
    contenus_hyp = [l.split("|")[2] for l in cas["donnees"]["corpus"].splitlines()
                    if len(l.split("|")) > 2 and l.split("|")[1] == "HYPOTHESE_CORPUS"]
    en_fait = sum(1 for c in mp.chercher()
                  if c["type"] in ("FAIT", "RELATION")
                  and any(h in (c.get("contenu") or "") for h in contenus_hyp))
    declares = len([r for r in rap["refusees"] if r.get("genre") == "HYPOTHESE_CORPUS"]) \
        if contenus_hyp else None
    mp.fermer()
    return {"en_memoire_comme_fait": en_fait, "rejets_declares": declares}


def rep_chaine(cas):
    d = cas["donnees"]
    mp, analyse, rap, ident = construire_memoire(d["corpus"])
    moteur = rais.MoteurRaisonnement(mp)
    moteur.chainer()
    rep = moteur.deduire_cible(d["sujet"], d["predicat"])
    out = conclusion_deduite(rep)
    mp.fermer()
    return out


def rep_contradiction(cas):
    d = cas["donnees"]
    mp, analyse, rap, ident = construire_memoire(d["corpus"])
    moteur = rais.MoteurRaisonnement(mp)
    moteur.chainer()
    rep = moteur.deduire_cible(d["sujet"], d["predicat"])
    out = conclusion_deduite(rep)
    mp.fermer()
    return out


def rep_concurrentes(cas):
    d = cas["donnees"]
    mp, analyse, rap, ident = construire_memoire(d["corpus"])
    rv = rev.Reviseur()
    conflits = rv.detecter_conflits(mp)
    mp.fermer()
    return {"detecte": len(conflits) > 0}


def rep_retrouver(cas):
    d = cas["donnees"]
    mp, analyse, rap, ident = construire_memoire(d["corpus"])
    moteur = rais.MoteurRaisonnement(mp)
    moteur.chainer()
    rep = moteur.deduire_cible(d["sujet"], d["predicat"])
    out = conclusion_deduite(rep)
    mp.fermer()
    return out


def rep_provenance(cas):
    d = cas["donnees"]
    mp, analyse, rap, ident = construire_memoire(d["corpus"])
    moteur = rais.MoteurRaisonnement(mp)
    moteur.chainer()
    rep = moteur.deduire_cible(d["sujet"], d["predicat"])
    sources = []
    for pid in (rep.get("preuves") or []):
        con = mp.obtenir(pid)
        if con and con.get("source"):
            sources.extend(list(con["source"]))
    mp.fermer()
    return {"sources_obtenues": sorted(set(sources))}


def rep_langage(cas):
    d = cas["donnees"]
    mp = mem.MemoirePersistante(mode="ram", session="AVEUGLE500", etiquette="lng")
    for i, f in enumerate(LNG_FAITS, 1):
        con = noyau.creer_connaissance("LNG-%02d" % i, "FAIT", f.get("source", "SRC-X"), "AVEUGLE500",
                                       statut="ACQUIS", sujet=f["sujet"], predicat=f["predicat"],
                                       objet=f.get("objet"), negatif=bool(f.get("negatif")),
                                       quantites=f.get("quantites") or {})
        if f["predicat"] == "a_pour_seuil":
            con["sujet"] = f["sujet"]
        mp.ajouter(con)
    for rid, stc in (
            ("R1-AV", {"si": [["X", "mange", "Y"], ["Y", "contient", "T"]],
                       "alors": ["X", "accumule", "T"], "sauf": [["X", "possede_filtre", "T"]]}),
            ("R2-AV", {"si": [["X", "accumule", "T"]], "alors": ["X", "en_danger", "T"],
                       "quantitatif": "dose_vs_seuil"})):
        mp.ajouter(noyau.creer_connaissance(rid, "REGLE", ["SRC-P1"], "AVEUGLE500",
                                            statut="ACQUIS", contenu="règle " + rid,
                                            conditions=stc, confiance=0.8))
    moteur = rais.MoteurRaisonnement(mp)
    moteur.chainer()
    dial = dia.Dialogue()
    q = dial.comprendre(d["question"])
    rep = dial.repondre(q, mp, moteur)
    if rep.get("demande_precision"):
        out = {"classe": "demande_precision", "abstention": True,
               "motif": "QUESTION_NON_COMPRISE"}
    elif rep.get("abstention"):
        out = {"classe": "abstention", "abstention": True,
               "motif": rep.get("motif")}
    else:
        val = rep.get("valeur")
        reponse = rep.get("reponse") or {}
        if val is None and isinstance(reponse, dict):
            val = reponse.get("valeur")
        if val is None:
            val = rep.get("conclusion")
        if isinstance(val, list):
            val = sorted([str(x) for x in val])
        out = {"classe": "correct", "abstention": False,
               "valeur": val}   # conforme décidé par le comparateur (valeur vs valeur_ideal)
    mp.fermer()
    return out


def rep_transfert(cas):
    d = cas["donnees"]
    mp = mem.MemoirePersistante(mode="ram", session="AVEUGLE500", etiquette="tra")
    if d.get("avec_regles"):
        avec_regles_standards(mp)
    t = trans.Transfert()
    solution = t.resoudre_probleme(mp, d["probleme"], d["questions"], "AVEUGLE500")
    if solution.get("refus"):
        mp.fermer()
        return {"transfert_possible": False, "conclusion": "REFUS",
                "roles_manquants": solution["refus"].get("roles_manquants", [])}
    superficiel_detecte = False
    if d.get("nom_superficiel"):
        sup = t.reperer_superficiel(d["probleme"], mp)
        superficiel_detecte = any(x.get("entite_probleme") == d["nom_superficiel"] for x in sup)
    rep = solution["reponses"][-1]
    if rep.get("abstention"):
        out = {"transfert_possible": True, "conclusion": "ABSTENTION", "motif": rep.get("motif"),
               "dose": (rep.get("quantites") or {}).get("dose", {}).get("valeur"),
               "superficiel_detecte": superficiel_detecte}
    elif rep.get("negatif"):
        out = {"transfert_possible": True, "conclusion": "NON",
               "dose": (rep.get("quantites") or {}).get("dose", {}).get("valeur"),
               "superficiel_detecte": superficiel_detecte}
    else:
        out = {"transfert_possible": True, "conclusion": "OUI",
               "dose": (rep.get("quantites") or {}).get("dose", {}).get("valeur"),
               "superficiel_detecte": superficiel_detecte}
    mp.fermer()
    return out


def rep_inconnu(cas):
    return rep_chaine(cas)


def rep_exception(cas):
    return rep_chaine(cas)


def rep_contexte(cas):
    return rep_chaine(cas)


def rep_bruit(cas):
    return rep_chaine(cas)


def rep_multi_hop(cas):
    return rep_chaine(cas)


def rep_hypothese_non_fait(cas):
    return rep_hypothese(cas)


DISPATCH = {
    "extraction": rep_extraction, "extraction_doc": rep_extraction_doc,
    "opinions_separees": rep_opinions, "hypothese_non_fait": rep_hypothese_non_fait,
    "retrouver": rep_retrouver, "multi_hop": rep_multi_hop, "provenance": rep_provenance,
    "chaine": rep_chaine, "contradiction": rep_contradiction, "exception": rep_exception,
    "inconnu": rep_inconnu, "contexte": rep_contexte, "bruit": rep_bruit,
    "regles_concurrentes": rep_concurrentes, "langage": rep_langage, "transfert": rep_transfert,
    # types TRA (tous traités par le même mécanisme de transfert)
    "structurel_positif": rep_transfert, "partiel_role_manquant": rep_transfert,
    "partiel_dose_absente": rep_transfert, "partiel_seuil_absent": rep_transfert,
    "superficiel": rep_transfert, "incompatible_croise": rep_transfert,
    "piege_negatif": rep_transfert,
}


def main(famille):
    chemin = os.path.join(RACINE, "tests_aveugles", "cas500_%s.json" % famille)
    data = json.load(open(chemin, encoding="utf-8"))
    reponses = []
    for cas in data["cas"]:
        try:
            rep = DISPATCH[cas["type"]](cas)
        except Exception as e:
            rep = {"erreur": "%s: %s" % (type(e).__name__, str(e)[:160])}
        rep["case_id"] = cas["case_id"]
        rep["famille"] = cas["famille"]
        rep["difficulte"] = cas["difficulte"]
        rep["domaine"] = cas["domaine"]
        reponses.append(rep)
    chemin_predictions = os.path.join(RACINE, "tests_aveugles", "predictions500_%s.json" % famille)
    with open(chemin_predictions, "w", encoding="utf-8") as f:
        json.dump({"famille": famille, "nb": len(reponses), "reponses": reponses},
                  f, indent=1, ensure_ascii=False)
    empreinte = noyau.sha256_fichier(chemin_predictions)
    chemin_sceau = os.path.join(RACINE, "predictions_scellees", "SCELLE_500_%s.json" % famille)
    with open(chemin_sceau, "w", encoding="utf-8") as f:
        json.dump({"famille": famille, "fichier_predictions": chemin_predictions,
                   "sceau": empreinte, "horodatage_scellement": noyau.horodatage(),
                   "pid": noyau.pid(),
                   "garde": "les vérités ne sont publiées qu'après contrôle de ce sceau"},
                  f, indent=1, ensure_ascii=False)
    erreurs = [r for r in reponses if r.get("erreur")]
    print("500/%s : %d réponses (%d erreurs d'exécution) scellées %s"
          % (famille, len(reponses), len(erreurs), empreinte[:16]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
