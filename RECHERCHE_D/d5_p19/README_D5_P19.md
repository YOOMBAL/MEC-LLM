# D5-P19 — ancrage explicite des relations dans C12

## Problème visé
P18 orchestre C12 et P17, mais ses deux observations relationnelles pouvaient être fournies séparément de la situation C12. Sans liaison explicite, un résultat P17 pouvait être présenté à tort comme directement issu de cette situation.

## Contrat P19
L'opérateur doit désigner :
- le fragment exact de C12 qui ancre la relation source;
- le fragment exact qui ancre la relation cible;
- une justification du lien déclaré.

P19 vérifie que les deux fragments existent exactement dans les prédicats situés de la situation C12, que leurs noms de prédicats correspondent aux observations P17 et que leur arité correspond au nombre de rôles déclarés.

Un fragment ne peut pas ancrer les deux côtés. Un ancrage différent ne peut pas réaffecter une proposition E6 déjà enregistrée : l'historique reste inchangé et la nouvelle demande est refusée.

## Ce que P19 ne prouve pas
La présence textuelle du fragment, l'égalité du nom de prédicat et l'arité ne prouvent pas que l'interprétation sémantique est correcte. La justification reste déclarée par l'opérateur et n'est pas validée comme vérité. P19 ne déduit pas automatiquement les rôles ni le sens.

## Effet sur E6
Après validation structurelle, P19 appelle P18 et ajoute les fragments et la justification à l'historique de la proposition E6. E6 reste au statut proposee; aucune option n'est choisie automatiquement.

## Tests
python -m unittest discover -s RECHERCHE_D/d5_p19 -p "test_*.py" -v

Tests internes, adversariaux mais non indépendants.
