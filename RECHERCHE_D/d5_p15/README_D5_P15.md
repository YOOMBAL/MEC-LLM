# D5-P15 — apprentissage contrastif incrémental

P15 introduit une mémoire d'exemples contrastifs validés par un décideur humain. MEC-LLM peut comparer une nouvelle paire de relations aux exemples retenus, proposer une décision candidate, conserver les contre-exemples et intégrer une correction sans effacer l'historique.

## Ce que le prototype fait
- mémorise des décisions EQUIVALENT / DISTINCT avec décideur, justification, référence et preuves des observations;
- contrôle l'intégrité SHA-256 des extraits fournis;
- compare définitions, contextes, rôles, types par rôle et polarité;
- abstient si les exemples sont trop éloignés ou si les preuves positives et négatives se concurrencent;
- conserve les anciennes décisions et exige un lien explicite `remplace` pour toute correction;
- produit une empreinte déterministe de toute la mémoire.

## Ce qu'il ne fait pas
- Il n'apprend pas le sens sans exemples étiquetés par un humain.
- Les caractéristiques sont symboliques et lexicales; pas de modèle linguistique, lemmatisation, désambiguïsation ni compréhension causale.
- Les SHA-256 garantissent seulement l'intégrité des extraits reçus, pas l'authenticité ou la vérité des sources.
- Les seuils sont heuristiques et n'ont pas été validés indépendamment.
- Une sortie `CANDIDAT_A_VERIFIER` n'est jamais une vérité ni un fait.

## Tests
`python -m unittest discover -s RECHERCHE_D/d5_p15 -p "test_*.py" -v`

Tests internes de développement, non indépendants.
