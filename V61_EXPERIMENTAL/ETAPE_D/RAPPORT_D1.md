# RAPPORT D1 — M13_perception : perception linguistique et structures

**Date** : 2026-12-29 · **Étape** : D1 (autorisation EXCLUSIVE D1 — ni D2, ni D3, ni D4, ni D5) · **Module** : `modules/mec_m13_perception_v61.py` (644 lignes → ~790 lignes après corrections déclarées) · **Statut** : D1 TERMINÉ, M13 GELÉ, **point d'arrêt respecté : M14 NON commencé**.

---

## 0. Réserves permanentes (affichées en tête, jamais masquées par les scores)

1. **Résultats rapportés par Arena AI, non reproduits indépendamment par l'utilisateur.**
2. **Absence de relecture humaine indépendante du banc** — cette réserve est maintenue dans tous les rapports et n'est couverte par aucun score interne.
3. **65/65 et 29/29 ne sont PAS une preuve de compréhension générale du français.** M13 identifie et structure des éléments linguistiques ; il ne « comprend pas comme un humain ».
4. **Le banc d'évaluation figé (130 cas) n'a ni été consulté ni exécuté pendant D1** — conformément au GO. Toute règle a été formulée en langue générale (journal R-D-1 à R-D-39) avec exemples hors bancs.
5. **Position grammaticale ≠ fonction sémantique** : M13 produit des statuts « probable » ; aucune décision sémantique n'est prise à ce stade.

## 1. Rappel de l'objectif D1 (formulation du GO, verbatim préservé)

M13 doit identifier et structurer les éléments linguistiques/grammaticaux SANS décider seul du sens sémantique : segmentation/tokenisation ; élisions et formes contractées ; variations morphologiques ; accords et flexions ; formes verbales ; structures interrogatives ; négations et leur portée syntaxique ; les 11 structures du cahier D v2.

## 2. Protections préalables et re-vérification au jalon

| Protection | État préalable (avant D1) | État au jalon (fin D1) |
|---|---|---|
| Gel V61 étape C (`manifestes/GEL_CODE_V61.json`, 2026-12-29T13:10:16.081Z) | 8 fichiers | **8/8 conformes** (dont mec_semantique_v61.py = M11, mec_validateur_semantique_v61.py = M12 — intacts) |
| BASE_V60 (`VERIF_BASE_V60.json`) | 363 empreintes | **363/363 conformes** (racine `/home/user/MEC-LLM/V60_EXPERIMENTAL/`) |
| Banc évaluation figé v1.0.1 (`ETAPE_D/banc_evaluation/MANIFESTE_GEL_BANC_EVALUATION.json`) | 3 empreintes | **3/3 conformes** |
| Témoins banc v1.0.0 / v1.0.1 (`sauvegardes/etape_d_banc_evaluation_temoin_2026-12-29*`) | présents | **8 + 4 fichiers présents** |
| Sauvegarde avant D1 | — | `sauvegardes/etape_d_etat_avant_d1_2026-12-29/` (548 fichiers + MANIFESTE_AVANT_D1.json) |
| Gel M13 D1 | — | `ETAPE_D/manifestes/GEL_M13_D1.json` (6 fichiers, empreintes = dernière opération) |

Aucune modification : V24–V60 (lecture seule), M11/M12, banc d'évaluation, attendus, témoins.

## 3. Livrables D1 (tous produits)

1. **Module** `modules/mec_m13_perception_v61.py` — classe `PerceptionLinguistique` :
   - `analyser(texte, identifiant)` → {identifiant, module, texte_source, phrases[{numero, texte, tokens[{forme, categorie_probable, forme_verbale{temps_probable, personne_nombre_probable, lemme_probable, methode, resolution}, elision/expansion_probable, valeur_probable, nombre}], formes_verbales_conjuguees, negations, interrogation, structures, propositions_syntaxiques}], elements_inconnus, notes, structures_globales} ;
   - `rapport_robustesse(texte)` — ne lève jamais.
2. **Tests officiels** `tests/mec_tests_m13_v61.py` → **65/65** : unitaires 18/18 ; 11 structures + cas pièges 31/31 ; robustesse 11/11 ; non-régression (A–D **26/26**, équivalences **20/20**) 2/2 ; banc développement 3/3.
3. **Traces reproductibles** `ETAPE_D/TRACES_M13_D1.json` (banc développement 20 phrases + suite 29 structures, horodatées, SHA-256 du module).
4. **Journal des règles** `ETAPE_D/JOURNAL_REGLES_M13M14M15.md` — **39 règles R-D-1 à R-D-39**, chacune avec formulation linguistique générale, exemples hors bancs, tests dédiés.
5. **Rapport erreurs/limites/cas non pris en charge** `ETAPE_D/RAPPORT_ERREURS_LIMITES_M13_D1.md` (17 erreurs corrigées, 10 limites déclarées, 5 familles de cas non pris en charge).
6. **Baseline de non-régression** `ETAPE_D/BASELINE_M13_BANC_DEV.sha256` (SHA-256 des structures du banc de développement — toute évolution D2+ doit la justifier).
7. **Gel** `ETAPE_D/manifestes/GEL_M13_D1.json`.

