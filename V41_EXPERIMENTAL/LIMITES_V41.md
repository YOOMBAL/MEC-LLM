# LIMITES — MEC-LLM V41

1. Le prompt s'est interrompu à la section 9 (« Document B : La réunion a eu lieu mardi. ») ; les sections 1 à 9 ont été implémentées et testées.
2. Les relations de discours reposent sur des marqueurs explicites (pas de détection implicite d'ironie ou de causalité tacite).
3. La recherche multi-passages utilise un index lexical exact avec provenance `doc_id:P{p}:S{s}` ; la recherche sémantique vectorielle reste hors périmètre.
