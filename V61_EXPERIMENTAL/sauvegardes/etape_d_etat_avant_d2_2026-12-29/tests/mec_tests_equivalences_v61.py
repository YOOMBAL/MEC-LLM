# -*- coding: utf-8 -*-
"""
V61 — ÉTAPE C : TESTS DES ÉQUIVALENCES DÉCLARÉES DU VALIDATEUR.
Le protocole correctif (post-NO-GO) exige que toute équivalence soit
explicitement définie, justifiée et testée. Ce fichier teste _nom_nettoyee
et _nom_eq (correspondance de noms) sur une table ACCEPTER/REFUSER figée.
Toute modification future de _nom_eq doit faire passer cette table.
"""
import os
import sys

V61 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(V61, "modules"))
from mec_validateur_semantique_v61 import ValideurSemantique

v = ValideurSemantique()

# (obtenu, attendu, resultat_attendu, regle)
TABLE = [
    # règle (1) : égalité après nettoyage
    ("awa", "Awa", True, "égalité après normalisation des accents/casse"),
    ("frere", "son frère", True, "possessif 'son' retiré + accent ignoré"),
    ("leurs cahiers", "cahiers", True, "possessif 'leurs' retiré"),
    ("l'autre", "autre", True, "élision 'l'' coupée"),
    ("pas de voiture", "voiture", True, "négation 'pas'/'de' retirées"),
    ("aucun des deux candidats", "candidats", True, "'aucun des deux' retiré"),
    # règle (2) : préfixe morphologique (pluriel)
    ("mangues", "mangue", True, "pluriel 's'"),
    ("lampes", "lampe", True, "pluriel 's'"),
    ("chevres", "chevre", True, "pluriel 's'"),
    ("cahiers", "cahier", True, "pluriel 's'"),
    # règle (2) : préfixe morphologique (complément)
    ("père de Mamadou", "père", True, "complément ' de mamadou'"),
    ("moutons blancs", "moutons", True, "qualité ' blancs'"),
    # refus
    ("trois", "mangues", False, "mots différents sans relation de préfixe"),
    ("demba", "awa", False, "personnes distinctes"),
    ("cahier", "poulet", False, "objets distincts"),
    ("mange", "mangues", False, "verbe vs nom : préfixe 'mange' mais reste 'ues' ni pluriel ni complément"),
    ("reussi", "reussir", False, "reste 'ir' : ni pluriel ni complément"),
    ("a", "awa", False, "nom trop court (< 3) pour le préfixe"),
    ("", "awa", False, "nom vide"),
    ("cet animal du marais", "animal", True, "déterminant 'cet' retiré + complément ' du marais'"),
]

echecs = []
for obt, att, attendu, regle in TABLE:
    obtenu = v._nom_eq(obt, att)
    verdict = "OK" if obtenu == attendu else "ÉCHOUÉ"
    if obtenu != attendu:
        echecs.append((obt, att, attendu, obtenu, regle))
    print("  [%s] _nom_eq(%r, %r) = %s (attendu %s) — %s"
          % (verdict, obt, att, obtenu, attendu, regle))

print("SYNTHÈSE : %d/%d cas d'équivalence conformes à la table déclarée"
      % (len(TABLE) - len(echecs), len(TABLE)))
if echecs:
    for e in echecs:
        print("  ÉCHEC :", e)
    sys.exit(1)
print("VALIDÉ : les équivalences du validateur sont explicitement définies, "
      "justifiées et testées.")
