# D5-P06 — ontologie de types et héritage

Statut : prototype expérimental ; aucune validation indépendante.

P06 ajoute une taxonomie déclarative avec :
- héritage transitif et réflexif ;
- vérification de compatibilité d'une instance avec un rôle ;
- détection des cycles, parents absents et doublons ;
- calcul prudent du plus proche ancêtre commun ;
- statut INDETERMINE lorsque les types sont inconnus.

L'ontologie est fournie par le concepteur : elle n'est pas apprise ni découverte par le moteur. Une compatibilité taxonomique ne prouve pas qu'une entité joue réellement le rôle attendu dans une situation. Ce module n'est pas encore intégré au transfert P03/P04 ; il constitue une brique à évaluer avant intégration.

Exécution :
```powershell
python -m unittest discover -s RECHERCHE_D/d5_p06 -p "test_*.py" -v
```
