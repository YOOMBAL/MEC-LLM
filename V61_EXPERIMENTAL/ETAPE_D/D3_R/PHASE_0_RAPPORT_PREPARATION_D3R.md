# PHASE 0 — RAPPORT DE PRÉPARATION · CAMPAGNE D3-R

**Date :** 2026-12-29 · **Statut : POINT D'ARRÊT — aucun code écrit, attente de la confirmation du décideur.**
Portée : vérification des 9 prérequis obligatoires avant toute implémentation, conformément à l'autorisation conditionnelle et au protocole révisé (`REVISION_PROTOCOLE_DEV_EVAL_D3R.md`).

---

## 0. Autorisation archivée (décisions du décideur, enregistrées telles que reçues)

1. **DA autorisée** pour la campagne D3-R, à condition de conserver le texte original ET le texte traité et de garantir la traçabilité de leur transformation.
2. **DB interdite dans D3-R** (mission distincte à arbitrer avant D4).
3. **M13 gelé** — aucune modification directe.
4. **M15 interdit.**
5. **M11/M12 : protection intégrale.**
6. **Phase 0 obligatoire** : 9 prérequis avant tout code ; échec d'un prérequis → arrêt + rapport ; point d'arrêt après le rapport de préparation.
7. Exécution (phases 1→5) **exclusivement selon le protocole révisé** ; état récupérable enregistré après chaque phase.
8. **Sans contrôleur indépendant : qualification obligatoire « NON INDEPENDANTE — ÉVALUATION INTERNE »** ; jamais présenter les résultats internes comme une validation externe.
9. Boucle de correction : **max 5 cycles par défaut**, échec jamais masqué ; banc 130 = **une seule régression finale** ; rapport final avec tous les dénominateurs, résultats bruts, empreintes et limites.

Ces décisions sont également consignées au journal (`ETAPE_D/JOURNAL_REGLES_M13M14M15.md`, section H.0).

---

## 1→9. État des prérequis

| # | Prérequis | Statut | Preuves / empreintes |
|---|---|---|---|
| 1 | Intégrité modules / tests / traces / banc / comparateur / schéma | **SATISFAIT** | 10 fichiers identiques aux gels : M13 `085ba302…`, M14 `e6b2c0c0…`, tests M13 `f1d5a69c…` / M14 `181be414…`, traces D3 M14 `e352ca1e…` / M11 `978f0303…`, banc `ebd8c2f0…`, comparateur `86be7349…`, schéma `6d93c156…`, journal `ce6d61a8…` (avant extensions) |
| 2 | Vérification de toutes les sauvegardes | **SATISFAIT (avec limite documentée)** | voir §2 |
| 3 | Approbation + empreinte du lexique d'infinitifs | **EN ATTENTE D'APPROBATION** | lexique créé, versionné, empreint — décision du décideur requise |
| 4 | Gel des critères quantitatifs | **SATISFAIT** | `manifestes/GEL_CRITERES_D3R.json` — document `d1a51b7a1bf425b6…` |
| 5 | Déclaration des règles H v2 au journal | **SATISFAIT** | section H ajoutée (H-01→H-14 + H.0) — append pur, historique intact |
| 6 | Création + scellement des bancs B-DEV / B-VAL | **SATISFAIT** | B-DEV 120 items `f39bd8e0ca1d0b35…` ; B-VAL 60 items `1c8e4613223463f8…` (scellement 5 étapes) |
| 7 | Non-chevauchement vérifié mécaniquement | **SATISFAIT** | `manifestes/VERIF_NON_CHEVAUCHEMENT_PHASE0.json` — toutes les intersections vides |
| 8 | Situation du contrôleur indépendant | **CONSTATÉ : ABSENT** | qualification obligatoire enregistrée (§8) |
| 9 | Confirmation traçabilité texte original / traité | **CONFIRMÉE (conception)** | H-03 consignée au journal ; aucun code à ce stade — REP porteront `texte_source`/`texte_traité` dès la phase 1 |

---

## 2. Sauvegardes — vérification détaillée

| Sauvegarde | Fichiers | Vérification |
|---|---|---|
| `etape_c_etat_no_go_2026-12-29` | 113 | empreintes 11/11 conformes |
| `etape_d_banc_evaluation_temoin_2026-12-29` | 8 | empreintes 7/7 conformes |
| `etape_d_banc_evaluation_temoin_…_v1_0_1` (témoin courant) | 4 | empreintes 3/3 conformes |
| `etape_d_etat_avant_d1_2026-12-29` | 549 | empreintes **548/548 conformes** |
| `etape_d_etat_avant_d2_2026-12-29` | 522 | **manifeste ancien sans empreintes** (`fichiers`=compteur entier) → vérification d'empreinte IMPOSSIBLE ; présence des 521 fichiers constatée — **limite documentée, non masquée** |
| `b_corr_v1`, `c_corr_v1`, `d_corr_int`, `d_corr_v1` | 5 chacun | sans manifeste — présence constatée |
| **`etape_d_etat_avant_d3r_2026-12-29` (NOUVELLE)** | 560 | **créée en phase 0** : 559 fichiers + `MANIFESTE_AVANT_D3R.json` avec empreintes complètes (leçon avant-D2 appliquée) |

