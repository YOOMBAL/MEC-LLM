# D5-P120 — Bootstrap par document pour la comparaison M/A

P120 estime l'incertitude en rééchantillonnant des documents entiers, pas des
phrases isolées. Les phrases d'un même document restent dans la même grappe.
Il fournit des intervalles percentiles à 95 % pour l'exactitude stricte M/A,
la différence M-A et les dimensions D1-D7 applicables.

API :

    from analyseur_bootstrap_documents import analyser_bootstrap_documents
    result = analyser_bootstrap_documents(rapport_p117, document_by_case,
                                          n_bootstrap=2000, seed=20270102)

Le mapping \`document_by_case\` doit provenir d'un registre de provenance réel.
Si un identifiant manque ou si un seul document est disponible, le statut est
NON_ESTIMABLE : aucune grappe n'est devinée.

Tests :

    python -m unittest discover -s RECHERCHE_D/d5_p120 -p "test_*.py" -v

Même avec plusieurs documents, le bootstrap ne prouve pas leur indépendance
éditoriale et ne compense pas un corpus biaisé. P120 ne remplace ni le
dépositaire indépendant ni le paquet VAL aveugle.
