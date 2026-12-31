# D5-P07 — intégration contrôlée de l'ontologie au transfert

P07 relie la taxonomie explicite P06 au transfert source-cible P03.

## Contrat
- Les faits source sont unifiés avec les prémisses en acceptant seulement les sous-types déclarés par P06.
- Les faits utilisés doivent être distincts, sourcés et au statut `hypothese` ou `validee`.
- Chaque correspondance doit identifier les types concrets réellement déclarés pour la source et la cible.
- Les deux types concrets doivent être assignables au type de rôle de la règle.
- Les correspondances manquantes donnent `INDETERMINE`; les collisions de cible donnent `AMBIGUE`.
- Les types sont normalisés uniquement dans des copies en mémoire, pour déléguer ensuite à P03.
- P03 conserve les contrôles de domaines, préconditions, exceptions et contre-exemples.
- Un succès reste `CANDIDAT_A_VERIFIER`.

## Limites
L'ontologie est fournie manuellement. P07 ne découvre ni les types ni les correspondances. La compatibilité taxonomique ne prouve pas l'équivalence fonctionnelle ou causale des rôles. Les tests sont internes et co-conçus, pas indépendants. Aucun résultat ne démontre la compréhension du français ou une intelligence générale.
