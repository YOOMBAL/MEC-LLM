# NOTE EXPÉRIMENTALE P116 — Ablation M13 dans le pipeline M14

**Statut :** contrôle négatif technique implémenté ; aucune VAL indépendante.

P116 définit le système A comme une version du pipeline V61 où les annotations
morphologiques verbales de M13 sont retirées avant l'appel à M14. Les surfaces
textuelles restent identiques ; l'ablation retire les champs de morphologie
verbale et la liste de verbes conjugués produits par M13. M14 garde ses
heuristiques propres.

Un micro-test interne avec « Mamadou dort. » vérifie que M complet identifie
\`dormir\` alors que A ne reçoit plus l'annotation M13 correspondante et perd
cette identification. Ce résultat est une vérification de la construction de
l'ablation, pas une preuve de validité linguistique générale.

Les entrées et références sont séparées comme dans P56. Les références ne sont
jamais lues par P116. Les sorties suivent le même contrat JSONL que P115.
Aucune règle activée n'est inventée ; les identifiants de règles restent vides.

L'ablation ne retire pas tous les mécanismes possibles de reconnaissance
verbale : les heuristiques internes M14 restent actives. Le rapport doit donc
être nommé précisément « ablation des annotations morphologiques M13 » et
non « système sans morphologie ».
