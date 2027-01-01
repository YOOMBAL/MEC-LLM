# D5-P90 — Sensibilité au retrait d'un document

## But
Mesurer si une comparaison P88 entre hypothèses dépend excessivement d'un document
d'évaluation. P90 retire chaque document une fois, puis reconstruit toute la chaîne
P89 sur le corpus réduit. Toutes les hypothèses partagent le même corpus dans chaque pli.

## Contrat
- Au moins trois documents avec identifiants uniques.
- Les rapports P83 restent figés : P90 ne réentraîne pas les hypothèses.
- Chaque pli conserve les empreintes du corpus réduit et du dossier P89.
- Les résultats sont agrégés par paire d'hypothèses.

## Statuts
- `DOMINATION_EXPLORATOIRE_STABLE` : la même hypothèse domine dans tous les plis.
- `NON_DEPARTAGE_STABLE` : aucun pli ne départage la paire.
- `RESULTAT_VARIABLE_SELON_DOCUMENT` : le résultat varie selon le document retiré.
- `DONNEES_INSUFFISANTES_SUR_AU_MOINS_UN_PLI` : au moins un pli ne permet pas une comparaison.

## Exécution
Depuis la racine du dépôt, avec les objets Python `hypotheses` et `documents_evaluation` :
```python
from RECHERCHE_D.d5_p90.sensibilite_documents import analyser_sensibilite_documents
rapport = analyser_sensibilite_documents(hypotheses, documents_evaluation)
```
Le dossier exporte les identifiants et empreintes, pas les textes sources.

## Limites
Les plis se chevauchent et ne sont pas des réplications indépendantes. Une stabilité
ne prouve ni la vérité, ni le sens, ni une compréhension autonome du français.
Les documents doivent être réellement indépendants et les hypothèses doivent avoir
été définies avant examen des résultats.
