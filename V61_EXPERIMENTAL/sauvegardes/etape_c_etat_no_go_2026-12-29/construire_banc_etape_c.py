# -*- coding: utf-8 -*-
"""
V61 — ÉTAPE C : GÉNÉRATEUR DU BANC DE DÉVELOPPEMENT (≥100 phrases, 7 dimensions).
Les attendus sont calculés depuis les PARAMÈTRES SÉMANTIQUES des familles
(indépendants du constructeur), plus les 10 phrases imposées annotées à la main.
Banc de DÉVELOPPEMENT : la mesure qui en sort est une mesure d'ingénierie de
l'Étape C, PAS une évaluation générale (l'évaluation viendra en Étape H).
"""
import json
import os

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEST = os.path.join(RACINE, "ETAPE_C", "banc_semantique_v61.json")

NOMBRES = {"un": 1, "une": 1, "deux": 2, "trois": 3, "quatre": 4, "cinq": 5, "six": 6,
           "sept": 7, "huit": 8, "neuf": 9, "dix": 10, "onze": 11, "douze": 12,
           "quinze": 15, "vingt": 20, "trente": 30}

cas = []


def ajouter(phrase, dimensions, attendu, tags):
    cas.append({"id": "DEV-%03d" % (len(cas) + 1), "phrase": phrase,
                "dimensions": dimensions, "attendu": attendu, "tags": tags})


# ============ F1 : possession + transfert (D1 rôles, D3 quantités, D5 références)
F1 = [("Mamadou", "possède", "trois", "lampes", "en donne une", "à son frère", "lui"),
      ("Awa", "possède", "cinq", "mangues", "en vend deux", "à Demba", "lui"),
      ("Moussa", "a", "sept", "cahiers", "en prête trois", "à Ibrahima", "lui"),
      ("Fatou", "possède", "dix", "poulets", "en vend cinq", "à Saliou", "lui"),
      ("Omar", "a", "quatre", "chevres", "en donne deux", "à Bineta", "lui"),
      ("Demba", "possède", "douze", "marmites", "en prête une", "à Awa", "lui")]
for (np1, vposs, n, obj, vtrans, vdest, pron) in F1:
    phrase = "%s %s %s %s. %s %s." % (np1, vposs, n, obj,
                                      {"possède": "Il en donne"}.get(vposs,
                                      "Il en " + vtrans.split(" ")[1])
                                      if False else None, vdest)
    # construction propre : "Il en donne une à son frère." pour la 1re ; sinon
    # "Il en <verbe> <k> à <dest>."
    k_map = {"en donne une": ("donne", 1), "en vend deux": ("vend", 2),
             "en prête trois": ("prête", 3), "en vend cinq": ("vend", 5),
             "en donne deux": ("donne", 2), "en prête une": ("prête", 1)}
    (verbe, k) = k_map[vtrans]
    dest = vdest.replace("à ", "")
    subj = "Elle" if np1 in ("Awa", "Fatou") else "Il"
    refexp = "elle" if np1 in ("Awa", "Fatou") else "il"
    phrase = "%s %s %s %s. %s en %s %s à %s. Combien de %s lui reste-t-il ?" % (
        np1, vposs, n, obj, subj, verbe, "une" if k == 1 else str(k).replace(
            "1", "une").replace("2", "deux").replace("3", "trois").replace("5", "cinq"),
        dest, obj)
    ajouter(phrase, ["D1", "D3", "D5"],
            {"evenements": [
                {"verbe": {"possède": "posseder", "a": "avoir"}[vposs], "agent": np1},
                {"verbe": {"donne": "donner", "vend": "vend", "prête": "prêter"}[verbe]
                 if verbe in ("donne",) else
                 {"vend": "vendre", "prête": "preter"}[verbe],
                 "agent": np1, "destinataire": dest}],
             "quantites": [
                 {"entite": obj, "valeur": NOMBRES[n], "role": "initiale"},
                 {"entite": obj, "valeur": k, "role": "transferee"}],
             "references": [
                 {"expression": refexp, "referent": np1},
                 {"expression": "lui", "referent": np1}]},
            ["transfert", "quantites", "references"])

