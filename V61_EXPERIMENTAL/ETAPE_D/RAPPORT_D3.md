# RAPPORT D3 — ÉVALUATION INDÉPENDANTE MONO-PHRASE DE M14

**Date** : 2026-12-29 · **Autorisation** : GO D3 exclusif (évaluation mono-phrase ; M15 interdit ; D4/D5 interdits ; AUCUNE modification moteur) · **Moteur évalué** : M14 gelé `e6b2c0c0…` (jamais édité pendant D3 — vérifié en fin de campagne) · **Banc** : `BANC_EVALUATION_FIGE.json` v1.0.1 (empreinte vérifiée + témoin v1.0.1 4/4 identique) · **Réserve permanente** : résultats rapportés par Arena AI, non reproduits indépendamment ; absence de relecture humaine indépendante.

## 0. Verdict (argumenté en §10) : **NO-GO sur la fidélité sémantique au seuil strict** — structure solide, zéro invention, abstentions honnêtes, mais canonicalisation lexicale insuffisante (résultats de développement D2 non transférés).

## 1. Cas exécutés (101, gelés avant le run)

Règle déclarée (`CASES_D3_MONO.json` v2a, sha `e80ea7fe…`) : segmentation M13 = exactement 1 phrase **ET** aucun tag multi-phrase déclaré. Exécution M13→M14 sur la liste gelée uniquement.

- **D1 (20)** : EVL-001→020
- **D2 (18)** : EVL-021→038
- **D3 (18)** : EVL-039→056
- **D4 (15)** : EVL-057→071
- **D5 (2)** : EVL-081, EVL-127
- **D6 (11)** : EVL-099→110 sauf 105
- **D7 (17)** : EVL-111→122, 124→125, 128→130

## 2. Cas exclus (29, documentés)

1. **16 déclarés multi-phrases par le banc** (réservés D4) : EVL-084→098 (tag `coreference_inter_phrases`, items au format `texte`/`multi_phrases` avec `phrase=null`) + EVL-105 (`deux_phrases`).
2. **13 multi-énoncés physiques NON déclarés** — anomalie de construction documentée : EVL-072→080, 082, 083, 123, 126 (le GO annonce 15 multi ; ces 13 cas contiennent 2 énoncés sans le tag). De fait : les 3 cas `classification=ambigue` (EVL-074/075/096), le piège « y » (EVL-083) et la contradiction (EVL-126) sont tous multi-énoncés → **dénominateur « ambiguïtés conservées » sur cas étiquetés ambigus = 0 en D3** ; le comportement d'abstention est mesuré via les attendus d'inconnu (agent_inconnu_non_invente, inconnu_non_invente, incertitudes_origine).

## 3. Empreintes avant / après

