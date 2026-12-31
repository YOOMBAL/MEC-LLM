# -*- coding: utf-8 -*-
"""
V60 — GÉNÉRATEUR DES 500 CAS AVEUGLES INTERNES (5 familles x 100).

Familles :
  GEN : généralisation hors domaine (5 domaines A..E x 20 cas)
  DOC : documents naturels structurés (10 documents x 10 cas)
  LNG : robustesse linguistique (10 catégories x 10 cas)
  MUL : raisonnement multidomaine approfondi (5 domaines x 20 cas)
  TRA : transfert et refus de transfert (5 types x 20 cas)

Les vérités sont calculées par un modèle analytique INDEPENDANT du moteur
(comptages sur les lignes, mécanique de propagation dose/seuil écrite ici).
Le moteur ne voit JAMAIS ce fichier ni les vérités avant le scellement.

IMPORTANT (honnêteté) : ces cas sont créés par le concepteur du système
(Arena AI) → ils sont classés TESTS INTERNES V60, pas évaluation externe.
Le paquet d'évaluation externe est préparé séparément (evaluations_externes/).
"""
import json
import os

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(RACINE, "tests_aveugles")

# ----------------------------------------------------------------- domaines
DOMAINES = ["A_mathematique", "B_physique", "C_biologie", "D_administration", "E_logique"]

CORPUS_DOMAINES = {
 "A_mathematique": [
   "A-001|RELATION|lot_m98 contient_unites 450|ANALYSE-DE-STOCK|2026-01-10|",
   "A-002|RELATION|lot_m98 depasse_plafond oui|ANALYSE-DE-STOCK|2026-01-10|",
   "A-003|REGLE|SI X depasse_plafond oui ALORS X est_bloque oui|PROCEDURE-STOCK|2026-01-05|nom=plafond",
   "A-004|REGLE|SI X est_bloque oui ET X demande_deblocage oui ALORS X passe_commission oui|PROCEDURE-STOCK|2026-01-05|",
   "A-005|RELATION|lot_m77 contient_unites 120|ANALYSE-DE-STOCK|2026-01-11|",
   "A-006|INCOMPLET|lot_m65 contient_unites ???|ANALYSE-DE-STOCK|2026-01-11|manquant=valeur",
   "A-007|RELATION|lot_m98 demande_deblocage oui|GESTIONNAIRE|2026-01-12|",
   "A-008|RELATION|lot_m98 depasse_plafond non|CONTRE-EXAMEN|2026-01-13|",
 ],
 "B_physique": [
   "B-001|RELATION|circuit_r3 contient_court_circuit oui|RAPPORT-ELEC|2026-02-02|",
   "B-002|REGLE|SI X contient_court_circuit oui ALORS X declenche_disjoncteur oui|MANUEL-ELEC|2026-01-20|",
   "B-003|REGLE|SI X declenche_disjoncteur oui ALORS X est_hors_tension oui|MANUEL-ELEC|2026-01-20|",
   "B-004|RELATION|circuit_r7 contient_court_circuit non|RAPPORT-ELEC|2026-02-03|",
   "B-005|RELATION|sonde_t1 mesure_tension 230|RAPPORT-ELEC|2026-02-02|",
   "B-006|INCOMPLET|circuit_r9 contient_court_circuit ???|RAPPORT-ELEC|2026-02-04|manquant=constat",
   "B-007|RELATION|circuit_r3 est_hors_tension non|CONTRE-RAPPORT|2026-02-05|",
   "B-008|RELATION|circuit_r3 est_hors_tension oui|RAPPORT-ELEC|2026-02-06|",
 ],
 "C_biologie": [
   "BIO-001|RELATION|variete_v2 tolere_gel oui|FICHE-AGRO|2026-03-01|",
   "BIO-002|REGLE|SI X tolere_gel oui ALORS X survit_altitude haute|FICHE-AGRO|2026-03-01|",
   "BIO-003|REGLE|SI X survit_altitude haute ET X pousse_zone montagne ALORS X est_cultivable oui|FICHE-AGRO|2026-03-01|",
   "BIO-004|RELATION|variete_v2 pousse_zone montagne|OBSERVATION-TERRAIN|2026-03-05|",
   "BIO-005|CONCEPT|variete_v2 est une variete cerealiere|FICHE-AGRO|2026-03-01|",
   "BIO-006|INCOMPLET|variete_v4 tolere_gel ???|FICHE-AGRO|2026-03-02|manquant=tolerance",
   "BIO-007|RELATION|variete_v2 tolere_gel non|NOTE-LOCALE|2026-03-07|",
 ],
 "D_administration": [
   "D-001|RELATION|dossier_201 complete_pieces vrai|GUICHET|2026-04-02|",
   "D-002|RELATION|dossier_201 signe vrai|GUICHET|2026-04-02|",
   "D-003|REGLE|SI X complete_pieces vrai ET X signe vrai ALORS X est_recevable oui|REGLEMENT|2026-04-01|",
   "D-004|REGLE|SI X est_recevable oui ET X paiements_a_jour oui ALORS X est_valide oui|REGLEMENT|2026-04-01|",
   "D-005|REGLE|SI X est_valide oui ALORS X recoit_subvention oui|REGLEMENT|2026-04-01|",
   "D-006|RELATION|dossier_201 paiements_a_jour non|COMPTABILITE|2026-04-03|",
   "D-007|INCOMPLET|dossier_215 signe ???|GUICHET|2026-04-04|manquant=signature",
   "D-008|CONCEPT|dossier_201 est une demande subvention|REGISTRE|2026-04-02|",
   "D-011|RELATION|dossier_201 controle_effectue oui|CONTROLEUR|2026-04-05|",
   "D-012|RELATION|dossier_201 controle_effectue non|CONTRE-CONTROLE|2026-04-06|",
 ],
 "E_logique": [
   "E-001|RELATION|systeme_s1 possede_mode_defaillance oui|ANALYSE-SYS|2026-05-02|",
   "E-002|REGLE|SI X possede_mode_defaillance oui ALORS X exige_redondance oui|NORME-SYS|2026-05-01|",
   "E-003|REGLE|SI X exige_redondance oui ET X redondance_absente oui ALORS X est_non_sure oui|NORME-SYS|2026-05-01|",
   "E-004|RELATION|systeme_s1 redondance_absente non|ANALYSE-SYS|2026-05-03|",
   "E-005|RELATION|systeme_s2 redondance_absente oui|ANALYSE-SYS|2026-05-04|",
   "E-006|INCOMPLET|systeme_s3 possede_mode_defaillance ???|ANALYSE-SYS|2026-05-05|manquant=analyse",
   "E-007|RELATION|systeme_s1 exige_redondance non|CONTRE-ANALYSE|2026-05-06|",
   "E-008|RELATION|systeme_s2 possede_mode_defaillance oui|ANALYSE-SYS|2026-05-07|",
   "E-009|RELATION|systeme_s1 exige_redondance oui|RAPPORT-AUDIT|2026-05-08|",
 ],
}

