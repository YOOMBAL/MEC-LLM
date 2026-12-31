# D5-P20 — importer un arbitrage humain E6 vers la supervision P17

## Objectif
Fermer prudemment la boucle : une décision E6 réellement appliquée par un décideur peut devenir un exemple supervisé P17. Un candidat ou une simple proposition ne suffit jamais.

## Conditions obligatoires
- La proposition P18 liée doit toujours être au statut proposee.
- Le résultat P19 doit être ancré et son fingerprint doit être présent dans la proposition.
- La décision E6 doit être de type correctif, au statut appliquee, avec un auteur humain déclaré.
- La décision doit référencer la proposition P18 dans ses liens.
- L'option doit être explicitement EQUIVALENT, DISTINCT ou ABSTENTION.
- Les deux preuves E6 doivent correspondre exactement aux extraits/localisateurs des observations P17.
- Le contexte E6 doit conserver les SHA-256 des extraits et le fingerprint P19.
- Les fichiers référencés par E6 doivent exister et leurs SHA-256 doivent être recalculés.

## Résultat
- EQUIVALENT / DISTINCT : crée une nouvelle entrée de supervision P17 dans E1; l'historique E6 est conservé et référencé.
- ABSTENTION : reste une décision humaine E6; aucun label P17 n'est créé.
- Réimport identique : idempotent, aucune copie supplémentaire.

## Limites
L'auteur E6 est une identité déclarée, non une signature cryptographique. Les empreintes prouvent l'intégrité des octets contrôlés, pas la vérité du contenu. Le label P17 reste une supervision humaine contextualisée, pas une loi universelle. Tests internes, non indépendants.

## Tests
python -m unittest discover -s RECHERCHE_D/d5_p20 -p "test_*.py" -v
