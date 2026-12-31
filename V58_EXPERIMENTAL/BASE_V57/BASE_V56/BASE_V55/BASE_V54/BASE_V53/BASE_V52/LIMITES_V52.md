# LIMITES — MEC-LLM V52

- L'analyse linguistique (`M01`), l'identification des intentions (`M02`) et l'extraction des contraintes (`M03`) reposent sur des règles déterministes et ne couvrent pas tout le français naturel.
- Les formulations avec variantes syntaxiques non prévues (ex. *« un maximum de 20 euros »* vs *« maximum 20 euros »*) provoquent un échec d'extraction documenté dans les tests aveugles (`B1`, `B2`, `C4` : `12/15`).
- La résolution arithmétique ne traite pas la conversion automatique d'unités hétérogènes (abstention `AMBIGU_UNITES`).
- La coréférence (`M01`) détecte les pronoms mais ne réalise pas encore de résolution anaphorique générale multi-phrases.
- Évaluation externe par un tiers humain : **NON RÉALISÉE — PROTOCOLE PRÉPARÉ**.
