# NOTE EXPÉRIMENTALE P112 — Lanceur de campagne

**Statut :** orchestration technique implémentée ; aucune découverte linguistique.

P112 fournit une séquence d'exécution où les fichiers TRAIN et surfaces sont
lus séparément du fichier de références. Les adaptateurs B0/B1 et, si fourni,
B2 génèrent leurs prédictions. Celles-ci sont écrites dans des fichiers JSONL
et hachées avant l'ouverture du fichier des références. P111 est ensuite appelé
pour calculer les mesures communes.

Le manifeste conserve les empreintes SHA-256 des fichiers et des prédictions,
la partition et l'ordre des étapes. En cas de références incohérentes, les
prédictions déjà produites restent disponibles pour audit.

Les tests sont synthétiques. L'ordre d'exécution réduit le risque de fuite dans
ce lanceur, mais ne prouve pas l'aveuglement d'un dépositaire ou d'un opérateur
externe. Aucun corpus réel n'est intégré et aucune performance linguistique
n'est revendiquée.


## Intégration P113

Le lanceur P112 appelle maintenant P113 après avoir produit les prédictions et
lu le fichier des références, puis écrit `analyse_statistique.json` à côté du
rapport P111. Le manifeste conserve les empreintes SHA-256 des deux rapports.
Cette intégration automatise les statistiques ; elle ne change pas le statut
scientifique des exemples synthétiques.