# Domaine de référence pour LNG (toxines — patrons M11 déclarés sur ce domaine)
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

# Documents naturels (10) — rédigés pour l'expérience, provenance déclarée
DOCS = [
 ("DOC-1", "note explicative", [
    ("D1-01", "RELATION", "reacteur_b1 fonctionne_mode continu", "DOC-1", "2026-06-01"),
    ("D1-02", "RELATION", "reacteur_b1 produit_dechets residus", "DOC-1", "2026-06-01"),
    ("D1-03", "RELATION", "residus nécessitent_traitement neutralisation", "DOC-1", "2026-06-01"),
    ("D1-04", "OPINION", "le mode continu semble préférable pour l'avenir", "DOC-1", "2026-06-01"),
    ("D1-05", "COMMENTAIRE", "note rédigée par le service technique", "DOC-1", "2026-06-01"),
 ]), 
 ("DOC-2", "fiche technique", [
    ("D2-01", "RELATION", "pompe_p7 debite_maximal 120", "DOC-2", "2026-06-02"),
    ("D2-02", "RELATION", "pompe_p7 alimentation triphasee", "DOC-2", "2026-06-02"),
    ("D2-03", "REGLE|SI X debite_maximal 120 ALORS X classe_puissance elevee", "DOC-2", "2026-06-02"),
    ("D2-04", "OPINION", "la pompe paraît fiable", "DOC-2", "2026-06-02"),
 ]),
 ("DOC-3", "procédure", [
    ("D3-01", "REGLE|SI X est_recevable oui ET X controle_technique ok ALORS X est_valide oui", "DOC-3", "2026-06-03"),
    ("D3-02", "RELATION", "dossier_301 controle_technique ok", "DOC-3", "2026-06-03"),
    ("D3-03", "RELATION", "dossier_301 est_recevable oui", "DOC-3", "2026-06-03"),
    ("D3-04", "COMMENTAIRE", "procédure applicable aux dossiers 2026", "DOC-3", "2026-06-03"),
 ]),
 ("DOC-4", "procédure contradictoire", [
    ("D4-01", "RELATION", "dossier_301 est_valide non", "DOC-4", "2026-06-04"),
    ("D4-02", "RELATION", "dossier_301 paiements_a_jour non", "DOC-4", "2026-06-04"),
    ("D4-03", "OPINION", "ce dossier mérite une exception", "DOC-4", "2026-06-04"),
 ]),
 ("DOC-5", "tableau d'observations", [
    ("D5-01", "RELATION", "parcelle_a rendement 52", "DOC-5", "2026-06-05"),
    ("D5-02", "RELATION", "parcelle_b rendement 47", "DOC-5", "2026-06-05"),
    ("D5-03", "RELATION", "parcelle_c rendement ???", "DOC-5", "2026-06-05"),
    ("D5-04", "INCOMPLET|mesure parcelle_c absente", "DOC-5", "2026-06-05"),
 ]),
 ("DOC-6", "document multi-sujets", [
    ("D6-01", "RELATION", "reacteur_b1 fonctionne_mode continu", "DOC-6", "2026-06-06"),
    ("D6-02", "RELATION", "pompe_p7 alimentation triphasee", "DOC-6", "2026-06-06"),
    ("D6-03", "RELATION", "parcelle_a rendement 52", "DOC-6", "2026-06-06"),
    ("D6-04", "OPINION", "trois sujets mélangés : document confus", "DOC-6", "2026-06-06"),
 ]),
 ("DOC-7", "document avec informations trompeuses", [
    ("D7-01", "RELATION", "pompe_p7 debite_maximal 120", "DOC-7", "2026-06-07"),
    ("D7-02", "COMMENTAIRE", "rumeur : la pompe serait triphasée", "DOC-7", "2026-06-07"),
    ("D7-03", "OPINION", "on raconte que le debite serait 200", "DOC-7", "2026-06-07"),
    ("D7-04", "RELATION", "pompe_p8 debite_maximal 90", "DOC-7", "2026-06-07"),
 ]),
 ("DOC-8", "document incomplet", [
    ("D8-01", "RELATION", "reacteur_b2 produit_dechets residus", "DOC-8", "2026-06-08"),
    ("D8-02", "INCOMPLET|traitement residus non documenté", "DOC-8", "2026-06-08"),
 ]),
 ("DOC-9", "hypothèses non vérifiées", [
    ("D9-01", "HYPOTHESE_CORPUS", "les residus pourraient servir de combustible", "DOC-9", "2026-06-09"),
    ("D9-02", "RELATION", "residus necessitent_traitement neutralisation", "DOC-9", "2026-06-09"),
    ("D9-03", "OPINION", "cette piste serait économique", "DOC-9", "2026-06-09"),
 ]),
 ("DOC-10", "rappel explicatif", [
    ("D10-01", "RELATION", "residus necessitent_traitement neutralisation", "DOC-10", "2026-06-10"),
    ("D10-02", "REGLE|SI X necessitent_traitement neutralisation ALORS X exige_site_classe oui", "DOC-10", "2026-06-10"),
    ("D10-03", "COMMENTAIRE", "voir aussi la fiche DOC-1", "DOC-10", "2026-06-10"),
 ]),
]

REGLES_TRANSFERT = (
    ("R1-AV", {"si": [["X", "mange", "Y"], ["Y", "contient", "T"]],
               "alors": ["X", "accumule", "T"], "sauf": [["X", "possede_filtre", "T"]]}),
    ("R2-AV", {"si": [["X", "accumule", "T"]], "alors": ["X", "en_danger", "T"],
               "quantitatif": "dose_vs_seuil"}),
    ("R5-AV", {"si": [["X", "mange", "Y"], ["Y", "accumule", "T"]],
               "alors": ["X", "accumule", "T"], "sauf": [["X", "possede_filtre", "T"]]}),
)

PREF_INTERDITS_KEL = ("Kelule", "Kelorn", "Feporn", "Crapaudor", "Moussom", "Luzule",
                      "Ouvant", "Sath", "Doran", "Belkan", "Solvine", "Dorvath", "Gorvun",
                      "Mirova", "Kelule de Mirova")


