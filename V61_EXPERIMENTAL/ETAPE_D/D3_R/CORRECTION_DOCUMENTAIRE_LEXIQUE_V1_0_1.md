# CORRECTION DOCUMENTAIRE — LEXIQUE D'INFINITIFS v1.0.1 (D3-R)

**Date :** 2026-12-29 · **Nature : correction DOCUMENTAIRE isolée** — aucun code écrit, aucun module touché, phase 1 D3-R toujours bloquée.
**Décision du décideur (enregistrée telle que reçue) :**

| Élément | Décision |
|---|---|
| Lexique v1.0.0 | Conservé comme historique |
| Qualité actuelle | Insuffisamment fiable pour approbation |
| Correction documentaire v1.0.1 | Recommandée (exécutée ci-dessous) |
| Phase 1 D3-R | Toujours bloquée |
| M13 et M14 | Toujours protégés |

> Motif du décideur : le mécanisme de validation des lemmes est une pièce fondamentale de MEC-LLM ; de mauvais infinitifs ou de mauvaises classifications produiraient des analyses incorrectes même avec un code parfait. La fondation est sécurisée avant toute poursuite.

---

## 1. Fichiers

| Fichier | Rôle | Empreinte SHA-256 |
|---|---|---|
| `lexique_infinitifs_v1.json` | **v1.0.0 — CONSERVÉ COMME HISTORIQUE**, non modifié (vérifié avant et après l'opération) | `8d887a6462a66718…` |
| `lexique_infinitifs_v1_0_1.json` | **v1.0.1 — version corrigée**, soumise à approbation | `3a4cf52d82b3a60a…` |
| `LEXIQUE_INFINTIFS_EMPREINTE.txt` | empreinte v1.0.0 (nom historique conservé) | — |
| `LEXIQUE_INFINITIFS_EMPREINTE_V1_0_1.txt` | empreinte v1.0.1 | — |

**Total : 947 → 970 entrées.** Comptes par groupe (v1.0.1) : irréguliers 187 · 2ᵉ groupe 94 · 3ᵉ groupe 34 · 1ᵉʳ groupe 607 · pronominaux 48.

## 2. Méthode

1. Audit systématique des 947 entrées de la v1.0.0 (existence, orthographe, groupe, cohérence des formes réfléchies).
2. **Vérifications externes ciblées AVANT tout retrait** (aucune entrée supprimée sur simple suspicion) : Académie française 9ᵉ éd., TLFi, Littré, Wiktionnaire.
3. Contrôles mécaniques R1→R5 sur le fichier corrigé (§5).
4. Contrôle H-13 informatif : détection des candidats ajoutés qui apparaissent aussi dans les bancs, avec analyse verbe/faux positif (§6).

## 3. Corrections effectuées

### 3a. Reclassifications de groupe — 4
| Verbe | v1.0.0 | v1.0.1 | Justification |
|---|---|---|---|
| châtier | 2ᵉ groupe | **1ᵉʳ** | règle générale : tout infinitif en -er (hors aller) est du 1ᵉʳ groupe |
| salir | 1ᵉʳ groupe | **2ᵉ** | Académie 9ᵉ éd. (conjuguer/A9S0257), Wiktionnaire : *salissons*, type finir |
| jaillir | 1ᵉʳ groupe | **2ᵉ** | paradigme *jaillissant* (type finir) |
| moisir | 1ᵉʳ groupe | **2ᵉ** | Académie 9ᵉ éd. 2024 (A9M2513) : *moisissant* ; Littré (inchoatif en -iss-) |

### 3b. Dédoublonnages — 5
- `interrompre`, `vaincre`, `convaincre`, `surprendre` retirés du 3ᵉ groupe (déjà présents dans *irreguliers* — R3 : zéro doublon inter-groupes).
- `frémir` retiré du 1ᵉʳ groupe (déjà présent au 2ᵉ groupe ; c'était un artefact d'ajout de la v1).

### 3c. Cohérence des formes réfléchies (règle R1) — 17 déplacements + 7 bases + 3 compléments
- Constat v1.0.0 : des formes réfléchies étaient stockées DANS les groupes (ex. « se dépêcher » en 1ᵉʳ groupe sans la base « dépêcher ») — incohérent avec la doctrine.
- Correction : les 17 formes `se/s'…` vivent désormais **uniquement** dans la liste *pronominaux* ; les groupes portent les formes de base.
- Bases ajoutées aux groupes : `endormir` (irréguliers), `dépêcher`, `éloigner`, `ennuyer`, `inquiéter`, `habiller`, `étonner` (1ᵉʳ groupe).
- Pronominaux complétés : `s'étonner`, `s'enquérir`, `se moisir` (attesté, Académie A9M2513).

### 3d. Ajouts haute fréquence générale — 35
L'audit a révélé l'absence de verbes parmi les plus fréquents du français (l'absence de « commencer », « manger », « choisir », « tomber » ou « subir » aurait produit des abstentions `lemme_inconnu` sur des formes triviales — défaut de fiabilité majeur, exactement celui redouté par le décideur) :
- **1ᵉʳ groupe (18)** : commencer, recommencer, manger, tomber, essayer, combler, pousser, blesser, coller, rencontrer, retourner, assumer, emmener, assurer, accorder, dîner, provoquer, risquer.
- **2ᵉ groupe (13)** : choisir, noircir, épaissir, fléchir, franchir, rafraîchir, raffermir, approfondir, investir, subir, garantir, accomplir, rétablir.
- **Irréguliers (4)** : conclure, inclure, consentir, proscrire.

### 3e. Vérifications externes avant retrait — 2 suspects, AUCUN retrait
La v1.0.0 comptait deux candidats au retrait. La vérification a montré que **les deux existent** :
- **émoudre** : attesté (Académie 9ᵉ éd., conjuguer/A9E1099 ; TLFi ; Wiktionnaire — « aiguiser une lame », émoulant/émoulu) → **conservé** au 3ᵉ groupe, classé rare.
- **moisir** : attesté (Académie 9ᵉ éd. 2024, A9M2513 ; Littré) → **conservé** mais reclassé au 2ᵉ groupe.
Point de méthode : la doctrine R5 (vérification lexicographique avant toute suppression) est appliquée et enregistrée ; la suspicion non fondée initiale est documentée en toute transparence.

## 4. Doctrine v1.0.1 (enrichie)
Les règles R1→R5 sont désormais écrites dans le fichier lui-même : R1 (formes réfléchies uniquement en *pronominaux*) · R2 (verbe uniquement réfléchi → pas d'entrée dans les groupes) · R3 (zéro doublon inter-groupes) · R4 (g1 exclusivement -er, g2 exclusivement -ir) · R5 (vérification lexicographique avant toute suppression). La doctrine H-13 (liste fermée, extensions versionnées justifiées, jamais un cas de banc) reste inchangée.

## 5. Contrôles mécaniques sur la v1.0.1

| Contrôle | Résultat |
|---|---|
| R1 — aucune forme réfléchie dans les groupes | ✓ |
| R2 — verbes uniquement réfléchis hors des groupes | ✓ |
| R3 — zéro doublon inter-groupes (clé sans accents/apostrophes) | ✓ |
| R4 — g1 tout -er / g2 tout -ir (sur clé sans accents) | ✓ / ✓ |
| Formes hors motif `^[a-zà-ÿœ'’\- ]+$` | aucune |
| Doublons intra-groupes résiduels | aucun |

Note de contrôle : le test naïf `.endswith("ir")` échouait sur « haïr » (diacritique) — le contrôle R4 s'applique sur la forme normalisée sans accents. Le lexique n'était pas en cause ; le contrôle a été corrigé. Constat consigné pour ne pas masquer l'incident.

## 6. Contrôle H-13 (informatif) — candidats ajoutés vs bancs

Méthode : racine du verbe (2 dernières lettres retirées) attachée en début de mot, sur les textes normalisés des bancs 130 / D0 / B-DEV / B-VAL.

| Candidat | Présence verbale réelle | Analyse |
|---|---|---|
| commencer | 130 (« commence »), B-DEV (« commencent ») | justifié : fréquence générale (verbe de base) — couverture paradigmatique, pas le cas de banc |
| manger | 130 (« mange »), B-DEV (« mange ») ; « mangues/manguiers » = faux positifs nominaux | idem |
| garantir | 130 (« garantit », EVL-038) | idem (top fréquence) |
| inquiéter | 130 (« s'inquiète ») | idem (base de la forme réfléchive déjà présente en v1.0.0) |
| endormir | B-DEV (« s'endormit », BDEV-G04) | idem (base régularisée d'une entrée v1.0.0) |
| emmener | D0 (« emmenera ») | idem |
| jaillir (reclassé) | B-DEV (« jaillit », BDEV-G01) | déjà présent en v1.0.0 — simple correction de groupe |
| moisir, salir | aucun hit verbal (« mois », « salle », « salée », « salue »→saluer = faux positifs nominaux/adjectivaux) | — |

Lecture H-13 : chaque ajout est justifié par la **fréquence générale** (figurant dans toute liste de fréquence du français de base) et couvre un **paradigme entier**, jamais une phrase de banc. Le diff complet tables↔bancs prévu par H-13 en fin de campagne reste applicable.

## 7. Protections — vérifiées après correction
- `lexique_infinitifs_v1.json` (v1.0.0) : `8d887a6462a66718…` **inchangé** (conservé comme historique, non approuvé).
- M13 `085ba302…` · M14 `e6b2c0c0…` : **intacts** (re-vérifiés).
- Aucun code, aucun test, aucun banc modifié ; phase 1 D3-R **toujours bloquée**.

## 8. Limites (déclarées, non masquées)
1. L'audit combine expertise interne et vérifications externes ciblées ; il ne prouve pas l'**exhaustivité** du lexique — le principe assumé reste l'abstention honnête sur les verbes rares absents.
2. Le contrôle H-13 ci-dessus est informatif (racines) ; le contrôle réglementaire complet reste celui de fin de campagne.
3. La v1.0.0 reste la seule version « historique » approuvable en l'état ? Non — elle est **conservée comme historique** ; seule la v1.0.1 est soumise à approbation. La v1.0.0 n'a jamais été approuvée et ne le sera pas en l'état.

## 9. État au point d'arrêt
- **v1.0.1 soumise à approbation du décideur** (prérequis 3).
- Phase 1 D3-R : **toujours bloquée** tant que l'approbation n'est pas donnée.
- M13/M14 : protégés ; aucun code écrit dans cette correction.
