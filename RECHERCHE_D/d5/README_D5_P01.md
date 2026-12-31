# D5-P01 — abstraction typée

Prototype expérimental initial : unification exacte de prédicats et d'arguments typés. Il ne réalise pas encore une abstraction sémantique ouverte ni une validation de vérité.

## Contrat
Variables typées ; prémisses et conclusion en atomes ; domaine explicite ; préconditions et exceptions ; provenance obligatoire ; liaison cohérente des variables. Toute sortie est une candidate au statut `hypothese`, confiance plafonnée à 0,4.

## Refus
Domaine hors validité, condition manquante, exception active, prémisse absente, prédicat non identique ou type incompatible.

## Limites
Les prédicats doivent être identiques ; synonymie/paraphrase et sous-typage ne sont pas gérés. Les domaines valides sont déclaratifs et non des preuves. Les statuts d'entrée sont fournis par l'appelant et ne sont pas vérifiés par ce module. Pas de LLM.

## Test
`python -m unittest -v`
