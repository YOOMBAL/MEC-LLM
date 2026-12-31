# PROPOSITION DE RÈGLES GÉNÉRALES (GO D3-R §7.5)

Règles candidates pour le journal (section H — M14 révisé), toutes de portée GÉNÉRALE, aucune liée à une phrase de banc. Elles devront être déclarées AVANT implémentation lors de la campagne autorisée.

## H-01 · Confiance graduée du lemme
Tout événement porte `verbe` + `lemme_probable` + `methode` + `confiance ∈ {table, paradigme, rejet, inconnu}`. Un radical sans paradigme confirmé est émis comme `lemme_inconnu: true` avec statut honnête — jamais comme lemme certifié. (Remplace la table manuelle de 96 radicaux et la règle `[:-1]+"er"`.)

## H-02 · Nominal d'abord
Une forme proposée comme verbe ne devient un événement que si la lecture verbale est confirmée ET aucune lecture nominale/conjonction/connecteur/préposition/adverbe déclarée ne prime. Les catégories bloquantes sont des listes FERMÉES déclarées (connecteurs : puis, car, donc, mais, ni, et, ou ; adverbes de phrase : Soudain, désormais, enfin, bientôt, longtemps, soudainement…) ; les mots capitalisés hors début de phrase ne sont jamais des verbes.

## H-03 · Pré-normalisation déclarée du texte
M14 normalise ses vues de tokens (œ→oe) pour compenser la tokenisation M13 ; la règle est déclarée, documentée comme compensation (M13 gelé), et ne remplace pas une correction M13 future.

## H-04 · Structure du groupe nominal
`[Déterminant] [Adjectifs*] TÊTE [Complément*]` : la TÊTE porte les rôles (dislocation = tête ; complément du nom jamais patient de la tête) ; les quantités se rattachent à la TÊTE ; les noms propres sont reconnus par capitalisation interne et ne sont jamais verbes.

## H-05 · Inversion sujet-verbe
Verbe non pronominal ouvrant un segment sans sujet à gauche → premier GN à droite = sujet/agent ; les adverbes de phrase initiaux ne sont jamais agents.

## H-06 · Connecteur → sémantique (table fermée)
Chaque connecteur (si, quand, lorsque, dès que, tant que, à moins que/de, au cas où, parce que, puisque, car, grâce à, à cause de, faute de, donc, avant/après + GN déverbal) mappe vers {type de condition, causalite_explicite, portee}. Aucune causalité sans connecteur textuel (R-D-53 inchangée). Les coordonnées d'événements ne créent jamais de causalité.

## H-07 · Transferts et partitif
Verbes de transfert (donner, vendre, offrir, prêter, remettre…) : possession initiale + quantité transférée sur la MÊME entité ; `en` partitif = référence à la dernière entité massée/comptée antérieure ; proportion « sur N, M » = total N + part M ; fractions déclarées (moitié, tiers, quart).

## H-08 · Opérateurs quantitatifs fermés
{exactement, au_moins, au_plus, plus_de, moins_de, entre} — valeur null reste autorisée avec quantificateur (convention C3 conservée). La famille de grandeur (poids, durée, température, vitesse, monnaie, nombre) est une table fermée alignée après arbitrage CV.

## H-09 · Négation composée
Enveloppe « être + pas vrai/impossible/… + complétive » → polarité FINALE déduite (DEDUIT + justification) ; `ni A ni B` → négation sur les deux coordonnés ; « ne…que » reste restrictif-affirmé (inchangé) ; porteur null (impératif) conservé.

## H-10 · Comparaisons répétables
Un segment peut porter N CMP ; motif : opérateur (plus/moins/aussi/le_plus/le_moins) + dimension-adjectif + segment `que…` ; multiplicateur explicite (« deux fois ») ; comparaison implicite déclarée (Contrairement à) avec statut DEDUIT.

## H-11 · Incertitudes déclarées obligatoires
Formes inconnues/énoncé tronqué/formulation littéraire → INC `formulation_inhabituelle` ou `information_absente` (element cité) — l'abstention partielle est désormais SIGNALÉE et non seulement pratiquée.

## H-12 · Conventions arbitrées (source unique de vérité)
La table de conventions (QI, grandeurs, rôles, états des subordonnées futures) est écrite une fois, signée au journal, et est LA SEULE référence de l'implémentation et des attendus des NOUVEAUX bancs ; les attendus historiques restent intouchés.

## H-13 · Anti-banc-fitting
Aucun mot observé dans un banc (dev, historique, validation) n'entre dans une table sans être couvert par une règle générale ou une liste fermée déjà déclarée ; chaque ajout de table est justifié par un paradigme, jamais par un cas de test. Vérification : chaque table publie son historique d'ajouts.

## H-14 · Honnêteté inchangée
R-D-60/61/62 conservées : abstention ≠ compréhension, double validation, mono-phrase (M15 hors périmètre).
