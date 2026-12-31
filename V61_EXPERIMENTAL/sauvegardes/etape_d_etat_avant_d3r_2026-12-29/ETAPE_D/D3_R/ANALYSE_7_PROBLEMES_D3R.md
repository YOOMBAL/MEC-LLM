# ANALYSE DES SEPT PROBLÈMES PRINCIPAUX (GO D3-R §2)

Pour chaque problème : exemples observés · module responsable · cause technique · limites M13 · limites M14 · solution générale envisagée · risques de régression · tests nécessaires. Les identifiants EVL-x renvoient à `RESULTATS_D3.json` (par_cas, revue_manuelle) et `TRACES_D3_M14_SORTIES.json`.

---

## P1 — Canonicalisation lexicale et lemmatisation

- **Exemples** : examine→`examin`, coupée→`coup`, attendaient→`attender`, finissait→`finisser`, préparée→M14 `prépaer`, répare→M14 `repaer`, raté→`rat`, admis→`adm`, s'inquiète→`s'inquiet`. 29/71 événements en radical, 17 absents, 43 non-conformités de type `lemme_brut_non_canonique`.
- **Responsable** : M13 (production de radicaux) + M14 (consommation sans canonicalisation générale).
- **Cause technique** : M13 = tables (63 présent, 31 PP) + règles de suffixe normalisées ; branche accentuée à double passe qui annule la règle « é→er » ; imparfait → radical+« er » (1er groupe seulement) ; présent/PP → radical pur. M14 : table manuelle de 96 radicaux + `radical[:-1]+"er"`.
- **Limites M13** : aucun statut d'incertitude de lemme ; aucun paradigme par groupe ; homographes non distingués ; noms/adjectifs verbalisés.
- **Limites M14** : table lexicalite calée sur les bancs de dev ; corruption `+er` ; pas de couple (radical, lemme probable, confiance).
- **Solution générale** : couche de lemmatisation à confiance graduée (études dans `ETUDE_LEMMATISATION_D3R.md`) : tables d'irréguliers (~100 verbes, liste fermée déclarée) + paradigmes par groupe avec gardes + statut inconnu explicite. Jamais une liste de mots de D3.
- **Risques de régression** : sur-stemming de noms (idea→ider), confusions d'homographes (est/est, a/à), corruption existante si la règle `[:-1]+"er"` n'est pas retirée, rupture du gel M13 si Option B.
- **Tests** : corpus de conjugaison interne (~60 verbes × formes) ; unitaires par règle ; re-run bancs D0 (20) + tests M14 (39) + tests M13 (65) ; mesure sur B-DEV/B-VAL inédits.

## P2 — Identification des participants et rôles

- **Exemples** : EVL-061 agent=Soudain (inversion) ; EVL-071 patient=saison (complément du nom) ; EVL-081 elle→bureau au lieu de porte ; EVL-128 Pout/Saint-Louis consommés ; EVL-052 « avoir » fantôme à la place de vendre/patient vases.
- **Responsable** : M13 (pas de catégorie nom propre/adverbe ; morphologie sur majuscules) et M14 (rôles par position gauche/droite, tête de GN non calculée).
- **Cause technique** : M14 attribue agent = premier GN nominal à gauche du cluster, patient = premier nominal à droite ; pas d'analyse de la structure du GN (tête vs complément), pas d'inversion, pas de gardes majuscules.
- **Limites M13** : `Soudain`→nom_adjectif, `Pout`→participe, absence de NER.
- **Limites M14** : pas de tête de GN, pas d'inversion, candidats de coréférence ordonnés par proximité.
- **Solution générale** : parseur de GN (déterminant/adjectif/tête/complément) ; garde « mot capitalisé interne → nom propre » ; règle d'inversion (verbe initial sans sujet pronominal → GN droit = sujet) ; règle dislocation = TÊTE du GN.
- **Risques** : les inversions rares mal déclenchées ; la règle de majuscule casse « Le/La » en début (gardes) ; GN complexes mal segmentés (rappel des erreurs `s`/`urs`).
- **Tests** : unitaires inversion/dislocation/GN ; bancs inédits avec prénoms ouest-africains et toponymes ; régression EVL-061/071/081/128 seulement en fin de campagne (banc historique = régression, jamais développement).

## P3 — Négations simples, doubles négations, litotes

- **Exemples** : EVL-025 `n'est pas impossible que… gagne` (attendu affirmée déduite) ; EVL-026 `N'est-il pas vrai que` ; EVL-027 `n'est pas vrai que… menti` (attendu mentir niee — M14 nie l'ENVELOPPE, pas l'encaissée) ; EVL-033 `ni…ni` ; EVL-022/024/035/038 négations correctes mais événements en radical.
- **Responsable** : M14 (sémantique de la portée) ; M13 fournit negations {noyau, porteur, seconde_partie} correctes sur les formes simples.
- **Cause technique** : M14 applique la polarité à l'événement du noyau (« est ») et ne descend pas dans la complétive ; pas de règle de double négation ; `ni…ni` non modélisé.
- **Limites M13** : « ne…que » seconde_partie=null ; porteur null sur impératifs.
- **Limites M14** : portée = clause ; pas de traversée complétive ; pas de stack de négations.
- **Solution générale** : règle déclarée de DOUBLE NÉGATION (pas…pas/plus/rien/ jamais dans l'enveloppe être+adjectif évaluatif → polarité finale déduite avec statut DEDUIT + règle déclarée) ; `ni A ni B` → négation portée par les deux coordonnés ; complétive encaissée : polarité appliquée au verbe encaissé.
- **Risques** : la double négation mal bornée change des polarités correctes (garder statut DEDUIT + justification) ; interaction avec « ne…que » restrictif (déjà testé D2 — re-tester).
- **Tests** : unitaires litote/double négation/ni…ni ; vérifier `ne…que` reste affirmé ; cas négatifs (« il n'est pas vrai qu'il est venu » reste au niveau factuel de la règle déclarée).

## P4 — Quantités, transferts, partitif « en », unités, portée

- **Exemples** : EVL-044 `en donne quatre` (Q transférée absente) ; EVL-055 proportion 10/7 ; EVL-043/051 `la moitié des` ; EVL-045/053 `moins de`/`plus de` émis `egal` ; EVL-042 rôle `distribuee` vs `statique` ; EVL-047/056 unités temporelles/loyer non détectées ; EVL-048 `peu de riz`.
- **Responsable** : M14 (moteur `_quantite_num`), M13 (valeur_probable sur nombres en toutes lettres OK).
- **Cause technique** : `_quantite_num` gère numéral+nom+unité et possession ; pas de grammaire du partitif (`en` + verbe de transfert), pas de proportions ni fractions, opérateurs ≤/> non cartographiés, familles de grandeurs limitées (`kilogrammes→autre`).
- **Limites M13** : aucune (valeurs numériques fiables).
- **Limites M14** : couverture opérateurs/rôles/grandeurs partielle ; conventions divergentes du banc (poids, distribuee).
- **Solution générale** : grammaire de transfert (posséder/initiale → donner/vendre/transféré ; partitif `en` = référence à la même entité) ; opérateurs déclarés (au_moins/au_plus/plus_de/moins_de/exactement) ; fractions déclarées (moitié=0,5 ou portee partielle+fraction string) ; proportions (total/part) ; table grandeurs alignée sur les attendus après arbitrage de convention.
- **Risques** : double comptage possession+transfert ; interaction avec R-D-50 (quantificateurs) ; changement de `autre→poids` casse le test D2 « colis pèse cinq kilogrammes » (à re-déclarer et re-mesurer).
- **Tests** : unitaires transfert/partitif/proportion/fraction/opérateurs ; bancs inédits de quantités ; re-run bancs D0.

## P5 — Connecteurs temporels et causaux

- **Exemples** : EVL-058 `dès que`, EVL-069 `tant que`, EVL-109 `à moins de`, EVL-101 `grâce à`, EVL-103 `à cause de` ; EVL-064 `avant de + infinitif` ; EVL-068 `à notre arrivée` ; côté OK : si/quand/parce que/donc/au cas où.
- **Responsable** : M14.
- **Cause technique** : `_conditions` ne connaît qu'un sous-ensemble de connecteurs (R-D-52/53 déclarées mais implémentation tronquée) ; pas de catégorie « infinitif prépositionnel » ni « GN déverbal » (notre arrivée).
- **Limites M13** : `dès/tant` non marqués comme conjonctions de subordination (CONJ_SUB partiel).
- **Limites M14** : lexique de connecteurs interne incomplet.
- **Solution générale** : table déclarée connecteur→{type, causalite_explicite} étendue (dès que, tant que, à moins que/de, au cas où, grâce à, à cause de, faute de, sans) + règles GN déverbaux (à/avant/après + nominal déverbal → temporelle avec antécédent cité).
- **Risques** : faux positifs de causalité (« grâce à » dans une simple mention) — la règle exige le connecteur textuel (déjà R-D-53) ; « à cause de » vs « parce que » (niveau GN vs clause).
- **Tests** : unitaires par connecteur ; cas négatifs sans causalité ; re-tester « plus…que » (risque D7 historique si « que » modifié).

## P6 — Comparaisons, superlatifs, comparaisons coordonnées

- **Exemples** : EVL-112 `le_plus` ; EVL-116 superlatif+relative ; EVL-115/119 `aussi…que`→egal_a décalé ou absent ; EVL-121 « plus cher que X, mais moins que Y » ; EVL-114 multiplicateur 2 ; EVL-120 « Contrairement à » ; EVL-118 ellipse « qu'à la ville ».
- **Responsable** : M14.
- **Cause technique** : le comparateur M14 cartographie `plus/moins/aussi…que` sur un motif linéaire unique ; superlatif, coordination de comparaison et multiplicateur hors motif ; égalité décalée (termes a/b pris dans le mauvais segment).
- **Limites M13** : aucune directe (motifs textuels).
- **Limites M14** : un CMP par phrase, pas de fusion des deux comparatives de « coûte plus… mais moins… ».
- **Solution générale** : règle générale « opérateur comparatif + segment que… → CMP(opérateur, a=sujet du segment, b=contenu après que, dimension=adjectif) » répétable ; superlatif = CMP(le_plus/le_moins, b=ensemble) ; multiplicateur = champ multiplier (nombre avant plus) ; coordination → CMP multiples.
- **Risques** : régression historique D7 « plus…que » — TOUTE modification de « que » exige re-test des équivalences (20/20) ; égalité déjà testée en D2.
- **Tests** : unitaires superlatif/coordination/multiplicateur/implicite ; suite équivalences inchangée 20/20.

## P7 — Références, dislocations, noms propres, homographes

- **Exemples** : EVL-081 elle→bureau (tête vs complément) ; EVL-044/051 partitif `en` sans REF ; EVL-037 `la` REF absente, `il` AMBIGU (attendu louer par Awa) ; EVL-116 `que` relatif ; EVL-102 `il` consécutif ; EVL-127 fragments `s`/`urs` (tokenizer œ) ; EVL-128 homographe `entre`.
- **Responsable** : M14 (résolution), M13 (tokenisation œ, homographes).
- **Cause technique** : sélection du candidat par proximité au lieu de structure (tête de GN) ; partitif `en` non modélisé comme référence nominale ; relatif `que` déjà géré D2 mais non re-branché ici (EVL-116 chaîne brisée par radical `cit`).
- **Limites M13** : œ détruit ; `entre` ambigu par règle ; `Celle-ci`/`Ce dernier` (EVL-078/079, exclus D3) à venir en D4.
- **Limites M14** : pas de modèle du GN ; REF limitée aux pronoms listés.
- **Solution générale** : résolution par TÊTE de GN disloqué ; `en` partitif → REF vers la Q/entité du nom antérieur ; pré-normalisation œ côté M14 (le tokenizer M13 est gelé : M14 peut re-segmenter le texte brut pour compensation déclarée).
- **Risques** : coréférence inter-phrases interdite (M15) — rester intra-phrase ; pré-normalisation = double analyse (coût, divergence tokens M13 — documenter la règle).
- **Tests** : unitaires dislocation GN complexe, partitif, relatif ; bancs inédits avec œ ; régression « Le bébé, il pleure » et famille possessive.
