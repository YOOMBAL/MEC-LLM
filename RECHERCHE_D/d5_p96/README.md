# D5-P96 — Induction contextuelle pondérée

Depuis la racine du dépôt :

    python -m unittest discover -s RECHERCHE_D/d5_p96 -p "test_*.py" -v

Exemple :

    from induction_contextes_ponderee import apprendre_contextes, proposer_paires

    modele = apprendre_contextes(phrases_train, rayon=2, support_minimal=2)
    candidats = proposer_paires(modele, seuil_cosinus=0.55)

L'inducteur ne reçoit que les phrases TRAIN brutes. Les sorties sont des paires de similarité contextuelle non validées. Ne pas interpréter ces propositions comme des POS, des sens ou des règles grammaticales.
