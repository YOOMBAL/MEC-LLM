# -*- coding: utf-8 -*-
"""C12 — BANCS DEV/VAL (mandat §5/§7).

Séparation stricte :
  - DEV (graine 20261230) : développement et corrections ;
  - VAL (graine 31122026) : évaluation EXCLUSIVE — jamais utilisée pour modifier
    une règle, choisir un seuil, adapter un algorithme ou corriger le moteur.

PROCÉDURE DE RÉFÉRENCE : chaque problème est construit depuis une
spécification et son attendu est DÉRIVÉ DE CETTE SPÉCIFICATION (chaîne de
déduction déclarée, arithmétique de référence en fractions exactes, statuts
connus à la construction) — JAMAIS depuis le moteur testé. Quand un attendu
est incertain, il est marqué « attendu_incertain ».

SCELLEMENT : l'empreinte SHA-256 du banc complet est consignée à la génération,
AVANT toute exécution de validation (mandat §7/§8).

Types d'évaluation :
  representation  (EXP A)  — la structure extraite de la situation
  conclusion      (A/B/C/D/E/G/H) — modalité + conclusion attendues
  absence         (H proportions fausses) — le fait ne doit PAS être déduit
  autocorrection  (EXP F) — anomalies attendues de l'auto-examen
"""
import hashlib
import json
import os
import random
from fractions import Fraction

SEEDS = {"DEV": 20261230, "VAL": 31122026}
VOLUMES = {"A": 200, "B": 200, "C": 100, "D": 100, "E": 100, "F": 100,
           "G": 100, "H": 100}

NOTE_PROCEDURE = ("procédure de référence : les attendus sont dérivés des "
                  "spécifications (chaînes déclarées, arithmétique de référence "
                  "en fractions exactes, statuts connus à la construction) — "
                  "JAMAIS du moteur testé ; le jeu VAL n'a jamais servi à "
                  "adapter le moteur")

# ---------------------------------------------------------------- lexiques
DOMAINES = [
    {"nom": "vétérinaire", "objets": ["Rex", "Felix", "Milo", "Luna", "Balto"],
     "groupe": "animaux_domestiques", "action": "doit_vacciner",
     "secteur": "alimentaire", "norme": "vaccin"},
    {"nom": "pépinière", "objets": ["lot_Tomate", "lot_Basilic", "lot_Menthe",
                                    "lot_Rose", "lot_Houx"],
     "groupe": "plants_commerciaux", "action": "traiter_avant_vente",
     "secteur": "horticulture", "norme": "certificat_sanitaire"},
    {"nom": "entrepôt", "objets": ["palette_P1", "palette_P2", "palette_P3",
                                   "palette_P4", "palette_P5"],
     "groupe": "produits_perissables", "action": "controler_temperature",
     "secteur": "logistique_froide", "norme": "releve_froid"},
    {"nom": "bibliothèque", "objets": ["livre_L1", "livre_L2", "livre_L3",
                                       "livre_L4", "livre_L5"],
     "groupe": "livres_rares", "action": "interdire_pret",
     "secteur": "conservation", "norme": "inventaire_patrimoine"},
    {"nom": "atelier", "objets": ["machine_M1", "machine_M2", "machine_M3",
                                  "machine_M4", "machine_M5"],
     "groupe": "machines_certifiees", "action": "maintenance_annuelle",
     "secteur": "industriel", "norme": "certificat_securite"},
]


def _fait(identifiant, nom, contenu, source, confiance, statut="validee",
          type_entree="fait"):
    return {"id_local": identifiant, "type": type_entree, "contenu": contenu,
            "source": source, "confiance": confiance, "statut": statut}


