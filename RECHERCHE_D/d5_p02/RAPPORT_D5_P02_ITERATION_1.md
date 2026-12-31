# RAPPORT D5-P02 — ITERATION 1

Date : 2026-12-31
Branche : `dev/d5-p02-clean`
Commit de reference : `b2c0028ca41b6fc65d44ad00f4d738c4cb2a0aac`
Statut : prototype experimental ; compilation et tests CI reussis sur la revision documentee.

## Objet

Durcir le transfert de relations structurelles en conservant une separation stricte entre hypothese, candidat et fait valide.

## Corrections apportees

1. Remplacement de l'association gloutonne des premisses par une recherche avec retour-arriere. Une premiere correspondance locale ne doit plus masquer une autre combinaison globale coherente.
2. Cohesion des variables entre les premisses.
3. Verification des types, du domaine, du statut et de la provenance des faits.
4. Blocage des exceptions et contre-exemples structurels.
5. Conservation de la sortie `CANDIDAT_A_VERIFIER` avec statut epistemique `hypothese`.
6. Aucun acces a e1, aucune ecriture memoire et aucune promotion automatique.

## Banc de tests

Le module contient 23 methodes de test unitaires, dont :
- regression de retour-arriere sur plusieurs premisses ;
- coherence et repetition des variables ;
- refus des domaines et types incompatibles ;
- provenance, statuts, preconditions et exceptions ;
- contre-exemples et correspondances alternatives ;
- balayage systematique de 120 combinaisons domaine/type/statut.

## Resultats automatises

La revision `b2c0028ca41b6fc65d44ad00f4d738c4cb2a0aac` a passe la compilation et les tests dans GitHub Actions (Python 3.11), y compris le balayage de 120 combinaisons domaine/type/statut. La revision documentaire courante `12b41cbc3b042a12cb44a23f01f18cc36dcf01da` a egalement passe la CI.

Execution automatisee reussie ; aucune execution locale sous Windows n'a ete effectuee dans cette session.

## Limites connues

- Les predicats sont des symboles exacts ; aucun traitement du francais libre, des synonymes ou des paraphrases.
- Les types, domaines, statuts et conditions sont fournis par l'appelant ; leur exactitude n'est pas prouvee.
- La provenance est une etiquette, pas une verification de source externe.
- La confiance declarative n'est pas une probabilite calibree.
- Le test co-ecrit avec le prototype ne constitue pas une evaluation independante.
- Un resultat candidat n'est pas une preuve scientifique et ne doit pas etre presente comme une comprehension generale.

## Decision provisoire

**P02-ITERATION-1 : tests unitaires et balayage structurel de 120 cas reussis sous CI ; aucune validation cognitive ou linguistique.**

Poursuivre seulement apres CI verte de la revision courante. Ensuite, construire un banc DEV plus riche, puis un banc VAL separe, scelle avant toute evaluation. Ne pas fusionner dans `main` avant revue des diffs et verification locale.
