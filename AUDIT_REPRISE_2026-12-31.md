# Audit de reprise MEC-LLM — 31 décembre 2026

## Source examinée
- Archive : `MEC-LLM_win_2026-12-31.zip`
- SHA-256 : `ff8bd994bd18a8dc6cb350e866ab1ba153f1c28b6c3224eae843d5fa902cd052`
- 10 294 fichiers ; 117 301 620 octets décompressés ; 29 346 291 octets compressés.
- Arborescences détectées : V24–V61, ESPACE_EXP_E, C12_EXPERIMENTAL, RECHERCHE_D, état de reprise et journal.

## Vérifications ré-exécutées depuis l'archive
Les scripts ont été extraits dans un répertoire temporaire de travail. Les fichiers de l'archive n'ont pas été modifiés.

| Suite | Résultat |
|---|---:|
| D4 — acquisition | 11/11 PASS |
| e1 — mémoire | 30/30 PASS |
| e2 — relations typées | 58/58 PASS |
| e3 — questions/hypothèses | 39/39 PASS |
| **Total de ces quatre suites** | **138/138 PASS** |

Avertissements non bloquants observés : plusieurs `ResourceWarning` de fichiers JSON ouverts sans fermeture explicite dans les modules/tests e1/e3. Ils n'ont pas fait échouer les suites. Un avertissement d'initialisation d'un runtime tableur est apparu au démarrage de Python, sans incidence sur les résultats.

## Portée exacte
- Ces tests ont été ré-exécutés dans l'environnement d'exécution de cette session, sur les fichiers de l'archive.
- Ils ne constituent pas une validation indépendante du projet ni une reproduction de tous les résultats historiques.
- Les suites e4–e7, C12, D2/D2-ter et D3 n'ont pas été ré-exécutées dans cet audit.
- Les résultats rapportés dans les documents historiques restent des résultats rapportés tant qu'ils ne sont pas ré-exécutés ici.

## Décision de reprise
La prochaine tâche active est D5 — abstraction et transfert structurel. Les versions historiques et les bancs scellés restent en lecture seule. Les nouvelles expérimentations seront placées dans `RECHERCHE_D/d5/` sur une branche dédiée.