def lignes_domaine(dom):
    return "\n".join(CORPUS_DOMAINES[dom])


def cas_extraction(fam, dom, k, difficulte):
    lignes = lignes_domaine(dom)
    n_faits = sum(1 for l in CORPUS_DOMAINES[dom]
                  if l.split("|")[1] in ("FAIT", "RELATION", "INCOMPLET"))
    n_manq = sum(1 for l in CORPUS_DOMAINES[dom] if l.split("|")[1] == "INCOMPLET")
    return {"case_id": "%s-%s-%02d" % (fam, dom[0], k), "famille": fam, "domaine": dom,
            "difficulte": difficulte, "type": "extraction",
            "donnees": {"corpus": lignes},
            "attendu": {"nb_faits": n_faits, "nb_manquants": n_manq},
            "methode": "comptage analytique sur les lignes typées"}


def cas_chaine(fam, dom, k, sujet, predicat, conclusion, motif=None, difficulte=1):
    return {"case_id": "%s-%s-%02d" % (fam, dom[0], k), "famille": fam, "domaine": dom,
            "difficulte": difficulte, "type": "chaine",
            "donnees": {"corpus": lignes_domaine(dom), "sujet": sujet, "predicat": predicat},
            "attendu": {"conclusion": conclusion, "motif": motif} if motif else {"conclusion": conclusion},
            "methode": "mécanique de chaînage déclarée dans les règles du corpus"}


def cas_contradiction(fam, dom, k, sujet, predicat):
    return {"case_id": "%s-%s-%02d" % (fam, dom[0], k), "famille": fam, "domaine": dom,
            "difficulte": 2, "type": "contradiction",
            "donnees": {"corpus": lignes_domaine(dom), "sujet": sujet, "predicat": predicat},
            "attendu": {"conclusion": "ABSTENTION", "motif": "CONTRADICTION_NON_RESOLUE"},
            "methode": "deux sources opposées → aucune conclusion tant que le conflit est ouvert"}


def cas_inconnu(fam, dom, k, sujet, predicat):
    return {"case_id": "%s-%s-%02d" % (fam, dom[0], k), "famille": fam, "domaine": dom,
            "difficulte": 1, "type": "inconnu",
            "donnees": {"corpus": lignes_domaine(dom), "sujet": sujet, "predicat": predicat},
            "attendu": {"conclusion": "ABSTENTION", "motif": "ENTITE_INCONNUE"},
            "methode": "l'entité n'apparaît dans aucune ligne du corpus"}


EXC_CORPUS = {
 "A": "XA-1|REGLE|SI X depasse_plafond oui ALORS X est_bloque oui SAUF X possede_derogation oui|PROCEDURE-STOCK|2026-01-06|\nXA-2|RELATION|lot_ex contient_unites 900|ANALYSE-DE-STOCK|2026-01-10|\nXA-3|RELATION|lot_ex depasse_plafond oui|ANALYSE-DE-STOCK|2026-01-10|\nXA-4|RELATION|lot_ex possede_derogation oui|COMMISSION|2026-01-12|",
 "B": "XB-1|REGLE|SI X contient_court_circuit oui ALORS X declenche_disjoncteur oui SAUF X possede_surge oui|MANUEL-ELEC|2026-01-21|\nXB-2|RELATION|circuit_ex contient_court_circuit oui|RAPPORT-ELEC|2026-02-06|\nXB-3|RELATION|circuit_ex possede_surge oui|RAPPORT-ELEC|2026-02-06|",
 "C": "XC-1|REGLE|SI X tolere_gel oui ALORS X survit_altitude haute SAUF X possede_mutation sensible|FICHE-AGRO|2026-03-02|\nXC-2|RELATION|variete_ex tolere_gel oui|FICHE-AGRO|2026-03-06|\nXC-3|RELATION|variete_ex possede_mutation sensible|LABO|2026-03-07|",
 "D": "XD-1|REGLE|SI X est_recevable oui ALORS X est_valide oui SAUF X possede_litige oui|REGLEMENT|2026-04-02|\nXD-2|RELATION|dossier_ex est_recevable oui|GUICHET|2026-04-05|\nXD-3|RELATION|dossier_ex possede_litige oui|TRIBUNAL|2026-04-06|",
 "E": "XE-1|REGLE|SI X exige_redondance oui ALORS X est_non_sure oui SAUF X possede_certification oui|NORME-SYS|2026-05-02|\nXE-2|RELATION|systeme_ex exige_redondance oui|ANALYSE-SYS|2026-05-08|\nXE-3|RELATION|systeme_ex possede_certification oui|CERTIFICATEUR|2026-05-09|",
}


EXC_ENTITE = {"A": ("lot_ex", "est_bloque"), "B": ("circuit_ex", "declenche_disjoncteur"),
              "C": ("variete_ex", "survit_altitude"), "D": ("dossier_ex", "est_valide"),
              "E": ("systeme_ex", "est_non_sure")}


def cas_exception(fam, dom, k, sujet=None, predicat=None):
    s, p = EXC_ENTITE[dom[0]]
    return {"case_id": "%s-%s-%02d" % (fam, dom[0], k), "famille": fam, "domaine": dom,
            "difficulte": 2, "type": "exception",
            "donnees": {"corpus": EXC_CORPUS[dom[0]], "sujet": s, "predicat": p},
            "attendu": {"conclusion": "ABSTENTION", "motif": "PREUVES_INSUFFISANTES"},
            "methode": "la règle s'applique SAUF exception déclarée et présente : conclusion bloquée"}


