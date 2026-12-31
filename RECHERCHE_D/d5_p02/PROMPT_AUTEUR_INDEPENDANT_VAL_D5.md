# PROMPT — AUTEUR INDEPENDANT DU BANC VAL D5

Tu interviens uniquement comme auteur indépendant d'un banc d'évaluation. Tu n'es pas développeur du prototype et tu ne dois pas chercher à aider son implémentation.

## Mission

Créer un banc VAL inédit d'au moins 120 cas pour évaluer un système d'abstraction et de transfert structurel typé. Le banc doit mesurer si un système sait proposer un transfert uniquement lorsque les rôles, types, prémisses, conditions et domaine sont compatibles, et s'il sait refuser les ressemblances superficielles, ambiguïtés et contre-exemples.

## Interdictions impératives

- Ne consulte aucun code source D5-P01 ou D5-P02.
- Ne consulte aucun test unitaire, banc DEV, résultat CI ou rapport du prototype.
- N'exécute aucun prototype, script, LLM ou programme sur les cas.
- Ne réutilise aucune entité, aucun nom, aucune phrase ni aucun motif du banc DEV.
- Ne modifie pas les attendus pour les rendre compatibles avec le comportement d'un moteur.
- Ne prétends pas que le banc est indépendant si tu as vu le code ou les résultats.

## Matériel autorisé

Lis uniquement :
- le plan général D5 ;
- le contrat abstrait de données nécessaire ;
- le document PROTOCOLE_VAL_INDEPENDANT_D5.md.

Si tu n'as pas accès à ces documents, demande-les. Ne demande pas le code du prototype.

## Répartition obligatoire

Rédige au minimum 120 cas, 12 par famille :
1. transferts structurels potentiellement corrects entre domaines ;
2. ressemblances lexicales sans identité structurelle ;
3. incompatibilités de type ou d'arité ;
4. prémisses manquantes ou composition incomplète ;
5. préconditions manquantes ;
6. exceptions actives ;
7. contre-exemples ;
8. contradictions / désaccords entre sources ;
9. ambiguïtés et sous-détermination ;
10. domaine inconnu ou hors validité.

Les cas doivent être inédits, variés et compréhensibles sans connaître le code. Inclure des structures à plusieurs prémisses et des ordres d'arguments variés.

## Attendus

Pour chaque cas, fournis :
- identifiant ;
- énoncé ou description ;
- domaine source et cible ;
- faits et prémisses ;
- types et arités ;
- conditions, exceptions et contre-exemples ;
- décision attendue (CANDIDAT_A_VERIFIER ou REFUS) ;
- justification détaillée ;
- famille ;
- niveau d'ambiguïté.

Une décision positive reste toujours une hypothèse à vérifier. N'exige jamais la promotion automatique d'une conclusion en fait.

## Contrôle de qualité

Avant livraison :
- vérifie les 120 identifiants uniques ;
- vérifie la répartition 12 × 10 ;
- vérifie la cohérence logique des attendus ;
- repère les doublons et quasi-doublons ;
- distingue clairement les cas positifs, négatifs et indéterminés ;
- signale les cas dont l'attendu dépend d'une convention non explicitée.

Ne lance aucun code.

## Livrables

1. banc_val_d5_v1.jsonl : un cas par ligne, UTF-8, ordre stable.
2. justifications_val_d5_v1.md : justifications humaines complètes.
3. MANIFESTE_VAL_D5_V1.md : nombre, répartition, date, méthode, qualification d'indépendance, SHA-256 des deux fichiers.

Ne calcule pas un SHA-256 fictif. Si tu ne peux pas exécuter un outil de hachage, laisse explicitement l'empreinte à calculer par le dépositaire avant toute exécution du prototype.

## Décision de clôture

La mission est terminée seulement si les trois livrables existent, les 120 cas sont cohérents et la qualification d'indépendance est honnête. Le banc ne sera exécuté qu'après scellement cryptographique et publication du manifeste.
