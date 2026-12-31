# RÉCONCILIATION HISTORIQUE — « DOUTRE »

**Date :** 2026-12-29 · **Question :** le rapport d'audit complémentaire affirmait que `doutre` avait été retiré AVANT la v1.0.0 ; une inspection antérieure relevait l'entrée dans le 3ᵉ groupe de la v1.0.0. Quelle affirmation est vraie ?

## 1. Présence réelle dans chaque version (comparaison directe, empreintes)

| Version | SHA-256 | « doutre » dans les DONNÉES | Détail |
|---|---|---|---|
| v1.0.0 | `8d887a6462a66718…` | **PRÉSENTE — troisieme_groupe** | après « forfaire », orthographe « doutre » SANS espace |
| v1.0.1 | `3a4cf52d82b3a60a…` | **PRÉSENTE — troisieme_groupe** | idem |
| v1.0.2-CANDIDAT | `bae136e13cda8498…` | **PRÉSENTE — troisieme_groupe** | idem |
| CSV d'audit (970 lignes) | `5b0484d7b081…` | ligne 287 | « doutre ;troisieme_groupe ;3e ;… ;verbe_atteste_courant ;expertise_interne_haute_confiance ;conserver » |
| M13/M14, bancs, journal | intacts | — | « doutre » n'y apparaît pas |

**Conclusion des faits : l'inspection antérieure était EXACTE — « doutre » est présent dans les données de toutes les versions. L'affirmation du rapport d'audit (« retirée avant v1.0.0 ») était ERRONÉE.** Le CSV d'audit était lui-même incohérent (il étiquetait « doutre » « conserver/verbe courant » pendant que le rapport déclarait son absence).

## 2. L'opération de retrait — existe-t-elle ?

La v1.0.0 porte une métadonnée `nettoyage_v2.supprimes = ["brompre", " doutre", "dé molir"]` qui REVENDIQUE le retrait de « doutre » (orthographié AVEC espace initial dans la métadonnée). **Cette métadonnée est fausse au regard des données réelles** : le retrait n'a jamais été effectif. La vérification empirique montre que « brompre » et « dé molir » sont bien absents des données, mais « doutre » y est présent.

## 3. Origine de la divergence — chaîne reconstituée

1. **Brouillon de phase 0** : l'entrée initiale était « doutre » (AVEC espace initial) dans le 3ᵉ groupe — bruit de rédaction (le verbe « douter » figure déjà au 1ᵉʳ groupe).
2. **Premier nettoyage (phase 0)** : ce nettoyage appliquait `v.strip()` AVANT le test de validité — normalisation SILENCIEUSE : « doutre » → « doutre » (sans espace), qui passait le motif de validité et était conservée. La métadonnée de ce nettoyage (`invalides_supprimes: []`) est comptablement exacte mais masque la mutation.
3. **Deuxième nettoyage** : suppression CIBLÉE sur la chaîne littérale « doutre » (avec espace) — **ratée** car l'entrée avait été renommée « doutre » par l'étape précédente ; le filtre « espace » ne l'attrapait plus (elle n'avait plus d'espace) ; « brompre » et « dé molir » (sans mutation) ont bien été retirés.
4. **Métadonnée écrite sans vérification post-opération** : `nettoyage_v2.supprimes` a consigné le retrait INTENDU comme effectué → contradiction interne du fichier v1.0.0.
5. **Audit complémentaire** : l'affirmation d'absence s'est appuyée sur cette métadonnée sans re-vérification des données — erreur propagée dans le rapport (détectée par le CSV de la même audit, qui disait le contraire).

**Statut de la reconstitution :** chaque étape est attestée par un artefact préservé (métadonnées des deux nettoyages dans v1.0.0, états des trois versions, CSV), SAUF l'état intermédiaire post-premier-nettoyage, non archivé — l'étape `strip()` est donc **inférée** (elle est la seule explication cohérente de l'écart orthographique entre la métadonnée « doutre » et la donnée « doutre »).

## 4. Verdict

- **Présence réelle :** « doutre » dans v1.0.0, v1.0.1, v1.0.2 (données, 3ᵉ groupe) — RÉCONCILIÉ.
- **Opération de retrait :** revendiquée par la métadonnée v1.0.0, **jamais exécutée** — RÉCONCILIÉ.
- **Origine de la divergence :** bug de normalisation silencieuse + métadonnée sans vérification + audit fondé sur la métadonnée — reconstitué (une étape inférée, l'état intermédiaire n'étant pas archivé).
- **Nature de l'entrée :** « doutre » n'est pas un verbe du français (aucune source lexicographique ne l'atteste — Académie, TLFi/CNRTL, Larousse, Littré, Wiktionnaire : aucune entrée ; les recherches antérieures sur les fautives n'avaient rien trouvé).

## 5. Décision et leçon (sans modification de l'historique)

- **Aucun fichier historique n'est modifié** pour harmoniser les rapports : v1.0.0/v1.0.1/v1.0.2 restent tels quels, et le rapport d'audit complémentaire conserve son erreur — le présent document la corrige EN AVANT.
- **v1.0.3** retire « doutre » (diff vérifié : −1).
- **Leçon enregistrée dans les métadonnées de la v1.0.3** (champ `lecons_doutre` + R5) : AUCUNE normalisation silencieuse des données ; toute opération suivie d'un diff ensembliste et d'une empreinte ; métadonnées écrites seulement après vérification du résultat réel.