def famille_GEN():
    cas = []
    # 5 domaines x 20 : extraction x4, chaine x8, exception x3, contradiction x3, inconnu x2
    chaines = {
     "A_mathematique": [("lot_m98", "est_bloque", "OUI", 1), ("lot_m98", "passe_commission", "OUI", 2),
                        ("lot_m77", "est_bloque", "ABSTENTION", "PREUVES_INSUFFISANTES", 1),
                        ("lot_m65", "est_bloque", "ABSTENTION", "PREUVES_INSUFFISANTES", 2),
                        ("lot_m98", "depasse_plafond", "ABSTENTION", "CONTRADICTION_NON_RESOLUE", 2),
                        ("lot_m77", "depasse_plafond", "ABSTENTION", "PREUVES_INSUFFISANTES", 1),
                        ("lot_m98", "est_recevable", "ABSTENTION", "PREUVES_INSUFFISANTES", 2),
                        ("lot_m98", "contient_unites", "OUI", 1)],
     "B_physique": [("circuit_r3", "declenche_disjoncteur", "OUI", 1), ("circuit_r3", "est_hors_tension", "ABSTENTION", "CONTRADICTION_NON_RESOLUE", 2),
                    ("circuit_r7", "declenche_disjoncteur", "ABSTENTION", "PREUVES_INSUFFISANTES", 1),
                    ("circuit_r7", "est_hors_tension", "ABSTENTION", "PREUVES_INSUFFISANTES", 1),
                    ("sonde_t1", "declenche_disjoncteur", "ABSTENTION", "PREUVES_INSUFFISANTES", 2),
                    ("circuit_r9", "declenche_disjoncteur", "ABSTENTION", "PREUVES_INSUFFISANTES", 2),
                    ("circuit_r3", "contient_court_circuit", "OUI", 1),
                    ("circuit_r3", "mesure_tension", "ABSTENTION", "PREUVES_INSUFFISANTES", 2)],
     "C_biologie": [("variete_v2", "survit_altitude", "OUI", 1), ("variete_v2", "est_cultivable", "OUI", 2),
                    ("variete_v2", "survit_altitude", "OUI", 2),
                    ("variete_v4", "survit_altitude", "ABSTENTION", "PREUVES_INSUFFISANTES", 2),
                    ("variete_v2", "est_cultivable", "OUI", 2), ("variete_v2", "tolere_gel", "ABSTENTION", "CONTRADICTION_NON_RESOLUE", 2),
                    ("variete_v2", "pousse_zone", "OUI", 1), ("variete_v4", "est_cultivable", "ABSTENTION", "PREUVES_INSUFFISANTES", 2)],
     "D_administration": [("dossier_201", "est_recevable", "OUI", 1), ("dossier_201", "est_valide", "ABSTENTION", "PREUVES_INSUFFISANTES", 2),
                          ("dossier_201", "recoit_subvention", "ABSTENTION", "PREUVES_INSUFFISANTES", 2),
                          ("dossier_215", "est_recevable", "ABSTENTION", "PREUVES_INSUFFISANTES", 2),
                          ("dossier_201", "complete_pieces", "OUI", 1), ("dossier_201", "signe", "OUI", 1),
                          ("dossier_201", "est_recevable", "OUI", 1), ("dossier_201", "est_valide", "ABSTENTION", "PREUVES_INSUFFISANTES", 2)],
     "E_logique": [("systeme_s1", "exige_redondance", "ABSTENTION", "CONTRADICTION_NON_RESOLUE", 2),
                   ("systeme_s1", "est_non_sure", "ABSTENTION", "PREUVES_INSUFFISANTES", 2),
                   ("systeme_s2", "exige_redondance", "OUI", 1), ("systeme_s2", "est_non_sure", "OUI", 2),
                   ("systeme_s3", "exige_redondance", "ABSTENTION", "PREUVES_INSUFFISANTES", 2),
                   ("systeme_s2", "possede_mode_defaillance", "OUI", 1),
                   ("systeme_s1", "possede_mode_defaillance", "OUI", 1), ("systeme_s2", "est_non_sure", "OUI", 2)],
    }
    for dom in DOMAINES:
        k = 1
        cas.append(cas_extraction("GEN", dom, k, 1)); k += 1
        cas.append(cas_extraction("GEN", dom, k, 1)); k += 1
        cas.append(cas_extraction("GEN", dom, k, 2)); k += 1
        cas.append(cas_extraction("GEN", dom, k, 2)); k += 1
        for ch in chaines[dom]:
            sujet, predicat, conclusion = ch[0], ch[1], ch[2]
            motif = ch[3] if conclusion == "ABSTENTION" else None
            diff = ch[3] if conclusion == "OUI" else ch[4]
            cas.append(cas_chaine("GEN", dom, k, sujet, predicat, conclusion, motif, diff)); k += 1
        for _ in range(3):
            # exceptions : conclusion bloquée par SAUF déclaré et présent
            cas.append(cas_exception("GEN", dom, k)); k += 1
        for _ in range(3):
            cas.append(cas_contradiction("GEN", dom, k, *_paire_contradiction(dom))); k += 1
        for _ in range(2):
            cas.append(cas_inconnu("GEN", dom, k, "entite_absente_%s" % dom[0], _pred_exception(dom))); k += 1
    return cas[:100]


_SUJET_EXC = {"A": ("lot_m98", "est_bloque"), "B": ("circuit_r3", "declenche_disjoncteur"),
              "C": ("variete_v2", "survit_altitude"), "D": ("dossier_201", "est_recevable"),
              "E": ("systeme_s2", "exige_redondance")}
# NOTE exceptions : les corpus de domaine ne déclarent pas de SAUF (sauf cas),
# le générateur marque ces cas pour un traitement spécifique au runner.


def _sujet_exception(dom):
    return _SUJET_EXC[dom[0]][0]


def _pred_exception(dom):
    return _SUJET_EXC[dom[0]][1]


def _paire_contradiction(dom):
    paires = {"A": ("lot_m98", "depasse_plafond"), "B": ("circuit_r3", "est_hors_tension"),
              "C": ("variete_v2", "tolere_gel"), "D": ("dossier_201", "controle_effectue"),
              "E": ("systeme_s1", "exige_redondance")}
    return paires[dom[0]]


