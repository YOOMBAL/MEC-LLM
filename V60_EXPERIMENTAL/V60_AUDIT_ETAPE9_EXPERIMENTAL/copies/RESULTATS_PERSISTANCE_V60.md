# V60 — Étape 9 (mission §9) : persistance sur 12 cycles

**Protocole** : `scripts/mec_persistance_v60.py` (run final 2026-12-29T02:42:11Z, banc remis à
zéro à chaque exécution, re-gel avant run). Mémoire réelle M03 (SQLite + export JSON +
manifeste) dans `memoire_persistante_p9/`. Chaque cycle : ouverture → intégrité → **rappel des
acquis** → **réutilisation dans le raisonnement** (M06 : créatures apprises aux cycles
antérieurs, dose vs seuil 10 mg/kg) → apprentissage → sauvegarde → fermeture propre.

**Mesures d'apprentissage = rappel + réutilisation. La volumétrie est relevée à titre
informatif UNIQUEMENT et n'est pas présentée comme preuve d'apprentissage.**

## Résultats globaux

| Mesure | Résultat | Dénominateur |
|---|---|---|
| Rappel des acquis (tous cycles cumulés) | **124/124 (100 %)** | connaissances devant survivre, vérifiées par `obtenir(id)` à chaque réouverture |
| Réutilisation effective (dérivation M06 sur acquis antérieurs) | **61/61 (100 %)** | questions inter-cycles tentées (les 5 du cycle 6 post-restauration comptées séparément : 5/5) |
| Doublons de contenu signalés sans 2ᵉ ligne | 37/37 | cycles 3 (6), 8 (14), 11 (17) ; volumétrie stable à chaque fois |
| Doublon d'identifiant rejeté | oui | exception `DoublonIdentifiant` (cycle 3) |
| Intégrité finale | ok | `verifier_integrite()` du cycle 12 |

## Événements adversariales (tous détectés, tous résolus)

| Cycle | Événement | Détection | Résolution | Effet mesuré |
|---|---|---|---|---|
| 4 | **SIGKILL** du processus écrivain (sans fermeture) | `CONTENU_MODIFIE_DEPUIS_MANIFESTE` (intégrité False) | resynchronisation du manifeste à la fermeture de rattrapage | 2/2 faits committés survivants ; rappel 100 % ; réutil. 3/3 |
| 6 | **Corruption silencieuse de l'export** (512 octets nuls à l'offset 4096) | `EXPORT_ALTERE_SUR_DISQUE` | `restaurer_sauvegarde(cycle 5)` vérifiée | rappel 100 % ; réutil. post-restauration 5/5 |
| 7 | **Restauration ANCIENNE** (rewind volontaire au cycle 3) | 5 acquis réellement perdus (constatés) | reprise contrôlée : ré-apprentissage tracé des 5 | rappel 100 % après reprise ; réutil. 6/6 |
| 9 | **Source disparue** (fichier d'observation supprimé après apprentissage) | — (vérification) | le fait reste en mémoire | fait conservé, provenance `fichier:source_c9.txt` intacte |
| 10 | **Corruption de la base SQLite** (512 octets nuls à l'offset 8192) | `OUVERTURE_IMPOSSIBLE: database disk image is malformed` | restauration de secours au niveau fichier depuis la sauvegarde vérifiée du cycle 9, puis réouverture | intégrité ok ; rappel 100 % ; réutil. 9/9 |

## Métriques par cycle (rappel % / réutilisation)

| Cycle | Événement | Rappel | Réutilisation |
|---|---|---|---|
| 1 | fondation (faits + règles R1-AV/R2-AV) | 100 % (3/3) | — |
| 2 | + chaîne Bruna | 100 % (6/6) | 1/1 |
| 3 | + Colim ; doublons 6/6 ; même-id rejeté | 100 % (8/8) | 2/2 |
| 4 | SIGKILL | 100 % (10/10) | 3/3 |
| 5 | + Elik | 100 % (12/12) | 4/4 |
| 6 | corruption export → restauration cycle 5 | 100 % (12/12) | 5/5 |
| 7 | restauration ancienne cycle 3 → reprise contrôlée | 100 % (19/19) | 6/6 |
| 8 | + Piko ; doublons 14/14 | 100 % (20/20) | 7/7 |
| 9 | + Nova ; source disparue | 100 % (21/21) | 8/8 |
| 10 | corruption base → restauration secours | 100 % (21/21) | 9/9 |
| 11 | + Loto ; doublons 17/17 | 100 % (23/23) | 10/10 |
| 12 | + Mira ; bilan final | 100 % (24/24) | 11/11 |

Cumuls : rappel 124/124 ; réutilisation 61/61 (hors cycle 6 : 5/5 comptés dans son propre
cycle). 11 créatures dérivées correctement au cycle 12 (6 OUI, 5 NON quantitatif prouvé).

## Limites déclarées

- 12 cycles sur un banc reproductible : cela prouve la robustesse de M03 sur ces scénarios ;
  ce n'est pas une garantie sur tout environnement (petit échantillon ≠ garantie générale).
- La reprise contrôlée du cycle 7 ré-apprend des faits identiques : les nouveaux identifiants
  (suffixe de reprise) tracent l'historique de perte — aucun fait n'est dupliqué en contenu.
- Tests internes V60 (Arena AI) ; la volumétrie finale (~25 connaissances) n'a JAMAIS été
  utilisée comme preuve : seuls rappel et réutilisation comptent.

Artéfacts : `rapports/RESULTATS_PERSISTANCE_V60.json` (métriques complètes par cycle),
`memoire_persistante_p9/`, `sauvegardes/p9_cycle1..12/`.
