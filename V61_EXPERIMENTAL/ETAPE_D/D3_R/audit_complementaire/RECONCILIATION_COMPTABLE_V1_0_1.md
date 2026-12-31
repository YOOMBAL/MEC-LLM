# RÉCONCILIATION COMPTABLE — LEXIQUE v1.0.0 (947) → v1.0.1 (970)

**Date :** 2026-12-29 · **Méthode :** diff ensembliste INDÉPENDANT exécuté par script sur les fichiers réels (clés normalisées sans accents/apostrophes), non dérivé des métadonnées revendiquées. Vérification arithmétique par groupe : exacte sur les 5 catégories.

## 1. Constat central

| Mesure | Valeur |
|---|---|
| v1.0.0 — total déclaré | 947 |
| v1.0.0 — total réel (somme des listes) | **947 ✓** (déclaration exacte) |
| v1.0.0 — **clés uniques** | **928** |
| v1.0.0 — **doublons inter-groupes** | **19 instances** (défaut révélé par l'audit) |
| v1.0.1 — total déclaré / réel | 970 / **970 ✓** |
| v1.0.1 — clés uniques | 970 (aucun doublon, R3 respectée) |

## 2. Les 19 doublons inter-groupes de la v1.0.0

947 = 928 clés uniques + 19 instances dupliquées :

| Doublon | Position(s) v1.0.0 |
|---|---|
| convaincre, interrompre, surprendre, vaincre | irreguliers + 3ᵉ groupe |
| frémir | 2ᵉ groupe + 1ᵉʳ groupe |
| s'éloigner, s'ennuyer, s'habiller, s'inquiéter, s'installer, se dépêcher, se moquer | 1ᵉʳ groupe + pronominaux |
| s'endormir, s'enfuir, se souvenir, se taire | irreguliers + pronominaux |
| s'épanouir, s'évanouir, se blottir | 2ᵉ groupe + pronominaux |

## 3. Diff détaillé par groupe (v1.0.0 → v1.0.1)

| Groupe | v1.0.0 | v1.0.1 | Gardés | Déplacés | Dédoublonnés | Supprimés réels | Ajouts réels |
|---|---|---|---|---|---|---|---|
| irreguliers | 187 | 187 | 182 | 1 (s'enquérir → pron.) | 4 (se souvenir, se taire, s'endormir, s'enfuir) | 0 | 5 |
| deuxieme_groupe | 82 | 94 | 78 | 1 (châtier → 1ᵉʳ) | 3 (s'épanouir, s'évanouir, se blottir) | 0 | 13 |
| troisieme_groupe | 38 | 34 | 34 | 0 | 4 (convaincre, interrompre, surprendre, vaincre) | 0 | 0 |
| premier_groupe | 595 | 607 | 582 | 4 (salir, jaillir, moisir → 2ᵉ ; s'étonner → pron.) | 8 (7 se-formes + frémir) | **1 (se lamenter)** | 24 |
| pronominaux | 45 | 48 | 45 | 0 | 0 | 0 | 1 (se moisir) |
| **Total** | **947** | **970** | | 6 | 19 | 1 | 43 |

Vérification arithmétique par groupe : **exacte sur les 5 catégories** (script indépendant).

## 4. Équation globale

**947 − 19 (instances dupliquées éliminées) − 1 (se lamenter, perte involontaire) + 43 (ajouts réels) = 970 ✓**

## 5. Les 43 ajouts réels, identifiés individuellement

**2ᵉ groupe (13)** : accomplir, approfondir, choisir, fléchir, franchir, garantir, investir, noircir, raffermir, rafraîchir, rétablir, subir, épaissir.
**1ᵉʳ groupe (18 ajouts)** : accorder, assumer, assurer, blesser, coller, combler, commencer, dîner, emmener, essayer, manger, pousser, provoquer, recommencer, rencontrer, retourner, risquer, tomber.
**1ᵉʳ groupe (6 bases pronominale-cohérence)** : dépêcher, éloigner, ennuyer, habiller, inquiéter, étonner.
**irreguliers (5)** : conclure, consentir, **endormir** (base), inclure, proscrire.
**pronominaux (1)** : se moisir.

## 6. Métadonnées revendiquées (v1.0.1) vs réalité

| Opération revendiquée | Revendiqué | Réel | Écart |
|---|---|---|---|
| « supprimes » (dédoublonnages) | 5 (interrompre, vaincre, convaincre, surprendre, frémir) | **19 dédoublonnages** | les 14 se-formes retirées des groupes étaient en réalité des dédoublonnages (déjà présentes en pronominaux) — couvertes par la revendication « 17 conversions pronominales » |
| « reclasse » | 4 (châtier, salir, jaillir, moisir) | 4 ✓ | — |
| « conversions pronominales » | 17 se-formes | 17 = 14 dédoublonnages + 2 déplacements (s'étonner, s'enquérir) + **1 perte (se lamenter)** | perte détectée uniquement par l'audit (anomalie A-02) |
| « bases_ajoutees » | 7 (endormir + 6 g1) | 7 ✓ | — |
| « ajoutes » | 38 | **36 réels** + 2 no-ops (s'étonner, s'enquérir = déplacements déjà comptés) | s'enquérir figurait en irréguliers (déplacement), s'étonner en 1ᵉʳ groupe (déplacement) |

## 7. Leçon comptable
La v1.0.0 déclarait un total exact (947) mais ce total masquait 19 doublons inter-groupes ; la v1.0.1 déclarait 38 « ajouts » dont 2 étaient des déplacements. **Les totaux ne suffisent pas : la comptabilité doit porter sur les clés uniques et le diff ensembliste indépendant.** La candidate v1.0.2 intègre cette exigence (contrôle R3 sur clés normalisées + réconciliation par diff).