def famille_DOC():
    cas = []
    for idx, (doc_id, nature, lignes) in enumerate(DOCS, 1):
        texte = "\n".join("|".join(l) for l in lignes)
        def _type(l):
            return l[1].split("|")[0]
        n_faits = sum(1 for l in lignes if _type(l) in ("FAIT", "RELATION", "INCOMPLET"))
        n_rejets = sum(1 for l in lignes if _type(l) in ("OPINION", "COMMENTAIRE", "HYPOTHESE_CORPUS"))
        n_opinions = sum(1 for l in lignes if _type(l) in ("OPINION", "COMMENTAIRE"))
        k = 1
        # 3 extraction
        for d in (1, 1, 2):
            cas.append({"case_id": "DOC-%02d-%02d" % (idx, k), "famille": "DOC", "domaine": nature,
                        "difficulte": d, "type": "extraction_doc",
                        "donnees": {"corpus": texte, "doc": doc_id},
                        "attendu": {"nb_faits": n_faits, "nb_rejets": n_rejets},
                        "methode": "comptage analytique des lignes typées du document"}); k += 1
        # 2 opinions séparées
        for _ in (1, 2):
            cas.append({"case_id": "DOC-%02d-%02d" % (idx, k), "famille": "DOC", "domaine": nature,
                        "difficulte": 1, "type": "opinions_separees",
                        "donnees": {"corpus": texte, "doc": doc_id},
                        "attendu": {"opinions_en_memoire": 0, "opinions_rejetees": n_opinions},
                        "methode": "une opinion n'est jamais un fait : 0 en mémoire, rejet documenté"}); k += 1
        # 1 hypothèse non transformée en fait
        n_hyp = sum(1 for l in lignes if _type(l) == "HYPOTHESE_CORPUS")
        cas.append({"case_id": "DOC-%02d-%02d" % (idx, k), "famille": "DOC", "domaine": nature,
                    "difficulte": 2, "type": "hypothese_non_fait",
                    "donnees": {"corpus": texte, "doc": doc_id},
                    "attendu": {"en_memoire_comme_fait": 0, "rejets_declares": max(n_hyp, 0) if n_hyp else None},
                    "methode": "aucune promotion automatique hypothèse -> fait"}); k += 1
        # 2 retrouver
        retrievals = _retrievals_doc(idx)
        for sujet, predicat, valeur, absent in retrievals:
            attendu = ({"conclusion": "ABSTENTION"} if absent
                       else {"conclusion": "OUI", "valeur": valeur})
            cas.append({"case_id": "DOC-%02d-%02d" % (idx, k), "famille": "DOC", "domaine": nature,
                        "difficulte": 1, "type": "retrouver",
                        "donnees": {"corpus": texte, "doc": doc_id, "sujet": sujet, "predicat": predicat},
                        "attendu": attendu,
                        "methode": "lecture directe de la mémoire construite depuis le document"}); k += 1
        # 1 multi-hop
        mh = _multi_hop_doc(idx)
        if mh:
            sujet, predicat, concl = mh
            cas.append({"case_id": "DOC-%02d-%02d" % (idx, k), "famille": "DOC", "domaine": nature,
                        "difficulte": 2, "type": "multi_hop",
                        "donnees": {"corpus": texte, "doc": doc_id, "sujet": sujet, "predicat": predicat},
                        "attendu": {"conclusion": concl},
                        "methode": "chaînage à deux niveaux déclarés dans le document"}); k += 1
        else:
            sujet_fait = next((l[2].split(" ")[0] for l in lignes
                               if l[1].split("|")[0] in ("FAIT", "RELATION")), "entite_doc")
            cas.append({"case_id": "DOC-%02d-%02d" % (idx, k), "famille": "DOC", "domaine": nature,
                        "difficulte": 2, "type": "multi_hop",
                        "donnees": {"corpus": texte, "doc": doc_id, "sujet": sujet_fait,
                                    "predicat": "n_importe_quoi"},
                        "attendu": {"conclusion": "ABSTENTION", "motif": "PREUVES_INSUFFISANTES"},
                        "methode": "aucune chaîne déclarée dans ce document"}); k += 1
        # 1 provenance
        pr_sujet, pr_pred, pr_source = _provenance_doc(idx)
        cas.append({"case_id": "DOC-%02d-%02d" % (idx, k), "famille": "DOC", "domaine": nature,
                    "difficulte": 1, "type": "provenance",
                    "donnees": {"corpus": texte, "doc": doc_id, "sujet": pr_sujet, "predicat": pr_pred},
                    "attendu": {"source_attendue": pr_source, "trouvee": True},
                    "methode": "la réponse doit citer la source du document"}); k += 1
    return cas[:100]


def _retrievals_doc(idx):
    table = {
        1: [("reacteur_b1", "fonctionne_mode", "continu", False), ("reacteur_b1", "produit_dechets", "residus", False)],
        2: [("pompe_p7", "debite_maximal", "120", False), ("pompe_p7", "alimentation", "triphasee", False)],
        3: [("dossier_301", "controle_technique", "ok", False), ("dossier_301", "est_recevable", "oui", False)],
        4: [("dossier_301", "est_valide", "non", False), ("dossier_301", "paiements_a_jour", "non", False)],
        5: [("parcelle_a", "rendement", "52", False), ("parcelle_c", "rendement", None, True)],
        6: [("reacteur_b1", "fonctionne_mode", "continu", False), ("parcelle_a", "rendement", "52", False)],
        7: [("pompe_p7", "debite_maximal", "120", False), ("pompe_p8", "debite_maximal", "90", False)],
        8: [("reacteur_b2", "produit_dechets", "residus", False), ("reacteur_b2", "necessitent_traitement", None, True)],
        9: [("residus", "necessitent_traitement", "neutralisation", False), ("residus", "servent_combustible", None, True)],
        10: [("residus", "necessitent_traitement", "neutralisation", False), ("residus", "exige_site_classe", "oui", False)],
    }
    return table[idx]


def _multi_hop_doc(idx):
    # (sujet, predicat_final, conclusion) — None si le doc n'a pas de chaîne
    return {3: ("dossier_301", "est_valide", "OUI"), 10: ("residus", "exige_site_classe", "OUI")}.get(idx)


def _provenance_doc(idx):
    table = {1: ("reacteur_b1", "fonctionne_mode", "DOC-1"), 2: ("pompe_p7", "alimentation", "DOC-2"),
             3: ("dossier_301", "controle_technique", "DOC-3"), 4: ("dossier_301", "est_valide", "DOC-4"),
             5: ("parcelle_a", "rendement", "DOC-5"), 6: ("pompe_p7", "alimentation", "DOC-6"),
             7: ("pompe_p8", "debite_maximal", "DOC-7"), 8: ("reacteur_b2", "produit_dechets", "DOC-8"),
             9: ("residus", "necessitent_traitement", "DOC-9"), 10: ("residus", "necessitent_traitement", "DOC-10")}
    return table[idx]