Point de reprise garanti : l'état complet avant la phase 1 est désormais scellé avec empreintes fichier par fichier.

---

## 3. Lexique d'infinitifs v1.0.0 — créé, empreint, SOUMIS À APPROBATION

- Fichier : `ETAPE_D/D3_R/lexique_infinitifs_v1.json` — **947 entrées** (irréguliers 187 · 2ᵉ groupe 83 · 3ᵉ groupe 37 · 1ᵉʳ groupe 595 · pronominaux 45), empreinte **`8d887a6462a66718…`** (`LEXIQUE_INFINTIFS_EMPREINTE.txt`).
- Doctrine enregistrée : liste **fermée et versionnée** ; toute extension = version nouvelle justifiée (jamais un cas de banc — H-13) ; rédigée **indépendamment des bancs** ; l'absence d'un verbe rare produit une **abstention honnête**, jamais un lemme inventé.
- **Prérequis 3 n'est complet qu'après l'approbation explicite du décideur.** Sans approbation, la phase 1 n'ouvre pas.

## 4. Critères quantitatifs — gelés
`ETAPE_D/D3_R/manifestes/GEL_CRITERES_D3R.json` pointe vers `REVISION_CRITERES_GO_NOGO_D3R.md` (`d1a51b7a1bf425b6…`). Toute modification ultérieure = nouvelle autorisation.

## 5. Règles H v2 — déclarées au journal AVANT toute implémentation
Section H du journal : H.0 (décisions) puis H-01 confiance graduée du lemme + validation lexique · H-02 politique nominale 7 indices · H-03 pré-normalisation traçable (DA) · H-04 structure du GN · H-05 inversion · H-06 connecteurs · H-07 transferts/partitif · H-08 opérateurs quantitatifs · H-09 négation composée · H-10 comparaisons répétables · H-11 incertitudes · H-12 conventions CV non arbitrées · H-13 anti-banc-fitting · H-14 protection des acquis · H.15 enregistrement de la phase 0. Le journal reste append-only : `ce6d61a8…` → `85f4ba92…` → `985ab9ea…` (historique intact).

## 6. Bancs scellés

