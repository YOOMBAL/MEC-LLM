# RAPPORT DE COHÉRENCE INDÉPENDANT — CANDIDATE v1.0.3 (mission MASTER-AUTONOMOUS-1.0, mission 2)

**Date :** 2026-12-29 · **Cycle C02** · **Statut : contrôle documentaire indépendant — la candidate n'est PAS approuvée par ce rapport ; elle est déclarée cohérente et PRÊTE POUR DÉCISION DU DÉCIDEUR.**

## 1. Identité de la candidate
- Fichier : `ETAPE_D/D3_R/cloture_lexique/lexique_infinitifs_v1_0_3_CANDIDAT.json`
- SHA-256 réel : `e572e18a90647c84556347c75c7b5d09569690c4d4e2ce8a3d2077197a1d78d3` — **concordant** avec le fichier d'empreinte de la clôture (`LEXIQUE_INFINITIFS_V1_0_3_CANDIDAT_EMPREINTE.txt`).

## 2. Vérification mécanique ré-exécutable (outil indépendant)
Outil créé ce cycle : `outils/verif_lexique_infinitifs.py` (SHA-256 dans `_preuves_coherence.json`) — **24/24 contrôles PASS** : R1 (aucune forme réfléchie dans les groupes) · R2 (cohérence bases/pronominaux, liste R2 respectée) · R3 (zéro doublon exact et normalisé) · R4 (g1 tout -er, aller hors g1, g2 tout -ir, bouillir hors g2, haïr en g2, maudire/ouïr/seoir/forfaire en 3ᵉ, doctrine documentée et non automatisable) · R5 (leçon doutre enregistrée, doutre absent des données, se lamenter restauré, base lamenter présente) · comptabilité (980 réel = 980 déclaré ; par groupe : irréguliers 188 · 2ᵉ 94 · 3ᵉ 34 · 1ᵉʳ 615 · pronominaux 49).
**Incident consigné** : la première exécution de l'outil a produit 2 FAIL — deux bugs DU CONTRÔLE (ouïr/seoir/forfaire recherchés dans « irreguliers » au lieu du « troisieme_groupe » ; « OYANT » en majuscules non trouvé par une recherche sensible à la casse). Corrigés ; les données n'étaient pas en cause. Incident documenté conformément à la règle « ne pas masquer ».

## 3. Recoupement avec les livrables d'audit
| Recoupement | Résultat |
|---|---|
| `TABLEAU_FINAL_VERIFICATION_LEXIQUE.csv` (980 lignes) ↔ JSON | formes identiques ✓ · groupes identiques ✓ |
| `AUDIT_EXCEPTIONS_VERBES_IR.csv` (227 lignes) | les 8 verbes de la mission conformes : maudire 3ᵉ · haïr 2ᵉ · finir 2ᵉ · choisir 2ᵉ · bouillir 3ᵉ · faillir 3ᵉ · assaillir 3ᵉ · tressaillir 3ᵉ ✓ |
| Réconciliation « doutre » re-vérifiée par diff direct | v1.0.0 PRÉSENT · v1.0.1 PRÉSENT · v1.0.2 PRÉSENT · **v1.0.3 ABSENT** ✓ (le retrait annoncé est réel) |
| 16 fichiers protégés (v1.0.0/v1.0.1/v1.0.2, M11, M12, M13, M14, bancs, comparateur, schéma, journal) vs sauvegarde de clôture | **16/16 inchangés** ✓ |

## 4. Résolution externe des cas pendables (recherches sourcées du cycle C01)

| Cas | Résolution | Sources consultables | Conséquence |
|---|---|---|---|
| **seoir** (entrée à confirmer) | **RÉSOLU** — verbe du 3ᵉ groupe en -oir, défectif, usité seulement aux 3ᵉ personnes ; participe présent **séant** (sens « siéger ») / **seyant** (sens « convenir »), participe passé sis/sise | Académie 9ᵉ éd. conjuguer/A9S1259 ; Larousse conjugaison seoir/8438 | classification 3ᵉ CONFIRMÉE ; participe présent documenté — plus aucun doute |
| **forfaire** (entrée + participe à confirmer) | **RÉSOLU** — 3ᵉ groupe, défectif, « se conjugue comme Faire » ; ne s'emploie guère qu'à l'infinitif, au singulier du présent de l'indicatif et aux temps composés ; **participe présent INUSITÉ** (ConjugArt : case vide) | Académie 9ᵉ éd. conjuguer/A9F1250 ; TLFi/CNRTL ; ConjugArt | classification 3ᵉ CONFIRMÉE ; l'« incertitude » sur le participe devient un FAIT documenté (inusité) — aucune forme à inventer |
| **falloir** (participe présent) | **RÉSOLU** — participe présent **fallant**, attesté (ex. Molière) | Wiktionnaire Conjugaison:français/falloir + article fallant | doctrine R4 : fallant ≠ -issant, falloir 3ᵉ — cohérent avec le lexique |
| **évanouir** (base R2 à confirmer) | **RÉSOLU** — usage transitif **attesté et vivant** : « détruire, dissiper, faire disparaître » (Voltaire, Zadig 1748 ; Rufin, Rouge Brésil 2001) ; « emploi transitif rare et plutôt littéraire » | Wiktionnaire évanouir ; Conjugaison.com | la doctrine R2 conservatrice (base non ajoutée) est désormais VALIDÉE PAR SOURCE ; recommandation : ajouter la base « évanouir » (2ᵉ groupe) à la prochaine version si le décideur l'accepte — **v1.0.3 laissée inchangée** (elle est sous décision) |

**Bilan des réserves de l'avis favorable sous réserve :** les 3 entrées « à confirmer » et le participe de falloir sont maintenant documentés par sources externes ; il ne subsiste AUCUNE donnée incertaine — subsistent uniquement deux décisions prospectives (ajout évanouir-base en v1.0.4 ; annotation séant/seyant si le décideur le souhaite).

## 5. Métadonnées R1–R5
Présentes et vérifiées (R4 contient le critère conjoint, la liste d'exceptions avec sources, les exemples positifs, les cas rares et la règle de conduite anti-classement-automatique « NE SUFFISENT JAMAIS » ; R5 contient la leçon doutre — aucune normalisation silencieuse). La doctrine R4 est utilisable telle quelle comme référence de la cascade R-GR2 en phase 1, après décision.

## 6. Verdict (point d'arrêt conservé)
- La candidate v1.0.3 est **cohérente à 100 % des contrôles mécaniques ré-exécutables** (24/24), réconciliée avec tous les livrables d'audit, et les réserves documentaires sont levées ou transformées en faits sourcés.
- **Ce rapport n'approuve pas la candidate** : l'approbation appartient exclusivement au décideur (MASTER-AUTONOMOUS-1.0 §5).
- Phase 1 D3-R : **non ouverte**. M11/M12/M13/M14, bancs, comparateur, schéma, tests, journal historique : inchangés (16/16).

## 7. Preuves brutes
`_preuves_coherence.json` (horodatage, empreintes, résultats détaillés, identité de l'outil).
