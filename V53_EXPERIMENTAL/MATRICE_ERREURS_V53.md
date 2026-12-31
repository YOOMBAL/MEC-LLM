# MATRICE D'ERREURS — MEC-LLM V53 (historique conservé)

- **V52 M05 (bug historique conservé)** : `OMISSION_QUANTITE` sur suites sans unité (`T11.01`–`T11.10`, première passe V52 `110/120`, corrigé dans V52 avec exception documentée pour `PREDIRE`).
- **V52 M03 (échecs aveugles conservés)** : `B1`, `B2`, `C4` (`12/15` en V52) causés par la préposition `de` dans *« maximum de 20 euros »* / *« minimum de 10 euros »*.
- **V53** : les 3 cas historiques (`B1`, `B2`, `C4`) passent en régression (`S11.01`–`S11.03`), et les **150 cas aveugles** (`A=50/50`, `B=50/50`, `C=50/50`) passent avec 0 échec sur le périmètre testé.