**B-DEV — 120 items** (`ETAPE_D/D3_R/BDEV_PHRASES_ATTENDUS.json`, `f39bd8e0ca1d0b35…`) : développement, attendus auteur, jamais présentés comme une évaluation.
**B-VAL — 60 items** (`ETAPE_D/D3_R/BVAL_PHRASES_ATTENDUS.json`, `1c8e4613223463f8…`), scellement en 5 étapes enregistré dans `manifestes/MANIFESTE_BVAL_D3R.json` : rédaction → contrôle de non-chevauchement → gel/empreinte → signature des attendus (**contrôleur ABSENT → non signés**) → qualification enregistrée.
Distribution B-VAL : lemmatisation 8 · participants 7 · négations 6 · quantités 8 · connecteurs 6 · interrogations 3 · références 5 · comparaisons 5 · entités 2 · ordre 2 · incertitudes 3 · **anti-invention 5** (pièges où l'invention classique est tentée : « à vendre », « retardé », « il lui faut », passive future, « après avoir »).
Qualification enregistrée dans le fichier B-VAL lui-même : **« NON INDEPENDANTE — ÉVALUATION INTERNE »**.

## 7. Non-chevauchement — contrôle mécanique
Méthode : identité de phrase entière après normalisation (NFD, suppression des accents, œ→oe, apostrophes uniformisées, espaces réduits).
Résultat : **toutes les intersections vides** — B-DEV↔130, B-DEV↔D0, B-VAL↔130, B-VAL↔D0, B-DEV↔B-VAL.
**Transparence :** la v1 de B-DEV contenait 3 phrases inconsciemment identiques au banc 130 (BDEV-N03↔EVL-038, BDEV-N08↔EVL-034, BDEV-Q09↔EVL-049) — **détectées par le contrôle mécanique, remplacées avant scellement**, historique consigné dans `MANIFESTE_BDEV_D3R.json`. Un contrôle de similarité informatif (Jaccard ≥ 0.55) sur B-VAL : **0 paire**.

## 8. Contrôleur indépendant — situation
**Aucun contrôleur désigné à ce jour.** Conséquences enregistrées (H.0) : toute évaluation sur B-VAL est qualifiée **« NON INDEPENDANTE — ÉVALUATION INTERNE »** ; les attendus B-VAL restent des attendus d'auteur non contrôlés ; **jamais** ces résultats ne seront présentés comme une validation externe. Un contrôleur peut encore être désigné avant la phase 5 : il signerait alors les attendus B-VAL et la qualification serait mise à jour.

## 9. Traçabilité texte original / texte traité (DA) — confirmée au niveau conception
Conception consignée (H-03) : M14 normalisera le texte **avant** l'appel M13 (œ→oe, Œ→OE uniquement) et chaque REP concernée portera **`texte_source` ET `texte_traité`**. Aucun code n'existe encore ; la confirmation vaut pour l'ouverture de la phase 1.

---

## Erreurs survenues pendant la phase 0 (consignées, jamais masquées)
1. **Crash initial de la vérification des sauvegardes** — TypeError « 'int' object is not iterable » : un manifeste ancien porte `fichiers` en compteur entier. Corrigé par un parseur robuste avec gardes de format ; conséquence durable découverte : le manifeste avant-D2 **ne contient aucune empreinte** (limite documentée ci-dessus, non réparable a posteriori).
2. **3 chevauchements B-DEV ↔ banc 130** détectés par le contrôle mécanique — remplacés avant scellement (transparence complète : manifeste B-DEV).
3. Corrections de rédaction mineures : entrées fautives du lexique retirées (`dé molir`, `brompre`, `" doutre"`), verbes manquants ajoutés (examiner, couper, préparer, sonner), correction de l'attendu BDEV-Q07 (deux cahiers).

## Vérifiabilité « aucun code écrit »
- Gels re-vérifiés **en fin** de phase 0 : M13, M14, comparateur, schéma, banc — tous conformes.
- Suites de garde re-passées : **équivalences 20/20 · M13 65/65 · M14 39/39**.
- Aucun module, patch ou script d'évaluation créé ou modifié.

## Décisions en attente au point d'arrêt
1. **Approbation du lexique d'infinitifs v1.0.0** (947 entrées, `8d887a64…`) — ou demande de modification/extension avant gel.
2. (Facultatif, avant phase 5) désignation d'un **contrôleur indépendant** — sinon la qualification « NON INDEPENDANTE — ÉVALUATION INTERNE » s'appliquera aux résultats B-VAL.
3. **Confirmation du GO phase 1** (causes racines → corrections autorisées dans l'espace D3-R, état récupérable après chaque phase).

## Fichiers produits en phase 0
`sauvegardes/etape_d_etat_avant_d3r_2026-12-29/` (559 fichiers + `MANIFESTE_AVANT_D3R.json`) · `ETAPE_D/D3_R/lexique_infinitifs_v1.json` + `LEXIQUE_INFINTIFS_EMPREINTE.txt` · `ETAPE_D/D3_R/manifestes/GEL_CRITERES_D3R.json` · `ETAPE_D/D3_R/BDEV_PHRASES_ATTENDUS.json` + `manifestes/MANIFESTE_BDEV_D3R.json` · `ETAPE_D/D3_R/BVAL_PHRASES_ATTENDUS.json` + `manifestes/MANIFESTE_BVAL_D3R.json` · `ETAPE_D/D3_R/manifestes/VERIF_NON_CHEVAUCHEMENT_PHASE0.json` · extensions du journal (H.0→H.15).

---

**CONCLUSION :** Phase 0 complète à l'exception de l'approbation du lexique (prérequis 3, décision du décideur). Les 8 autres prérequis sont satisfaits avec preuves et empreintes ; les limites (manifeste avant-D2 sans empreintes, contrôleur absent) sont documentées sans masquage. **Aucun développement ne commence tant que le point d'arrêt n'est pas levé.**

---

## ADDENDUM 1 (2026-12-29, post-décision du décideur) — Correction documentaire du lexique

Le décideur a jugé la v1.0.0 du lexique **insuffisamment fiable pour approbation** et ordonné une **correction documentaire isolée** (v1.0.0 conservé comme historique ; phase 1 toujours bloquée ; M13/M14 toujours protégés). Rapport complet : `CORRECTION_DOCUMENTAIRE_LEXIQUE_V1_0_1.md`.

Exécuté (aucun code) : 4 reclassifications de groupe (vérifiées Académie 9ᵉ éd.) ; 5 dédoublonnages inter-groupes ; cohérence des formes réfléchies (R1) ; 35 ajouts haute fréquence (l'absence de « commencer », « manger », « choisir », « tomber » ou « subir » aurait produit des abstentions fausses sur des formes triviales) ; vérification externe des 2 suspects avant retrait (**émoudre et moisir attestés → conservés**, moisir reclassé) ; contrôles mécaniques R1→R5 tous conformes ; contrôle H-13 informatif enregistré.

État du prérequis 3 : lexique **v1.0.1 (970 entrées, empreinte `3a4cf52d82b3a60a…`)** — **soumis à approbation**. La v1.0.0 (`8d887a6462a66718…`) reste conservée comme historique, jamais approuvée. La phase 1 D3-R reste bloquée au point d'arrêt jusqu'à l'approbation du lexique et la confirmation du GO.
