# D5-P69 — Stabilité des ressemblances sur phrases tenues à part

**Statut : expérience contrôlée exploratoire. Ce résultat ne démontre ni compréhension du français, ni acquisition de catégories grammaticales ou de sens.**

## Question

Lorsqu'une paire de formes présente des profils contextuels similaires dans TRAIN, cette relation de similarité persiste-t-elle dans des phrases distinctes, non utilisées pour construire les profils TRAIN ?

## Protocole

- Les phrases TRAIN et TEST sont fournies séparément.
- Les phrases sont normalisées par le tokenizer P63.
- Une phrase normalisée présente dans les deux partitions provoque un refus explicite (contrôle de fuite).
- Les profils sont construits indépendamment dans chaque partition.
- Le rayon contextuel est paramétrable de 1 à 3 tokens, avec direction et distance conservées.
- Seules les formes présentes dans les deux partitions et atteignant le support minimal sont comparées.
- Pour chaque paire, le programme calcule le Jaccard dans TRAIN, le Jaccard dans TEST et l'écart absolu entre les deux scores.
- Les empreintes SHA-256 des partitions sont conservées pour la traçabilité.

## Démonstration synthétique

TRAIN :
- Le chat mange ici.
- Le chat dort dehors.
- Le chien mange dehors.
- Le chien dort ici.

TEST :
- Un chat mange dehors.
- Un chat dort ici.
- Un chien mange ici.
- Un chien dort dehors.

Dans ce petit dispositif construit à la main, les contextes partagés de « chat » et « chien » changent entre partitions, mais leur relation de similarité peut rester identique. Le test vérifie cette propriété mathématique sur un exemple contrôlé ; il ne constitue pas une découverte linguistique indépendante.

## Mesures et interprétation

L'écart absolu proche de zéro indique que le score de similarité entre deux formes est stable entre les deux partitions. Un score stable n'implique pas que les formes ont le même sens, la même fonction grammaticale ou la même catégorie. Il indique uniquement que la relation calculée par cette représentation distributionnelle se maintient sur ces données.

Le rayon 2 ou 3 ajoute des voisins plus éloignés ; cela peut augmenter l'information disponible, mais aussi introduire du bruit. Il faut comparer les résultats et ne pas choisir le rayon après inspection d'un TEST présenté comme indépendant.

## Limites et suite nécessaire

Le corpus est minuscule, artificiel et rédigé par les auteurs. Les phrases TEST sont inédites pour le calcul, mais pas issues d'une collecte indépendante. Les observations partagent volontairement une structure simple. Le tokenizer P63 reste lui-même un composant préexistant.

La suite scientifique exige un corpus français externe, une séparation par document ou source, des annotations indépendantes et un protocole fixé avant consultation du jeu final. Les résultats devront être comparés à des baselines simples et à des contrôles négatifs. Aucun résultat de P69 ne doit être présenté comme une compréhension ou une découverte générale.