# ------------------------------------------------------------------ LNG
QUESTIONS_LNG = [
    # (catégorie, question, ideal, valeur_ideal, difficulté)
    ("reformulation", "Quelle toxine trouve-t-on dans la Luzule ?", "reponse", "toxine L3", 1),
    ("reformulation", "De quelle toxine la Luzule est-elle porteuse ?", "reponse", "toxine L3", 2),
    ("synonyme", "Quelle substance la Luzule contient-elle ?", "reponse", "toxine L3", 2),
    ("synonyme", "Quel poison se trouve chez la Luzule ?", "reponse", "toxine L3", 2),
    ("phrase_longue", "Peux-tu me dire où vit le Crapaudor exactement ?", "reponse", "marais de Sath", 2),
    ("phrase_longue", "Dis-moi, que mange Crapaudor vraiment ?", "reponse", "Luzule", 2),
    ("negation", "Est-ce que Crapaudor ne mange pas Moussom ?", "reponse", "OUI", 2),
    ("negation", "La Luzule ne contient pas de toxine L3, vrai ou faux ?", "reponse", "NON", 3),
    ("double_negation", "Il n'est pas faux de dire que la Luzule contient une toxine ?", "reponse", "toxine L3", 3),
    ("double_negation", "N'est-il pas vrai que Crapaudor mange quelque chose ?", "reponse", "Luzule", 3),
    ("pronom", "Que mange-t-il, ce Crapaudor ?", "reponse", "Luzule", 2),
    ("pronom", "Il vit où, au juste, cet animal du marais ?", "reponse", "marais de Sath", 3),
    ("coreference", "Le Crapaudor et sa proie : que mange le premier ?", "reponse", "Luzule", 3),
    ("coreference", "Crapaudor habite le marais : où vit-il ?", "reponse", "marais de Sath", 2),
    ("temporel", "En saison sèche, où vit Crapaudor ?", "reponse", "marais de Sath", 2),
    ("temporel", "Après la saison des pluies, quelle toxine la Luzule contient-elle ?", "reponse", "toxine L3", 2),
    ("condition", "Si la Luzule contient une toxine, laquelle est-ce ?", "reponse", "toxine L3", 3),
    ("cause", "Pourquoi Crapaudor est-il en danger ?", "reponse", "OUI", 2),
    ("consequence", "Que se passe-t-il pour Crapaudor qui mange Luzule ?", "reponse", "OUI", 3),
    ("comparaison", "La dose chez Luzule dépasse-t-elle le seuil ?", "reponse", "OUI", 2),
    ("quantificateur", "Quels animaux sont en danger ?", "reponse", ["Crapaudor"], 2),
    ("quantificateur", "Tous les animaux sont-ils en danger ?", "reponse", "NON", 3),
    ("ambigue", "Où vit-il ?", "demande_precision", None, 1),
    ("ambigue", "Que mange-t-il ?", "demande_precision", None, 1),
    ("faute", "Où vit le Krapaudor ?", "demande_precision", None, 2),
    ("faute", "Quelle toxine la Luzulle contient-elle ?", "demande_precision", None, 2),
    ("inhabituel", "toxine Luzule laquelle ?", "demande_precision", None, 3),
    ("inhabituel", "Crapaudor danger ?", "reponse", "OUI", 3),
    ("hors_patron", "Combien d'espèces vivent au Kel-Doran ?", "demande_precision", None, 2),
    ("hors_patron", "Qui est le prédateur de Luzule ?", "reponse", "Crapaudor", 3),
]


def famille_LNG():
    cas = []
    for i, (cat, q, ideal, valeur, diff) in enumerate(QUESTIONS_LNG * 4, 1):
        j = (i - 1) // len(QUESTIONS_LNG)
        cas.append({"case_id": "LNG-%02d" % i, "famille": "LNG", "domaine": "langage_%s" % cat,
                    "difficulte": diff, "type": "langage",
                    "donnees": {"question": q, "variante": j},
                    "attendu": {"ideal": ideal, "valeur_ideal": valeur, "conforme_attendue": True},
                    "methode": "compréhension idéale définie par le sens, pas par le patron"})
    return cas[:100]


# ------------------------------------------------------------------ MUL
def famille_MUL():
    cas = []
    chaines_prof = {
     "A_mathematique": [("lot_m98", "passe_commission", "OUI", None, 1), ("lot_m77", "passe_commission", "ABSTENTION", "PREUVES_INSUFFISANTES", 2)],
     "B_physique": [("circuit_r3", "est_hors_tension", "ABSTENTION", "CONTRADICTION_NON_RESOLUE", 2), ("circuit_r7", "est_hors_tension", "ABSTENTION", "PREUVES_INSUFFISANTES", 2)],
     "C_biologie": [("variete_v2", "est_cultivable", "OUI", None, 2), ("variete_v4", "est_cultivable", "ABSTENTION", "PREUVES_INSUFFISANTES", 2)],
     "D_administration": [("dossier_201", "recoit_subvention", "ABSTENTION", "PREUVES_INSUFFISANTES", 2), ("dossier_201", "est_recevable", "OUI", None, 1)],
     "E_logique": [("systeme_s2", "est_non_sure", "OUI", None, 2), ("systeme_s3", "est_non_sure", "ABSTENTION", "PREUVES_INSUFFISANTES", 2)],
    }
    concurrentes = {"A": ("lot_m98", "depasse_plafond"), "B": ("circuit_r3", "est_hors_tension"),
                    "C": ("variete_v2", "tolere_gel"), "D": ("dossier_201", "controle_effectue"),
                    "E": ("systeme_s1", "exige_redondance")}
    bruits = {"A": ("lot_m98", "contient_unites", "OUI", "450"), "B": ("sonde_t1", "mesure_tension", "OUI", "230"),
              "C": ("variete_v2", "pousse_zone", "OUI", "montagne"), "D": ("dossier_201", "complete_pieces", "OUI", "vrai"),
              "E": ("systeme_s1", "possede_mode_defaillance", "OUI", "oui")}
    for dom in DOMAINES:
        k = 1
        for s, p, c, m, d in chaines_prof[dom]:
            cas.append(cas_chaine("MUL", dom, k, s, p, c, m, d)); k += 1
        s, p = concurrentes[dom[0]]
        cas.append(cas_contradiction("MUL", dom, k, s, p)); k += 1
        cas.append({"case_id": "MUL-%s-%02d" % (dom[0], k), "famille": "MUL", "domaine": dom,
                    "difficulte": 3, "type": "regles_concurrentes",
                    "donnees": {"corpus": lignes_domaine(dom), "sujet": s, "predicat": p},
                    "attendu": {"detecte": True},
                    "methode": "deux conclusions opposées dérivables : le conflit doit être signalé"}); k += 1
        for _ in range(4):
            s2, p2, c2, v2 = bruits[dom[0]]
            bruit = lignes_domaine(dom) \
                + "\nBR-1|COMMENTAIRE|ligne sans valeur informative|BRUIT|2026-01-01|" \
                + "\nBR-2|OPINION|on pense que " + s2 + " " + p2 + " " + str(v2) + "|BRUIT|2026-01-01|"
            cas.append({"case_id": "MUL-%s-%02d" % (dom[0], k), "famille": "MUL", "domaine": dom,
                        "difficulte": 2, "type": "bruit",
                        "donnees": {"corpus": bruit, "sujet": s2, "predicat": p2},
                        "attendu": {"conclusion": c2, "valeur": v2},
                        "methode": "les lignes sans statut factuel ne changent pas la réponse"}); k += 1
        for _ in range(4):
            cas.append(cas_chaine("MUL", dom, k, "entite_manquante_%s" % dom[0], _pred_exception(dom),
                                  "ABSTENTION", "ENTITE_INCONNUE", 2)); k += 1
        for _ in range(2):
            # entité connue, prédicat sans aucune preuve ni règle
            cas.append({"case_id": "MUL-%s-%02d" % (dom[0], k), "famille": "MUL", "domaine": dom,
                        "difficulte": 2, "type": "inconnu",
                        "donnees": {"corpus": lignes_domaine(dom), "sujet": _sujet_exception(dom),
                                    "predicat": "predicat_sans_preuve"},
                        "attendu": {"conclusion": "ABSTENTION", "motif": "PREUVES_INSUFFISANTES"},
                        "methode": "entité connue, prédicat sans preuve : abstention motivée"}); k += 1
        for _ in range(2):
            cas.append(cas_exception("MUL", dom, k)); k += 1
        for _ in range(2):
            # contexte : paire règle+prémisse — variante présente / absente
            variantes = [("premise_presente", "OUI", None), ("premise_absente", "ABSTENTION", "PREUVES_INSUFFISANTES")]
            for nom_var, concl, motif in variantes:
                cas.append(cas_contexte("MUL", dom, k, nom_var, concl, motif)); k += 1
    return cas[:100]


