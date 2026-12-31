# PROPOSITION DE CAMPAGNE D3-R (GO D3-R §7.9)

**Pré-requis** : autorisation explicite du décideur citant ce plan (aucune correction ne démarre sans elle). Périmètre de modification : M14 + tests + B-DEV/B-VAL neufs. M13/M11/M12/schéma/bancs historiques/gels : intouchés (option A du diagnostic M13 ; toute option B = autorisation séparée).

## Phase 0 — Mise en place (1 session)

1. Déclarer les règles H-01→H-14 au journal (section H) — AVANT implémentation.
2. Construire B-DEV (~120 phrases inédites + attendus) ; soumettre les attendus au contrôleur indépendant ; geler (empreintes).
3. Définir B-VAL (60 phrases) avec le contrôleur ; l'auteur n'accède pas aux attendus ; gel + scellé.
4. Protections : sauvegarde complète avant D3-R + empreintes (`PROTECTIONS_D3R.md`).

## Phase 1 — P0 lemmatisation + gardes (2-3 sessions)

1. Implémentation L-LEM par paradigmes (une mesure B-DEV par paradigme activé).
2. Implémentation G-GARDES (nominal d'abord, connecteurs bloquants, majuscules, copules orphelines).
3. À chaque itération : tests unitaires + bancs D0 + régression 46 + tests M14/M13 re-run.
4. Point d'arrêt de phase : seuils intermédiaires du `CRITERES_GO_NOGO_D3R.md` (événements radical ≥ 85 % sur B-DEV, fantômes = 0) — sinon ré-audit.

## Phase 2 — P1 connecteurs (1 session)

C-CONN (table connecteur→type) + re-tests équivalences 20/20 (motif « que ») + mesure B-DEV conditions ≥ 70 %, causalité inventée = 0.

## Phase 3 — P2 couverture (2-3 sessions)

Q-QUANT (transferts/partitif/proportions/opérateurs) → R-REF (tête de GN, partitif, coordination objet) → CMP-CMP (superlatif, coordonnées, multiplicateur) → NEG-NEG/INC-INC (double négation, ni…ni, incertitudes). Mesure B-DEV après chaque sous-item ; re-run complet à chaque patch.

## Phase 4 — P3 conventions (1 session, décision requise)

Arbitrage CV-01→CV-07 par le décideur (liste présentée avec recommandations) ; implémentation UN PAR UN côté M14 ; mise à jour JUSTIFIÉE des tests concernés (R-D-71) ; re-run complet après chaque arbitrage.

## Phase 5 — Gel + évaluation finale (1-2 sessions)

1. Gel du code et des tables (empreintes) ; gel B-DEV final.
2. Exécution B-VAL : scellé des sorties AVANT comparaison → comparateur publié → résultats détaillés.
3. Régression historique : UNE exécution du banc 130 mono, comparée aux traces D3 scellées (cible ≥ 45/101 strict, AN-12 : jamais itératif).
4. `RAPPORT_D3R.md` (résultats + comparaisons par catégorie + erreurs + limites + verdict GO/NO-GO selon `CRITERES_GO_NOGO_D3R.md`) + `GEL_D3R.json`.

## Phase 6 — Point d'arrêt

Livraison du rapport ; aucune retouche post-rapport ; D4/D5/M15 restent interdits sans nouveau GO.

## Estimation et sauvegardes

- Durée estimée : 7-11 sessions de travail ; chaque session se termine par des empreintes + un point de mesure archivé.
- Sauvegarde complète AVANT la phase 1 (même procédure que D1/D2 : répertoire daté + manifeste) ; sauvegarde intermédiaire après P0.
- Interdiction permanente pendant toute la campagne : consulter les attendus de B-VAL (jusqu'au scellé), itérer sur le banc 130, modifier M13/M11/M12/schéma, créer M15.

## Décisions attendues du décideur (check-list)

1. Valider Option A (M13 gelé, compensation dans M14) ou commander l'Option B (révision M13).
2. Désigner le contrôleur indépendant des attendus (B-VAL, revue B-DEV).
3. Arbitrer les conventions CV-01→CV-07 (en phase 4).
4. Approuver les seuils GO/NO-GO.
5. Autoriser l'ouverture de la campagne (point de départ daté, campagne « clairement identifiée » comme le requiert le GO D3).
