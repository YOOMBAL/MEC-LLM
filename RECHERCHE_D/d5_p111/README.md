# D5-P111 — Évaluateur comparatif

P111 compare B0 (abstention), B1 (mémorisation lexicale exacte) et B2 (motifs
symboliques gelés) sur les mêmes cas VALIDATION ou TEST.

Depuis la racine du dépôt, exécuter :

    python -m unittest discover -s RECHERCHE_D/d5_p111 -p "test_*.py" -v

Intégration :

    from evaluateur_comparatif import comparer_systemes
    rapport = comparer_systemes(cas_validation, references_validation,
                                predictions_par_systeme, "VALIDATION", cas_train)

Les prédictions doivent être construites avant que les références ne soient
rendues accessibles. Couverture = couverts / total. Exactitude couverte =
corrects / couverts. Exactitude globale = corrects / total ; les abstentions
ne sont pas correctes. La nouveauté est définie uniquement par l'absence de la
clé lexicale exacte dans TRAIN : elle ne prouve pas une généralisation
grammaticale. P111 ne peut pas prouver qu'un adaptateur externe n'a jamais vu
les références. Les tests sont synthétiques et ne constituent pas une
découverte linguistique.