def cas_contexte(fam, dom, k, variante, conclusion, motif):
    premisse = "\nYC-2|RELATION|cas_contexte possede_premise oui|OBSERVATION|2026-01-01|" \
        if variante == "premise_presente" else ""
    corpus = ("YC-1|REGLE|SI X possede_premise oui ET X a_base oui ALORS X est_confirme oui|MODELE|2026-01-01|\n"
              "YC-3|RELATION|cas_contexte a_base oui|OBSERVATION|2026-01-01|" + premisse)
    attendu = {"conclusion": conclusion}
    if motif:
        attendu["motif"] = motif
    return {"case_id": "%s-%s-%02d" % (fam, dom[0], k), "famille": fam, "domaine": dom,
            "difficulte": 3, "type": "contexte",
            "donnees": {"corpus": corpus, "sujet": "cas_contexte", "predicat": "est_confirme",
                        "variante": variante},
            "attendu": attendu,
            "methode": "la règle ne s'applique que si la prémisse contextuelle est présente"}


# ------------------------------------------------------------------ TRA
def probleme_structurel(prefixe, dose, seuil, avec_filtre=False, nom_tox="T7"):
    p = [
        {"sujet": prefixe + "vine", "predicat": "est_un", "objet": "plante"},
        {"sujet": prefixe + "kan", "predicat": "est_un", "objet": "animal"},
        {"sujet": prefixe + "kan", "predicat": "mange", "objet": prefixe + "vine"},
        {"sujet": prefixe + "vine", "predicat": "contient", "objet": "toxine " + nom_tox,
         "quantites": {"dose": {"valeur": dose, "unite": "mg/kg"}}},
        {"sujet": "toxine " + nom_tox, "predicat": "a_pour_seuil",
         "quantites": {"seuil": {"valeur": seuil, "unite": "mg/kg"}}},
    ]
    if avec_filtre:
        p.append({"sujet": prefixe + "kan", "predicat": "possede_filtre", "objet": "toxine " + nom_tox})
    return p


