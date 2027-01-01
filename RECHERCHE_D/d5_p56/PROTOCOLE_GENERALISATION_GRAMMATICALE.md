# D5-P56 — Protocole préenregistré de généralisation grammaticale

**Statut : protocole de recherche — pas un résultat expérimental.**  
**Branche :** `research/d5-p56-generalisation-protocol`  
**Point de départ :** D5-P55, sans modification de ses fichiers.

## 1. Question scientifique

Le système peut-il acquérir une règle grammaticale à partir d'observations d'apprentissage, puis l'appliquer correctement à des exemples nouveaux, sans que les mots, phrases, patrons ou réponses attendues du test aient été encodés dans ses lexiques, règles, tests ou paramètres ?

La réussite sur des patrons explicitement programmés ne constitue pas une preuve d'apprentissage ni de généralisation.

## 2. Hypothèses concurrentes

- **H1 — transfert de règle :** le système extrait une règle explicite, en indique les conditions et la transfère à des formes lexicales jamais vues.
- **H2 — mémorisation lexicale :** la performance dépend des mots ou formes présents dans les lexiques.
- **H3 — mémorisation de patrons :** la performance dépend de structures proches des exemples d'entraînement.
- **H4 — heuristique superficielle :** la performance repose sur des indices de surface qui échouent sur des contre-exemples contrôlés.

Les résultats doivent permettre de distinguer ces hypothèses ; un score global seul ne suffit pas.

## 3. Séparation stricte des données

Trois ensembles sont obligatoires :

1. **TRAIN** : exemples autorisés pour apprendre ou construire la règle.
2. **DEV** : exemples autorisés pour corriger le mécanisme et choisir les paramètres.
3. **VAL-AVEUGLE** : exemples inédits, gardés par un dépositaire indépendant, jamais visibles par les développeurs ni par l'agent avant le gel du système.

Le dépositaire VAL ne communique ni les phrases, ni les lexiques, ni les étiquettes, ni les distributions détaillées avant le gel. Il ne transmet qu'un manifeste signé et un engagement d'intégrité (SHA-256) du paquet chiffré ou conservé hors dépôt. Le contenu VAL est ouvert après gel, puis son empreinte est vérifiée.

**Interdiction :** utiliser VAL pour corriger le système puis continuer à appeler le même jeu « aveugle ». Après toute correction inspirée par VAL, ce jeu devient DEV ; une nouvelle VAL indépendante est nécessaire.

## 4. Construction du test indépendant

Le dépositaire constitue au minimum 240 cas, rédigés indépendamment des auteurs du moteur :

- 60 cas de transfert lexical : lemmes et noms absents de TRAIN/DEV ;
- 60 cas de transfert structurel : structures nouvelles combinant des règles apprises ;
- 60 contre-exemples minimaux : une modification contrôlée doit changer ou invalider l'analyse ;
- 60 cas hors domaine ou ambigus : le système doit s'abstenir plutôt que fabriquer une analyse.

Les cas doivent couvrir plusieurs genres/nombres, accords, rôles sémantiques et contextes. Les items doivent être répartis par familles de phénomènes, et non par simple tirage aléatoire de phrases quasi identiques. Les variantes d'une même phrase, d'un même lemme ou d'un même patron restent dans une seule partition.

Le dépositaire fournit les références attendues, les justifications linguistiques et les cas litigieux. Les désaccords de référence sont arbitrés avant ouverture au système ; les items non arbitrables sont exclus et comptabilisés.

## 5. Gel avant évaluation

Avant l'ouverture de VAL, archiver et hacher :

- commit Git exact et arbre source ;
- paramètres, configuration et lexiques ;
- règles acquises et leur provenance ;
- dépendances et version Python ;
- commande exacte d'exécution ;
- sortie de TRAIN/DEV ;
- code d'évaluation et barème ;
- manifeste VAL scellé, détenu indépendamment.

Le moteur ne peut pas accéder au réseau ni à des fichiers contenant VAL pendant l'évaluation. Toute modification après gel invalide l'essai.