NOMBRES = {"un": 1, "une": 1, "deux": 2, "trois": 3, "quatre": 4, "cinq": 5, "six": 6,
           "sept": 7, "huit": 8, "neuf": 9, "dix": 10, "onze": 11, "douze": 12,
           "quinze": 15, "vingt": 20, "trente": 30}

# ============ F2 : négations simples et doubles (D2)
F2_simple = [
    ("Awa ne possède pas de voiture.", "posseder", "Awa"),
    ("Moussa ne mange jamais de viande.", "manger", "Moussa"),
    ("Ibrahima ne boit plus de café.", "boire", "Ibrahima"),
    ("Fatou n'a pas de radio.", "avoir", "Fatou"),
    ("Saliou ne vend pas ses tapis.", "vendre", "Saliou"),
]
for phrase, verbe, agent in F2_simple:
    ajouter(phrase, ["D2"],
            {"negations": [{"verbe": verbe, "polarite": "niee"}]},
            ["negation_simple"])
F2_double = [
    ("Il n'est pas faux que la Luzule contient une toxine.", "contient",
     "affirmee", "Luzule", "toxine"),
    ("Il n'est pas impossible que Demba gagne le match.", "gagne",
     "affirmee", "Demba", "match"),
    ("N'est-il pas vrai que Bineta chante bien ?", "chante",
     "affirmee", "Bineta", None),
    ("Il n'est pas vrai que Moussa ne possède pas de vélo.", "posseder",
     "affirmee", "Moussa", "vélo"),
]
for phrase, verbe, pol_finale, sujet, obj in F2_double:
    attendu = {"double_negations": [{"verbe": verbe if verbe != "contient" else "contient",
                                     "polarite_finale": pol_finale, "deduit_requis": True}],
               "negations": [{"verbe": verbe if verbe != "contient" else "contient",
                              "polarite": pol_finale}]}
    ajouter(phrase, ["D2"], attendu, ["double_negation"])

# ============ F3 : conditions, causes, conséquences (D6)
F3 = [
    ("Si la température augmente, le liquide se dilate.", "condition",
     "température", "dilate", False),
    ("Si Demba plante trois arbres, la cour sera ombragée.", "condition",
     "plante", "ombragée", False),
    ("Si Awa étudie, elle réussira l'examen.", "condition", "étudie", "réussira", False),
    ("Si le marché ferme tôt, les vendeurs rentrent chez eux.", "condition",
     "ferme", "rentrent", False),
    ("Parce qu'il pleuvait, la terre était mouillée.", "cause", "pleuvait",
     "mouillée", True),
    ("À cause du brouillard, le vol a été retardé.", "cause", "brouillard",
     "retardé", True),
    ("Puisque la route est coupée, le camion revient.", "cause", "coupée",
     "revient", True),
]
for phrase, ctype, antecedent, consequence, caus in F3:
    ajouter(phrase, ["D6"],
            {"conditions": [{"type": ctype, "antecedent_contient": antecedent,
                             "consequence_contient": consequence,
                             "causalite_explicite": caus}]},
            [ctype])
F3_succession = [
    ("Fatou a fermé la porte, puis elle a quitté la maison.", "fermer", "quitter"),
    ("Moussa a mangé et ensuite il a bu un thé.", "manger", "boire"),
    ("Ibrahima a bu de l'eau salée et ensuite il a eu soif.", "boire", "a eu soif"),
]
for phrase, v1, v2 in F3_succession:
    ajouter(phrase, ["D6", "D4"],
            {"conditions": [], "aucune_causalite": True,
             "ordre": [v1, v2]},
            ["succession_sans_causalite"])

