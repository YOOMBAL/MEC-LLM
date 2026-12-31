# État du dépôt GitHub — 31 décembre 2026

Dépôt : https://github.com/YOOMBAL/MEC-LLM
Branche de travail : `dev/d5-abstraction`
Pull request : https://github.com/YOOMBAL/MEC-LLM/pull/1 (ouverte en brouillon, non fusionnée)

## Ce qui est effectivement présent sur GitHub

Le dépôt contient le socle documentaire (README et inventaire) ainsi que les fichiers d'audit et le prototype D5-P01 :
- `README.md`
- `INVENTAIRE_IMPORT_2026-12-31.md`
- `AUDIT_REPRISE_2026-12-31.md`
- `RECHERCHE_D/d5/PLAN_D5_P01.md`
- `RECHERCHE_D/d5/abstraction_d5.py`
- `RECHERCHE_D/d5/test_abstraction_d5.py`
- `RECHERCHE_D/d5/README_D5_P01.md`
- `RECHERCHE_D/d5/RAPPORT_D5_P01.md`

## Vérifications réellement exécutées dans cette session

| Suite | Résultat |
|---|---:|
| D4 | 11/11 PASS |
| e1 | 30/30 PASS |
| e2 | 58/58 PASS |
| e3 | 39/39 PASS |
| D5-P01 | 10/10 PASS |
| **Total** | **148/148 PASS** |

Les suites D4 et e1–e3 ont été lancées depuis une extraction temporaire de l'archive. D5-P01 a été récupéré depuis la branche GitHub et ses deux fichiers Python ont été exécutés dans un répertoire temporaire. Les sources de l'archive n'ont pas été modifiées.

Avertissements observés : des `ResourceWarning` signalent des fichiers JSON ouverts sans fermeture explicite dans certains tests e1/e3. Ils n'ont pas fait échouer les tests. Un avertissement externe d'initialisation du runtime tableur est également apparu au démarrage de Python.

## Ce qui n'est PAS encore fait

L'archive complète de 10 294 fichiers n'est pas encore importée dans le dépôt. Seuls l'inventaire et le sous-ensemble énuméré ci-dessus y sont actuellement suivis. Les versions V24–V61, les dossiers complets ESPACE_EXP_E et C12, les recherches D1–D4, les journaux, bases et sauvegardes ne doivent pas être considérés comme transférés.

Le blocage est technique : l'accès GitHub disponible ici permet les écritures de fichiers texte et la création de blobs/arborescences, mais ne fournit pas de transfert direct du fichier ZIP local vers GitHub. L'archive de 29,3 Mo ne peut donc pas être déclarée déposée. Il faudra effectuer un import Git contrôlé depuis une machine qui possède l'archive et l'accès Git au dépôt, ou disposer d'un mécanisme de transfert binaire adapté.

## Règles de sécurité de reprise

1. Ne pas fusionner la PR tant que l'import et la revue ne sont pas terminés.
2. Ne jamais écraser les historiques V24–V61, les bancs scellés, les journaux ou les sauvegardes.
3. Distinguer sources actives, copies de sauvegarde, bases de données et artefacts temporaires.
4. Ne pas nettoyer les doublons avant inventaire et décision documentée.
5. Conserver l'archive source et son SHA-256 comme référence d'intégrité.
