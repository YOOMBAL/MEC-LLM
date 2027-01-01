# D5-P76 — Transfert de classes gelées vers TEST

**Statut : mesure de transfert sur texte tenu à part ; aucune validation linguistique externe.**

## Différence avec P75

P75 mesure si une induction indépendante sur TEST retrouve des paires semblables à celles de TRAIN. P76 va plus loin : les classes apprises par P74 sur TRAIN sont gelées, et aucune classe n'est apprise sur TEST.

Le système prend les paires internes aux classes TRAIN comme hypothèses à éprouver. Il construit seulement les profils de contextes du TEST et mesure, paire par paire, si les contextes restent assez proches.

## Protocole

1. Normaliser et dédupliquer TRAIN et TEST séparément.
2. Refuser toute phrase normalisée commune entre les partitions.
3. Induire les classes une seule fois depuis TRAIN via P74.
4. Geler les classes et les paires internes.
5. Construire les profils gauche/droite du TEST sans appeler l'inducteur de classes sur TEST.
6. Calculer, pour chaque paire apprise, son Jaccard TEST et le nombre de contextes communs.
7. Marquer les formes absentes du TEST comme non couvertes.
8. Créer un contrôle négatif en permutant l'ordre des mots dans les phrases TEST, sans modifier TRAIN.
9. Comparer les taux de transfert observés et permutés.

## Mesures

- Taux de transfert : proportion des paires TRAIN couvertes par TEST dont la similarité et le nombre de contextes communs dépassent les seuils préenregistrés.
- Jaccard TEST moyen des paires couvertes.
- Taux de transfert du contrôle permuté.
- Écart entre le taux observé et le contrôle.
- Empreintes des partitions et graine de permutation.

## Exécution

    python -m unittest discover -s RECHERCHE_D/d5_p76 -p "test_*.py" -v

## Limites

Le transfert montre uniquement que les profils contextuels des formes d'une classe candidate demeurent proches sur les phrases observées. Il ne prouve pas une catégorie grammaticale, une fonction syntaxique ni une signification. Les fixtures restent artificielles ; il faudra réexécuter le protocole sur des documents externes autorisés, indépendants et suffisamment diversifiés.
