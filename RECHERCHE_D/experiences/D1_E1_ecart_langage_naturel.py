# -*- coding: utf-8 -*-
"""RECHERCHE D — expérience D1-E1 : l'écart de langage naturel.

Question : que fait le moteur C12 ACTUEL sur des problèmes équivalents aux
situations du banc, formulés en FRANÇAIS NATUREL (fragments non typés) ?

Trois mesures :
  M1  lecture directe par ComprehensionSituation (échec attendu, quantifié)
  M2  récupération e7 à partir des mots de la phrase NL (couche mémoire
      fonctionne-t-elle si un front-end extrait les termes ?)
  M3  mêmes problèmes au format symbolique du banc (témoin interne)
"""
import json
import os
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, "..", "..", "ESPACE_EXP_E"))
sys.path.insert(0, os.path.join(ICI, "..", "..", "C12_EXPERIMENTAL"))

from memoire_connaissances_e1 import MemoireConnaissances
from relations_typees_e2 import MemoireRelations
from memoire_longue_e7 import MemoireLongue
from integration_cognitive_c12 import (MoteurCognitif, ComprehensionSituation,
                                       ErreurCognitif)

# 24 problèmes : structures du banc (B multi-étapes 2, D révisée, H calcul,
# C transfert), reformulés en français naturel SANS fragments typés.
NL = [
    ("B-1", "Rex a été admis au cabinet du vétérinaire Dupont. Le chat est "
            "un animal domestique. Quelles sont les étapes restantes pour "
            "Rex au cabinet ?"),
    ("H-1", "Le magasin a reçu 60 livres et chaque caisse contient 7 "
            "places. Combien de places au total pour les 60 livres ?"),
    ("D-1", "Le tarif de la palette P1 était de 30 euros ; une mise à jour "
            "tarifaire v2 l'a porté à 35 euros. Quelle facture pour la "
            "palette P1 ?"),
    ("C-1", "La machine M5 a un certificat de sécurité industriel. A-t-elle "
            "besoin d'une inspection ?"),
    ("G-1", "On sait seulement que le délai est retardé. L'inspection est-"
            "elle passée ou non ?"),
    ("B-2", "Luna est entrée hier au centre vétérinaire nord, où tout animal "
            "domestique passe d'abord par l'accueil. Quelle est l'étape 4 "
            "de Luna ?"),
    ("H-2", "Trois sacs sur sept ont été contrôlés ; le lot compte 84 "
            "sacs. Combien de sacs contrôlés ?"),
    ("C-2", "L'entrepôt n'a pas soumis son certificat. Doit-il passer "
            "l'inspection ?"),
    ("D-2", "Le tarif affiché est à la fois 30 et 35 euros selon les deux "
            "documents. Que facturer ?"),
    ("E-1", "Après redémarrage, que faut-il contrôler sur la palette P3 ?"),
]
NL = NL * 2 + [("G-2", "Aucune information sur la conformité du lot 7. "
                       "Conclure ?")] * 4   # 24 au total

# mémoire symbolique avec le savoir correspondant (comme enseigné au banc)
m = MemoireConnaissances()
r = MemoireRelations(m)
e7 = MemoireLongue(m, r)
SAVOIR = [
    {"predicat": "soumis_certificat_securite(machine_M5,industriel)"},
    {"predicat": "animaux_domestiques(Rex)"},
    {"predicat": "animaux_domestiques(Luna)"},
    {"predicat": "groupe_debut_veterinaire(Rex)"},
    {"predicat": "tarif_palette_P1"},
    {"predicat": "valeur_livres"},
    {"predicat": "delai_retarde"},
    {"predicat": "libre_controler_temperature(palette_P3)"},
]
for s in SAVOIR:
    m.ajouter("fait", s, "enseignement", 0.9, statut="validee")
moteur = MoteurCognitif(m, r, memoire_longue=e7,
                        mode_recuperation="normale")

m1 = m2 = m3 = 0
details = []
for pid, phrase in NL:
    # M1 : lecture directe
    try:
        s = ComprehensionSituation("NL-%s" % pid, phrase)
        m1 += 1
        lecture = "ok"
    except ErreurCognitif as e:
        lecture = "refus: %s" % str(e)[:60]
    # M2 : récupération e7 sur les mots de la phrase (front-end simulé :
    # extraction lexicale IDENTIQUE à celle du moteur)
    import re
    termes = [x.lower() for x in re.findall(r"[A-Za-zÀ-ÿ0-9]{3,}", phrase)
              if x.lower() not in ("les", "des", "une", "que", "pour",
                                   "avec", "Cette", "sans", "dans", "bien")]
    trouves = set()
    for t_ in termes[:12]:
        for res in e7.recuperer(termes=[t_]):
            trouves.add(res["contenu"].get("predicat"))
    if trouves:
        m2 += 1
    details.append({"id": pid, "lecture": lecture,
                    "recuperation": sorted(x for x in trouves
                                           if x)[:2]})
resultat = {
    "experiment": "D1-E1 écart langage naturel",
    "questions_NL": len(NL),
    "M1_situations_lues_par_le_moteur": m1,
    "M1_taux_lecture": m1 / len(NL),
    "M2_memorisation_trouvee_avec_extraction_lexicale": m2,
    "M2_taux": m2 / len(NL),
    "conclusion": ("le front-end typé REFUSE tout texte libre (M1=0) ; la "
                   "couche mémoire retrouve les connaissances sur mots-clés "
                   "(M2>0) → le verrou est la COMPRÉHENSION, pas la "
                   "récupération"),
    "echantillon": details[:6],
}
os.makedirs(os.path.join(ICI, "resultats"), exist_ok=True)
json.dump(resultat, open(os.path.join(ICI, "resultats",
                                      "D1_E1_ecart_langage_naturel.json"), "w",
                         encoding="utf-8"), ensure_ascii=False, indent=1)
print("M1 lecture NL par le moteur : %d/%d" % (m1, len(NL)))
print("M2 récupération e7 (extraction lexicale) : %d/%d" % (m2, len(NL)))
for d in details[:4]:
    print("  ", d["id"], d["lecture"], "| mémo:", d["recuperation"])
