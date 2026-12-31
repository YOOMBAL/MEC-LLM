# TABLEAU DES CAUSES RACINES (GO D3-R §7.3)

Synthèse consolidée des diagnostics (`DIAGNOSTIC_M13_D3R.md`, `DIAGNOSTIC_M14_D3R.md`, `AUDIT_STRUCTURE_D3R.md`, `AUDIT_BANC_D3R.md`). Colonnes : cause racine · module · preuve (occurrences D3) · dimension(s) touchée(s) · correctif (renvoi plan) · priorité.

| ID | Cause racine | Module | Preuve D3 | Dimensions | Correctif | Prio |
|---|---|---|---|---|---|---|
| RC-01 | Lemmatisation par troncature (radical présenté comme lemme) + imparfait « +er » naïf + double passe -ée défaillante | M13 | 29/71 événements en radical ; 43 non-conformités `lemme_brut_non_canonique` | événements, participants, négations, ordre | Lemmatisateur à confiance graduée (Étude) | **P0** |
| RC-02 | Consommation des radicaux sans canonicalisation + table manuelle calée sur les bancs de dev (96 entrées) + corruption `[:-1]+"er"` (`repaer`, `prépaer`) | M14 | mêmes cas | idem | Couche lemmatique M14 + suppression règle naïve | **P0** |
| RC-03 | Tokenizer perd « œ » ; mots hyphénés → suffixes ; pas de catégorie nom propre (majuscules en morphologie) | M13 | `sœurs`→s+urs (EVL-031) ; `Pout`→po ; `Saint-Louis`→saint-lou (EVL-128) | entités, participants | Pré-normalisation côté M14 + garde majuscule (M13 gelé) ; option B pour le tokenizer | P1 |
| RC-04 | Suffixe « -e » → forme_verbale_ambiguë systématique ; 2e passe mal arbitraire | M13 | `école`→ev `ecol` (EVL-012) ; `maternelle`→`maternell` (EVL-119) | événements | Politique « nominal d'abord » + gardes contextuelles (Étude §3.5) | P1 |
| RC-05 | Conjonctions incomplètes (`puis` absent de CONJ_COORD) + évincement de verbes réels par le fantôme | M13 / M14 | `pu` évince rangea+quitta (EVL-062, 007) | événements, ordre | Liste connecteurs bloquants + coordination d'événements (M14) ; CONJ_COORD en révision M13 | P1 |
| RC-06 | Connecteurs sémantiques déclarés non implémentés (dès que, tant que, à moins de, grâce à, à cause de) + GN déverbaux | M14 | 5 `connecteur_non_implémente` + EVL-064/068 | conditions/causes | Table connecteur→type étendue + règles GN déverbaux | P1 |
| RC-07 | Pas d'inversion sujet-verbe ; adverbes de phrase → participants ; tête de GN non calculée (dislocation, complément du nom) | M14 (M13 pour catégories) | EVL-061 (Soudain), EVL-081 (elle→bureau), EVL-071 (patient=saison) | participants, rôles, références | Parseur GN minimal + règle d'inversion + adverbes fermés | P2 |
| RC-08 | Moteur quantités partiel : partitif `en`, transfert, proportion, fraction, opérateurs plus/moins de, grandeurs | M14 | 11 `quantite_absente` + 4 `quantite_incomplete` | quantités | Grammaire de transfert/opérateurs/fractions (Plan P2) | P2 |
| RC-09 | Comparaisons : superlatif, égalité décalée, coordination « mais moins que », multiplicateur, implicite | M14 | 7 non-conformités | comparaisons | Motif comparatif répétable + superlatif + multiplicateur | P2 |
| RC-10 | Double négation/litote non résolue ; `ni…ni` ; polarité de la complétive | M14 | EVL-025/026/027/033 | négations | Règles déclarées de résolution avec DEDUIT + justification | P2 |
| RC-11 | Incertitudes attendues non déposées (formulation_inhabituelle, information_absente tronquée) | M14 | 4 `incertitude_non_signalée` (EVL-034/122/124/125) | inconnus signalés | Règle « formes inconnues/énoncé tronqué → INC » | P2 |
| RC-12 | Coréférence partitive (`en`) et objet coordonné non résolues ; relatif `que` sous chaîne brisée | M14 | EVL-044/051/037/116 | références | Règle partitif→REF + coordination objet | P3 |
| RC-13 | Conventions moteur ≠ attendus (QI, grandeur, rôle distribuee, état eventuel subordonnée, lemme composé) | M14 vs banc | CV-01→CV-07 | interrogations, quantités, conditions | Arbitrage de convention en campagne (règles côté moteur) | P3 |
| RC-14 | Banc de développement trop étroit (20 phrases, vocabulaire proche des tables) → ajustement implicite ; banc D3 devenu non-aveugle | méthode | D2 20/20 vs D3 20/101 | toutes | Deux bancs inédits + contrôle indépendant des attendus (Protocole) | **P0 méthodologique** |

## Lecture d'ensemble

1. **RC-01/02 (lemmatisation) est la cause racine dominante** : elle explique à elle seule ~45 % des non-conformités et dégrade INDIRECTEMENT négations, ordre, références (chaînes brisées).
2. **RC-03/04/05 (perception M13)** produisent des événements fantômes — corrigeables côté M14 par des gardes déclarées sans toucher M13.
3. **RC-07→RC-12 (couverture sémantique M14)** sont des chantiers indépendants, chacun borné et testable.
4. **RC-13 (conventions)** n'est pas une erreur de sens mais d'étiquetage — arbitrage explicite requis (décision humaine).
5. **RC-14** est la cause méthodologique de l'angle mort : la correction ne sera jugée que sur bancs inédits à contrôle indépendant.
