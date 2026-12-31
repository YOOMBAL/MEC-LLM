# D5-P05 — traçabilité documentaire des preuves

Statut : prototype expérimental ; aucune validation indépendante.

P05 vérifie :
- présence de pièces pour les sources de règle, les faits utilisés et les justifications des correspondances de rôles ;
- unicité des identifiants ;
- nature et domaine déclarés (source de règle, fait source ou correspondance cible) ;
- présence d'un extrait et d'un localisateur ;
- concordance de l'empreinte SHA-256 recalculée sur l'extrait UTF-8.

Une pièce valide signifie seulement que l'extrait fourni n'a pas changé depuis le calcul de son empreinte et qu'il est localisable selon les métadonnées fournies. Cela ne prouve ni l'authenticité du document original, ni la pertinence sémantique de l'extrait, ni la vérité de l'assertion. Toute conclusion demeure `CANDIDAT_A_VERIFIER`.

Exécution :
```powershell
python -m unittest discover -s RECHERCHE_D/d5_p05 -p "test_*.py" -v
```
