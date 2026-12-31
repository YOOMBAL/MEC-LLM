# AUDIT ARCHITECTURAL — D5-P02 ET EXIGENCES D5-P03

Date : 2026-12-31  
Périmètre : revue statique du code D5-P02 sur `dev/d5-p02-hardening-20261231`.  
Qualification : audit interne du développeur ; pas une expertise indépendante.

## 1. Conclusion

D5-P02 est un moteur d'unification symbolique prudent. Il vérifie des prédicats exacts, des arités, des types déclarés, des variables cohérentes, un domaine autorisé, des préconditions et des contre-exemples.

**Il ne démontre pas encore un transfert inter-domaines au sens fort.** Le code cherche les prémisses de la règle directement parmi les faits du domaine cible (`fait.domaine == domaine_cible`). Il n'existe pas encore de représentation séparée d'un cas source, d'un cas cible et d'une correspondance explicite entre les rôles source et cible. Le nom « transfert structurel » dépasse donc actuellement ce que le moteur exécute réellement.

## 2. Limites techniques observées

| Point | Comportement actuel | Conséquence |
|---|---|---|
| Domaines | Les faits utilisés doivent déjà appartenir au domaine cible. | Pas de démonstration d'un transfert source → cible. |
| Correspondance | Les variables sont unifiées par égalité d'identifiants d'entités. | Pas de mécanisme d'analogie ou d'alignement de rôles entre entités différentes. |
| Types | Égalité stricte des chaînes de types. | Pas de hiérarchie, sous-type ou conversion justifiée. |
| Prémisses | Recherche d'une première solution complète. | Les solutions concurrentes et ambiguïtés ne sont pas exposées. |
| Provenance | Présence d'une étiquette source exigée ; `Regle.provenance` n'est pas reliée aux sources des faits. | La traçabilité est partielle et ne constitue pas une vérification documentaire. |
| Conditions | Préconditions et exceptions sont des chaînes fournies par l'appelant. | Leur vérité et leur portée ne sont pas vérifiées. |
| Contre-exemples | Détection exacte du prédicat et de l'arité, variables non liées traitées comme jokers. | Politique prudente, potentiellement sur-refusante ; portée à mesurer. |
| Langue | Aucun analyseur de français ou de Wolof. | Aucun résultat de compréhension linguistique. |

## 3. Corrections P02 incluses dans la branche de durcissement

1. Un contre-exemple correspondant ne peut plus être ignoré uniquement parce que sa source est vide ou son statut non admissible.
2. Une variable de conclusion qui n'est pas liée par les prémisses est rejetée à la construction de la règle.
3. Les régressions correspondantes sont couvertes par des tests unitaires.

La CI a réussi sur le code de la révision `0e680fe59cf05b118ee444e45f721846e4708fa` : compilation, 26 méthodes de tests unitaires et banc DEV de 120 cas.

## 4. Contrat fonctionnel exigé pour D5-P03

D5-P03 ne doit pas simplement ajouter un champ de domaine. Il doit représenter explicitement deux situations distinctes :

- **Exemple source** : domaine source, faits observés, relations, types, sources et conditions de validité.
- **Cas cible** : domaine cible, entités cibles, faits connus, contraintes et informations manquantes.
- **Correspondance** : alignement explicite et justifié des rôles source ↔ cible, avec types compatibles et justification conservée.
- **Règle transférable** : relation abstraite extraite de l'exemple source, distincte des faits observés.
- **Candidat cible** : conclusion proposée, liée aux correspondances et prémisses qui la soutiennent, jamais automatiquement validée.

### Garde-fous obligatoires

- Ne jamais confondre une similitude de mots avec une correspondance de rôle.
- Refuser une correspondance sans preuve de compatibilité des types et des rôles.
- Exposer zéro, une ou plusieurs correspondances ; plusieurs solutions incompatibles doivent produire un statut ambigu, pas un choix arbitraire.
- Distinguer absence d'information, contradiction, exception active et preuve négative.
- Conserver les identifiants de sources et le chemin complet de provenance.
- Ne jamais promouvoir automatiquement un candidat en fait.
- Permettre une sortie `INDETERMINE` lorsque les données ne permettent ni candidat ni refus justifié.
- Les relations et règles doivent avoir une version de schéma explicite.

## 5. Tests D5-P03 requis avant toute revendication

1. Transfert source → cible avec deux domaines différents et correspondance explicite.
2. Même vocabulaire mais rôles inversés : refus.
3. Types incompatibles : refus.
4. Correspondance manquante : indéterminé ou refus motivé.
5. Deux correspondances concurrentes : ambiguïté explicitée.
6. Prémisse source absente : refus du transfert.
7. Fait cible contradictoire : blocage du candidat.
8. Exception limitée au domaine source : ne pas l'étendre sans justification.
9. Exception universelle : blocage.
10. Provenance manquante ou incohérente : candidat bloqué ou marqué non traçable.
11. Données incomplètes : aucune conclusion inventée.
12. Réexécution déterministe : mêmes entrées et version = même sortie.

Le banc de développement devra être séparé des futurs cas d'évaluation. Les résultats d'un banc rédigé par le développeur resteront qualifiés internes.

## 6. Décision

- D5-P02 : correction de robustesse technique utile, mais portée limitée à l'unification symbolique.
- D5-P03 : prochaine étape nécessaire pour tester réellement un transfert entre domaines.
- Aucune revendication de transfert général, de compréhension du français ou d'intelligence générale n'est autorisée à ce stade.
- Les versions historiques restent intactes ; P03 doit être développé dans une nouvelle branche.
