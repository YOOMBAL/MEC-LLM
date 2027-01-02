# D5-P104 — Diagnostic des limites de connaissance

## Objectif
Distinguer l'état des preuves fournies, les hypothèses, les contradictions et les décisions humaines, sans transformer un volume de preuves en vérité automatique.

## Contrat
Chaque proposition possède un identifiant, un énoncé, un statut épistémique fourni et une liste d'éléments. Chaque élément exige un identifiant, une référence, un groupe de source et une orientation POUR ou CONTRE. Les identifiants d'éléments doivent être uniques.

## Diagnostics
- `NON_ETABLIE` : aucun élément fourni.
- `FAIBLEMENT_ETAYEE` : éléments favorables dans un seul groupe déclaré.
- `ETAYEE_SANS_CONTRE_EXEMPLE_OBSERVE` : éléments favorables dans au moins deux groupes déclarés, sans élément contraire fourni.
- `CONTRADICTOIRE` : éléments favorables et contraires.
- `CONTREDITE_PAR_LES_ELEMENTS_FOURNIS` : éléments contraires seuls.
- `DECISION_HUMAINE_REQUISE` : le statut d'entrée est une décision humaine et doit rester traçable.

## Garde-fous
Les groupes distincts sont déclarés par l'appelant, pas authentifiés par P104. Le champ `independante` est conservé comme déclaration et n'est jamais considéré comme vérifié. Le module ne vérifie ni la qualité, ni l'authenticité, ni la pertinence des références. Il n'établit jamais la vérité objective, ne calcule pas de probabilité et ne promeut aucune hypothèse. Les preuves contradictoires restent visibles.

## Validation
Tests unitaires synthétiques couvrant les états, les entrées malformées, la non-modification de l'entrée et l'absence de promotion. Ces tests valident le logiciel, pas la validité empirique des propositions.

## Limites
P104 est un diagnostic de provenance et d'état de preuve, non un moteur de connaissance autonome. Une vraie validation exige des sources accessibles, indépendantes et évaluées par des humains ou des protocoles externes.
