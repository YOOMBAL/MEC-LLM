# D5-P99 — composition multi-relations

P99 prolonge le graphe P98 en chemins simples multi-arêtes. Il exige des témoins
disjoints, exclut les relations directes déjà présentes dans TRAIN, puis évalue
la relation directe entre extrémités sur TEST gelé.

Depuis la racine :

    python -m unittest discover -s RECHERCHE_D/d5_p99 -p "test_*.py" -v

Résultats candidats uniquement ; aucune règle linguistique n'est validée.
