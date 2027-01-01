# D5-P57 — Première induction symbolique générique

**Statut : prototype expérimental contrôlé. Aucune intégration dans le moteur principal.**

## Question testée

Peut-on extraire automatiquement une règle explicite à partir d'exemples étiquetés, puis l'appliquer à une combinaison d'attributs qui n'apparaissait pas exactement dans TRAIN ?

## Mécanisme

Le module `inducteur_regles.py` reçoit des exemples structurés :
- `features` : dictionnaire d'attributs observés ;
- `label` : classe attendue.

Il énumère des conjonctions `attribut = valeur`, calcule leur support et leur précision sur TRAIN, puis conserve les règles dépassant les paramètres déclarés. Un plafond `max_candidats` (10 000 par défaut) estime le volume combinatoire avant l'énumération et refuse explicitement les espaces trop grands, afin d'éviter une explosion mémoire/CPU silencieuse. À l'application :
- aucune règle correspondante : abstention ;
- règles applicables unanimes : prédiction ;
- règles applicables en désaccord : conflit explicite, sans choix arbitraire.

L'évaluation DEV est séparée et ne modifie pas les règles apprises.

## Test synthétique de transfert

TRAIN contient deux couleurs et deux formes. Le label dépend de la couleur. La combinaison « rouge + triangle » n'est pas présente dans TRAIN ; le système peut néanmoins produire A à partir de la règle apprise « couleur = rouge ».

Le système doit s'abstenir pour une couleur inconnue (« jaune »). Un autre test construit des exemples contradictoires et vérifie que l'inducteur ne tranche pas arbitrairement.

## Ce que cela démontre — et ne démontre pas

Cela vérifie le fonctionnement d'une induction de conjonctions symboliques sur des caractéristiques déjà extraites. Cela ne démontre PAS :
- l'acquisition autonome du sens des attributs ;
- l'extraction de caractéristiques depuis une phrase française ;
- l'apprentissage d'une règle grammaticale ;
- le transfert à des mots inconnus ;
- une intelligence générale ou une découverte scientifique.

Les attributs sont fournis par les données d'entrée. L'extraction linguistique doit être étudiée séparément, puis évaluée sans fuite.

## Protocole de progression

1. Vérifier les règles candidates sur TRAIN.
2. Mesurer les performances sur DEV sans réapprentissage.
3. Ajouter des contre-exemples qui distinguent règle causale et corrélation de surface.
4. Comparer à B0 (abstention), B1 (attribut dominant/majoritaire) et B2 (patrons fixes).
5. Geler le code, les paramètres et les caractéristiques avant une VAL détenue indépendamment.
6. Ne promouvoir aucune règle dans MEC-LLM sans provenance, validation et mécanisme de révocation.

## Tests

Tests synthétiques : induction, transfert de combinaison, abstention, conflit, support minimal, plafond combinatoire, paramètres invalides et entrées non conformes. La CI exécute les tests sur Python 3.11 et 3.14.

**Résultat attendu à ce stade :** validation du mécanisme expérimental et de ses limites, pas preuve d'une généralisation linguistique.