# ============ F4 : références et coréférences (D5)
F4 = [
    ("Moussa donne son livre à Ibrahima, puis il quitte la pièce.",
     [{"expression": "il", "referent": "Moussa"}, {"expression": "son", "referent": "Moussa"}]),
    ("Il dit à son frère qu'il doit partir.",
     [{"expression": "il", "ambigu": True}, {"expression": "il", "ambigu": True}]),
    ("Awa prête sa calculette à Bineta. Elle la rend le lendemain.",
     [{"expression": "elle", "ambigu": True}, {"expression": "la", "referent": "calculette"}]),
    ("Le chien poursuit le chat. Il court vite.",
     [{"expression": "il", "ambigu": True}]),
    ("Saliou achète des mangues. Il en mange trois.",
     [{"expression": "il", "referent": "Saliou"}, {"expression": "en", "referent": "mangues"}]),
    ("Omar appelle sa sœur.",
     [{"expression": "sa", "referent": "Omar"}]),
    ("Les élèves apportent leurs cahiers.",
     [{"expression": "leurs", "referent": "élèves"}]),
    ("Demba soigne son poulet. Il est malade.",
     [{"expression": "il", "ambigu": True}]),
    ("Awa donne la clef à son cousin, puis elle rentre.",
     [{"expression": "elle", "referent": "Awa"}]),
    ("Mamadou possède trois lampes. Il en donne une à son frère.",
     [{"expression": "il", "referent": "Mamadou"},
      {"expression": "en", "referent": "lampes"}]),
]
for phrase, refs in F4:
    ajouter(phrase, ["D5"], {"references": refs}, ["references"])

# ============ F5 : temps et chronologie (D4)
F5 = [
    ("Après avoir fermé la porte, Fatou quitte la maison.",
     [{"verbe": "fermer", "temps": "passe_compose", "etat": "termine"},
      {"verbe": "quitter", "temps": "present", "etat": "en_cours"}],
     ["fermer", "quitter"]),
    ("Demba mangeait du riz quand le téléphone a sonné.",
     [{"verbe": "manger", "temps": "imparfait", "etat": "en_cours"},
      {"verbe": "sonner", "temps": "passe_compose", "etat": "termine"}],
     ["manger", "sonner"]),
    ("Ibrahima vendra sa moto demain.",
     [{"verbe": "vendre", "temps": "futur", "etat": "futur"}], None),
    ("Awa a acheté une radio hier.",
     [{"verbe": "acheter", "temps": "passe_compose", "etat": "termine"}], None),
    ("Moussa conduit un taxi.",
     [{"verbe": "conduire", "temps": "present", "etat": "en_cours"}], None),
    ("Omar écrit une lettre, puis il l'envoie.",
     [{"verbe": "ecrire", "temps": "present", "etat": "en_cours"},
      {"verbe": "envoyer", "temps": "present", "etat": "en_cours"}],
     ["ecrire", "envoyer"]),
]
for phrase, evs, ordre in F5:
    attendu = {"evenements": evs}
    if ordre:
        attendu["ordre"] = ordre
    ajouter(phrase, ["D4"], attendu, ["temps"])

# ============ F6 : comparaisons (D7)
F6 = [
    ("Le camion rouge dépasse le camion bleu.",
     [{"verbe": "depasser", "agent": "camion rouge", "patient": "camion bleu"}],
     [{"a": "camion rouge", "b": "camion bleu", "operateur": "plus_que",
       "dimension": "vitesse"}]),
    ("Awa est plus grande que Bineta.",
     [], [{"a": "Awa", "b": "Bineta", "operateur": "plus_que", "dimension": "grande"}]),
    ("Moussa a autant de mangues que Fatou.",
     [], [{"a": "Moussa", "b": "Fatou", "operateur": "egal_a",
           "dimension": "nombre:mangues"}]),
    ("Ibrahima court plus vite que son frère.",
     [], [{"a": "Ibrahima", "b": "frère", "operateur": "plus_que",
           "dimension": "vite"}]),
    ("Cet immeuble est moins haut que l'autre.",
     [], [{"a": "immeuble", "b": "autre", "operateur": "moins_que",
           "dimension": "haut"}]),
]
for phrase, evs, cmps in F6:
    attendu = {"comparaisons": cmps}
    if evs:
        attendu["evenements"] = evs
    ajouter(phrase, ["D7", "D1"], attendu, ["comparaisons"])

