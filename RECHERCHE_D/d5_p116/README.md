# D5-P116 — Ablation ciblée de la morphologie M13 (système A)

P116 fournit le système A exigé par le protocole D5-P56. Il réutilise M13 et
M14 V61, mais retire du résultat M13 les annotations verbales avant de passer
la structure à M14.

## Définition exacte de l'ablation

Pour chaque token identifié comme forme verbale par M13, l'ablation retire
\`forme_verbale\`, \`forme_verbale_ambigue\`, les traits de lemme/temps/personne,
et remplace la catégorie probable \`forme_verbale\` par \`inconnu\`. La liste
synthétique \`formes_verbales_conjuguees\` est également vidée.

Les formes de surface restent présentes. Les heuristiques internes de M14 et
ses listes restent actives. Cette ablation mesure donc la contribution des
annotations morphologiques M13 dans le pipeline actuel ; elle ne désactive pas
tout mécanisme verbal du système.

## Exécution

    python RECHERCHE_D/d5_p116/adaptateur_ablation_morphologie_v61.py --self-check

Commande du système A pour le harnais P56 :

    ["python", "/chemin/absolu/MEC-LLM/RECHERCHE_D/d5_p116/adaptateur_ablation_morphologie_v61.py"]

Tests :

    python -m unittest discover -s RECHERCHE_D/d5_p116 -p "test_*.py" -v

## Interprétation

Comparer M (P115) et A (P116) sur les mêmes cas, mêmes références et même
protocole. Une différence mesure la sensibilité à cette source d'annotations.
Elle ne prouve pas à elle seule que la morphologie M13 est correcte, acquise
par apprentissage, ou généralisable à l'ensemble du français.
