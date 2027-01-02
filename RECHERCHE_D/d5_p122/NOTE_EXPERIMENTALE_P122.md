# Note expérimentale P122

P122 introduit une voie d'exécution système fondée sur bubblewrap : namespaces
isolés, root filesystem en lecture seule, /tmp temporaire et répertoire de
travail monté en écriture. Le constructeur n'est pas une preuve d'exécution :
la commande doit être effectivement lancée avec succès par P118.

Limites : Linux/bubblewrap requis ; l'activation dépend des permissions du
noyau et de l'hôte. Ce mécanisme ne prouve pas à lui seul l'absence de tous
canaux auxiliaires, l'intégrité des références ou l'indépendance scientifique
d'une VAL. Les tests unitaires ne prétendent pas exécuter un sandbox réel.