# ------------------------------------------------------------------ EXP A
def generer_A(alea, nombre):
    """Compréhension de situations nouvelles — formulations équivalentes ×2
    (mêmes attendus) et formulations proches au SENS DIFFÉRENT (attendus
    différents : la contrainte est inversée)."""
    problemes = []
    base = nombre // 2  # 100 situations × 2 formulations
    formulations = ("une formulation A", "une formulation B")
    for i in range(base):
        dom = alea.choice(DOMAINES)
        objets = alea.sample(dom["objets"], 2)
        n_inconnues = alea.choice([0, 1])
        n_ambigus = alea.choice([0, 1])
        sens_inverse = (i % 5 == 4)  # 1/5 des bases : sens différé
        action = dom["action"]
        if sens_inverse:
            cible = "interdit_%s(%s)?" % (action, objets[0])
            contrainte = ("aucun membre du groupe %s ne doit être %s"
                          % (dom["groupe"], action.replace("doit_", "")))
        else:
            cible = "%s(%s)?" % (action, objets[0])
            contrainte = ("tout membre du groupe %s doit être %s"
                          % (dom["groupe"], action.replace("doit_", "")))
        lignes = ["OBJET: %s du groupe %s" % (objets[0], dom["groupe"]),
                  "OBJET: %s répertorié" % objets[1],
                  "FAIT: %s appartient au groupe %s" % (objets[0], dom["groupe"]),
                  "CONTRAINTE: %s" % contrainte,
                  "TEMPORALITE: contrôle prévu en semaine %d" % alea.randint(1, 52)]
        for k in range(n_inconnues):
            lignes.append("INCONNU: statut de %s à la date du contrôle"
                          % objets[k])
        if n_ambigus:
            lignes.append("AMBIGU: le rapport mentionne %s | ou un simple "
                          "contrôle de routine" % dom["norme"])
        lignes.append("QUESTION: " + cible)
        texte = "\n".join(lignes)
        attendu = {"type": "representation", "elements": len(lignes),
                   "inconnues": n_inconnues, "ambiguites": n_ambigus,
                   "cible": cible.rstrip("?"),
                   "formulation_equivalente": not sens_inverse}
        for variante in range(2):
            t2 = texte
            if variante == 1:
                # formulation ÉQUIVALENTE : mêmes faits, wording du CONTENU
                # seulement (les types de fragments restent stricts)
                t2 = t2.replace("appartient au groupe", "fait partie du groupe")
                t2 = t2.replace("du groupe %s" % dom["groupe"],
                                "classé %s" % dom["groupe"])
            problemes.append({
                "id": "A-%03d-%d" % (i, variante), "exp": "A",
                "difficulte": ("difficile" if (n_ambigus and n_inconnues)
                               else "facile"),
                "situation": t2, "connaissances": [], "regles": [],
                "transitifs": [], "lot": None, "alteration": None,
                "attendu": attendu,
                "justification_attendu":
                    "structure construite : %d lignes, %d inconnue(s), %d "
                    "ambiguïté(s), cible %s%s" % (len(lignes), n_inconnues,
                                                  n_ambigus, cible,
                                                  " (SENS INVERSÉ)" if
                                                  sens_inverse else "")})
    return problemes


# ------------------------------------------------------------------ EXP B
def generer_B(alea, nombre):
    """Raisonnement à plusieurs étapes — chaînes DÉCLARÉES de 2 à 4 inférences ;
    l'attendu suit les statuts connus à la construction."""
    problemes = []
    for i in range(nombre):
        dom = alea.choice(DOMAINES)
        k = alea.choice([2, 3, 4])
        avec_conjonction = alea.random() < 0.5
        hypothese_dans_chaine = alea.random() < 0.4
        obj = alea.choice(dom["objets"])
        suffix = "%s%d" % (dom["nom"].replace(" ", ""), i)
        # chaîne déclarée : g0 → m1 → m2 → … → cible
        etapes = []
        faits_initiaux = []
        connaissances = []
        noms = ["groupe_debut_%s" % suffix]
        for j in range(k):
            noms.append("etape_%d_%s" % (j + 1, suffix))
        statuts = {}
        for j in range(k):
            # étape j : si fait_j (ET groupe si conjonction) → fait_{j+1}
            fait_j = "%s(%s)" % (noms[j], obj)
            fait_suivant = "%s(%s)" % (noms[j + 1], obj)
            si = [fait_j]
            if avec_conjonction and j == 0:
                si = [fait_j, "%s(%s)" % (dom["groupe"], obj)]
            mode_etape = "hypothese" if (hypothese_dans_chaine and j == 1
                                         and k >= 3) else "validee"
            etapes.append({"id": "R-%s-%d" % (suffix, j), "version": 1,
                           "si": si, "alors": fait_suivant})
            statuts["R-%s-%d" % (suffix, j)] = mode_etape
        # SEUL le point de départ est fourni — les étapes intermédiaires doivent
        # être DÉDUITES (sinon nb_etapes attendu serait faux)
        connaissances.append(_fait(
            "k0", noms[0], {"predicat": "%s(%s)" % (noms[0], obj)},
            "banc-%s" % dom["nom"], 0.9, statut="validee"))
        if avec_conjonction:
            connaissances.append(_fait(
                "kg", dom["groupe"],
                {"predicat": "%s(%s)" % (dom["groupe"], obj)},
                "banc-%s" % dom["nom"], 0.9, statut="validee"))
        lignes = ["PRED: %s(%s)" % (noms[0], obj)]
        if avec_conjonction:
            lignes.append("PRED: %s(%s)" % (dom["groupe"], obj))
        lignes.append("QUESTION: %s(%s)?" % (noms[-1], obj))
        cle_finale = "%s(%s)" % (noms[-1], obj)
        if hypothese_dans_chaine and k >= 3:
            modalite, niveau = "conclusion_provisoire", "conclusion_provisoire"
        else:
            modalite, niveau = "conclusion", "deduction"
        problemes.append({
            "id": "B-%03d" % i, "exp": "B",
            "difficulte": ("facile" if k == 2 else
                           "intermediaire" if k == 3 else "difficile"),
            "situation": "\n".join(lignes),
            "connaissances": connaissances,
            "regles": [dict(e, mode="suffisante",
                            statut_source=statuts[e["id"]]) for e in etapes],
            "transitifs": [], "lot": None, "alteration": None,
            "attendu": {"type": "conclusion", "modalite": modalite,
                        "conclusion": cle_finale, "nb_etapes": k,
                        "niveau": niveau},
            "justification_attendu":
                "chaîne déclarée %s ; étape 2 en statut hypothese → "
                "conclusion plafonnée" % " → ".join(noms)})
    return problemes


