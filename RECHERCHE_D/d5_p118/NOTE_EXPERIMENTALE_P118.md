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


## Intégration statistique P119

P118 appelle maintenant P119 à partir du seul rapport dimensionnel P117.
Le rapport statistique `analyse_statistique_M_A.json` est écrit à côté du
rapport D1-D7, et son empreinte SHA-256 est ajoutée au manifeste. Les statistiques
sont appariées et corrigées par Holm pour les comparaisons multiples disponibles.
Elles restent descriptives et ne corrigent pas la dépendance entre phrases d'un
même document ; aucune VAL indépendante n'a été ouverte.


P118 intègre également P120 : si les métadonnées de cas contiennent un
`document_id`, le mapping est transmis au bootstrap documentaire après le
scoring. Les identifiants documentaires ne sont pas transmis à M/A. Le rapport
`bootstrap_documentaire_M_A.json` et son empreinte sont ajoutés au manifeste.
En l'absence de provenance complète ou d'au moins deux documents, P120 renvoie
NON_ESTIMABLE plutôt que de traiter les phrases comme indépendantes.
