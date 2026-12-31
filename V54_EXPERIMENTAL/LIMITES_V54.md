# LIMITES — MEC-LLM V54

- La composition sémantique et la détection de portées emboîtées reposent sur des heuristiques déterministes et les primitives de `BASE_V53` : elles ne couvrent pas les structures syntaxiques arbitrairement profondes du français libre.
- Les 5 jeux aveugles multi-graines (`100/100`) testent la composition de portée (`TOTAL` vs `PAR_PERSONNE`) avec des gabarits contrôlés : ce score ne prouve pas une généralisation linguistique universelle.
- L'ablation de portée montre une différence réelle mais limitée (`4/4` vs `3/4`) sur le petit lot contrastif ; des jeux adversariaux plus vastes seraient nécessaires pour mesurer l'écart statistique à grande échelle.
- Évaluation externe par un tiers humain : **NON RÉALISÉE — PROTOCOLE PRÉPARÉ**.