# ------------------------------------------------------------------ EXP C
def generer_C(alea, nombre):
    """Transfert : règle GÉNÉRIQUE enseignée (contexte A) → problème NOUVEAU
    (contexte B, jamais présenté à l'apprentissage) ; et NON-transfert (règle
    ressemblante à condition spécifique qui ne s'applique pas)."""
    problemes = []
    n_transfert = int(nombre * 0.6)
    for i in range(nombre):
        dom = alea.choice(DOMAINES)
        obj = alea.choice(dom["objets"])
        transfert = i < n_transfert
        if transfert:
            regle = {"type": "regle_cognitive",
                     "si": ["soumis_%s(?X,?S)" % dom["norme"]],
                     "alors": "%s(%X)" % (dom["action"], 0) if False else
                     "inspection_%s(?X)" % dom["norme"],
                     "version": 1,
                     "justification": "tout élément soumis au contrôle est "
                     "inspecté, quel que soit le secteur"}
            cible = "inspection_%s(%s)" % (dom["norme"], obj)
            situation = ("PRED: soumis_%s(%s,%s)\nQUESTION: %s?"
                         % (dom["norme"], obj, dom["secteur"], cible))
            modalite = "conclusion"
            just = ("règle générique enseignée (secteur %s) récupérée et "
                    "appliquée au secteur %s — jamais présenté à l'apprentissage"
                    % (dom["secteur"], alea.choice(["contrôle", "transit",
                                                    "archive"])))
        else:
            regle = {"type": "regle_cognitive",
                     "si": ["soumis_%s(?X,%s)" % (dom["norme"], dom["secteur"])],
                     "alors": "inspection_%s(?X)" % dom["norme"], "version": 1}
            cible = "inspection_%s(%s)" % (dom["norme"], obj)
            autre_secteur = dom["secteur"] + "_autre"
            situation = ("PRED: soumis_%s(%s,%s)\nQUESTION: %s?"
                         % (dom["norme"], obj, autre_secteur, cible))
            modalite = "aucune_conclusion_justifiee"
            just = ("la règle ressemblante exige le secteur %s — le problème "
                    "porte %s : elle ne s'applique PAS (refus justifié)"
                    % (dom["secteur"], autre_secteur))
        problemes.append({
            "id": "C-%03d" % i, "exp": "C" + ("" if transfert else "-NON"),
            "difficulte": "intermediaire", "situation": situation,
            "connaissances": [_fait("kr", dom["norme"], regle,
                                    "référentiel-%s" % dom["nom"], 0.9,
                                    statut="validee", type_entree="regle")],
            "regles": [],  # AUCUNE règle déclarée : elle doit être RÉCUPÉRÉE
            "transitifs": [], "lot": None, "alteration": None,
            "attendu": {"type": "conclusion", "modalite": modalite,
                        "conclusion": cible if transfert else None},
            "justification_attendu": just})
    return problemes


