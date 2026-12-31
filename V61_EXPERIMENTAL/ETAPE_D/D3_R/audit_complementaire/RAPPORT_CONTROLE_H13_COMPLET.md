# CONTRÔLE H-13 COMPLET — AJOUTS DE LA v1.0.1 FACE AUX BANCS

**Date :** 2026-12-29 · **Principe :** une présence dans un banc ne constitue JAMAIS, à elle seule, la justification d'une entrée. Chaque ajout doit être justifié par la fréquence générale ou la correction d'un défaut documentaire. Les bancs (130, D0, B-DEV, B-VAL) sont examinés EN LECTURE SEULE — **aucun banc modifié**.

## 1. Périmètre
Les **43 ajouts réels** de la v1.0.1 (identifiés par diff indépendant, cf. `RECONCILIATION_COMPTABLE_V1_0_1.md`) ont chacun été recherchés dans les textes des 4 bancs (racine du verbe attachée en début de mot, normalisation accents/œ/apostrophes). Les 6 reclassifications (châtier, salir, jaillir, moisir, frémir + déplacements pronominaux) ne sont pas des ajouts et ne sont pas couvertes par ce contrôle d'ajout.

## 2. Résultat mécanique

| Ajout | Correspondance banc | Formes rencontrées | Nature | Justification indépendante | Décision |
|---|---|---|---|---|---|
| commencer | 130, B-DEV | « commence », « commencent » | VERBE | verbe de base du français, présent dans toute liste de fréquence ; couverture du paradigme -encer (commence→commencer) | conserver |
| manger | 130, B-DEV, B-VAL | « mange » (verbe) ; « mangues », « manguiers » (nominaux) | VERBE + faux positifs nominaux | verbe de base (fréquence top) ; paradigme -ger (mange→manger) | conserver |
| garantir | 130 | « garantit » (EVL-038) | VERBE | verbe de fréquence générale ; paradigme -ir/-issant | conserver |
| inquiéter | 130 | « s'inquiète » | VERBE | base de la forme réfléchie déjà présente en v1.0.0 (s'inquiéter) ; le verbe seul est de fréquence générale | conserver |
| emmener | D0 | « emmenera » | VERBE | verbe de fréquence générale ; paradigme -mener (amener/promener/ramener) | conserver |
| endormir | B-DEV | « endormit » (BDEV-G04) | VERBE | base régularisée de la forme réfléchie s'endormir (déjà présente en v1.0.0) ; verbe de fréquence générale | conserver |
| choisir, accomplir, approfondir, fléchir, franchir, investir, noircir, raffermir, rafraîchir, rétablir, subir, épaissir, conclure, consentir, inclure, proscrire, accorder, assumer, assurer, blesser, coller, combler, dîner, essayer, pousser, provoquer, recommencer, rencontrer, retourner, risquer, tomber, dépêcher, éloigner, ennuyer, habiller, étonner, se moisir | **aucune** | — | — | fréquence générale ou cohérence documentaire (bases) | conserver |

**Bilan : 6 ajouts sur 43 ont une correspondance verbale dans un banc ; 37 n'en ont aucune.** Les correspondances concernent exclusivement des verbes de fréquence fondamentale, dont l'absence aurait produit des abstentions fausses (`lemme_inconnu`) sur des formes triviales — défaut de fiabilité majeur, exactement celui redouté par le décideur.

## 3. Faux positifs nominaux (documentés)
- « mangues », « manguiers » (racine mang-) : noms, pas du verbe manger.
- Les reclassifications moisir/salir avaient produit des racines ambiguës (« mois » [nom], « salle/salée/salue » [adjectif/verbe saluer]) — aucune présence verbale réelle de moisir ou salir dans les bancs.

## 4. La candidate v1.0.2 face aux bancs (contrôle mécanique identique)
Les 12 opérations de la candidate ont été recherchées dans les bancs :
- **11 ajouts/restaurations** (effondrer, baigner, disputer, fâcher, marier, précipiter, soucier, épanouir, souscrire, souder, se lamenter) : **aucune présence verbale**. Faux positifs nominaux documentés : « disputes » (nom, 130) pour disputer ; « soudure » (nom) et « soudain » (adverbe) pour souder.
- **bouillir (reclassification, pas un ajout)** : formes verbales présentes (B-DEV « bouillait », B-VAL « bouilli ») — l'entrée existait DEPUIS la v1.0.0 ; sa reclassification en 3ᵉ groupe est justifiée par la source lexicographique (Académie A9B1738), jamais par le banc.
Données : `_data_h13.json` (43 ajouts v1.0.1) + contrôle de la candidate exécuté le 2026-12-29.

## 5. Données brutes
`_data_h13.json` : les 43 ajouts avec, pour chacun, les correspondances exactes par banc (ou l'absence de correspondance).
