# D5-P03 — transfert explicite entre domaines

Statut : prototype expérimental initial ; non validé.

## Objectif

P03 ajoute une séparation explicite entre :
- un exemple source et ses faits ;
- un domaine cible et ses entités ;
- les correspondances de rôles source → cible ;
- le candidat de conclusion dans le domaine cible.

Contrairement à P02, P03 n'utilise pas les faits cibles comme s'ils étaient les prémisses source. Il vérifie les prémisses dans le domaine source, puis applique la conclusion uniquement après alignement explicite des entités source et cible.

## Fichiers

- `transfert_interdomaines_d5_p03.py` : contrat et moteur minimal.
- `test_transfert_interdomaines_d5_p03.py` : tests de correspondance, types, domaines, exceptions, prémisses et contre-exemples.

## Exécution

Depuis la racine du dépôt :

```powershell
python -m unittest discover -s RECHERCHE_D/d5_p03 -p "test_*.py" -v
```

La CI compile P02/P03, exécute les suites unitaires séparément et conserve le banc DEV P02.

## Limites

- Les correspondances de rôles sont fournies comme données d'entrée ; leur justification n'est pas évaluée sémantiquement.
- Les types sont comparés par égalité stricte.
- Les règles et prédicats sont symboliques ; aucun langage naturel n'est analysé.
- Les préconditions et exceptions sont des déclarations de l'appelant.
- Une sortie positive est toujours `CANDIDAT_A_VERIFIER`, jamais un fait validé.
- Aucun transfert général ni compréhension linguistique n'est démontré.

Ce P03 est une première architecture exécutable, pas un résultat scientifique final.