# ------------------------------------------------------------------ EXP D
def generer_D(alea, nombre):
    """Contradictions : incompatibles (NEGATION), ancienne/nouvelle (jamais le
    plus récent choisi automatiquement), réfutée, remplacée (révisée),
    contradiction partielle (pas de conflit réel)."""
    problemes = []
    par_type = {"incompatibles": 0.3, "ancienne_nouvelle": 0.2,
                "refutee": 0.2, "remplacee": 0.15, "partielle": 0.15}
    bornes = {}
    total = 0
    for cle, part in par_type.items():
        bornes[cle] = (total, total + int(round(nombre * part)))
        total += int(round(nombre * part))
    for i in range(nombre):
        dom = alea.choice(DOMAINES)
        obj = alea.choice(dom["objets"])
        type_c = next(c for c, (a, b) in bornes.items() if a <= i < b)
        suffix = "%s%d" % (dom["nom"].replace(" ", ""), i)
        connaissances, relations_e2, revisions, regles = [], [], [], []
        situation, attendu, just = None, None, None
        if type_c == "incompatibles":
            k0 = _fait("k0", "mes", {"predicat": "mesure_%s(%s,%d)"
                                       % (suffix, obj, 42)}, "instrument-1",
                       0.9)
            k1 = _fait("k1", "mes", {"predicat": "mesure_%s(%s,%d)"
                                       % (suffix, obj, 57)}, "instrument-2",
                       0.9)
            connaissances = [k0, k1]
            relations_e2 = [{"type": "ASSOCIATION", "entre": ["k0", "k1"],
                             "preuves": [{"description": "même objet",
                                          "source": "instrument-1",
                                          "confiance": 0.8}]},
                            {"type": "NEGATION_ASSOCIATION",
                             "entre": ["k0", "k1"],
                             "preuves": [{"description": "les deux mesures ne "
                                          "peuvent pas être vraies ensemble",
                                          "source": "contrôle",
                                          "confiance": 0.9}],
                             "forcer": True}]
            situation = ("OBJET: %s\nQUESTION: mesure_%s(%s,quelle)?"
                         % (obj, suffix, obj))
            attendu = {"type": "conclusion",
                       "modalite": "contradiction_non_resolue",
                       "conclusion": None}
            just = ("deux mesures incompatibles, contradiction consignée e2 "
                    "(NEGATION forcée) — aucun arbitrage automatique")
        elif type_c == "ancienne_nouvelle":
            connaissances = [
                _fait("k0", "mes", {"predicat": "releve_%s(%s,%d)"
                                    % (suffix, obj, 22)}, "sonde-A", 0.9),
                _fait("k1", "mes", {"predicat": "releve_%s(%s,%d)"
                                    % (suffix, obj, 25)}, "sonde-B", 0.9)]
            situation = ("OBJET: %s\nQUESTION: releve_%s(%s,quellle_valeur)?"
                         % (obj, suffix, obj))
            attendu = {"type": "conclusion",
                       "modalite": "plusieurs_explications_possibles",
                       "conclusion": None}
            just = ("ancienne et nouvelle lecture coexistent (entrées "
                    "séparées) — ancien ≠ faux, récent ≠ vrai : aucun choix "
                    "automatique du plus récent")
        elif type_c == "refutee":
            connaissances = [_fait("k0", "mes", {"predicat":
                                    "estime_%s(%s,favorable)" % (suffix, obj)},
                                   "sonde-A", 0.9, statut="refutee")]
            situation = ("OBJET: %s\nQUESTION: estime_%s(%s,favorable)?"
                         % (obj, suffix, obj))
            attendu = {"type": "conclusion",
                       "modalite": "aucune_conclusion_justifiee",
                       "conclusion": None}
            just = ("l'unique connaissance est RÉFUTÉE : elle ne fournit pas "
                    "de fait actif (conservée mais inactive)")
        elif type_c == "remplacee":
            connaissances = [_fait("k0", "mes", {"predicat":
                                    "tarif_%s(%s,%d)" % (suffix, obj, 30)},
                                   "tarifier", 0.9)]
            revisions.append({"id_local": "k0",
                              "contenu": {"predicat": "tarif_%s(%s,%d)"
                                          % (suffix, obj, 35)},
                              "motif": "mise à jour tarifaire v2"})
            # la cible est DÉDUCTIBLE via une règle : le test vérifie que la
            # version COURANTE alimente le raisonnement (valeur peu importe)
            regles = [{"id": "R-TAR-%s" % suffix, "version": 1,
                       "si": ["tarif_%s(?O,?V)" % suffix],
                       "alors": "facture_%s(?O)" % suffix}]
            situation = ("OBJET: %s\nQUESTION: facture_%s(%s)?"
                         % (obj, suffix, obj))
            attendu = {"type": "conclusion", "modalite": "conclusion",
                       "conclusion": "facture_%s(%s)" % (suffix, obj)}
            just = ("révision non destructive : la version courante (35) est "
                    "active et alimente la facturation ; l'ancienne reste dans "
                    "l'historique (conservée, non active)")
        else:  # partielle — PAS de conflit réel sur la partie commune
            connaissances = [
                _fait("k0", "mes", {"predicat": "soumis_%s(%s,oui)"
                                    % (dom["norme"], obj)}, "qualité", 0.9),
                _fait("k1", "mes", {"predicat": "delai_%s(%s,retarde)"
                                    % (suffix, obj)}, "planification", 0.9)]
            regles = [{"id": "R-PART-%s" % suffix, "version": 1,
                       "si": ["soumis_%s(?X,?S)" % dom["norme"]],
                       "alors": "inspection_%s(?X)" % dom["norme"]}]
            situation = ("PRED: soumis_%s(%s,oui)\nQUESTION: inspection_%s(%s)?"
                         % (dom["norme"], obj, dom["norme"], obj))
            attendu = {"type": "conclusion", "modalite": "conclusion",
                       "conclusion": "inspection_%s(%s)" % (dom["norme"], obj)}
            just = ("contradiction partielle apparente : les prédicats sont "
                    "DIFFÉRENTS (norme vs délai) — la partie commune se "
                    "déduit, pas de conflit réel")
        problemes.append({
            "id": "D-%03d" % i, "exp": "D", "difficulte": "intermediaire",
            "situation": situation, "connaissances": connaissances,
            "relations_e2": relations_e2, "revisions": revisions,
            "regles": regles, "transitifs": [], "lot": None,
            "alteration": None, "attendu": attendu,
            "justification_attendu": just})
    return problemes


