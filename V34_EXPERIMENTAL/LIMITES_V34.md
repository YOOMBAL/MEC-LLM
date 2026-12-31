# LIMITES — MEC-LLM V34

1. Les environnements de test sont des simulations déterministes simplifiées (pas d'aléa physique continu).
2. Les stratégies de décision (`equilibre`, `glouton_cout`, `glouton_rapide`) sont heuristiques et locales (pas de recherche arborescente profonde multi-étapes).
3. La révision de modèle signale l'écart (`A_VERIFIER`) sans encore ré-apprendre automatiquement une nouvelle loi causale complète.
4. Ce système ne démontre pas une intelligence générale ni une autonomie ouverte hors périmètre simulé.
