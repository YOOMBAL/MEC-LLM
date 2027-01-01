# D5-P68 — Profils distributionnels locaux

**Statut : proposition exploratoire de similarité contextuelle ; aucune catégorie grammaticale n'est inférée.**

## Question
Deux formes lexicales observées dans des contextes voisins similaires peuvent-elles être rapprochées sans leur fournir de classe, de sens ou de POS ?

## Méthode
Pour chaque token, le système collecte les voisins immédiats observés à gauche et à droite, avec une direction explicite. Deux formes sont comparées par similarité de Jaccard entre leurs ensembles de contextes. Les paires dépassant un seuil sont proposées comme candidates, avec les contextes communs et les profils complets pour audit.

## Exemple contrôlé
Dans « Le chat mange… », « Le chat dort… », « Le chien mange… » et « Le chien dort… », les profils de « chat » et « chien » partagent notamment les contextes gauche `GAUCHE:le` et droits `DROITE:mange` / `DROITE:dort`. Le système peut donc proposer une similarité contextuelle sans savoir ce que désignent ces formes.

## Limites
Le voisinage local est très pauvre : les articles fréquents peuvent produire des similarités trompeuses ; les variations morphologiques, la distance, l'ordre libre et les ambiguïtés ne sont pas traités. Une similarité distributionnelle n'implique ni synonymie, ni même catégorie grammaticale identique. Le corpus est synthétique et conçu par les auteurs.

## Suite
P69 devra évaluer ces candidats sur des exemples nouveaux, des contrôles négatifs et une baseline de fréquence, puis déterminer si le résultat persiste sur un corpus français externe annoté indépendamment.
