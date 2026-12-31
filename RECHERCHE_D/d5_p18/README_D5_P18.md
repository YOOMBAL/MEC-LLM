# D5-P18 — orchestration C12 / P17 / E6

## But
Relier la réponse du moteur cognitif C12, l'évaluation contrastive P17 et le registre de décisions humaines E6, sans remplacer les moteurs ni les mémoires historiques.

## Flux
1. C12 reçoit une situation structurée typée et produit sa réponse ainsi que sa trace, selon les règles déjà déclarées.
2. P17 évalue une paire de relations par rapport aux seuls jugements humains actifs conservés dans E1 et retrouvés via E7.
3. Si P17 répond REFUS pour incompatibilité structurelle, aucun arbitrage sémantique n'est ouvert.
4. Pour un candidat, une ambiguïté ou une information insuffisante, E6 crée une proposition à l'attention du décideur.
5. La proposition E6 présente EQUIVALENT, DISTINCT et ABSTENTION, avec les références E1 consultées et une empreinte de contexte.
6. Une répétition exacte réutilise la proposition E6 ouverte et évite les doublons.

## Garde-fous
- E1, E6, E7 et C12 doivent partager les mêmes instances de mémoire; E7 est construit au-dessus de ce même E1.
- E6 reste en statut proposee. Aucune option n'est sélectionnée et aucune décision appliquée n'est créée.
- Une proposition E6 est stockée dans E1 avec statut d'entrée hypothese; P17 ne la considère pas comme une étiquette humaine.
- Les décisions et refus restent du ressort du décideur humain.
- Les composants C12, E1, E2, E6 et E7 restent inchangés.

## Tests
python -m unittest discover -s RECHERCHE_D/d5_p18 -p "test_*.py" -v

Tests internes, non indépendants. P18 relie des API existantes; il ne prouve ni compréhension autonome du français ni intelligence générale.