## 6. Baselines et ablations obligatoires

Exécuter sur les mêmes cas :

- **B0 — abstention :** référence minimale pour mesurer la valeur ajoutée ;
- **B1 — lexique seul :** désactive l'inférence de règles ;
- **B2 — patrons codés :** mécanisme actuel sans apprentissage nouveau ;
- **M — MEC-LLM complet :** règles acquises et mécanisme de transfert ;
- **A — ablation :** retirer une règle ou une source de preuve à la fois.

Les baselines doivent être gelées avec le même protocole. Toute différence de ressources ou de données doit être déclarée.

## 7. Mesures préenregistrées

Rapporter séparément :

- exactitude des rôles et relations ;
- précision, rappel et F1 sur les analyses produites ;
- taux d'abstention ;
- taux de fausses affirmations sur les cas ambigus/hors domaine ;
- exactitude sur le transfert lexical et structurel ;
- exactitude sur les contre-exemples minimaux ;
- traçabilité : règle invoquée, prémisses, source et version ;
- cohérence : même règle appliquée à des transformations contrôlées ;
- coût : temps, mémoire et nombre d'étapes.

Présenter les dénominateurs, intervalles de confiance et résultats par catégorie. Ne jamais masquer les erreurs par un score agrégé.

## 8. Critères de succès et d'échec

Un transfert n'est considéré comme démontré que si :

1. le système dépasse B0, B1 et B2 sur VAL-AVEUGLE ;
2. le gain concerne les catégories lexicales et structurelles inédites, pas seulement les cas proches de TRAIN ;
3. les contre-exemples sont correctement distingués ;
4. l'abstention est fiable sur les cas ambigus/hors domaine ;
5. les règles et preuves produites sont inspectables et reproductibles ;
6. le dépositaire confirme l'absence de fuite et l'intégrité du jeu.

Un résultat négatif, nul ou ambigu est publié comme tel. Aucun seuil de réussite ne peut être choisi après consultation des résultats VAL.

## 9. Rapport d'évaluation obligatoire

Le rapport doit inclure : commit gelé, empreintes, manifeste du jeu, nombre d'items exclus, versions des baselines, commandes, résultats complets, erreurs représentatives, intervalles de confiance, écarts au protocole et déclaration du dépositaire.

Les tests écrits par les auteurs du moteur restent des tests internes, même s'ils sont nombreux et réussis.

## 10. État actuel et prochaine action

Le dépôt contient maintenant :
- les contrôles D5-P59 : baseline majoritaire, permutation reproductible des labels et métriques séparant exactitude globale, couverture et exactitude sélective ;
- un vérificateur strict d'intégrité SHA-256 du paquet VAL ;
- un lanceur qui transmet les cas à un adaptateur sans transmettre les références, contrôle les sorties et les délais ;
- un scorer exact séparé, exécuté après la production des prédictions ;
- des tests synthétiques de bout en bout sur Python 3.11 et 3.14 ;
- un prototype D5-P57 d'induction de conjonctions symboliques sur caractéristiques structurées.

Ces composants constituent une infrastructure et un prototype d'induction, pas une démonstration de généralisation linguistique. Le lanceur n'est pas un bac à sable : l'exécution d'une vraie VAL exige encore une isolation OS/conteneur sans réseau. Aucun jeu VAL indépendant n'est fourni ni scellé dans le dépôt. Les adaptateurs des baselines et de MEC-LLM ne sont pas encore homologués. Les outils P59 sont des mesures génériques testées sur des cas synthétiques ; ils ne constituent pas encore une comparaison exécutée de B0/B1/B2/M.

**Prochaine étape admissible :** définir le contrat des caractéristiques linguistiques et construire les adaptateurs B0/B1/B2/M sur un même format. Tester d'abord TRAIN/DEV et les contre-exemples, puis geler les versions avant toute VAL externe indépendante.

**Règle de conservation :** cette branche est additive. Ne pas fusionner, réécrire ou supprimer les branches/PR D5-P02 à D5-P55 dans le cadre de cette étape.
