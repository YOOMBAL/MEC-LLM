# D5-P10 — ancrage explicite des relations

P10 complète P09. Un alignement d'entités par voisinages typés ne suffit plus : chaque prédicat des prémisses source doit disposer d'un contrat déclarant le prédicat cible correspondant, la permutation des arguments et une justification, un extrait et un localisateur pour chacun des deux domaines.

## Contrat
- Un contrat unique par prédicat source.
- La permutation des arguments doit être bijective et de la bonne arité.
- Une justification, un extrait et un localisateur sont obligatoires.
- Le fait cible correspondant doit être présent avec les entités alignées et l'ordre exact déclaré.
- Une relation cible absente ou non conforme produit INDETERMINE; contrat mal formé ou doublonné produit REFUS.
- Le succès reste CANDIDAT_A_VERIFIER.

## Limites
Le contrat de correspondance des prédicats est fourni par un opérateur; P10 ne l'apprend pas et ne vérifie pas la vérité de l'extrait. L'existence d'un fait cible ne prouve pas que le sens des deux prédicats est équivalent. Le contrôle d'intégrité documentaire P05 peut compléter ce module, sans authentifier à lui seul la source originale. Tests internes, non indépendants.
