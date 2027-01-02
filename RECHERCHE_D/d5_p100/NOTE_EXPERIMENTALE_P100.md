# D5-P100 — Induction de règles candidates et confrontation aux contre-exemples

## Objectif
Passer de la simple observation de co-occupations à la formulation d'implications distributionnelles candidates entre deux cadres locaux. Une règle A => B signifie uniquement que les formes observées dans le cadre A apparaissent aussi dans le cadre B avec un support et une confiance suffisants.

## Méthode
- Tokenisation de surface via P63; cadres locaux via la définition gelée de P97.
- Induction exclusivement sur TRAIN.
- Seuils explicites : support minimal, confiance minimale et gain par rapport au taux de base du conséquent.
- Conservation des témoins et contre-exemples TRAIN.
- Exposition des conséquents concurrents partageant le même antécédent.
- Evaluation des règles gelées sur TEST, sans réentraînement ni modification du modèle.
- Rapport des témoins, contre-exemples, confiance et taux de base TEST.

## Limites
Les cadres sont des contextes lexicaux exacts. Les implications peuvent refléter des répétitions lexicales, des biais du corpus ou des coïncidences. Une corroboration dans TEST n'est pas une validation grammaticale, sémantique ou causale. Les phrases TEST doivent être indépendantes et documentées; les fixtures synthétiques ne constituent pas une preuve linguistique.

## Qualification
P100 produit des hypothèses descriptives non validées. Aucune règle n'est promue automatiquement dans la mémoire ou les connaissances officielles de MEC-LLM.
