# D5-P77 — Note expérimentale

Date : 2027-01-01

## Question

Les paires des classes distributionnelles apprises sur un TRAIN unique conservent-elles leurs profils contextuels dans plusieurs conditions TEST distinctes : vocabulaire de contexte modifié, phrases plus longues et constructions variées ?

## Protocole

P77 appelle P76 séparément pour chaque lot TEST, avec les mêmes paramètres d'induction P74 et le même TRAIN. Les classes sont donc gelées et leur empreinte TRAIN doit rester identique d'une condition à l'autre.

Les lots sont normalisés, dédupliqués et contrôlés pour exclure les phrases communes à TRAIN ou réutilisées entre conditions. Pour chaque condition, sont mesurés longueur, nouveauté lexicale, couverture des paires gelées, taux de transfert et résultat d'un contrôle permuté.

## Portée

Les fixtures illustrent les trois variations attendues, mais elles ont été conçues pour vérifier le logiciel. Elles ne constituent pas une expérience indépendante sur le français naturel. Les taux observés ne doivent pas être généralisés au-delà de ces lots artificiels.
