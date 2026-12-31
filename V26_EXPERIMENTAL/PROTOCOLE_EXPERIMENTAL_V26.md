# PROTOCOLE EXPÉRIMENTAL — MEC-LLM V26

## Séparation des expériences
- **Expérience A** : acquisition de lexique polysémique (`avocat` métier vs fruit), doublons, entrées incomplètes, statuts invalides, hypothèses explicites et contradictions directes.
- **Expérience B** : analyse de 7 phrases françaises inédites évaluées contre une référence indépendante.
- **Expérience C** : 7 questions couvrant accès direct, relation simple, multi-sauts, négation bloquée (F1), contradiction, ambiguïté polysémique et information inconnue.
- **Expérience D** :
  1. Apprentissage.
  2. Fermeture de la mémoire (snapshot des identifiants).
  3. Prédictions sur requêtes inédites sans accès aux vérités.
  4. Scellement SHA-256 des prédictions.
  5. Révélation des vérités de référence.
  6. Calcul des métriques (précision, rappel, taux d'abstention, taux de fausses déductions).
  7. Vérification d'invariance par permutation de l'ordre des faits.
- **Expérience E** : audit négatif d'une preuve inventée (règle inconnue + prémisse absente).

## Critères de stabilité
3 cycles finaux indépendants sans nouvelle anomalie (`17/17` V26 + `27/27` non-régression V25.1).