## 4. Conformité structurelle — 29/29 (suite déclarée de la partie 2 des tests)

| Structure / cas piège | Résultat |
|---|---|
| Passive avec agent (+ complément d'agent « par ») | OK |
| Passive sans agent | OK |
| Inversion pronominale (va-t-il, partirons-nous) | OK |
| est-ce que : pas d'inversion, pas de subordination, « est » marqueur non prédicat | OK |
| Dislocation à gauche ; incise tonique (gauche et droite) | OK |
| Apposition de GN ; incise disruptive | OK |
| ni…ni → negation_portee_complexe, sans faux multi-événements | OK |
| Subordonnée (que et qu' élidé) ; comparatif plus…que exclu | OK |
| ne…que restrictif ; négation simple à portée déclarée | OK |
| COD + complément à/au/aux → multi_participants ; coordination de GN sujets | OK |
| Tour pronominal ≠ passive ; attribut adjectif ≠ passive ; passé composé actif ≠ passive | OK |
| Série verbale avec coordination ; multi-événements ; structures globales multi-phrases | OK |
| Noms en é/ée (bébé, idée) ≠ participes ; homographe « entre » ; participe « né » | OK |
| Relative avec qui/que/dont/où ; interrogation par intonation | OK |

Le banc d'évaluation 130 **n'a pas été exécuté** : la conformité ci-dessus est établie sur la suite de tests déclarée et le banc de développement (20 phrases, exécution sans erreur, sortie structurée complète).

## 5. Erreurs corrigées pendant D1 (17) — synthèse

Détail complet : `RAPPORT_ERREURS_LIMITES_M13_D1.md` §1. Familles principales :
- **Collisions d'accents par normalisation** (né/ne, à/a, bébé/idée/inauguré) → règles R-D-8, R-D-11, R-D-12 ;
- **Ambiguïtés morphologiques mal bornées** (-é accentué, -is/-it, homographe « entre ») → R-D-8, R-D-9, R-D-13 ;
- **Résolution contextuelle** (verbe fini bloquant, série verbale inatteignable, coordination) → R-D-17, R-D-20, R-D-21, R-D-22 ;
- **Marqueur est-ce que** → R-D-25 ;
- **Élision qu'** (apostrophe au rang 2) → R-D-3 ;
- **Terminaisons -end/-ends et verbes 3e groupe** → R-D-5, R-D-6 ; **lemmatisation futur** → R-D-7 ;
- **Dislocation incise tonique à droite** → R-D-29.

## 6. Limites déclarées (10) — acceptées, documentées, non masquées

Notamment : listes ouvertes non exhaustives (adjectifs non participaux, tables irrégulières) ; être+participe non discriminé passive/état/passé composé d'intransitif (« Elle est allée » → passive probable possible) ; lemmes du 3e groupe imparfaits (« viendra » → « viendr » probable) ; homographes hors suffixes ambigus mono-catégories ; coréférence et ordre d'antériorité non traités (M15/M14) ; ponctuation « ; » « : » non séparateurs de phrases ; accords sujet-verbe non vérifiés. Détail : `RAPPORT_ERREURS_LIMITES_M13_D1.md` §2.

## 7. Ce que M13 ne fait PAS (frontière D1/D2 respectée)

- Pas de rôles sémantiques (agent, bénéficiaire, patient) — M14 ;
- Pas de REP sur le schéma C — M14 ;
- Pas de coréférence intra/inter-phrases — M15 ;
- Pas de vérité, pas d'ordre d'antériorité, pas d'invention d'information absente (statuts inconnu/ambigu conservés).

## 8. Point d'arrêt fin D1 (conforme au GO)

1. ✅ M13 **gelé** (`ETAPE_D/manifestes/GEL_M13_D1.json`, empreintes SHA-256 = dernière opération) ;
2. ✅ Empreintes vérifiées ; protections re-vérifiées (§2) ;
3. ✅ Rapport D1 livré (le présent document) ;
4. ⛔ **M14 NON commencé** — aucune ligne de code M14, aucune règle M14/M15 au journal ;
5. ⏳ **Attente d'un GO/NO-GO explicite** avant tout travail D2 (et à plus forte raison D3/D4/D5).

## 9. Empreintes du gel D1

```
modules/mec_m13_perception_v61.py          085ba302b5a18d9a…
tests/mec_tests_m13_v61.py                 f1d5a69c58137626…
ETAPE_D/TRACES_M13_D1.json                 fdf31a2bc0a31c60…
ETAPE_D/JOURNAL_REGLES_M13M14M15.md        38ef0a9f600935d6…
ETAPE_D/RAPPORT_ERREURS_LIMITES_M13_D1.md  ba45d3a28c0dce3d…
ETAPE_D/BASELINE_M13_BANC_DEV.sha256       dca6a708522c9f0b…
```
(empreintes complètes dans `ETAPE_D/manifestes/GEL_M13_D1.json`)

**Critères proposés pour D2 (rappel, à valider par l'utilisateur)** : structure 100 % ; dimension ≥ 85 % ; régressions signalées même si le global monte ; inventions = 0 ; 6 compteurs coréférence publiés ; abstention correcte ≠ compréhension correcte ; aucune règle « À SUPPRIMER » résiduelle au journal en D4.
