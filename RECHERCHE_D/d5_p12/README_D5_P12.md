# D5-P12 — banc contrastif français

Ce banc contient 20 paires de définitions couvrant paraphrases proches, synonymies lexicalement éloignées, morphologie, négation, inversion des rôles, homonymie et faux amis.

## Protocole
- Le seuil et le nombre minimal de mots communs sont figés dans le JSON.
- Le banc vérifie la décision lexicale de P11 et compare aussi ces décisions à des étiquettes sémantiques de référence.
- Les faux positifs (P11 propose alors que l'étiquette est NON_EQUIVALENT) et les faux négatifs (P11 s'abstient alors que l'étiquette est EQUIVALENT) sont rapportés séparément.
- Les cas et les étiquettes ont été conçus dans le même cycle de développement : ce banc est interne, non indépendant. Il ne doit pas servir de preuve de performance générale.
- Le cas de polysemie/homonymie où les mots se recouvrent mais le sens diffère est volontairement conservé comme contre-exemple de la méthode lexicale.

Exécution : `python RECHERCHE_D/d5_p12/evaluer_banc_d5_p12.py`.
