# PLAN DE CORRECTION CLASSÉ PAR PRIORITÉ (+ ANALYSE DES RISQUES DE RÉGRESSION) (GO D3-R §7.4 et §7.7)

**Pré-condition** : nouvelle autorisation explicite (campagne D3-R, cf. `CAMPAGNE_D3R.md`). Aucun de ces items n'est exécuté. Modules modifiables sous Option A : **M14 uniquement** (+ tests). M13, M11, M12, schéma, bancs historiques : gelés.

## Ordre de priorité et dépendances

```
P0 (socle) ──► P1 (perception) ──► P2 (couverture) ──► P3 (conventions) ──► Gel + évaluation
 L-LEM          G-GARDES            Q-QUANT, C-CONN,      CV-arbitrages
                                    R-REF, CMP-CMP, NEG-NEG, INC-INC
```

Chaque item : objectif · module · approche générale · tests · risques.

## P0 — L-LEM : lemmatisation générale à confiance graduée

- **Objectif** : éliminer les 43 non-conformités `lemme_brut_non_canonique` et les corruptions `repaer/prépaer` ; ne plus jamais émettre un radical comme lemme certifié.
- **Module** : M14 (nouveau bloc `_lemmatiseur` + tables déclarées ; suppression de la règle `radical[:-1]+"er"` et de la logique actuelle de `_reparer_lemme`).
- **Approche** : cf. `ETUDE_LEMMATISATION_D3R.md` (tables irréguliers fermées ~100 verbes ; paradigmes 1er/2e/3e groupe ; homographes ; inconnu explicite ; nominal d'abord).
- **Tests** : corpus de conjugaison interne (~60 verbes témoins × formes) ; 8 classes de paradigmes unitarisées ; re-run tests M14 (39, certains attendus re-déclarés si la sortie évolue — chaque changement justifié au journal) ; bancs D0 + régression 46 ; mesure B-DEV à chaque itération (JAMAIS le banc D3).
- **Risques de régression** : (R1) re-canalisation fausse de radicaux vers des lemmes plausibles mais erronés → sortir du PROBABLE avec incertitude quand le paradigme est rare ; (R2) verbalisation de noms en -ée/-é avec déterminant (journée, idée) → garde nominale stricte testée sur noms ; (R3) collision avec les gardes D2 existantes (ADJECTIFS_M14, PARTICIPE) → re-run complet des suites D2 ; (R4) lemmes actuels corrects qui changeraient (regression “a inauguré”, “est né”, “cousu”) → corpus de conjugaison couvre ces cas (table irréguliers) ; (R5) plus lent (mesure du temps d'exécution sur 101 phrases, objectif <2 s).

## P0 — G-GARDES : politique « nominal d'abord » + gardes anti-fantômes

- **Objectif** : zéro événement fantôme (`pu`, `ecol`, `entrer`, `po`, `saint-lou`, `cher`, `desormer`, `maternell`, copules orphelines).
- **Module** : M14 (garde de cluster unifiée).
- **Approche** : une forme verbale proposée par M13 ne devient cluster QUE si : lecture verbale confirmée (table/paradigme confiance≥paradigme) ET aucune lecture nominale/conjonction/préposition/adverbe déclarée ne prime ; token capitalisé interne → jamais verbe ; connecteurs fermés (puis, car, donc, mais, ni, et, ou) jamais clusters ; `entre`/`en` prépositionnels exclus sauf sujet pronominal adjacent ; copule sans attribut/lieu détectable → supprimée ou gardée avec statut inconnu déclarée.
- **Tests** : unitaires par garde (cas positifs ET négatifs : « École », « Pu » en début de phrase sont des noms) ; re-run bancs D0 ; B-DEV garde.
- **Risques** : sous-génération (gardes trop dures bloquent de vrais verbes : « Puis il part » — le connecteur puis EST un verbe possible ? non, mais « Puis-je ? » existe → garde contextuelle interrogative) ; interactions L-LEM (ordre des passes) ; re-test complet D2 (32 phrases) obligatoire.

## P1 — C-CONN : connecteurs temporels/causaux complets

- **Objectif** : dès que, tant que, à moins de/que, au cas où, grâce à, à cause de, faute de, avant/après de+GN déverbal → conditions/causes/temps correctes ; maintien de si/quand/parce que/donc.
- **Module** : M14 (`_conditions` + lexique connecteur→{type, causalite_explicite} déclarée au journal).
- **Tests** : unitaires par connecteur (positif/négatif sans causalité) ; re-test « plus…que » et équivalences 20/20 (le mot « que » est impliqué) ; re-run D0.
- **Risques** : régression historique D7 sur « que » (déjà rencontrée en D1) → la modification de tout lexique contenant « que » exige le re-test de la suite équivalences ; causalité inventée sur simple succession → la règle exige le connecteur textuel (R-D-53 inchangée).

## P2 — Q-QUANT : quantités, transferts, partitif, proportions, opérateurs

- **Objectif** : EVL-044 (12 initiale + 4 transférée + partitif), EVL-055 (10/7 admis), EVL-043/051 (moitié), EVL-045/053 (moins de/plus de), EVL-042 (distribuée), EVL-047/048/056.
- **Module** : M14 (`_quantite_num` + nouvelle `_transfert`).
- **Approche** : grammaire déclarée du transfert (verbe donner/vendre/offrir/prêter + partitif `en` → REF même entité + Q transférée) ; opérateurs (au_moins, au_plus, plus_de, moins_de, exactement, entre) ; fractions déclarées (moitié/tiers/quart + portee partielle) ; proportions (total dans segment prépositionnel « sur N ») ; grandeurs étendues par table déclarée (poids, durée, température, vitesse, prix, monnaie).
- **Tests** : unitaires par structure ; collisions possession/transfert ; re-run D0 (le test « Awa a trois mangues » doit rester stable).
- **Risques** : double comptage (possession+transfert) ; changement de famille kilogrammes `autre→poids` = arbitrage de convention CV-03 (déclaré, re-tests D2 mis à jour JUSTIFIÉS) ; opérateur `au_moins` par défaut (convention C3) à préserver.

## P2 — R-REF : références, dislocation (tête de GN), partitif

- **Objectif** : EVL-081 (elle→porte), EVL-044/051 (en→mangues/moutons), EVL-037 (la→boutique, il→Awa), EVL-116 (que relatif).
- **Module** : M14 (`_reference`, nouveau mini-parseur GN).
- **Tests** : unitaires tête/complément ; partitif ; coordination objet ; re-run « Le bébé, il pleure » et possessifs (D2) ; ambiguïtés restent AMBIGUES.
- **Risques** : sélection par tête change des cas D2 corrects par proximité → re-run complet D2 + suite équivalences ; partitif `en` pronom vs préposition (garde contextuelle existante à étendre, pas remplacer).

## P2 — CMP-CMP : comparaisons répétables + superlatif + multiplicateur

- **Objectif** : EVL-112/116 (le_plus), 115/119 (aussi…que correct), 121 (coordonnées), 114 (×2), 120 (implicite), 118 (ellipse).
- **Module** : M14 (`_comparaisons`).
- **Tests** : unitaires ; ÉQUIVALENCES 20/20 OBLIGATOIRES ; cas « plus…que » D2 inchangés.
- **Risques** : régression D7 connue ; double CMP dans une phrase (ordre des a/b) ; implicite (« Contrairement à ») peut créer des comparaisons fautives sur simples compléments → règle à antécédent strict.

## P2 — NEG-NEG + INC-INC : double négation, ni…ni, incertitudes

- **Objectif** : EVL-025/026/027 (polarité finale déduite, DEDUIT), EVL-033 (ni…ni sur les deux membres), EVL-034/122/124 (`formulation_inhabituelle`), EVL-125 (`information_absente` tronquée).
- **Module** : M14 (`_negations` + détection de troncature : phrase sans ponctuation finale / dernier token conjonction).
- **Tests** : unitaires ; négatifs (« n'est pas vrai qu'il a menti » : quelle polarité attendue selon règle déclarée — la règle doit être écrite AVANT, arbitrage inclus) ; re-test `ne…que` restrictif (D2).
- **Risques** : inversion de polarité erronée sur des négations simples → bornes strictes (enveloppe = être + adjectif évaluatif / pas vrai/impossible + complétive) ; `ni…ni` sans négation noyau.

## P3 — CV-ARB : arbitrage des 7 conventions divergentes

- **Objectif** : décision EXPLICITE (décideur humain) sur CV-01→CV-07 (QI oui_non/fait ; quel/distance ; kilogrammes→poids ; rôle distribuee ; état eventuel des subordonnées futures ; lemme composé ; dimension multiplicateur), puis implémentation côté M14 + journal + re-tests.
- **Risques** : chaque changement de convention casse potentiellement un test D2 (ex. kilogrammes→poids vs « colis pèse cinq kilogrammes ») → mise à jour JUSTIFIÉE des tests (R-D-71 : jamais silencieuse) ; rester cohérent avec le constructeur de référence C quand c'est lui qui fonde la convention.

## P3 — M15-PREP : préparation D4 (hors périmètre de D3-R, aucun code)

Coréférence inter-phrases, dislocations inter-énoncés, chaînes : la conception du banc D4 doit reprendre les 16+13 cas exclus (cf. `AUDIT_BANC_D3R.md` §2-3) après arbitrage du registre AN-01/02.

## Analyse consolidée des risques de régression (GO §7.7)

1. **Le plus grand risque est la couche lemmatique (L-LEM)** : elle touche TOUTES les sorties. Mitigation : implémentation PARADIGME PAR PARADIGME avec mesure B-DEV à chaque étape ; gel intermédiaire possible ; table d'irréguliers fermée pour les verbes déjà corrects.
2. **Second risque : les gardes (G-GARDES)** — sous-génération. Mitigation : chaque garde a un cas positif ET négatif dans les tests ; mesure de RECALL sur B-DEV (pas seulement précision).
3. **Troisième risque : « que »** (connecteurs + comparaisons) — régression D7 documentée deux fois. Mitigation : suite équivalences 20/20 à chaque patch la touchant.
4. **Quatrième risque : conventions** — chaque arbitrage modifie des sorties valides. Mitigation : arbitrages en FIN de campagne, un par un, re-test complet.
5. **Risque méthodologique** : ré-introduire du banc-fitting. Mitigation : protocole `PROTOCOLE_DEV_EVAL_D3R.md` (bancs inédits, interdiction d'utiliser le vocabulaire des bancs dans les tables, contrôle indépendant des attendus, D3 historique en régression seulement).

## Critère d'arrêt de campagne

Si après P0+P1 la mesure B-DEV strict < 40 %, ré-auditer avant de continuer (les P2/P3 ne rattrapent pas une perception cassée). Si inventions > 0 à la fin, NO-GO automatique (tolérance zéro).