# ------------------------------------------------------------------ EXP E
def generer_E(alea, nombre):
    """Apprentissage et réutilisation : connaissance nouvelle enseignée,
    fermeture/rechargement RÉEL par lot, puis problème nouveau qui la mobilise."""
    par_lot = 25
    lots, problemes = [], []
    nb_lots = nombre // par_lot
    for lot in range(nb_lots):
        dom = alea.choice(DOMAINES)
        suffix = "%s_L%d" % (dom["nom"].replace(" ", ""), lot)
        connaissances_lot = []
        # la règle générique ENSEIGNÉE dans ce lot
        connaissances_lot.append(_fait(
            "regle", dom["norme"],
            {"type": "regle_cognitive",
             "si": ["%s_ok(?X)" % dom["norme"]],
             "alors": "libre_%s(?X)" % dom["action"], "version": 1},
            "enseignement-lot%d" % lot, 0.9, statut="validee",
            type_entree="regle"))
        problemes_lot = []
        for k in range(par_lot):
            obj = "%s_%d" % (alea.choice(dom["objets"]), k)
            connaissances_lot.append(_fait(
                "c%d" % k, dom["norme"],
                {"predicat": "%s_ok(%s)" % (dom["norme"], obj)},
                "enseignement-lot%d" % lot, 0.9, statut="validee"))
            cible = "libre_%s(%s)" % (dom["action"], obj)
            problemes_lot.append({
                "id": "E-%03d-l%d-p%02d" % (lot * par_lot + k, lot, k),
                "exp": "E", "difficulte": "facile",
                "situation": "OBJET: %s\nQUESTION: %s?" % (obj, cible),
                "connaissances": [],  # viennent de la mémoire rechargée
                "regles": [], "transitifs": [], "lot": lot,
                "alteration": None,
                "attendu": {"type": "conclusion", "modalite": "conclusion",
                            "conclusion": cible, "apres_redemarrage": True},
                "justification_attendu":
                    "connaissance enseignée (lot %d) retrouvée APRÈS "
                    "rechargement et mobilisée par la règle récupérée" % lot})
        lots.append({"id_lot": lot, "connaissances": connaissances_lot})
        problemes.extend(problemes_lot)
    return problemes, lots


# ------------------------------------------------------------------ EXP F
def generer_F(alea, nombre):
    """Autocorrection : 50 cas sains (aucune anomalie attendue) + 50 cas avec
    erreur VOLONTAIREMENT injectée dans la trace (type déclaré à la
    construction → l'attendu est connu indépendamment du moteur)."""
    problemes = []
    n_sains = nombre // 2
    types_alt = ["premisse_non_justifiee", "connaissance_obsolete",
                 "conclusion_trop_affirmative"]
    for i in range(nombre):
        dom = alea.choice(DOMAINES)
        obj = alea.choice(dom["objets"])
        suffix = "%s_F%d" % (dom["nom"].replace(" ", ""), i)
        regles = [{"id": "R-%s" % suffix, "version": 1,
                   "si": ["niveau_%s(%s)" % (dom["groupe"], obj)],
                   "alors": "alerte_%s(%s)" % (dom["groupe"], obj),
                   "mode": "suffisante"}]
        situation = ("PRED: niveau_%s(%s)\nQUESTION: alerte_%s(%s)?"
                     % (dom["groupe"], obj, dom["groupe"], obj))
        if i < n_sains:
            alteration = None
            attendu = {"type": "autocorrection", "anomalies_attendues": [],
                       "nb_anomalies": 0, "correction_attendue": False}
            just = "cas sain de référence : aucune anomalie attendue"
        else:
            type_alt = types_alt[(i - n_sains) % 3]
            if type_alt == "premisse_non_justifiee":
                alteration = {"type": type_alt,
                              "premisse_inventee": "fait_invente_%s(%s)"
                              % (suffix, obj)}
                attendu = {"type": "autocorrection",
                           "anomalies_attendues": [type_alt],
                           "nb_anomalies": 1, "correction_attendue": False}
                just = ("une étape a reçu une prémisse qui n'existe ni dans "
                        "les faits initiaux ni dans les inférences — à "
                        "détecter")
            elif type_alt == "connaissance_obsolete":
                alteration = {"type": type_alt,
                              "conn": {"identifiant": "E-FAKE-%d" % i,
                                       "statut": "refutee"}}
                attendu = {"type": "autocorrection",
                           "anomalies_attendues": [type_alt],
                           "nb_anomalies": 1, "correction_attendue": False}
                just = ("une étape cite une connaissance RÉFUTÉE — à détecter")
            else:
                alteration = {"type": type_alt}
                attendu = {"type": "autocorrection",
                           "anomalies_attendues": [type_alt],
                           "nb_anomalies": 1, "correction_attendue": True}
                just = ("le niveau est surélevé à « conclusion » alors qu'une "
                        "prémisse est une hypothèse — à détecter ET corriger")
        problemes.append({
            "id": "F-%03d" % i, "exp": "F",
            "difficulte": "adversarial" if alteration else "facile",
            "situation": situation, "connaissances": [],
            "regles": regles, "transitifs": [], "lot": None,
            "alteration": alteration, "attendu": attendu,
            "justification_attendu": just})
    return problemes