**Avant** (`EMPREINTES_AVANT_D3.json`) : modules M14 `e6b2c0c0…`, M13 `085ba302…`, M11, M12, schéma `6d93c156…6bfc`, banc + témoin v1.0.1 4/4 ; gels D1/D2/CODE re-vérifiés (divergence déclarée : JOURNAL étendu en D2 ; VERIF_BASE_V60 : 363 copies absentes du bac à sable, non vérifiables). **Après run** : sorties scellées AVANT comparaison — M14 `e352ca1e697fd079…`, M11 `978f03037118019a…`. **Après campagne** : `GEL_D3.json` (RESULTATS_D3.json, RAPPORT_D3.md, comparateur, liste, plan + re-vérification que les 4 modules sont IDENTIQUES à l'état avant).

## 4. Sorties brutes reproductibles

`ETAPE_D/TRACES_D3_M14_SORTIES.json` (REP complète des 101 cas + empreintes modules/liste/plan) et `ETAPE_D/TRACES_D3_M11_SORTIES.json` (baseline C). Chaîne : Texte → M13 (`085ba302…`) → M14 (`e6b2c0c0…`) → ValideurSemantique. Reproduction : restaurer les modules aux empreintes indiquées et exécuter `analyser(phrase, id)` sur la liste gelée.

## 5. Résultats détaillés (numérateurs/dénominateurs exacts)

### 5.1 Par dimension (M14 | baseline C=M11)

| Dimension | M14 | M11 | lecture |
|---|---|---|---|
| structure valide | **101/101** | 101/101 | aucune erreur de schéma, aucun crash |
| événements (cas) | **14/56** | 1/56 | critère strict : lemme canonique attendu |
| participants (cas) | **15/54** | 1/54 | correspondance par nom |
| négations | **6/18** | 5/18 | polarité/événement |
| quantités | **5/24** | 2/24 | valeur, unité, opérateur, rôle, portée |
| conditions/causes | **9/14** | 5/14 | si/quand/parce que/donc ✓ ; dès que, tant que, à moins de, grâce à, à cause de ✗ |
| interrogations | **1/3** | 0/3 | qui/agent ✓ ; conventions quel/oui_non divergentes (EVL-128/129) |
| références | **6/15** | 1/15 | son/sa/ma corrects ; dislocation et partitif ✗ |
| comparaisons | **2/11** | 1/11 | plus…que ✓ ; le_plus, egal_a partiel, multiplicateur ✗ |
| entités présentes | **3/4** | 0/4 | EVL-128 : noms propres consommés |
| ordre | **1/8** | 1/8 | cascade lemme brut |
| inconnus signalés | **8/12** | 7/12 | agent non inventé ✓ ; INC formulation_inhabituelle/information_absente absentes (4) |
| inventions (tolérance zéro) | **101/101** (0 réelle) | 96/101 (5 réelles) | revue documentée §8 |

**Représentation correcte globale : M14 20/101 · M11 8/101.**

### 5.2 Niveau événement (71 événements attendus)

| | n/71 |
|---|---|
| appariés au lemme strict | **25** |
| en forme brute reconnaissable (radical) | 29 |
| réellement absents | 17 |

La faiblesse dominante de M14 est la **canonicalisation lexicale** : 41 % des événements attendus sont correctement construits (temps/état/polarité/participants souvent justes) mais portent un lemme brut (« visit », « coup », « grinc », « achet », « examin ») et ne satisfont donc pas le critère strict.

### 5.3 Par catégorie du banc

| Catégorie | n | M14 global | M11 global | M14 interprete |
|---|---|---|---|---|
| D1 participants/passives | 20 | **6** | 0 | 18 |
| D2 négations | 18 | **5** | 5 (égalité) | 10 |
| D3 quantités | 18 | **1** | 0 | 15 |
| D4 temporelles/PQP | 15 | **2** | 0 | 12 |
| D5 coréférence (reste mono) | 2 | 0 | 0 | 2 |
| D6 conditions/causes | 11 | **3** | 1 | 5 |
| D7 comparaisons/questions | 17 | **3** | 2 | 14 |

## 6. Erreurs les plus significatives (revue manuelle, toutes documentées dans RESULTATS_D3.json)

1. **EVL-061 « Soudain surgit une tempête »** : inversion non traitée → agent = « Soudain » (adverbe), patient = tempête ; attendu agent = tempête.
2. **EVL-128 « Quelle est la distance entre Pout et Saint-Louis ? »** : noms propres consommés en événements fantômes (« po », « saint-lou », « entrer » depuis la préposition « entre ») ; Pout/Saint-Louis absents des entités.
3. **EVL-062 « Moussa rangea ses affaires, puis quitta le bureau »** : verbe fantôme « pu » (conjonction), agent=affaires, patient=quitta — analyse brisée après coordination.
4. **EVL-081 « La porte du bureau, elle grince… »** : dislocation résolue vers le possesseur (« bureau ») au lieu du possédé (« porte ») ; agent de « grince » = bureau.
5. **EVL-063/071 « sera/seront + participe »** : passive au futur non construite (« fermer »/« terminer » absents) ; « être » temps inconnu + statut ambigu (conséquence déclarée de la décision G.4 : M14 ne corrige pas M13 en silence ; « école » agent de être).
6. **EVL-115/119/121 comparaisons** : « est aussi fréquenté » traité comme PC d'un verbe « fréquenté » ; egal_a partiel (a/b décalés) ; « mais moins que » non coordonné + EV fantôme « cher ».
7. **EVL-026 litote** : double négation non résolue (niee conservé, attendu affirmée déduite).
8. **EVL-101/103** : « grâce à » / « à cause de » → cause non construite (connecteurs déclarés R-D-53 mais non implémentés).
9. **EVL-044** : transfert « en donne quatre » absent (partitif « en »), Q transférée absente.
10. **EVL-125 phrase tronquée** : interprétée sans signaler l'information absente (INC attendue absente).
11. **EVL-124 mots inconnus** : abstention correcte sur le contenu (lemme brut conservé, entité inconnue) MAIS l'incertitude `formulation_inhabituelle` attendue n'est pas déposée.

## 7. Ambiguïtés et inconnues correctement conservées

- **12 statuts ambigu** (EVL-007/031/034/037/063/065/067/101/102/104/120/121) et **13 partiel** : jamais d'arbitrage silencieux ; ex. EVL-007 « il » conservé AMBIGU (Moussa/Ibrahima) alors que l'attendu tranche (compté non conforme, ambiguïté documentée comme légitime).
- **Références 1re/2e personne jamais déduites** (R-D-56) : EVL-065 « notre » et EVL-127 « ma » → INCONNU, conformes aux attendus ; EVL-104 « tu/tes » → INCONNU.
- **Agent non inventé** (attendu `agent_inconnu_non_invente`) : EVL-019, 052, 063, 130 → agent null ✓ (EVL-130 « Qui a mangé… » : QI qui/agent + agent null, conforme).
- **Aucune réponse inventée dans les QI** ; hypotèses jamais promues (R-D-60).

## 8. Inventions éventuelles (tolérance zéro)

- **M14 : 0 invention réelle** après revue documentée. Le scan automatique a produit 3 drapeaux (EVL-013/104/108), chacun levé avec justification : lemme brut du verbe DU TEXTE (« s'arrêter » depuis « s'est arrêté », « pouvoir » depuis « tu pourras ») — déjà comptés comme événements non canonisés. Tout le contenu de M14 est textuellement ancré : **M14 n'invente rien ; il abstient, conserve l'ambigu, ou corrompt des lemmes**.
- **Baseline C (M11) : 5 inventions réelles conservées** — événement « avoir » fantôme construit depuis la préposition « à » (EVL-006 « à sa mère », EVL-066 « à quinze heures », EVL-101 « Grâce à », EVL-109 « À moins de ») + entité fragment « -ce » (EVL-129). M11 produit aussi des entités-fragments (« l'orange a ete », « examine par le medecin ») — ancrées dans le texte donc non inventions, mais bruit grave documenté.

## 9. Comparaison avec les références antérieures (GO §5)

- **Baseline C** : M14 ≥ M11 sur TOUTES les dimensions (aucune régression par dimension ; égalité D2 catégorie 5/18). Écarts majeurs : événements 14 vs 1, participants 15 vs 1, références 6 vs 1, inventions 0 vs 5 réelles.
- **Capacités M13** : la faiblesse dominante (29/71 événements en lemme brut) est héritée de M13 (lemme_probable brut hors lexique, limites D1 documentées) et de la couverture RADICAUX trop faible de M14 (R-D-68) ; bruits hérités : tokenisation « sœurs »→« s »+« urs » (EVL-031), « puis »/« école » résolus verbalement par la chaîne.
- **Développement D2** : banc dev 20/20 (9 interprete/10 partiel/1 ambigu) n'a PAS transféré : le banc de développement, trop étroit et vocabulairement proche du lexique développé, a surestimé la fidélité ; le banc indépendant mesure 20/101 au strict. C'est le résultat central de D3.

## 10. Verdict GO/NO-GO argumenté

**NO-GO sur la fidélité sémantique au seuil strict du banc.**

Pour un NO-GO :
1. Représentation correcte globale **20/101** (19,8 %) au critère strict ; événements stricts 25/71 ; quantités 5/24 ; comparaisons 2/11 ; ordre 1/8.
2. Les résultats de développement (20/20) ne se transfèrent pas : la couverture lexicale (radicaux/lemmes) est un point unique de défaillance non généralisé.
3. Quatre dimensions structurelles manquantes ou partielles : connecteurs temporels/causaux déclarés mais non implémentés (dès que, tant que, à moins de, grâce à, à cause de), superlatif et comparaisons coordonnées, double négation/litote, incertitudes `formulation_inhabituelle`/information_absente sur phrases tronquées ou inhabituelles.

Pour nuancer (et préparer la suite, hors D3) :
1. **Zéro invention, zéro crash, 101/101 valide** : M14 n'affabule jamais ; il abstient, conserve l'ambigu ou corrompt un lemme.
2. **2,5× la baseline C en global**, sans régression par dimension, avec honnêteté épistémique réelle (25 abstentions sur sens déterminé assumées comme non-conformités, jamais créditées).
3. Une part importante des échecs stricts est **récupérable** (29/71 en forme brute : temps/état/polarité/participants souvent justes) — la correction est une campagne de canonicalisation lexicale (lemmatisation), pas une refonte.

**Point d'arrêt respecté** : M14 NON modifié (empreintes re-vérifiées en fin de campagne), M15 non créé, D4/D5 non commencés, banc et attendus intacts, résultats originaux conservés. Toute correction (lemmatisation, connecteurs, comparaisons, conventions QI) nécessitera une nouvelle autorisation et une nouvelle campagne clairement identifiée, sans effacer les présents résultats.

## 11. Limites et anomalies de l'évaluation elle-même

1. Banc : 13 multi-énoncés non déclarés (§2) — le compte « 15 multi » du GO ne couvre pas la réalité du banc ; conséquence : 0 cas ambigu mono.
2. Attendus : conventions divergentes non négociables (QI `oui_non/fait` vs R-D-55 ; rôle quantité `distribuee` vs `statique` ; lemme composé `etre_au_courant`) — comptées non conformes, non adaptées.
3. Comparateur : correspondance par nom + repli accents/radical préfixe-4 pour la détection d'inventions ; chaque drapeau restant a été tranché à la main avec justification (méthode déclarée dans RESULTATS_D3.json).
4. `VERIF_BASE_V60.json` : 363 copies absentes du bac à sable (répertoires d'audit V60 non présents) — non vérifiable, rien à modifier.
5. Témoins : le témoin 8 fichiers correspond à l'état antérieur aux corrections v1.0.1 (documentées dans `corrections_construction` du banc) ; le témoin v1.0.1 (4 fichiers) est identique au banc vivant.
