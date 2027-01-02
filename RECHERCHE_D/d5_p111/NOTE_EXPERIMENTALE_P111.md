# NOTE EXPÉRIMENTALE P111 — Évaluation comparative

Statut : infrastructure implémentée ; aucune validation linguistique réelle.

P111 évalue des prédictions déjà produites sur VALIDATION ou TEST. Il compare
les identifiants des cas, références et prédictions ; refuse les partitions
incorrectes, les doublons, les champs inattendus et les abstentions mal formées.

Les métriques distinguent couverture, exactitude sur cas couverts et exactitude
globale. Les abstentions sont exclues de la matrice de confusion, mais comptent
comme non correctes dans l'exactitude globale.

Un cas est lexicalement nouveau si sa clé P110 n'existe pas dans TRAIN. Ce
critère n'est pas une preuve de généralisation grammaticale. B2 est un système
de motifs symboliques explicitement fournis ; il ne s'agit pas d'une découverte
autonome de MEC-LLM.

Les tests automatisés utilisent des données synthétiques. Pour une expérience
réelle, un dépositaire indépendant doit garder les références, les prédictions
doivent être figées avant dévoilement, B2 doit être gelé et la provenance ainsi
que la licence des données doivent être vérifiées. P111 ne peut pas certifier
l'aveuglement d'un processus externe qui aurait déjà reçu les références.