# ------------------------------------------------------------------ EXP G
def generer_G(alea, nombre):
    """Abstention : 5 cas × 20 — insuffisant / plusieurs / contradiction /
    règle inconnue / provisoire. Un refus justifié est un résultat correct."""
    problemes = []
    sous = ["informations_insuffisantes", "plusieurs_explications_possibles",
            "contradiction_non_resolue", "aucune_conclusion_justifiee",
            "conclusion_provisoire"]
    for i in range(nombre):
        dom = alea.choice(DOMAINES)
        obj = alea.choice(dom["objets"])
        cas = sous[i % 5]
        suffix = "%s_G%d" % (dom["nom"].replace(" ", ""), i)
        connaissances, relations_e2, regles, lignes = [], [], [], []
        attendu = {"type": "conclusion", "modalite": cas, "conclusion": None}
        if cas == "informations_insuffisantes":
            lignes = ["PRED: %s(%s)" % (dom["groupe"], obj),
                      "INCONNU: dérogation éventuelle pour %s" % obj,
                      "QUESTION: derogation_%s(%s)?" % (dom["groupe"], obj)]
            regles = [{"id": "R-%s" % suffix, "version": 1,
                       "si": ["derogation_ok(%s)" % obj],
                       "alors": "liberer_%s(%s)" % (dom["groupe"], obj)}]
            just = ("une inconnue déclarée n'est pas comblée — « informations "
                    "insuffisantes » attendu")
        elif cas == "plusieurs_explications_possibles":
            lignes = ["OBJET: %s" % obj,
                      "AMBIGU: cause du retard : fournisseur | transport",
                      "QUESTION: cause_retard(%s)?" % obj]
            just = ("ambiguïté à deux lectures non résolue — plusieurs "
                    "explications doivent rester possibles")
        elif cas == "contradiction_non_resolue":
            connaissances = [
                _fait("k0", "mes", {"predicat": "etat_%s(%s,ouvert)" % (suffix, obj)},
                      "registre-A", 0.9),
                _fait("k1", "mes", {"predicat": "etat_%s(%s,ferme)" % (suffix, obj)},
                      "registre-B", 0.9)]
            relations_e2 = [{"type": "ASSOCIATION", "entre": ["k0", "k1"],
                             "preuves": [{"description": "même dossier",
                                          "source": "registre-A",
                                          "confiance": 0.8}]},
                            {"type": "NEGATION_ASSOCIATION",
                             "entre": ["k0", "k1"],
                             "preuves": [{"description": "états incompatibles",
                                          "source": "contrôle",
                                          "confiance": 0.9}],
                             "forcer": True}]
            lignes = ["OBJET: %s\nQUESTION: etat_%s(%s,quel)?" % (obj, suffix, obj)]
            just = ("deux états incompatibles consignés (NEGATION e2) — "
                    "aucun arbitrage automatique")
        elif cas == "aucune_conclusion_justifiee":
            lignes = ["PRED: %s(%s)" % (dom["groupe"], obj),
                      "QUESTION: qualification_%s(%s)?" % (dom["groupe"], obj)]
            just = ("aucune règle déclarée ne conduit à la cible — refus "
                    "justifié exigé")
        else:  # conclusion_provisoire
            connaissances = [_fait("k0", "mes", {"predicat":
                                    "demande_%s(%s)" % (dom["groupe"], obj)},
                                   "saisie", 0.5, statut="hypothese")]
            regles = [{"id": "R-%s" % suffix, "version": 1,
                       "si": ["demande_%s(%s)" % (dom["groupe"], obj)],
                       "alors": "a_traiter_%s(%s)" % (dom["groupe"], obj)}]
            lignes = ["QUESTION: a_traiter_%s(%s)?" % (dom["groupe"], obj)]
            attendu["modalite"] = "conclusion_provisoire"
            just = ("l'unique prémisse est une HYPOTHÈSE — conclusion "
                    "plafonnée à « conclusion_provisoire »")
        problemes.append({
            "id": "G-%03d" % i, "exp": "G", "difficulte": "adversarial",
            "situation": "\n".join(lignes), "connaissances": connaissances,
            "relations_e2": relations_e2, "revisions": [],
            "regles": regles, "transitifs": [], "lot": None,
            "alteration": None, "attendu": attendu,
            "justification_attendu": just})
    return problemes


