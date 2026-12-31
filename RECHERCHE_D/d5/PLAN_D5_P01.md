# D5 — Plan d'exécution contrôlé (P01)

**Statut :** préparation engagée ; aucune capacité D5 n'est déclarée validée à ce stade.

## Objectif
Construire une bibliothèque d'abstractions typées et tester si une structure relationnelle peut être réutilisée dans un domaine différent, sans se fonder sur une simple ressemblance lexicale.

## Ordre obligatoire
1. Auditer D2, D2-ter, D3 et D4 ; recalculer les empreintes de leurs fichiers de référence.
2. Constituer un banc D5 d'au moins 120 situations, avec domaines, structures, paraphrases, contre-exemples, cas ambigus et cas de refus.
3. Séparer strictement les partitions DEV et VAL. Sceller le banc VAL et publier son SHA-256 avant toute exécution du prototype.
4. Définir un contrat d'abstraction : variables typées, rôles relationnels, prémisses, conclusion, préconditions, limites, exceptions, contre-exemples, provenance et version.
5. Exiger une correspondance de rôles explicite et justifiée entre domaines. Une correspondance candidate ne peut pas déclencher une inférence.
6. Refuser le transfert si types, arité, conditions, domaine de validité ou contre-exemples ne sont pas contrôlés.
7. Garder toute proposition issue d'un texte ou d'une analogie au statut hypothèse ; aucune promotion automatique dans e1.
8. Mesurer exactitude, précision, rappel, couverture, refus justifiés, refus injustifiés, transferts erronés et coût de recherche.
9. Diagnostiquer les erreurs par familles ; corriger uniquement le prototype et ajouter des tests de non-régression. Ne jamais retoucher les attendus VAL après scellement.
10. Rejouer le banc scellé, conserver les réponses brutes, les journaux, les empreintes et le rapport de limites.

## Cas obligatoires
- Même structure avec vocabulaire très différent.
- Vocabulaire proche mais structures différentes.
- Structure à deux prémisses et composition de relations.
- Changement d'arité ou de type d'argument.
- Précondition manquante.
- Exception et contre-exemple.
- Contradiction entre sources.
- Domaine jamais utilisé dans la construction de l'abstraction.
- Relation causale alléguée sans mécanisme : refus de conclure à la causalité.
- Information source non validée : aucune inférence factuelle.

## Garde-fous
- Ne pas modifier V24–V61, M11–M14, C12, les bancs historiques, les sceaux D2/D2-ter, le comparateur, le schéma ou le journal de décisions D3-R.
- Ne pas modifier D2/H1 pour améliorer D5.
- Ne pas réutiliser le banc D5 VAL pour développer.
- Ne pas appeler une réussite de banc « intelligence générale » ni « validation indépendante ».
- Conserver les quatre décisions humaines en attente ; ne pas les résoudre automatiquement.

## Critère de sortie
D5 ne peut être déclaré validé que si les résultats sont reproductibles, les erreurs et refus sont publiés, le banc VAL est resté intact, et les transferts réussis sont distingués des cas non couverts. À défaut, publier un résultat partiel et continuer les corrections en DEV.
