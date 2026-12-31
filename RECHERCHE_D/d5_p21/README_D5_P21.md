# D5-P21 — correction traçable des arbitrages E6 vers P17

## Objectif
Permettre à un humain de corriger un ancien arbitrage sans contradiction silencieuse ni effacement de mémoire.

## Contrat
Une nouvelle décision E6 doit être :
- de type correctif et au statut appliquee;
- explicitement reliée à la proposition P18 et à la décision E6 précédente;
- conservée avec le même fingerprint P19;
- signée administrativement par un auteur humain déclaré;
- accompagnée des deux mêmes preuves et de fichiers dont les SHA-256 sont recalculés.

## Deux issues possibles
- EQUIVALENT / DISTINCT : P17 ajoute un nouveau jugement dont le champ remplace référence l'ancien jugement. L'historique E1 reste append-only; seul le nouveau label reste actif pour l'apprentissage.
- ABSTENTION : aucun label ABSTENTION n'est créé. L'ancien label P17 est réfuté dans E1 et sort de l'apprentissage actif, sans être supprimé.

## Idempotence
Un même arbitrage correctif ne peut pas ajouter plusieurs copies. Une abstention déjà appliquée ne réfute pas plusieurs fois le même label.

## Limites
L'auteur E6 est une identité déclarée, non authentifiée cryptographiquement. L'intégrité des extraits/fichiers ne démontre pas leur vérité. Les statuts E6 doivent résulter d'un processus humain réel; P21 ne simule pas l'approbation. Tests internes, non indépendants.

## Tests
python -m unittest discover -s RECHERCHE_D/d5_p21 -p "test_*.py" -v
