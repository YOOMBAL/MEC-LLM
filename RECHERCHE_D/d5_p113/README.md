# D5-P113 — Incertitude et comparaison appariée

P113 ajoute des intervalles de Wilson à 95 % pour la couverture, l'exactitude
globale et l'exactitude sur les cas couverts. Il compare aussi les systèmes
deux à deux avec le test exact bilatéral de McNemar sur les mêmes cas.

Exécution :

    python -m unittest discover -s RECHERCHE_D/d5_p113 -p "test_*.py" -v

Les abstentions sont considérées comme non correctes pour la comparaison
appariée. Les intervalles ne tiennent pas compte d'une dépendance entre
phrases issues d'un même document. Aucune correction des comparaisons
multiples n'est appliquée. Les tests sont synthétiques : ces statistiques
ne transforment pas un micro-jeu artificiel en preuve linguistique.