# ============ F7 : quantificateurs (D3 + D2)
F7 = [
    ("Tous les élèves ont réussi sauf deux.",
     [{"entite": "élèves", "portee": "universelle"},
      {"entite": "élèves", "valeur": 2, "portee": "exceptionnelle"}]),
    ("Certains travailleurs ne portent pas leurs gants.",
     [{"entite": "travailleurs", "portee": "partielle"}]),
    ("Aucun des deux candidats n'a répondu.",
     [{"entite": "candidats", "valeur": 2, "portee": "negative_universelle"}]),
    ("Chaque participant reçoit un badge.",
     [{"entite": "participant", "portee": "universelle"}]),
    ("Trois enfants dorment.",
     [{"entite": "enfants", "valeur": 3, "role": "statique"}]),
    ("Plusieurs clients attendent.",
     [{"entite": "clients", "portee": "partielle"}]),
]
for phrase, qs in F7:
    ajouter(phrase, ["D3", "D2"], {"quantites": qs}, ["quantificateurs"])

# ============ F8 : les 10 phrases IMPOSÉES (annotées à la main) ============
IMPOSEES = [
    {"id": "IMP-01", "phrase": "Mamadou possède trois lampes. Il en donne une à son frère.",
     "dimensions": ["D1", "D3", "D5"],
     "attendu": {"evenements": [{"verbe": "posseder", "agent": "Mamadou"},
                                {"verbe": "donner", "agent": "Mamadou",
                                 "destinataire": "frère"}],
                 "quantites": [{"entite": "lampes", "valeur": 3, "role": "initiale"},
                               {"entite": "lampes", "valeur": 1, "role": "transferee"}],
                 "references": [{"expression": "il", "referent": "Mamadou"},
                                {"expression": "en", "referent": "lampes"}],
                 "tags": ["imposee", "epreuve_centrale_fondation"]}},
    {"id": "IMP-02", "phrase": "Awa ne possède pas de voiture.",
     "dimensions": ["D2"],
     "attendu": {"negations": [{"verbe": "posseder", "polarite": "niee"}],
                 "tags": ["imposee"]}},
    {"id": "IMP-03", "phrase": "Si la température augmente, le liquide se dilate.",
     "dimensions": ["D6"],
     "attendu": {"conditions": [{"type": "condition", "antecedent_contient": "augmente",
                                 "consequence_contient": "dilate",
                                 "causalite_explicite": False}],
                 "tags": ["imposee"]}},
    {"id": "IMP-04", "phrase": "Moussa donne son livre à Ibrahima, puis il quitte la pièce.",
     "dimensions": ["D1", "D4", "D5"],
     "attendu": {"evenements": [{"verbe": "donner", "agent": "Moussa",
                                 "destinataire": "Ibrahima"},
                                {"verbe": "quitter", "agent": "Moussa"}],
                 "ordre": ["donner", "quitter"],
                 "references": [{"expression": "son", "referent": "Moussa"},
                                {"expression": "il", "referent": "Moussa"}],
                 "tags": ["imposee"]}},
    {"id": "IMP-05", "phrase": "Tous les élèves ont réussi sauf deux.",
     "dimensions": ["D3"],
     "attendu": {"quantites": [{"entite": "élèves", "portee": "universelle"},
                               {"entite": "élèves", "valeur": 2,
                                "portee": "exceptionnelle"}],
                 "tags": ["imposee"]}},
    {"id": "IMP-06", "phrase": "Certains travailleurs ne portent pas leurs gants.",
     "dimensions": ["D2", "D3", "D5"],
     "attendu": {"negations": [{"verbe": "porter", "polarite": "niee"}],
                 "quantites": [{"entite": "travailleurs", "portee": "partielle"}],
                 "references": [{"expression": "leurs", "referent": "travailleurs"}],
                 "tags": ["imposee"]}},
    {"id": "IMP-07", "phrase": "Le camion rouge dépasse le camion bleu.",
     "dimensions": ["D1", "D7"],
     "attendu": {"evenements": [{"verbe": "depasser", "agent": "camion rouge",
                                 "patient": "camion bleu"}],
                 "comparaisons": [], "tags": ["imposee"]}},
    {"id": "IMP-08", "phrase": "Après avoir fermé la porte, Fatou quitte la maison.",
     "dimensions": ["D4", "D1"],
     "attendu": {"evenements": [{"verbe": "fermer", "temps": "passe_compose"},
                                {"verbe": "quitter", "agent": "Fatou"}],
                 "ordre": ["fermer", "quitter"], "tags": ["imposee"]}},
    {"id": "IMP-09", "phrase": "Aucun des deux candidats n'a répondu.",
     "dimensions": ["D2", "D3"],
     "attendu": {"negations": [{"verbe": "repondre", "polarite": "niee"}],
                 "quantites": [{"entite": "candidats", "valeur": 2,
                                "portee": "negative_universelle"}],
                 "tags": ["imposee"]}},
    {"id": "IMP-10", "phrase": "Il dit à son frère qu'il doit partir.",
     "dimensions": ["D5"],
     "attendu": {"references": [{"expression": "il", "ambigu": True},
                                {"expression": "il", "ambigu": True}],
                 "tags": ["imposee", "ambigu_conserve"]}},
]
for c in IMPOSEES:
    tags = c["attendu"].pop("tags")
    cas.append({"id": c["id"], "phrase": c["phrase"], "dimensions": c["dimensions"],
                "attendu": c["attendu"], "tags": tags})

