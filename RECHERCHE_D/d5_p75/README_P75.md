# D5-P75 — Stabilité des classes distributionnelles

**Statut : banc de stabilité interne avec contrôle négatif par permutation ; aucune validation linguistique indépendante.**

## Objectif

P74 génère des classes distributionnelles candidates depuis TRAIN. P75 mesure si les mêmes paires de formes sont réinduites lorsque le mécanisme est exécuté séparément sur un lot TEST tenu à part.

Le module P75 ne transmet jamais TEST à l'inducteur TRAIN. Il lance deux inductions indépendantes, puis compare leurs paires. Les phrases doivent provenir de partitions établies au préalable au niveau du document, par exemple avec P71.

## Contrôle négatif

P75 construit un second jeu de contrôle en permutant déterministement l'ordre des tokens à l'intérieur de chaque phrase. Ce contrôle conserve le sac de mots de chaque phrase et sa longueur, mais détruit l'ordre local qui sert à former les profils.

Les classes sont induites séparément sur TRAIN permuté et TEST permuté. L'accord observé sur le corpus original est comparé à l'accord du contrôle permuté.

## Mesure

La mesure principale est le Jaccard entre les ensembles de paires contenues dans les classes TRAIN et TEST :

    |paires communes| / |paires présentes dans au moins une partition|

Le résultat distingue les paires stables, propres à TRAIN et propres à TEST. Si aucune paire candidate n'existe dans les deux ensembles, la mesure est \`null\` plutôt que 1.

## Exécution

    python -m unittest discover -s RECHERCHE_D/d5_p75 -p "test_*.py" -v

## Limites

Une stabilité supérieure au contrôle permuté indique que l'ordre contextuel contribue à reproduire les candidats sur ces partitions. Cela ne prouve pas que les groupes sont des noms, des verbes, des déterminants, des synonymes ou des unités sémantiques. Le contrôle par permutation n'est pas un test statistique complet et ne remplace pas un corpus externe indépendant, des annotations indépendantes ou une préinscription du protocole.