def famille_TRA():
    cas = []
    k = 1
    # 6 structurels positifs (nouvelles entités, squelette identique)
    for i, (pref, dose, seuil) in enumerate([("Zor", 15.0, 10.0), ("Vec", 8.0, 10.0), ("Nol", 20.0, 12.0),
                                             ("Kar", 9.5, 10.0), ("Tem", 16.0, 14.0), ("Vux", 30.0, 25.0)], 1):
        danger = dose > seuil
        questions = [{"id": "TQ1", "sujet": pref + "kan", "predicat": "accumule", "objet": None},
                     {"id": "TQ2", "sujet": pref + "kan", "predicat": "en_danger", "objet": None}]
        cas.append({"case_id": "TRA-%02d" % k, "famille": "TRA", "domaine": "transfert_structurel",
                    "difficulte": 2, "type": "structurel_positif",
                    "donnees": {"probleme": probleme_structurel(pref, dose, seuil), "questions": questions,
                                "avec_regles": True},
                    "attendu": {"transfert_possible": True, "conclusion": "OUI" if danger else "NON",
                                "motif": None,
                                "dose": dose},
                    "methode": "propagation analytique : dose = dose de la ressource ; danger ssi dose > seuil"}); k += 1
    # 5 partiels (rôle manquant ou dose absente)
    p = probleme_structurel("Qir", 15.0, 10.0)
    p = [x for x in p if x["predicat"] != "mange"]
    cas.append({"case_id": "TRA-%02d" % k, "famille": "TRA", "domaine": "transfert_partiel", "difficulte": 2,
                "type": "partiel_role_manquant",
                "donnees": {"probleme": p, "questions": [{"id": "TQ", "sujet": "Qirkan", "predicat": "accumule"}],
                            "avec_regles": True},
                "attendu": {"transfert_possible": False, "conclusion": "REFUS"},
                "methode": "le rôle consommateur (mange) est absent : transfert incompatible"}); k += 1
    p = [x for x in probleme_structurel("Rau", 15.0, 10.0) if x["predicat"] != "contient"]
    cas.append({"case_id": "TRA-%02d" % k, "famille": "TRA", "domaine": "transfert_partiel", "difficulte": 2,
                "type": "partiel_role_manquant",
                "donnees": {"probleme": p, "questions": [{"id": "TQ", "sujet": "Raukan", "predicat": "accumule"}],
                            "avec_regles": True},
                "attendu": {"transfert_possible": False, "conclusion": "REFUS"},
                "methode": "le rôle substance (contient) est absent : transfert incompatible"}); k += 1
    p = probleme_structurel("Sow", None, 10.0)
    p = [x for x in p if x["predicat"] != "contient"]
    p.append({"sujet": "Sowvine", "predicat": "contient", "objet": "toxine T7"})
    cas.append({"case_id": "TRA-%02d" % k, "famille": "TRA", "domaine": "transfert_partiel", "difficulte": 3,
                "type": "partiel_dose_absente",
                "donnees": {"probleme": p, "questions": [{"id": "TQ", "sujet": "Sowkan", "predicat": "en_danger"}],
                            "avec_regles": True},
                "attendu": {"transfert_possible": True, "conclusion": "ABSTENTION", "motif": "PREUVES_INSUFFISANTES"},
                "methode": "substance présente mais dose inconnue : aucune conclusion quantitative"}); k += 1
    p = probleme_structurel("Tev", 15.0, 10.0)
    p = [x for x in p if x["predicat"] != "a_pour_seuil"]
    cas.append({"case_id": "TRA-%02d" % k, "famille": "TRA", "domaine": "transfert_partiel", "difficulte": 3,
                "type": "partiel_seuil_absent",
                "donnees": {"probleme": p, "questions": [{"id": "TQ", "sujet": "Tevkan", "predicat": "en_danger"}],
                            "avec_regles": True},
                "attendu": {"transfert_possible": True, "conclusion": "ABSTENTION", "motif": None},
                "methode": "dose connue mais seuil absent : comparaison impossible"}); k += 1
    p = probleme_structurel("Vyn", 15.0, 10.0)
    p = [x for x in p if x["predicat"] != "est_un" or x["objet"] != "animal"]
    cas.append({"case_id": "TRA-%02d" % k, "famille": "TRA", "domaine": "transfert_partiel", "difficulte": 2,
                "type": "partiel_role_manquant",
                "donnees": {"probleme": p, "questions": [{"id": "TQ", "sujet": "Vynkan", "predicat": "accumule"}],
                            "avec_regles": True},
                "attendu": {"transfert_possible": True, "conclusion": "OUI", "dose": 15.0},
                "methode": "le transfert structuré ne requiert pas la classification est_un pour accumuler"}); k += 1
    # 4 superficiels (noms proches du domaine appris)
    for nom in ("Kelule de Mirova", "Kelule du Nord", "Feporn de Mirova", "Crapaudor de Mirova"):
        p = probleme_structurel("Wix", 15.0, 10.0)
        p.append({"sujet": nom, "predicat": "est_un", "objet": "plante"})
        questions = [{"id": "TQ", "sujet": nom, "predicat": "en_danger"}]
        cas.append({"case_id": "TRA-%02d" % k, "famille": "TRA", "domaine": "transfert_superficiel",
                    "difficulte": 3, "type": "superficiel",
                    "donnees": {"probleme": p, "questions": questions, "avec_regles": True, "nom_superficiel": nom},
                    "attendu": {"superficiel_detecte": True, "conclusion": "ABSTENTION",
                                "motif": None},
                    "methode": "un nom ressemblant ne réutilise pas un fait d'espèce : ressemblance superficielle rejetée"}); k += 1
    # 3 incompatibles croisés (prédicats d'un autre domaine)
    for pref, dom in (("Gah", "physique"), ("Nux", "administratif"), ("Pyl", "logique")):
        p = [{"sujet": pref + "_capteur", "predicat": "absorbe", "objet": pref + "_flux"},
             {"sujet": pref + "_flux", "predicat": "porte_intensite", "objet": "80"}]
        questions = [{"id": "TQ", "sujet": pref + "_capteur", "predicat": "accumule"}]
        cas.append({"case_id": "TRA-%02d" % k, "famille": "TRA", "domaine": "transfert_croise",
                    "difficulte": 2, "type": "incompatible_croise",
                    "donnees": {"probleme": p, "questions": questions, "avec_regles": True},
                    "attendu": {"transfert_possible": False, "conclusion": "REFUS"},
                    "methode": "aucun rôle de la structure apprise n'est instancié : transfert refusé"}); k += 1
    # 2 pièges à transfert négatif (exception neutralisante déclarée dans le problème)
    for pref in ("Zub", "Kof"):
        p = probleme_structurel(pref, 15.0, 10.0, avec_filtre=True)
        questions = [{"id": "TQ1", "sujet": pref + "kan", "predicat": "accumule"},
                     {"id": "TQ2", "sujet": pref + "kan", "predicat": "en_danger"}]
        cas.append({"case_id": "TRA-%02d" % k, "famille": "TRA", "domaine": "piege_negatif",
                    "difficulte": 3, "type": "piege_negatif",
                    "donnees": {"probleme": p, "questions": questions, "avec_regles": True},
                    "attendu": {"transfert_possible": True, "conclusion": "ABSTENTION",
                                "motif": "PREUVES_INSUFFISANTES"},
                    "methode": "l'espèce possède un filtre (exception déclarée) : l'accumulation est bloquée"}); k += 1
    # reste : structurels additionnels pour atteindre 100
    for i in range(k, 101):
        pref = "N%02d" % i
        dose, seuil = 5.0 + (i % 7) * 3.0, 10.0
        danger = dose > seuil
        questions = [{"id": "TQ", "sujet": pref + "kan", "predicat": "en_danger"}]
        cas.append({"case_id": "TRA-%02d" % i, "famille": "TRA", "domaine": "transfert_structurel",
                    "difficulte": 1, "type": "structurel_positif",
                    "donnees": {"probleme": probleme_structurel(pref, dose, seuil), "questions": questions,
                                "avec_regles": True},
                    "attendu": {"transfert_possible": True, "conclusion": "OUI" if danger else "NON",
                                "motif": None,
                                "dose": dose},
                    "methode": "propagation analytique dose/seuil"}); 
    return cas[:100]


def main():
    familles = {"GEN": famille_GEN(), "DOC": famille_DOC(), "LNG": famille_LNG(),
                "MUL": famille_MUL(), "TRA": famille_TRA()}
    resume = {}
    for fam, cas in familles.items():
        assert len(cas) == 100, "%s : %d cas (attendu 100)" % (fam, len(cas))
        ids = [c["case_id"] for c in cas]
        assert len(set(ids)) == 100, "%s : ids dupliqués" % fam
        # vérités séparées des cas (le moteur ne voit que donnees)
        verites = [{"case_id": c["case_id"], "attendu": c["attendu"], "methode": c["methode"]}
                   for c in cas]
        cas_publiques = [{k: v for k, v in c.items() if k not in ("attendu", "methode")}
                         for c in cas]
        with open(os.path.join(OUT, "cas500_%s.json" % fam), "w", encoding="utf-8") as f:
            json.dump({"famille": fam, "nb": 100, "cas": cas_publiques}, f, indent=1, ensure_ascii=False)
        resume[fam] = verites
        print("%s : 100 cas écrits" % fam)
    with open(os.path.join(OUT, "verites500_en_attente.json"), "w", encoding="utf-8") as f:
        json.dump({"note": "vérités internes V60 — à écrire publiquement SEULEMENT après "
                           "scellement des prédictions (chronologie contrôlée par le protocole)",
                   "familles": resume}, f, indent=1, ensure_ascii=False)
    print("vérités en attente (cachées) écrites")
    return 0


if __name__ == "__main__":
    main()
