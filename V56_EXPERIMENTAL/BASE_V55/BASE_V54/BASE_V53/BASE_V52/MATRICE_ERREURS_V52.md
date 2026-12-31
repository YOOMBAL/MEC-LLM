# MATRICE D'ERREURS — MEC-LLM V52

| Étape | Erreur observée | Cas | Cause racine | Statut |
|---|---|---|---|---|
| M05 Fidélité sémantique | `OMISSION_QUANTITE` sur suites numériques sans unité | `T11.01`–`T11.10` (première passe : `110/120`) | `verifier_fidelite` exigeait une unité pour chaque nombre | Corrigé (exception documentée pour `PREDIRE`) → `120/120` |
| M03 Extraction des contraintes | Contrainte `maximum de` / `minimum de` non extraite | Jeux aveugles `B1`, `B2`, `C4` (`12/15`) | Motif regex attendait `maximum 20` sans préposition `de` | **Conservé non patché** pour préserver l'intégrité du test aveugle |