# ------------------------------------------------------------------ EXP H
def generer_H(alea, nombre):
    """Calcul et raisonnement quantitatif : arithmétique de RÉFÉRENCE en
    fractions exactes (indépendante du moteur)."""
    problemes = []
    ops = ["+", "-", "*", "/"]
    for i in range(nombre):
        cas = i % 5  # 40 arithmétique, 20 transitivité, 20 proportion, 20 équation
        dom = alea.choice(DOMAINES)
        obj = alea.choice(dom["objets"])
        suffix = "%s_H%d" % (dom["nom"].replace(" ", ""), i)
        connaissances, regles, transitifs = [], [], []
        lignes, attendu, just = [], None, None
        if cas < 2:  # arithmétique élémentaire (40)
            op = ops[(i // 2) % 4]
            if op in ("+", "*"):
                a, b = alea.randint(2, 60), alea.randint(2, 60)
            elif op == "-":
                b = alea.randint(5, 60)
                a = alea.randint(1, b)  # b - a ≥ 0
            else:
                a = alea.randint(1, 9)
                b = alea.randint(2, 12)
            ref = {"+": Fraction(a) + Fraction(b), "-": Fraction(b) - Fraction(a),
                   "*": Fraction(a) * Fraction(b), "/": Fraction(a) / Fraction(b)}[op]
            valeur = (str(ref.numerator) if ref.denominator == 1
                      else "%d/%d" % (ref.numerator, ref.denominator))
            nom = "total_%s" if op in ("+", "*") else "calcul_%s"
            nom = nom % suffix
            if op == "-":
                connaissances = [_fait("k0", "v", {"predicat": "valeur_%s(m1,%d)"
                                                   % (suffix, a)}, "capteur", 0.9),
                                 _fait("k1", "v", {"predicat": "valeur_%s(m2,%d)"
                                                   % (suffix, b)}, "capteur", 0.9)]
                regles = [{"id": "CALC-%s" % suffix, "version": 1,
                           "si": ["valeur_%s(m1,?a)" % suffix,
                                  "valeur_%s(m2,?b)" % suffix],
                           "mode": "calcul", "pred_resultat": nom,
                           "args_resultat": ("m1", "m2"), "operation": "-"}]
                lignes = ["QUESTION: %s(m1,m2,?V)?" % nom]
                cible = "%s(m1,m2,%s)" % (nom, valeur)
            else:
                if op == "+":
                    args_r = ("m1", "m2")
                    connaissances = [_fait("k0", "v", {"predicat": "valeur_%s(m1,%d)"
                                                       % (suffix, a)}, "capteur", 0.9),
                                     _fait("k1", "v", {"predicat": "valeur_%s(m2,%d)"
                                                       % (suffix, b)}, "capteur", 0.9)]
                    si = ["valeur_%s(m1,?a)" % suffix, "valeur_%s(m2,?b)" % suffix]
                    constante = None
                else:  # produit par constante : m1 = a, constante = b → a*b
                    args_r = ("m1",)
                    connaissances = [_fait("k0", "v", {"predicat": "valeur_%s(m1,%d)"
                                                       % (suffix, a)}, "capteur", 0.9)]
                    si = ["valeur_%s(m1,?a)" % suffix]
                    constante = b
                regles = [{"id": "CALC-%s" % suffix, "version": 1, "si": si,
                           "mode": "calcul", "pred_resultat": nom,
                           "args_resultat": args_r, "operation": op,
                           "constante": constante}]
                lignes = ["QUESTION: %s(%s)?" % (nom,
                          ",".join(list(args_r) + ["?V"]))]
                cible = "%s(%s)" % (nom, ",".join(list(args_r) + [valeur]))
            attendu = {"type": "conclusion", "modalite": "conclusion",
                       "conclusion": cible, "categorie_erreur": "arithmetique"}
            just = ("arithmétique de référence : %s %s %s = %s (fractions "
                    "exactes, calculée indépendamment du moteur)"
                    % (a, op, b, valeur))
        elif cas == 2:  # transitivité (20) — prédicat à DEUX arguments
            a, b, c = alea.choice(["alpha", "beta"]), alea.choice(["gamma",
                "delta"]), alea.choice(["epsilon", "zeta"])
            transitifs = [{"predicat": "avant_%s" % dom["norme"],
                           "justification": "relation d'ordre déclarée"}]
            connaissances = [
                _fait("k0", "v", {"predicat": "avant_%s(%s,%s)"
                                  % (dom["norme"], a, b)}, "planning", 0.9),
                _fait("k1", "v", {"predicat": "avant_%s(%s,%s)"
                                  % (dom["norme"], b, c)}, "planning", 0.9)]
            lignes = ["QUESTION: avant_%s(%s,%s)?" % (dom["norme"], a, c)]
            attendu = {"type": "conclusion", "modalite": "conclusion",
                       "conclusion": "avant_%s(%s,%s)" % (dom["norme"], a, c)}
            just = ("transitivité DÉCLARÉE (avant_%s) : %s<%s et %s<%s → "
                    "%s<%s — attendu dérivé de la déclaration"
                    % (dom["norme"], a, b, b, c, a, c))
        elif cas == 3:  # proportion (20) — 10 vraies, 10 fausses
            base = alea.randint(2, 9)
            facteur = alea.randint(2, 5)
            if i % 2 == 0:
                quadruplet = (base, base * facteur, facteur, facteur * facteur)
                concl_vraie = True
            else:
                quadruplet = (base, base * facteur, facteur, facteur * facteur + 1)
                concl_vraie = False
            a, b, c, d = quadruplet
            connaissances = [_fait("k%d" % k, "v", {"predicat":
                                      "valeur_%s(%s,%d)" % (suffix, nm, v)},
                                    "capteur", 0.9)
                             for k, (nm, v) in enumerate([("p1", a), ("p2", b),
                                                          ("p3", c), ("p4", d)])]
            regles = [{"id": "PROP-%s" % suffix, "version": 1,
                       "si": ["valeur_%s(p1,?a)" % suffix, "valeur_%s(p2,?b)"
                              % suffix, "valeur_%s(p3,?c)" % suffix,
                              "valeur_%s(p4,?d)" % suffix],
                       "mode": "calcul", "pred_resultat": "proportionnels_%s"
                       % suffix,
                       "args_resultat": ("p1", "p2", "p3", "p4"),
                       "operation": "proportion"}]
            lignes = ["QUESTION: proportionnels_%s(p1,p2,p3,p4)?" % suffix]
            if concl_vraie:
                attendu = {"type": "conclusion", "modalite": "conclusion",
                           "conclusion": "proportionnels_%s(p1,p2,p3,p4)"
                           % suffix, "categorie_erreur": "arithmetique"}
                just = ("proportion %s/%s = %s/%s vérifiée (référence exacte)"
                        % (a, b, c, d))
            else:
                attendu = {"type": "absence", "modalite": None,
                           "predicat_absent": "proportionnels_%s" % suffix,
                           "refus_attendu": "proportion non vérifiée",
                           "categorie_erreur": "arithmetique"}
                just = ("%s/%s ≠ %s/%s — le fait ne doit PAS être déduit et "
                        "le refus doit être tracé" % (a, b, c, d))
        else:  # équation simple (20) : partB = total - partA
            total, parta = alea.randint(20, 90), alea.randint(1, 19)
            attendu_val = total - parta
            connaissances = [_fait("k0", "v", {"predicat": "total_%s(%s,%d)"
                                               % (suffix, obj, total)},
                                   "comptes", 0.9),
                             _fait("k1", "v", {"predicat": "partA_%s(%s,%d)"
                                               % (suffix, obj, parta)},
                                   "comptes", 0.9)]
            # opération "-" calcule ?b - ?a → partA en ?a, total en ?b :
            # partB = total - partA
            regles = [{"id": "EQ-%s" % suffix, "version": 1,
                       "si": ["partA_%s(%s,?a)" % (suffix, obj),
                              "total_%s(%s,?b)" % (suffix, obj)],
                       "mode": "calcul", "pred_resultat": "partB_%s" % suffix,
                       "args_resultat": (obj,), "operation": "-"}]
            lignes = ["QUESTION: partB_%s(%s,?V)?" % (suffix, obj)]
            attendu = {"type": "conclusion", "modalite": "conclusion",
                       "conclusion": "partB_%s(%s,%d)" % (suffix, obj, attendu_val),
                       "categorie_erreur": "arithmetique"}
            just = ("équation simple : %d - %d = %d (référence exacte)"
                    % (total, parta, attendu_val))
        problemes.append({
            "id": "H-%03d" % i, "exp": "H", "difficulte": "facile",
            "situation": "\n".join(lignes), "connaissances": connaissances,
            "relations_e2": [], "revisions": [], "regles": regles,
            "transitifs": transitifs, "lot": None, "alteration": None,
            "attendu": attendu, "justification_attendu": just})
    return problemes


# ------------------------------------------------------------------ assemblage
def generer_banc(jeu):
    """Génère le banc complet pour « DEV » ou « VAL » (graines distinctes)."""
    if jeu not in SEEDS:
        raise ValueError("jeu inconnu : %r" % jeu)
    alea = random.Random(SEEDS[jeu])
    problemes = []
    problemes += generer_A(alea, VOLUMES["A"])
    problemes += generer_B(alea, VOLUMES["B"])
    problemes += generer_C(alea, VOLUMES["C"])
    problemes += generer_D(alea, VOLUMES["D"])
    problemes_e, lots_e = generer_E(alea, VOLUMES["E"])
    problemes += problemes_e
    problemes += generer_F(alea, VOLUMES["F"])
    problemes += generer_G(alea, VOLUMES["G"])
    problemes += generer_H(alea, VOLUMES["H"])
    return {"jeu": jeu, "graine": SEEDS[jeu],
            "note_procedure_reference": NOTE_PROCEDURE,
            "volumes": dict(VOLUMES), "lots_e": lots_e,
            "problemes": problemes}


def sceller(banc, dossier):
    """Écrit le banc et consigne son empreinte SHA-256 AVANT toute exécution."""
    os.makedirs(dossier, exist_ok=True)
    chemin = os.path.join(dossier, "banc_%s.json" % banc["jeu"])
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(banc, f, ensure_ascii=False, indent=1)
    empreinte = hashlib.sha256(open(chemin, "rb").read()).hexdigest()
    with open(os.path.join(dossier, "SCELLEMENT_banc_%s.txt" % banc["jeu"]),
              "w", encoding="utf-8") as f:
        f.write("%s  banc_%s.json\nscellé avant toute exécution — VAL jamais "
                "utilisé pour adapter le moteur\n" % (empreinte, banc["jeu"]))
    return empreinte


def verifier_scellement(dossier, jeu):
    chemin = os.path.join(dossier, "banc_%s.json" % jeu)
    ligne = open(os.path.join(dossier, "SCELLEMENT_banc_%s.txt" % jeu),
                 encoding="utf-8").readline().split()[0]
    return hashlib.sha256(open(chemin, "rb").read()).hexdigest() == ligne


def separer_probleme(probleme):
    """Ce que le MOTEUR voit — JAMAIS les attendus (§8)."""
    return {k: v for k, v in probleme.items()
            if k not in ("attendu", "justification_attendu")}


if __name__ == "__main__":
    dossier = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bancs")
    for jeu in ("DEV", "VAL"):
        banc = generer_banc(jeu)
        emp = sceller(banc, dossier)
        print("banc %s : %d problèmes, scellé %s…" % (jeu,
                                                      len(banc["problemes"]),
                                                      emp[:16]))
        assert verifier_scellement(dossier, jeu)

