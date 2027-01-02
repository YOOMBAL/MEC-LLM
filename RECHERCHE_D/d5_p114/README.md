# D5-P114 — Porte de préparation VAL indépendante

P114 contrôle les prérequis déclaratifs d'une véritable campagne VAL :
minimum de 240 cas et 60 par strate, nouveauté des cas, contre-exemples,
annotations indépendantes, provenance/licences, dépositaire externe, gel des
systèmes B0/B1/B2/M/A et isolation de l'exécution.

La fonction `auditer_preparation` ne reçoit que des métadonnées de cas :
aucune phrase et aucun label VAL ne doivent figurer dans le catalogue.

Exécution :

    python -m unittest discover -s RECHERCHE_D/d5_p114 -p "test_*.py" -v

Le statut positif est `PRET_POUR_REVUE_HUMAINE_AVANT_VAL`, jamais une
autorisation d'ouvrir le paquet. La revue du dépositaire, les justificatifs et
l'isolation effective doivent être vérifiés séparément. Une attestation
déclarative ne prouve pas, à elle seule, l'indépendance réelle.

Les fixtures sont artificielles et servent uniquement aux tests du code.
