# RÉVISION D — PROTECTION DES TESTS HISTORIQUES M14 (GO révision §D)

## 1. Ce qui est gelé comme référence historique (inchangé, jamais modifié)

| Référence | Empreinte (relevée) | Statut |
|---|---|---|
| `tests/mec_tests_m14_v61.py` (39 tests) | `181be414815f…` (gel D2) | RÉFÉRENCE HISTORIQUE — aucun attendu ne sera modifié, jamais |
| `modules/mec_m14_semantique_v61.py` (M14 gelé D2) | `e6b2c0c0161f…` | Module auquel se réfèrent les 39 tests |

Correction apportée par cette révision : la v1 du plan prévoyait de « re-déclarer » certains attendus des 39 tests si la sortie évolue — **retiré** : les 39 tests restent EXACTEMENT tels quels pour toujours.

## 2. Mécanisme de préservation (au démarrage de la campagne, si autorisée)

1. **Archive** : copie figée de `{mec_m14_semantique_v61.py (e6b2c0c0…), mec_tests_m14_v61.py (181be414…)}` dans `sauvegardes/etape_d_archive_m14_d2_<date>/` + manifeste d'empreintes. La suite historique exécutée contre l'archive DOIT rester 39/39 à tout moment de la campagne (preuve de non-altération).
2. **Nouvelle suite séparée** : `tests/mec_tests_m14_d3r.py` — écrite ex nihilo pour la nouvelle version, orientée sur les nouveaux comportements (lemmatisation à confiance, gardes contextuelles, connecteurs, transferts…), avec ses propres empreintes et son gel propre.
3. **Tableau de comparaison obligatoire** : pour chaque test historique dont le verdict changerait sur la nouvelle version (s'il était exécuté dessus), une ligne : {id du test, ancien verdict, nouveau verdict, règle H-x qui justifie le changement, diff de sortie}. Ce tableau vit dans le journal de campagne — JAMAIS dans le fichier de tests.

## 3. Changements de convention (identifiés, justifiés, comparés)

Tout changement qui altère une sortie validée par un test historique doit :
1. être rattaché à une règle déclarée AVANT implémentation (section H) ;
2. apparaître dans le tableau de comparaison avec l'ancienne et la nouvelle sortie EXACTES ;
3. être re-mesuré sur les bancs de garde (D0 20/20, régression 46) ;
4. être approuvé dans le rapport de campagne (aucun changement silencieux).

Exemples anticipés (aucun appliqué) : lemme `prevenu` → `prévenir` (R-D-68 remplacée par R-IRREG/lexique) ; « sera » passif futur (chaîne aux temps inconnu, G.4 élargie) ; QI `vrai_faux` → `oui_non` si CV-01 arbitré.

## 4. Interdiction absolue (rappel du GO)
« Faire passer » la nouvelle version en modifiant les attendus des 39 tests = violation du gel D2 et du présent protocole. Toute pression de ce type pendant la campagne = point d'arrêt immédiat et rapport.
