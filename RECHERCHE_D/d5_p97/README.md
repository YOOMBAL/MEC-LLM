# D5-P97 — Relations candidates entre formes

Depuis la racine du dépôt :

    python -m unittest discover -s RECHERCHE_D/d5_p97 -p "test_*.py" -v

Exemple :

    from relations_cadres import apprendre_cadres, proposer_relations, evaluer_transfert_cadres

    modele = apprendre_cadres(phrases_train, rayon=1)
    relations = proposer_relations(modele, cadres_communs_minimaux=2)
    rapport = evaluer_transfert_cadres(modele, phrases_test)

P97 produit des relations de co-occupation de cadres non validées. Le TEST sert uniquement à mesurer leur réapparition.