# ============ F9 : cas particuliers (incomplètes, fautes, contradictions,
#                   inhabituelles, longues, multi-personnes) ============
F9 = [
    ("Mamadou possede troi lampes. Il en donne une a son frere.",
     ["D1", "D3"],
     {"evenements": [{"verbe": "posseder", "agent": "Mamadou"},
                     {"verbe": "donner", "agent": "Mamadou", "destinataire": "frere"}],
      "quantites": [{"entite": "lampes", "valeur": 3, "role": "initiale"}],
      "incertitudes_origine": ["faute_orthographe"]}, ["fautes"]),
    ("Awa n'a pa de calculete.",
     ["D2"],
     {"negations": [{"verbe": "avoir", "polarite": "niee"}],
      "incertitudes_origine": ["faute_orthographe"]}, ["fautes"]),
    ("Tous les eleves ont reussi sauf deux.",
     ["D3"],
     {"quantites": [{"entite": "eleves", "portee": "universelle"},
                    {"entite": "eleves", "valeur": 2, "portee": "exceptionnelle"}],
      "incertitudes_origine": ["faute_orthographe"]}, ["fautes", "quantificateurs"]),
    ("Awa possède une radio. Awa n'a pas de radio.",
     ["D7"],
     {"ambiguis_conserves": [], "incertitudes_origine": ["contradiction"]},
     ["contradictoire"]),
    ("Mamadou met la clef dans",
     ["D7"],
     {"incertitudes_origine": ["information_absente"], "inconnu_non_invente": True,
      "champs_inconnus": [{"section": "evenements", "champ": "lieu"}]}, ["incomplete"]),
    ("Il vit où, au juste, cet animal du marais ?",
     ["D7"],
     {"incertitudes_origine": ["formulation_inhabituelle", "ambiguite_referentielle"]},
     ["inhabituelle"]),
    ("Le chef du village a annoncé que les enfants qui ont terminé leurs devoirs "
     "recevront des mangues de la récolte du village, mais les autres ne "
     "recevront rien cette semaine.",
     ["D5", "D6"],
     {"incertitudes_presentes": True}, ["longue", "condition"]),
    ("Fatou achète des mangues à Demba, puis elle les vend à Bineta, ensuite "
     "elle part au marché.",
     ["D1", "D4", "D5"],
     {"evenements": [{"verbe": "acheter", "agent": "Fatou", "destinataire": "Demba"},
                     {"verbe": "vendre", "agent": "Fatou", "destinataire": "Bineta"},
                     {"verbe": "partir", "agent": "Fatou"}],
      "ordre": ["acheter", "vendre", "partir"],
      "references": [{"expression": "elle", "referent": "Fatou"},
                     {"expression": "les", "referent": "mangues"}]}, ["multi_actions"]),
    ("Bineta et Awa chantent. Elle est contente.",
     ["D5"],
     {"references": [{"expression": "elle", "ambigu": True}]}, ["multi_personnes"]),
    ("Le vétérinaire a soigné deux chevres hier ; l'une d'elles était malade.",
     ["D3", "D5"],
     {"quantites": [{"entite": "chevres", "valeur": 2, "role": "statique"}]},
     ["longue", "quantites"]),
    ("Saliou, le frère de Awa, possède trois moutons blancs.",
     ["D1", "D3"],
     {"evenements": [{"verbe": "posseder", "agent": "Saliou"}],
      "quantites": [{"entite": "moutons blancs", "valeur": 3, "role": "initiale"}]},
     ["apposition"]),
    ("N'est-il pas vrai que les marchandes vendent des mangues mures ?",
     ["D2"],
     {"double_negations": [{"verbe": "vendre", "polarite_finale": "affirmee",
                            "deduit_requis": True}],
      "incertitudes_origine": ["double_negation"]}, ["double_negation"]),
]
for phrase, dims, attendu, tags in F9:
    ajouter(phrase, dims, attendu, tags)

