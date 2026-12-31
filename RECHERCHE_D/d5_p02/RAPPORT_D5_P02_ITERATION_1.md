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

## Banc DEV de 120 cas

Un banc structurel DEV distinct est fourni par `banc_dev_d5_p02.py` : 20 correspondances exactes, 20 refus de domaine, 20 incompatibilites de type, 15 preconditions absentes, 15 exceptions actives, 10 contre-exemples, 10 statuts non admissibles et 10 predicats differents. Ce banc est explicitement qualifie DEV et non independant. Il ne contient pas encore de VAL scelle.

## Resultats automatises

La revision `b2c0028ca41b6fc65d44ad00f4d738c4cb2a0aac` a passe la compilation et les tests dans GitHub Actions (Python 3.11), y compris le balayage de 120 combinaisons domaine/type/statut. La revision `3b1f8b57649f359336b2a90be70ae6f092441161` a egalement passe la compilation, les 23 methodes de tests unitaires et l'execution du banc DEV distinct de 120 cas.

Execution automatisee reussie ; aucune execution locale sous Windows n'a ete effectuee dans cette session.

## Ecart de sequence experimentale

Le protocole initial D5 prevoyait le scellement du banc VAL avant toute execution du prototype. Les tests unitaires et le banc DEV P02 ont ete executes avant qu'un VAL soit constitue. Cet ordre n'a donc pas ete respecte. Les resultats ci-dessus restent des resultats techniques internes de developpement et ne doivent pas etre qualifies d'evaluation independante. Le protocole de construction d'un VAL aveugle est documente dans `PROTOCOLE_VAL_INDEPENDANT_D5.md`.

## Limites connues

- Les predicats sont des symboles exacts ; aucun traitement du francais libre, des synonymes ou des paraphrases.
- Les types, domaines, statuts et conditions sont fournis par l'appelant ; leur exactitude n'est pas prouvee.
- La provenance est une etiquette, pas une verification de source externe.
- La confiance declarative n'est pas une probabilite calibree.
- Le test co-ecrit avec le prototype ne constitue pas une evaluation independante.
- Un resultat candidat n'est pas une preuve scientifique et ne doit pas etre presente comme une comprehension generale.

## Decision provisoire

**P02-ITERATION-1 : 23 tests unitaires, un balayage de 120 combinaisons et un banc DEV de 120 cas reussis sous CI ; aucune validation cognitive ou linguistique, aucun banc VAL independant.**

Poursuivre seulement apres CI verte de la revision courante. Ensuite, construire un banc DEV plus riche, puis un banc VAL separe, scelle avant toute evaluation. Ne pas fusionner dans `main` avant revue des diffs et verification locale.
