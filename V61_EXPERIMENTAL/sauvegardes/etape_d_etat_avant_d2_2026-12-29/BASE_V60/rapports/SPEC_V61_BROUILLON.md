# SPEC V61 — BROUILLON (à valider — ne remplace pas le cahier des charges)

**Statut : brouillon de spécification. Aucune ligne de code V61 n'est écrite. L'ordre
d'exécution (finir V60 étapes 9–19 d'abord, ou basculer maintenant) est une décision de
l'utilisateur. Ce document capture la direction donnée dans l'analyse critique pour ne rien
perdre.**

## Objectif racine

V60 a mesuré : le noyau symbolique tient (GEN/DOC/MUL/TRA 100 % à toutes les difficultés,
0 FP, 0 FN), la couche linguistique est le goulot (10/82 sur formulations claires, 72 échecs
de compréhension). **La V61 ne cherche pas à augmenter un score : elle attaque la question
« comment transformer une phrase humaine en représentation de sens que le moteur peut
raisonner, sans jamais fabriquer »** — cf. question scientifique de la mission.

## Architecture proposée (direction utilisateur)

1. **M11 reste intact** comme référence linguistique actuelle (baseline comparaison, jamais
   rétro-modifié pour gonfler les résultats).
2. **Nouveau module M13 — représentation sémantique** : construit une représentation de sens
   (rôles sémantiques : agent/patient/lieu/temps/condition, portée de négation, résolution de
   coréférence) à partir de la formulation, puis la transmet au pipeline M01/M02 existant.
3. **Mécanisme neuronal expérimental** : composant réellement entraînable (pas de simulation,
   pas d'appel externe) qui apprend les correspondances formulation↔représentation sur un
   corpus d'entraînement **généré par nous et déclaré comme tel** (tests internes) ;
   entraînement, validation, test sur partitions disjointes ; métriques d'apprentissage
   publiées avec dénominateurs.
4. **Vérification symbolique en amont** : toute interprétation de M13 est vérifiée par le
   noyau (rôles mappés sur faits/règles existants) avant usage ; les interprétations incertaines
   déclenchent une **demande de précision** — jamais une réponse affirmée non prouvée.
5. **Le réseau ne remplace rien** : logique, connaissances, preuves, mémoire et abstention
   restent symboliques. Ne pas détruire la fondation symbolique pour améliorer le langage.

## Contraintes héritées (non négociables)

- V24–V60 intouchables ; BASE_V60 immuable après création ; expériences dans
  V61_EXPERIMENTAL uniquement ; empreintes avant/après chaque étape sensible.
- Interdits conservés : fuite des vérités, promotion hypothèse→fait, masquage d'échecs,
  patron masqué en compréhension, score unique fusionné, 100 % petit échantillon = garantie.
- M11 et son jeu LNG V60 servent de régression : la V61 doit montrer ses gains **sans
  régression** sur les 419 conformes V60 (cas identiques).
- Mesures séparées : compréhension (claires/ambiguës ventilées comme l'audit B),
  demandes de précision, abstentions, réponses mal formées — dénominateurs exacts.
- Évaluation : la partie linguistique devra distinguer formulations claires vs ambiguës par
  un évaluateur externe (paquet §4) — sinon déclaré NON RÉALISÉE.

## Contenu du cahier des charges à rédiger (si validé)

- Périmètre M13 (formats d'entrée/sortie, rôles sémantiques minimaux, refus explicite) ;
- corpus d'entraînement : génération, tailles, partitions, biais déclarés ;
- mécanisme neuronal : architecture exacte, entraînement reproductible (graine), métriques ;
- plan d'évaluation : LNG V60 (100 cas) + nouveaux ensembles de paraphrases + coréférences +
  négations, clair/ambigu étiqueté par l'évaluateur ;
- critères de verdict (vocabulaire exclusif), limites déclarées, ordre d'exécution.