# ============ F0 : phrases simples SVO (D1)
F0 = [
    ("Fatou chante.", [{"verbe": "chanter", "agent": "Fatou"}]),
    ("Omar écrit une lettre.", [{"verbe": "ecrire", "agent": "Omar", "patient": "lettre"}]),
    ("Demba roule vite.", [{"verbe": "rouler", "agent": "Demba"}]),
    ("Bineta soigne le poulet.", [{"verbe": "soigner", "agent": "Bineta", "patient": "poulet"}]),
    ("Saliou lit le journal.", [{"verbe": "lire", "agent": "Saliou", "patient": "journal"}]),
    ("Awa vend des mangues.", [{"verbe": "vendre", "agent": "Awa", "patient": "mangues"}]),
    ("Ibrahima ferme la porte.", [{"verbe": "fermer", "agent": "Ibrahima", "patient": "porte"}]),
    ("Moussa conduit un taxi.", [{"verbe": "conduire", "agent": "Moussa", "patient": "taxi"}]),
    ("Trois enfants jouent.", [{"verbe": "jouer", "agent": "enfants"}]),
    ("Deux clients attendent.", [{"verbe": "attendre", "agent": "clients"}]),
]
for phrase, evs in F0:
    ajouter(phrase, ["D1"], {"evenements": evs}, ["simple"])

# ============ F2 bis : négations lexicales (D2)
F2b = [
    ('Il n\'y a aucun rapport entre ces deux affaires.', "avoir"),
    ("Personne ne répond.", "repondre"),
    ("Elle ne mange rien depuis ce matin.", "manger"),
    ("Awa ne parle plus à Bineta.", "parler"),
]
for phrase, verbe in F2b:
    ajouter(phrase, ["D2"],
            {"negations": [{"verbe": verbe, "polarite": "niee"}]}, ["negation_lexicale"])

# ============ F4 bis : références supplémentaires (D5)
F4b = [
    ("Awa appelle son cousin, puis elle lui parle.",
     [{"expression": "elle", "referent": "Awa"}, {"expression": "lui", "referent": "cousin"}]),
    ("Moussa montre son jardin à Omar. Il admire les fleurs.",
     [{"expression": "il", "ambigu": True}]),
    ("Bineta prête sa radio à Awa, puis elle la réclame.",
     [{"expression": "elle", "referent": "Bineta"}, {"expression": "la", "referent": "radio"}]),
    ("Le père de Mamadou achète des mangues. Il les lave.",
     [{"expression": "il", "referent": "père de Mamadou"}, {"expression": "les", "referent": "mangues"}]),
]
for phrase, refs in F4b:
    ajouter(phrase, ["D5"], {"references": refs}, ["references"])

