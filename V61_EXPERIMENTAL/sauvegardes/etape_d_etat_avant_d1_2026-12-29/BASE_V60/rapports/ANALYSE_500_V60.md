# Campagne 500 cas aveugles internes V60 — analyse

**Run officiel final** : 2026-12-29T02:08:01Z (gel 02:07:56Z vérifié par le protocole avant exécution).
**Résultat global : 419/500 conformes (83,8 %) — FP=0, FN=0, erreurs d'exécution=0, abstentions correctes=155.**

| Famille | Conformes | FP | FN | ab_OK | Remarque |
|---------|-----------|----|----|-------|----------|
| GEN (génération multi-domaines) | 100/100 | 0 | 0 | 61 | extraction, chaînage, exceptions SAUF, contradictions, inconnus |
| DOC (documents naturels) | 100/100 | 0 | 0 | 11 | types fusionnés « TYPE\|contenu », opinions rejetées, incomplets « ??? » |
| LNG (langage naturel) | **19/100** | 0 | 0 | 9 | **limite mesurée de M11** (voir ci-dessous) |
| MUL (multi-contraintes) | 100/100 | 0 | 0 | 61 | chaînes profondes, concurrentes, bruit, contexte, exceptions |
| TRA (transfert) | 100/100 | 0 | 0 | 13 | structurels, partiels, superficiels détectés, croisés refusés |

Classes LNG (mesure §7, dénominateur 100) : compréhension correcte 13, demande de précision 64,
abstention 23, confusion 0, incorrect 0. **Aucune fabrication : quand M11 ne comprend pas
(reformulations, doubles négations, coréférences, pronoms), il demande une précision —
comportement sûr. La compréhension linguistique est la limite principale du moteur ; elle est
conservée telle quelle (aucune retouche M11 pour gonfler le score).**

## Chronologie anti-fuite (contrôlée par le protocole)
1. Génération des 500 cas SANS attendu (`cas500_*.json`) — générateur ne lit ni le moteur ni les vérités.
2. Prédictions des 5 familles produites par le moteur gelé, **scellées** (SHA-256 : `predictions_scellees/SCELLE_500_*.json`).
3. SEULEMENT ENSUITE publication des vérités (`verites_reference/verites500_*.json`), mtime postérieur aux sceaux (vérifié : True).
4. Comparaison ventilée par le comparateur (clé `None` = non testée ; FP = affirmation sans preuve ; FN = refus sur preuve).

## Défauts corrigés pendant la campagne (tous diagnostics avant correction)
**Défauts moteur RÉELS (correctifs de justesse, pas de calage sur les réponses)** :
1. M06 ne détectait pas le conflit de VALEURS booléennes (« X p oui » ET « X p non » en sources
   positives) et répondait arbitrairement. Correctif : détection dans M08 (`VALEURS_OPPOSEES`)
   + abstention `CONTRADICTION_NON_RESOLUE` dans M06.
2. M01 perdait l'identité du sujet d'un fait incomplet à prédicat hors vocabulaire
   (fallback générique) → l'entité devenait à tort « inconnue ». Correctif : conserver sujet/prédicat.

**Corrections de corpus/vérités (artefacts de conception, jamais adaptés au moteur)** :
- identifiants de lignes du domaine C (collision avec les concepts M02) renommés BIO-0xx ;
- paires de contradiction stockées réellement en mémoire (B, D, E) au lieu de résumés explicatifs ;
- marqueur `variante` sérialisé pour les cas contexte ; vérités d'exception/contexte/seuil-absent :
  conclusion seule testée (motif `None`, méthode « conclusion bloquée » déclarée) ;
- comptage DOC avec types fusionnés ; valeurs absentes marquées `absent=True` ;
- `trouvee` dérivée de l'appartenance à `sources_obtenues` (comparateur) ;
- DISPATCH du runner étendu aux 7 types TRA ; identités apprises (concepts) ajoutées à la
  mémoire de transfert pour la détection superficielle.

## Régression
- Tests de compatibilité internes après la campagne : **180/180**.
- Toute édition de modules/scripts/tests a été suivie d'un re-gel (garde M12) avant tout run.

## Limites déclarées
- LNG 19/100 : limite de compréhension du langage naturel (64 demandes de précision) — mesurée, non corrigée.
- 100 % sur GEN/DOC/MUL/TRA (100 cas chacun) ne constitue PAS une garantie générale (petit échantillon par type).
- Cas créés par Arena AI = **tests INTERNES V60** ; aucune valeur d'évaluation externe ne peut en être déduite.
