# NOTE EXPÉRIMENTALE P118 — Campagne appariée M/A

**Statut :** orchestration M/A intégrée et testée ; aucun essai VAL indépendant.

P118 exécute le véritable adaptateur M de P115 et l'ablation A de P116 sur le
même fichier de cas. Les prédictions des deux systèmes sont écrites et hachées
avant l'ouverture du fichier de références. Le scorer dimensionnel P117 est
appelé ensuite, et le rapport contient des résultats D1-D7 et une comparaison
appariée des décisions de M et A.

Le manifeste conserve les empreintes SHA-256 des données, des scripts M/A, des
prédictions et du rapport. Le fichier de références n'est jamais transmis aux
adaptateurs ; l'interface d'entrée filtre aussi la catégorie expérimentale.

P118 utilise des sous-processus et des répertoires temporaires séparés, mais
ne désactive pas le réseau. Il ne constitue donc pas le sandbox d'évaluation
externe décrit dans P56. Le paquet VAL doit rester fermé tant qu'une isolation
OS/réseau indépendante et un dépositaire n'ont pas été mis en place.

Le test d'intégration utilise une phrase synthétique connue. La différence M/A
mesurée sur ce contrôle montre seulement que l'ablation est techniquement
active ; elle ne prouve pas une généralisation grammaticale.