# ============ F5 bis : temps supplémentaires (D4)
F5b = [
    ("Demba dormait quand l'enfant a pleuré.",
     [{"verbe": "dormir", "temps": "imparfait", "etat": "en_cours"},
      {"verbe": "pleurer", "temps": "passe_compose", "etat": "termine"}]),
    ("Awa rentrera demain.",
     [{"verbe": "rentrer", "temps": "futur", "etat": "futur"}]),
    ("Saliou est né en 1990.",
     [{"verbe": "naitre", "temps": "passe_compose", "etat": "termine"}]),
    ("Le train est arrivé à l'heure.",
     [{"verbe": "arriver", "temps": "passe_compose", "etat": "termine"}]),
    ("Omar vendra sa maison en mars.",
     [{"verbe": "vendre", "temps": "futur", "etat": "futur"}]),
]
for phrase, evs in F5b:
    ajouter(phrase, ["D4"], {"evenements": evs}, ["temps"])

# ============ F6 bis : comparaisons supplémentaires (D7)
F6b = [
    ("Awa a plus de mangues que Fatou.",
     [{"a": "Awa", "b": "Fatou", "operateur": "plus_que", "dimension": "nombre"}]),
    ("La moto est plus rapide que le vélo.",
     [{"a": "moto", "b": "vélo", "operateur": "plus_que", "dimension": "rapide"}]),
    ("Ce cahier est moins épais que celui-ci.",
     [{"a": "cahier", "b": "celui-ci", "operateur": "moins_que", "dimension": "epais"}]),
]
for phrase, cmps in F6b:
    ajouter(phrase, ["D7"], {"comparaisons": cmps}, ["comparaisons"])



banc = {"banc": "DEV_ETAPE_C_V61", "version": "1.0.0", "date": "2026-12-29",
        "note": "banc de DÉVELOPPEMENT de l'Étape C : attendus calculés des paramètres "
                "sémantiques des familles + annotés à la main pour les phrases imposées ; "
                "ce n'est PAS une évaluation générale",
        "nb_cas": len(cas), "cas": cas}

# ---- canonisation déclarée : tout verbe d'attendu est exprimé en forme canonique
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.dirname(
    _os.path.abspath(__file__))), "modules"))
from mec_semantique_v61 import LEXIQUE_VERBES as _LV
import unicodedata as _ud

def _norm2(x):
    x = x.lower()
    x = _ud.normalize("NFD", x)
    return "".join(ch for ch in x if _ud.category(ch) != "Mn")

_LEX_N = {_norm2(k): v[0] for k, v in _LV.items()}

def _canon_verbe(v):
    if not isinstance(v, str):
        return v
    if _norm2(v) in _LEX_N:
        return _LEX_N[_norm2(v)]
    return v

def _canoniser(obj):
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            if k == "verbe":
                out[k] = _canon_verbe(v)
            elif k == "ordre" and isinstance(v, list):
                out[k] = [_canon_verbe(x) for x in v]
            else:
                out[k] = _canoniser(v)
        return out
    if isinstance(obj, list):
        return [_canoniser(x) for x in obj]
    return obj

for _c in banc["cas"]:
    _c["attendu"] = _canoniser(_c["attendu"])


with open(DEST, "w", encoding="utf-8") as f:
    json.dump(banc, f, indent=1, ensure_ascii=False)
print("banc écrit : %d cas -> %s" % (len(cas), DEST))
dims = {}
for c in cas:
    for d in c["dimensions"]:
        dims[d] = dims.get(d, 0) + 1
print("ventilation par dimension :", dims)
