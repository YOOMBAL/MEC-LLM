# D5-P63 — Induction de cadres de surface depuis des phrases brutes

**Statut : preuve de concept exploratoire ; pas de grammaire française complète, pas de compréhension sémantique.**

## Question
Peut-on extraire une régularité linguistique observable d'un petit corpus de phrases françaises sans fournir au programme un lexique, des catégories grammaticales, un arbre syntaxique, des labels ou la règle cible ?

## Méthode
Le programme reçoit exclusivement des phrases brutes TRAIN. Il :
1. tokenise les mots et normalise la casse et les apostrophes ;
2. vérifie que les phrases ont une longueur homogène ;
3. compte les formes observées à chaque position ;
4. repère les formes récurrentes à plusieurs positions ;
5. regroupe les positions partageant ces formes et construit un cadre de surface ;
6. vérifie des phrases distinctes en laissant ouvertes les positions qui n'ont pas d'ancrage appris.

Le corpus de démonstration comporte cinq phrases, sans annotation. Le contrôle utilise notamment une phrase contenant de nouveaux noms et un nouveau verbe. Le modèle peut la déclarer compatible parce que les positions d'ancrage observées restent compatibles, alors que les autres positions demeurent ouvertes.

## Ce que cela montre
Il s'agit d'une première extraction de régularités à partir de texte brut, sans appeler le parseur P22 et sans fournir d'étiquettes grammaticales. La généralisation testée concerne la compatibilité d'un motif positionnel et le transfert vers des mots non vus dans les positions ouvertes.

## Ce que cela ne montre pas
- Le système n'a pas découvert que les ancrages sont des déterminants.
- Il n'a pas identifié sujet, verbe, objet, agent ou patient.
- Il ne comprend pas les relations sémantiques et ne vérifie pas la plausibilité de la phrase.
- Le corpus est très petit, homogène et artificiellement construit.
- Les phrases de longueurs différentes ne sont pas encore traitées.
- Le test mesure une compatibilité de surface, pas une compréhension ni une généralisation linguistique robuste.

## Risques et suite
Le motif peut être accidentel ou propre au corpus. P64 devra comparer plusieurs corpus, tailles, ordres, phrases perturbées et contrôles négatifs ; tester la stabilité des cadres sous permutation des phrases et variation de longueur ; et mesurer les faux positifs. Les hypothèses grammaticales devront rester distinctes des observations brutes.
