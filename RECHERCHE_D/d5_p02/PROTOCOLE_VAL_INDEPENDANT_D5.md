# PROTOCOLE DE CONSTRUCTION DU BANC VAL INDEPENDANT — D5

Version : 1.0
Date : 2026-12-31
Statut : protocole de préparation ; aucun banc VAL n'est encore créé ni scellé.

## 1. Objectif

Construire une évaluation indépendante du transfert structurel D5. Le banc doit mesurer les correspondances justifiées, les refus corrects, les faux transferts, les cas ambigus et les limites de couverture. Il ne doit pas être utilisé pour développer ni corriger le prototype.

## 2. Séparation aveugle

L'auteur du banc VAL ne doit pas consulter :
- le code source D5-P01 ou D5-P02 ;
- les tests unitaires ;
- le banc DEV de 120 cas ;
- les résultats CI ;
- les rapports de sortie détaillés du prototype.

L'auteur reçoit uniquement le cahier des charges D5 général, le contrat de données nécessaire et les objectifs d'évaluation. Il rédige les cas et les attendus sans exécuter de programme.

L'auteur du banc et le développeur du prototype doivent être deux rôles distincts. Si cette séparation n'est pas possible, le banc est qualifié « indépendant non démontré ».

## 3. Taille et répartition minimale

Créer au moins 120 cas inédits, avec attendus justifiés manuellement :
- 12 transferts structurels potentiellement corrects entre domaines ;
- 12 ressemblances lexicales sans identité structurelle ;
- 12 incompatibilités de type ou d'arité ;
- 12 prémisses manquantes ou composition incomplète ;
- 12 préconditions manquantes ;
- 12 exceptions actives ;
- 12 contre-exemples ;
- 12 contradictions ou désaccords entre sources ;
- 12 cas ambigus ou sous-déterminés ;
- 12 cas hors domaine / domaine inconnu.

Les cas doivent varier les noms, les domaines, les relations, l'ordre des arguments, le nombre de prémisses et les formulations. Ne pas reprendre les entités ou motifs du banc DEV.

## 4. Format des cas

Chaque cas doit contenir :
- identifiant stable ;
- énoncé ou description indépendante ;
- domaine source et domaine cible ;
- faits / prémisses disponibles ;
- types et arités attendus ;
- préconditions et exceptions ;
- contre-exemples et contradictions éventuels ;
- décision attendue : CANDIDAT_A_VERIFIER ou REFUS ;
- justification humaine ;
- famille d'erreur ciblée ;
- auteur et date de rédaction.

Toute conclusion positive doit rester un candidat hypothétique. Le banc ne doit jamais exiger la promotion automatique en fait valide.

## 5. Scellement

Avant la première exécution du prototype sur VAL :
1. finaliser les 120 cas et les justifications ;
2. vérifier qu'aucun cas n'est copié du banc DEV ;
3. exporter le fichier canonique UTF-8 avec ordre stable ;
4. calculer SHA-256 ;
5. enregistrer le manifeste, la taille, le nombre de cas, la date et l'identité/qualification de l'auteur ;
6. rendre le fichier VAL immuable ;
7. publier l'empreinte dans un commit distinct ;
8. seulement ensuite, autoriser l'évaluation.

Aucune correction d'attendu n'est permise après scellement. Une erreur d'attendu impose une nouvelle version VAL, un nouveau SHA-256 et une justification publique ; l'ancien VAL reste conservé.

## 6. Mesures obligatoires

Publier au minimum :
- vrais positifs, faux positifs, vrais négatifs, faux négatifs ;
- précision, rappel et exactitude ;
- taux de refus justifiés et injustifiés ;
- transferts erronés ;
- cas non couverts ;
- résultats par famille ;
- sorties brutes, empreintes et version exacte du prototype.

Un faux transfert est prioritaire : un système prudent doit refuser plutôt que produire une conclusion non justifiée.

## 7. Statut actuel et limite procédurale

D5-P02 a déjà été exécuté sur ses tests unitaires et sur un banc DEV co-construit avec le prototype. Ces exécutions ne sont pas VAL et ne prouvent aucune indépendance.

Le protocole initial D5 demandait un VAL scellé avant toute exécution expérimentale. Cette séquence n'a pas été respectée pour les tests de développement P02. Il faut le déclarer comme écart de procédure ; ne pas présenter les tests existants comme une validation indépendante.

Un VAL rédigé maintenant peut encore être aveugle à l'implémentation si son auteur n'accède pas au code, aux tests, au banc DEV ni aux résultats. Si cette séparation n'est pas vérifiable, aucune qualification d'indépendance ne doit être revendiquée.

## 8. Critère de décision

- VAL indépendant, scellé et résultat reproductible : validation limitée au périmètre effectivement mesuré.
- Faux positifs ou échec de famille : retour DEV, correction, nouveau cycle et nouvelle version du prototype ; VAL historique reste inchangé.
- Indépendance non démontrée : résultat technique interne uniquement.
- Aucun résultat ne démontre à lui seul une compréhension générale du français ou une intelligence générale.
