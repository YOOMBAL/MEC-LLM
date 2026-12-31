# D5-P04 — résolution prudente des correspondances

Statut : prototype expérimental ; aucune validation indépendante.

P04 ajoute une étape de résolution avant le transfert P03 :
- zéro correspondance pour un rôle requis → `INDETERMINE` ;
- plusieurs cibles distinctes pour un rôle → `AMBIGUE` ;
- propositions dupliquées → `REFUS` ;
- deux rôles source fusionnés vers une même cible → `AMBIGUE` ;
- mapping unique → contrôle final par P03.

Un résultat positif reste `CANDIDAT_A_VERIFIER`. P04 ne déduit pas les rôles depuis le langage naturel et ne vérifie pas le sens des justifications. Les tests sont internes, construits avec le prototype, et non indépendants.

Exécution :
```powershell
python -m unittest discover -s RECHERCHE_D/d5_p04 -p "test_*.py" -v
```
